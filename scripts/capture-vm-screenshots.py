#!/usr/bin/env python3
"""
Capture Beonux OS screen-by-screen screenshots from a running QEMU instance via QMP.
Saves PNG (or PPM fallback) screenshots for visual verification against:
- beonux-design-guidelines-0.0.4.pdf
- beonux-build-workbook-0.0.2.pdf
"""

import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import time
import zlib


def _save_ppm_as_png(ppm_path: str, out_png: str) -> str:
    """Rewrite QEMU's binary PPM picture as a PNG file and remove the original."""
    with open(ppm_path, "rb") as f:
        _, size, _, pixels = f.read().split(b"\n", 3)
    width, height = map(int, size.split())
    rows = b"".join(b"\0" + pixels[y * width * 3:(y + 1) * width * 3] for y in range(height))

    def chunk(kind: bytes, data: bytes) -> bytes:
        """Frame one part of a PNG file with its length and checksum."""
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(out_png, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    os.remove(ppm_path)
    return out_png


class QmpClient:
    """Minimal QEMU Machine Protocol (QMP) client over a Unix domain socket."""

    def __init__(self, sock_path: str, timeout: float = 10.0) -> None:
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(timeout)
        self.sock.connect(sock_path)
        self._buf = b""
        self._recv_json()  # greeting
        self.cmd("qmp_capabilities")

    def _recv_json(self) -> dict:
        while b"\n" not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("QMP socket closed")
            self._buf += chunk
        line, self._buf = self._buf.split(b"\n", 1)
        return json.loads(line.decode("utf-8"))

    def cmd(self, execute: str, arguments: dict | None = None) -> dict:
        """Send a QMP command and wait for its synchronous return or error reply."""
        payload = {"execute": execute}
        if arguments:
            payload["arguments"] = arguments
        self.sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
        while True:
            msg = self._recv_json()
            if "return" in msg or "error" in msg:
                if "error" in msg:
                    raise RuntimeError(f"QMP error on {execute}: {msg['error']}")
                return msg

    def send_keys(self, keys: list[str], hold_ms: int = 80) -> None:
        """Send a chord of QEMU qcode key events held for `hold_ms` milliseconds."""
        qkeys = [{"type": "qcode", "data": k} for k in keys]
        self.cmd("send-key", {"keys": qkeys, "hold-time": hold_ms})

    def type_text(self, text: str, press_enter: bool = True) -> None:
        """Type an ASCII string key-by-key into the guest console via QMP."""
        qcode_map = {
            " ": "spc", "-": "minus", "_": "shift-minus", ".": "dot",
        }
        for ch in text:
            if ch.isupper():
                self.send_keys(["shift", ch.lower()], hold_ms=30)
            elif ch in qcode_map:
                key = qcode_map[ch]
                if "-" in key:
                    self.send_keys(key.split("-"), hold_ms=30)
                else:
                    self.send_keys([key], hold_ms=30)
            else:
                self.send_keys([ch], hold_ms=30)
            time.sleep(0.03)
        if press_enter:
            self.send_keys(["ret"], hold_ms=50)

    def screendump(self, out_png: str, retries: int = 20, retry_delay: float = 0.5) -> str:
        """Capture the guest display to `out_png`, retrying until a surface exists."""
        ppm_path = out_png[:-4] + ".ppm" if out_png.endswith(".png") else out_png + ".ppm"
        for attempt in range(retries):
            try:
                self.cmd("screendump", {"filename": ppm_path})
                break
            except RuntimeError as exc:
                if "no surface" in str(exc) and attempt + 1 < retries:
                    time.sleep(retry_delay)
                    continue
                raise

        return _save_ppm_as_png(ppm_path, out_png)


class VncClient:
    """Minimal RFB/VNC client for capturing rendered frames from QEMU egl-headless."""

    def __init__(self, sock_path: str, timeout: float = 15.0) -> None:
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(timeout)
        self.sock.connect(sock_path)
        self._recvn(12)  # RFB version
        self.sock.sendall(b"RFB 003.008\n")
        n_sec = self._recvn(1)[0]
        self._recvn(n_sec)
        self.sock.sendall(b"\x01")  # None auth
        if struct.unpack(">I", self._recvn(4))[0] != 0:
            raise RuntimeError("VNC authentication failed")
        self.sock.sendall(b"\x01")  # shared flag
        init = self._recvn(24)
        self.width, self.height = struct.unpack(">HH", init[:4])
        name_len = struct.unpack(">I", init[20:24])[0]
        self._recvn(name_len)
        # SetEncodings: Raw (0), DesktopSize (-223)
        self.sock.sendall(struct.pack(">BxHii", 2, 2, 0, -223))

    def close(self) -> None:
        """Close the underlying VNC Unix socket."""
        self.sock.close()

    def click(self, x: int, y: int) -> None:
        """Move the VNC pointer to `(x, y)` and perform a primary mouse click."""
        self.sock.sendall(struct.pack(">BBHH", 5, 0, x, y))
        time.sleep(0.05)
        self.sock.sendall(struct.pack(">BBHH", 5, 1, x, y))
        time.sleep(0.05)
        self.sock.sendall(struct.pack(">BBHH", 5, 0, x, y))

    def _recvn(self, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise RuntimeError("VNC socket closed")
            buf.extend(chunk)
        return bytes(buf)

    def screendump(self, out_png: str) -> str:
        """Request a full framebuffer update over VNC and save it to `out_png`."""
        ppm_path = out_png[:-4] + ".ppm" if out_png.endswith(".png") else out_png + ".ppm"
        for _ in range(10):
            self.sock.sendall(struct.pack(">BBHHHH", 3, 0, 0, 0, self.width, self.height))
            while True:
                msg_type = self._recvn(1)[0]
                if msg_type == 0:  # FramebufferUpdate
                    self._recvn(1)
                    n_rects = struct.unpack(">H", self._recvn(2))[0]
                    saved = False
                    for _ in range(n_rects):
                        rx, ry, rw, rh, enc = struct.unpack(">HHHHi", self._recvn(12))
                        if enc == -223:
                            self.width, self.height = rw, rh
                        elif enc == 0:
                            raw = self._recvn(rw * rh * 4)
                            if rw == self.width and rh == self.height:
                                rgb = bytearray(rw * rh * 3)
                                rgb[0::3] = raw[2::4]
                                rgb[1::3] = raw[1::4]
                                rgb[2::3] = raw[0::4]
                                with open(ppm_path, "wb") as f:
                                    f.write(f"P6\n{rw} {rh}\n255\n".encode("ascii"))
                                    f.write(rgb)
                                saved = True
                        else:
                            raise RuntimeError(f"Unsupported VNC encoding: {enc}")
                    if saved:
                        return _save_ppm_as_png(ppm_path, out_png)
                    break
                if msg_type == 1:  # SetColourMapEntries
                    self._recvn(3)
                    n_colors = struct.unpack(">H", self._recvn(2))[0]
                    self._recvn(n_colors * 6)
                elif msg_type == 2:  # Bell
                    pass
                elif msg_type == 3:  # ServerCutText
                    self._recvn(3)
                    length = struct.unpack(">I", self._recvn(4))[0]
                    self._recvn(length)
        raise RuntimeError("Timed out waiting for full VNC frame")


def build_demo_gif(frame_paths: list[str], gif_path: str, width: int = 1280, duration_ms: int = 1400) -> None:
    """Assemble captured PNG frames into an optimised looping demo GIF."""
    os.makedirs(os.path.dirname(os.path.abspath(gif_path)), exist_ok=True)
    valid_frames = [p for p in frame_paths if os.path.isfile(p)]
    if not valid_frames:
        return

    try:
        from PIL import Image
        frames = []
        for path in valid_frames:
            with Image.open(path) as img:
                rgb = img.convert("RGB")
                if rgb.width > width:
                    h = max(1, round(rgb.height * (width / rgb.width)))
                    rgb = rgb.resize((width, h), Image.Resampling.LANCZOS)
                frames.append(rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=duration_ms,
            loop=0,
            optimize=True,
        )
        print(f"[screenshots] Saved demo GIF: {gif_path} ({len(frames)} frames)")
        return
    except Exception:
        pass

    for tool in ("magick", "convert"):
        if shutil.which(tool):
            delay_cs = str(max(10, duration_ms // 10))
            subprocess.run(
                [tool, "-delay", delay_cs, "-loop", "0", *valid_frames, "-resize", f"{width}x", gif_path],
                check=True,
            )
            print(f"[screenshots] Saved demo GIF via {tool}: {gif_path} ({len(valid_frames)} frames)")
            return

    print("[screenshots] Neither Pillow nor ImageMagick available; skipping GIF assembly", file=sys.stderr)


def main() -> int:
    """Run the end-to-end QEMU screenshot capture sequence and emit a demo GIF."""
    qmp_sock = sys.argv[1] if len(sys.argv) > 1 else "/tmp/beonux-qmp.sock"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/tmp/beonux/screenshots"
    gif_path = sys.argv[3] if len(sys.argv) > 3 else "docs/assets/beonux-demo.gif"
    vnc_sock = sys.argv[4] if len(sys.argv) > 4 else "/tmp/beonux-vnc.sock"
    os.makedirs(out_dir, exist_ok=True)

    qmp = None
    for _ in range(120):
        if os.path.exists(qmp_sock):
            try:
                qmp = QmpClient(qmp_sock)
                break
            except (ConnectionRefusedError, FileNotFoundError, OSError):
                pass
        time.sleep(0.5)
    if qmp is None:
        print(f"[screenshots] QMP socket not ready: {qmp_sock}", file=sys.stderr)
        return 1

    use_vnc = False
    for _ in range(20):
        if os.path.exists(vnc_sock):
            try:
                probe = VncClient(vnc_sock)
                probe.close()
                use_vnc = True
                break
            except (ConnectionRefusedError, FileNotFoundError, OSError):
                pass
        time.sleep(0.25)

    def capture_frame(out_png: str) -> str:
        """Capture a single frame via VNC when available, otherwise via QMP."""
        if use_vnc:
            client = VncClient(vnc_sock)
            try:
                return client.screendump(out_png)
            finally:
                client.close()
        return qmp.screendump(out_png)

    # Wait past OVMF so 01-boot-plymouth captures the initrd Plymouth splash
    time.sleep(10.5)
    saved_frames: list[str] = []
    saved_frames.append(capture_frame(os.path.join(out_dir, "01-boot-plymouth.png")))
    print(f"[screenshots] Saved {saved_frames[-1]}")

    time.sleep(19.5)
    # Create first-boot account on tty1 so greetd launches dux-greeter GUI
    qmp.type_text("Beonux Demo")
    time.sleep(1.0)
    qmp.send_keys(["ret"])
    time.sleep(1.0)
    qmp.type_text("beonux")
    time.sleep(1.0)
    qmp.type_text("beonux")
    time.sleep(8.0)

    saved_frames.append(capture_frame(os.path.join(out_dir, "02-greeter.png")))
    print(f"[screenshots] Saved {saved_frames[-1]}")

    # Sign in through dux-greeter GUI (open "Select user...", pick first user, enter password)
    if use_vnc:
        client = VncClient(vnc_sock)
        try:
            client.screendump(os.path.join(out_dir, "02-greeter.png"))
            client.click(client.width // 2, client.height // 2)
            time.sleep(0.8)
            client.click(client.width // 2 - 40, client.height // 2 - 45)
            time.sleep(0.8)
        finally:
            client.close()
    qmp.type_text("beonux")
    time.sleep(8.0)

    # Dismiss "What's New" window if shown on first login
    qmp.send_keys(["meta_l", "q"])
    time.sleep(0.5)
    if use_vnc:
        client = VncClient(vnc_sock)
        try:
            client.click(976, 80)
        finally:
            client.close()
        time.sleep(0.5)

    captures = [
        ("03-desktop-dusk.png", None, None, 2.0, None),
        ("04-launcher.png", ["meta_l", "spc"], None, 1.5, ["esc"]),
        ("05-control-centre.png", None, (1152, 22), 1.5, ["esc"]),
        ("06-notifications.png", ["meta_l", "n"], None, 1.5, ["esc"]),
        ("07-overview.png", ["meta_l", "tab"], None, 1.5, ["meta_l", "tab"]),
        ("08-terminal-kitty.png", ["meta_l", "ret"], None, 2.0, None),
        ("09-files-yazi.png", ["meta_l", "e"], None, 2.0, None),
        ("10-power-menu.png", ["ctrl", "alt", "delete"], None, 1.5, None),
    ]

    for filename, keys, click_pos, wait_s, close_keys in captures:
        if keys:
            qmp.send_keys(keys)
        if click_pos and use_vnc:
            client = VncClient(vnc_sock)
            try:
                client.click(click_pos[0], click_pos[1])
            finally:
                client.close()
        time.sleep(wait_s)
        saved = capture_frame(os.path.join(out_dir, filename))
        saved_frames.append(saved)
        print(f"[screenshots] Saved {saved}")
        if close_keys:
            qmp.send_keys(close_keys)
            time.sleep(0.5)

    if gif_path:
        build_demo_gif(saved_frames, gif_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
