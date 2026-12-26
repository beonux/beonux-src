"""Start a built image in QEMU and test what it promises: sign-in, update, rollback, tampering.

The image is tested exactly as it was built. QEMU hands the guest a systemd
credential that adds one unit, a root shell on a private virtual port, and the
cases talk to the system through that shell. Nothing on the disk provides it.
"""
import argparse
import base64
import functools
import hashlib
import http.server
import importlib.util
import json
import os
import platform
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

PORT = "beonux.test"
KVM = platform.machine() == "x86_64" and os.access("/dev/kvm", os.R_OK | os.W_OK)
# Without KVM the guest is emulated, and everything in it takes far longer.
PATIENCE = 1 if KVM else 8
# niri only draws on accelerated graphics. QEMU offers them through a render node
# of this host; the kernel module vgem makes one where there is no graphics card.
RENDER = next((path for path in sorted(Path("/dev/dri").glob("renderD*"))
               if os.access(path, os.R_OK | os.W_OK)), None)
SLOT = {"usr": "8484680c-9521-48c6-9c11-b0720656f69e"}

# The port reads as closed until QEMU has reported the host's side of it, which
# ends the shell. So start it again whenever it ends.
SHELL_UNIT = f"""[Unit]
ConditionPathExists=!/etc/initrd-release
DefaultDependencies=no
After=systemd-remount-fs.service systemd-tmpfiles-setup-dev.service
StartLimitIntervalSec=0
[Service]
Restart=always
RestartSec=200ms
ExecStart=/usr/bin/bash -c 'exec /usr/bin/bash <>/dev/virtio-ports/{PORT} >&0 2>&1'
"""
SHELL_WANTED = "[Unit]\nWants=beonux-test-shell.service\n"


class Failure(Exception):
    """The image did not do what it promises."""


class Silence(Failure):
    """The system did not answer in time."""


def firmware():
    """Find a paired OVMF firmware image and writable variables template."""
    for prefix, code, variables in (
        ("/usr/share/OVMF", "OVMF_CODE_4M.fd", "OVMF_VARS_4M.fd"),
        ("/usr/share/edk2/x64", "OVMF_CODE.4m.fd", "OVMF_VARS.4m.fd"),
    ):
        pair = (Path(prefix, code), Path(prefix, variables))
        if all(path.is_file() for path in pair):
            return pair
    raise FileNotFoundError("Install OVMF with the x86-64 4 MB firmware and variables")


def credential(name, text):
    """Pass one systemd credential to the guest through its firmware tables."""
    value = base64.b64encode(text.encode()).decode()
    return ["-smbios", f"type=11,value=io.systemd.credential.binary:{name}={value}"]


def connect(path):
    """Connect to a socket that QEMU is about to create."""
    for _ in range(100):
        try:
            link = socket.socket(socket.AF_UNIX)
            link.connect(str(path))
            return link
        except OSError:
            link.close()
            time.sleep(0.1)
    raise Failure("QEMU did not start. See qemu.log.")


