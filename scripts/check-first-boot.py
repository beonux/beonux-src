"""Boot an immutable copy through UEFI and wait for the first-account prompt."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import time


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


def receive(process):
    """Read one JSON response or event from the QEMU monitor."""
    line = process.stdout.readline()
    if not line:
        raise RuntimeError("QEMU closed its monitor. See qemu.log and serial.log.")
    return json.loads(line)


def command(process, name, **arguments):
    """Send one monitor command and wait for its result."""
    request = {"execute": name, "arguments": arguments}
    process.stdin.write(json.dumps(request) + "\n")
    process.stdin.flush()
    while True:
        response = receive(process)
        if "return" in response:
            return
        if "error" in response:
            raise RuntimeError(response["error"])


def check_boot(image, results):
    """Boot a snapshot and save evidence of the first-user account prompt."""
    results.mkdir(parents=True, exist_ok=True)
    code, variables = firmware()
    kvm = platform.machine() == "x86_64" and os.access("/dev/kvm", os.R_OK | os.W_OK)
    with tempfile.TemporaryDirectory() as tmp, (results / "qemu.log").open("w") as errors:
        nvram = Path(tmp, "vars.fd")
        shutil.copyfile(variables, nvram)
        qemu = [
            "qemu-system-x86_64", "-machine", "q35", "-accel", "kvm" if kvm else "tcg",
            "-cpu", "host" if kvm else "max", "-smp", "2", "-m", "3072",
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
            "-drive", f"if=pflash,format=raw,file={nvram}",
            "-drive", f"if=virtio,format=raw,snapshot=on,file={image}",
            "-nic", "none", "-display", "none", "-vga", "std", "-no-reboot",
            "-serial", f"file:{results / 'serial.log'}", "-qmp", "stdio",
        ]
        start = time.monotonic()
        with subprocess.Popen(qemu, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=errors, text=True) as process:
            try:
                if "QMP" not in receive(process):
                    raise RuntimeError("Expected a QEMU monitor greeting")
                command(process, "qmp_capabilities")
                screen = results / "screen.png"
                while time.monotonic() - start < 480:
                    time.sleep(10)
                    command(process, "screendump", filename=str(screen), format="png")
                    lines = subprocess.check_output(
                        ["tesseract", str(screen), "stdout"], stderr=subprocess.DEVNULL, text=True,
                    )
                    (results / "screen.txt").write_text(lines)
                    if "create your account" in " ".join(lines.casefold().split()):
                        print(f"Reached the first-account prompt in {time.monotonic() - start:.0f}s")
                        return
                raise RuntimeError("Account setup did not appear within eight minutes")
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disk", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    check_boot(args.disk.resolve(), args.results.resolve())