def vnc_client():
    """Load the VNC client of the screenshot tour, whose file name cannot be imported."""
    path = Path(__file__).with_name("capture-vm-screenshots.py")
    spec = importlib.util.spec_from_file_location("capture", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.VncClient


class Machine:
    """One computer. Its disk and firmware variables last from one start to the next."""

    def __init__(self, image, work, results):
        self.work, self.results = work, results
        self.starts = 0
        self.process = self.shell = self.monitor = None
        self.disk = work / "disk.raw"
        subprocess.run(["cp", "--sparse=always", "--reflink=auto", str(image), str(self.disk)], check=True)
        os.truncate(self.disk, image.stat().st_size + 4 * 1024**3)
        self.code, variables = firmware()
        self.variables = work / "vars.fd"
        shutil.copyfile(variables, self.variables)

    def start(self, seconds=180):
        """Switch the computer on and wait for its root shell."""
        self.power_on()
        end = time.monotonic() + seconds * PATIENCE
        while True:
            # Whatever is sent before the shell is ready can be lost, so keep asking.
            try:
                self.try_run("true", 2)
                break
            except Silence:
                if self.process.poll() is not None or time.monotonic() > end:
                    raise Failure("The system did not start") from None
        # The answers to earlier questions come first, and end here.
        self.run("true")

    def power_on(self):
        """Switch the computer on."""
        self.starts += 1
        log = self.results / f"serial-{self.starts}.log"
        sockets = {name: self.work / f"{name}-{self.starts}" for name in ("shell", "monitor")}
        qemu = [
            "qemu-system-x86_64", "-machine", "q35", "-accel", "kvm" if KVM else "tcg,thread=multi",
            "-cpu", "host" if KVM else "max", "-smp", "4", "-m", "4096",
            "-drive", f"if=pflash,format=raw,readonly=on,file={self.code}",
            "-drive", f"if=pflash,format=raw,file={self.variables}",
            "-drive", f"if=virtio,format=raw,file={self.disk}",
            "-nic", "user,model=virtio-net-pci", "-device", "virtio-rng-pci",
            "-display", f"egl-headless,rendernode={RENDER}" if RENDER else "none",
            "-vga", "none", "-device", "virtio-vga-gl" if RENDER else "virtio-vga", "-no-reboot",
            "-serial", f"file:{log}",
            "-device", "virtio-serial",
            "-chardev", f"socket,id=shell,path={sockets['shell']},server=on,wait=off",
            "-device", f"virtserialport,chardev=shell,name={PORT}",
            "-qmp", f"unix:{sockets['monitor']},server=on,wait=off",
            # Accelerated pictures can only be read over VNC.
            *(["-vnc", f"unix:{self.work / 'vnc'}", "-device", "virtio-tablet-pci"] if RENDER else []),
            *credential("systemd.extra-unit.beonux-test-shell.service", SHELL_UNIT),
            *credential("systemd.unit-dropin.sysinit.target", SHELL_WANTED),
        ]
        with (self.results / "qemu.log").open("a") as errors:
            self.process = subprocess.Popen(qemu, stdin=subprocess.DEVNULL, stdout=errors, stderr=errors)
        self.shell = connect(sockets["shell"])
        self.monitor = connect(sockets["monitor"]).makefile("rw")
        self.ask("qmp_capabilities")

    def ask(self, name, **arguments):
        """Send QEMU one command and wait until it is done."""
        self.monitor.write(json.dumps({"execute": name, "arguments": arguments}) + "\n")
        self.monitor.flush()
        for line in self.monitor:
            answer = json.loads(line)
            if "error" in answer:
                raise Failure(f"QEMU refused {name}: {answer['error']}")
            if "return" in answer:
                return
        raise Failure("QEMU closed its monitor. See qemu.log.")

    def screenshot(self, name):
        """Save what the screen shows."""
        if RENDER:
            viewer = vnc_client()(str(self.work / "vnc"))
            try:
                viewer.screendump(str(self.results / f"{name}.png"))
            finally:
                viewer.close()
            return
        self.ask("screendump", filename=str(self.results / f"{name}.png"), format="png")

    def picture(self, name, seconds=60):
        """Wait until the screen shows more than plain colour and holds still, and save it."""
        path = self.results / f"{name}.png"
        end = time.monotonic() + seconds * PATIENCE
        before = b""
        while time.monotonic() < end:
            self.screenshot(name)
            now = path.read_bytes()
            # A blank screen, or one with only text, packs into a few kilobytes.
            if len(now) > 40_000 and now == before:
                return
            before = now
            time.sleep(1)
        raise Failure(f"Nothing was drawn for: {name}")

    def click(self, x, y):
        """Click at a place given in thousandths of the screen's width and height."""
        at = [{"type": "abs", "data": {"axis": axis, "value": value * 32767 // 1000}}
              for axis, value in (("x", x), ("y", y))]
        self.ask("input-send-event", events=at)
        for down in (True, False):
            time.sleep(0.3)
            self.ask("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])

    def type(self, text):
        """Type on the keyboard, then press Enter."""
        for char in text + "\n":
            keys = {"\n": ["ret"], " ": ["spc"]}.get(char, [char.lower()])
            keys = ["shift", *keys] if char.isupper() else keys
            self.ask("send-key", keys=[{"type": "qcode", "data": key} for key in keys])
            time.sleep(0.1)

    def try_run(self, command, seconds=30):
        """Run a command as root and return its exit status and output."""
        mark = hashlib.sha256(os.urandom(16)).hexdigest()[:16]
        line = f"bash -c {shlex.quote(command)} </dev/null; printf '\\n{mark} %d\\n' $?\n"
        self.shell.settimeout(seconds * PATIENCE)
        text = b""
        try:
            self.shell.sendall(line.encode())
            while not (found := re.search(rf"\n{mark} (\d+)\n".encode(), text)):
                part = self.shell.recv(65536)
                if not part:
                    raise Failure(f"The system stopped during: {command}")
                text += part
        except TimeoutError:
            raise Silence(f"No answer in {seconds * PATIENCE} seconds to: {command}") from None
        return int(found[1]), text[:found.start()].decode(errors="replace").strip()

    def run(self, command, seconds=30):
        """Run a command as root that must work, and return its output."""
        status, output = self.try_run(command, seconds)
        if status:
            raise Failure(f"Exit status {status} from: {command}\n{output}")
        return output

    def wait_for(self, what, command, seconds=60):
        """Wait until a command works."""
        end = time.monotonic() + seconds * PATIENCE
        while time.monotonic() < end:
            if self.try_run(command)[0] == 0:
                return
            time.sleep(1)
        raise Failure(f"Waited {seconds * PATIENCE} seconds in vain for {what}")

    def restart(self):
        """Restart the way a person would, and wait for the root shell."""
        self.shell.sendall(b"systemctl reboot\n")
        self.process.wait(timeout=120 * PATIENCE)
        self.close()
        self.start()

    def close(self):
        """Switch the computer off."""
        if self.process:
            self.process.kill()
            self.process.wait()
            for link in (self.shell, self.monitor):
                if link:
                    link.close()
            self.process = None


def version(machine):
    """Return the version that is running."""
    return machine.run(". /usr/lib/os-release; echo $IMAGE_VERSION")


def add_account(machine):
    """Make the first account without the keyboard, with a file to look for later."""
    machine.run("useradd --create-home --groups wheel ana && echo ana:correcthorse | chpasswd")
    machine.run("echo keep > /home/ana/file && sync")
    machine.run("systemctl kill beonux-create-account.service; "
                "systemctl reset-failed; systemctl restart beonux-create-account.service", 60)
    machine.run("systemctl start greetd.service", 60)


def expect_trial(machine, passes):
    """Check what the boot check decides about the running system.

    systemd runs it by itself only while an update is on trial. Starting it
    joins that run, or begins one on a system that is not on trial.
    """
    status, _ = machine.try_run("systemctl start beonux-health.service", 180)
    if (status == 0) != passes:
        raise Failure(f"The boot check ended with status {status}:\n" + machine.try_run(
            "systemctl --failed --no-legend; journalctl -b -o cat -u beonux-health.service -u greetd.service")[1])


def on_trial(machine):
    """Tell whether the running version still has to prove itself: its boot entry carries a counter."""
    entry = machine.run(f"ls /efi/EFI/Linux /boot/EFI/Linux 2>/dev/null | grep _{version(machine)} | sort -u")
    return "+" in entry


class Release:
    """A newer version, served to the guest the way a release page would."""

    def __init__(self, folder, work):
        self.work = work
        self.site = work / "site"
        self.site.mkdir()
        payloads = [p for p in folder.iterdir()
                    if re.search(r"\.(usr|usr-verity|usr-verity-sig)\.[0-9a-f]+\.raw\.zst$|\.efi$", p.name)]
        uki = next(p for p in payloads if p.suffix == ".efi")
        self.version = uki.stem.rsplit("_", 1)[1]
        for payload in payloads:
            (self.site / payload.name).symlink_to(payload.resolve())
        sums = "".join(f"{hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()}  {p.name}\n" for p in payloads)
        (self.site / "SHA256SUMS").write_text(sums)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(self.site))
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def sign(self, name):
        """Sign the list of files with a throwaway key and return the public key."""
        home = self.work / name
        home.mkdir(mode=0o700)
        gpg = ["gpg", "--homedir", str(home), "--batch", "--quiet", "--yes"]
        subprocess.run([*gpg, "--passphrase", "", "--quick-gen-key", name, "ed25519", "sign"], check=True)
        subprocess.run([*gpg, "--detach-sign", "--output", str(self.site / "SHA256SUMS.gpg"),
                        str(self.site / "SHA256SUMS")], check=True)
        return subprocess.check_output([*gpg, "--export"])

    def offer(self, machine, key):
        """Point the guest's updater here, and make it trust one key."""
        address = f"http://10.0.2.2:{self.server.server_port}"
        machine.run("mkdir -p /etc/sysupdate.d && cp /usr/lib/sysupdate.d/*.transfer /etc/sysupdate.d/ && "
                    f"sed -i 's|^Path=https://.*|Path={address}|' /etc/sysupdate.d/*.transfer")
        machine.run(f"echo {base64.b64encode(key).decode()} | base64 -d > /etc/systemd/import-pubring.gpg")
        machine.wait_for("the network", f"curl -sf -o /dev/null {address}/SHA256SUMS")


def slots(machine):
    """Return the names of the two system partitions."""
    return sorted(machine.run(f"lsblk -rno PARTTYPE,PARTLABEL | sed -n 's/^{SLOT['usr']} //p'").split())


def case_signin(machine, _release):
    """The first account is made at the console, and only its password opens the desktop."""
    if not RENDER:
        raise Failure("This needs a render node: sudo modprobe vgem, and access to /dev/dri/renderD*")
    machine.start()
    machine.wait_for("the account prompt",
                     "systemctl show beonux-create-account.service -p ActiveState | grep -q =activating")
    time.sleep(3 * PATIENCE)
    machine.screenshot("account")
    for answer in ("Ana Moreno", "", "correcthorse", "correcthorse"):
        machine.type(answer)
        time.sleep(PATIENCE)
    machine.wait_for("the account", "getent passwd ana")
    machine.run("passwd -S ana | grep -q ' P ' && passwd -S root | grep -q ' L '")
    expect_trial(machine, passes=True)
    machine.picture("greeter")
    # Open the list of accounts, then pick the only one.
    machine.click(500, 500)
    time.sleep(PATIENCE)
    machine.picture("accounts")
    machine.click(470, 443)
    time.sleep(PATIENCE)
    machine.picture("password")
    if machine.try_run("pgrep -u ana")[0] == 0:
        raise Failure("The account was signed in without a password")
    machine.type("wronghorse")
    time.sleep(8 * PATIENCE)
    if machine.try_run("pgrep -u ana")[0] == 0:
        raise Failure("A wrong password was accepted")
    machine.screenshot("refused")
    machine.type("correcthorse")
    machine.wait_for("the desktop", "pgrep -u ana -x niri && pgrep -u ana -f 'dms|quickshell'", 90)
    time.sleep(5 * PATIENCE)
    machine.picture("desktop")
    # Only systemd-resolved, which answers this computer's own programs, may listen.
    ports = machine.run("ss -Htulnp | grep -vE ' 127[.]0[.]0[.]5[34](%lo)?:53 ' || true")
    if ports:
        raise Failure(f"Something listens on the network after signing in:\n{ports}")


def case_update(machine, release):
    """An update that is not signed by the trusted key is refused; a signed one starts and stays."""
    machine.start()
    old = version(machine)
    add_account(machine)
    expect_trial(machine, passes=True)
    trusted = release.sign("trusted")
    release.sign("stranger")
    release.offer(machine, trusted)
    status, output = machine.try_run("beonux-update --try-once", 600)
    if status == 0 or slots(machine) != ["_empty", f"usr_{old}"]:
        raise Failure(f"An update signed by a stranger was not refused:\n{output}")
    print("Refused an update signed by a stranger")

    release.offer(machine, release.sign("trusted-again"))
    print(machine.run("beonux-update --try-once", 600))
    machine.restart()
    if version(machine) != release.version:
        raise Failure(f"Expected {release.version} to start, found {version(machine)}")
    expect_trial(machine, passes=True)
    machine.wait_for("the approval", "systemctl is-active systemd-bless-boot.service")
    if on_trial(machine):
        raise Failure("The boot check passed, but the update is still on trial")
    machine.run("beonux-update --keep", 60)
    machine.restart()
    if version(machine) != release.version:
        raise Failure("The update did not stay after it was kept")
    machine.run("grep -qx keep /home/ana/file")


def case_rollback(machine, release):
    """An update whose login screen crashes is given up, and the old system returns with all files."""
    machine.start()
    old = version(machine)
    add_account(machine)
    expect_trial(machine, passes=True)
    # The login screen crashes on the new version only.
    machine.run("mkdir -p /etc/systemd/system/greetd.service.d && printf '%s\\n' '[Service]' "
                f"'ExecStartPre=/usr/bin/bash -c \"! grep -q {release.version} /usr/lib/os-release\"' "
                "> /etc/systemd/system/greetd.service.d/zz-test.conf")
    release.offer(machine, release.sign("trusted"))
    print(machine.run("beonux-upgrade apply", 600))
    for attempt in range(1, 4):
        machine.restart()
        if version(machine) != release.version:
            raise Failure(f"Attempt {attempt} of 3 started {version(machine)}")
        expect_trial(machine, passes=False)
        if not on_trial(machine):
            raise Failure("The broken update was approved")
        print(f"Attempt {attempt}: the broken update was not approved")
    machine.restart()
    if version(machine) != old:
        raise Failure(f"Expected {old} to return, found {version(machine)}")
    expect_trial(machine, passes=True)
    machine.run("grep -qx keep /home/ana/file")


def case_tamper(machine, _release):
    """One changed block in the system is refused when it is read."""
    machine.start()
    table = json.loads(machine.run("sfdisk --json /dev/vda"))["partitiontable"]
    part = next(p for p in table["partitions"]
                if p["type"].lower() == SLOT["usr"] and p["name"] != "_empty")
    # A block well inside the compressed files, away from the superblock.
    block = 20000
    read = f"dd if=/dev/mapper/usr of=/dev/null bs=4096 skip={block} count=1 iflag=direct"
    machine.run(read)
    machine.shell.sendall(b"systemctl poweroff\n")
    machine.process.wait(timeout=120 * PATIENCE)
    machine.close()
    offset = part["start"] * table["sectorsize"] + block * 4096
    with machine.disk.open("r+b") as disk:
        disk.seek(offset)
        sector = disk.read(512)
        disk.seek(offset)
        disk.write(bytes(byte ^ 0xFF for byte in sector))
    try:
        machine.start()
        status, output = machine.try_run(read)
    except Failure as stopped:
        print(f"The changed system did not start: {stopped}")
        return
    if status == 0:
        raise Failure("A changed block was read as if nothing had happened")
    print(f"The changed block was refused: {output}")


CASES = {name[5:]: case for name, case in list(globals().items()) if name.startswith("case_")}


def main():
    """Run one case."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("image", type=Path, help="the disk image, unpacked")
    parser.add_argument("results", type=Path, help="where to keep the logs and screenshots")
    parser.add_argument("--next", type=Path, help="the folder that holds a newer build, for update and rollback")
    args = parser.parse_args()
    if args.case in ("update", "rollback") and not args.next:
        parser.error(f"{args.case} needs --next")
    args.results.mkdir(parents=True, exist_ok=True)
    sys.stdout.reconfigure(line_buffering=True)
    begin = time.monotonic()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/var/tmp")) as tmp:
        machine = Machine(args.image.resolve(), Path(tmp), args.results.resolve())
        release = Release(args.next, Path(tmp)) if args.next else None
        try:
            CASES[args.case](machine, release)
        except (Failure, subprocess.SubprocessError) as failure:
            if machine.process and machine.process.poll() is None:
                machine.screenshot("failure")
            sys.exit(f"FAIL {args.case}: {failure}")
        finally:
            machine.close()
    print(f"PASS {args.case} in {time.monotonic() - begin:.0f}s, {machine.starts} start(s)")


if __name__ == "__main__":
    main()
