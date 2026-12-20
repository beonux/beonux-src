#!/usr/bin/env bash
# Beonux VM Test Harness: QEMU + KVM + OVMF (UEFI) + swtpm (TPM 2.0) + VirtIO-GPU
# Supports both interactive GUI mode (-display sdl,gl=on) and --headless serial mode.
set -euo pipefail

PROFILE="${1:-znver4}"
MODE="${2:---gui}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$(uname -s)" = "Darwin" ]; then
    if command -v orb >/dev/null 2>&1; then
        exec orb bash "$ROOT_DIR/scripts/test-vm.sh" "$PROFILE" "$MODE"
    elif command -v limactl >/dev/null 2>&1; then
        VM="${BEONUX_LIMA_VM:-beonux-builder}"
        exec limactl shell "$VM" bash "$ROOT_DIR/scripts/test-vm.sh" "$PROFILE" "$MODE"
    else
        echo "[test-vm] Requires Linux KVM/QEMU (or OrbStack/Lima on macOS)." >&2
        exit 1
    fi
fi

cd "$ROOT_DIR"

case "$PROFILE" in
    x86-64-v3|x86-64-v4|znver4|installer) ;;
    *) echo "Unknown disk profile: $PROFILE" >&2; exit 2 ;;
esac
IMAGE_ID=$(sed -n 's/^ImageId=//p' "mkosi.profiles/$PROFILE/mkosi.conf")
ZST_IMG=$(python3 scripts/select-vm-image.py mkosi.output "$IMAGE_ID")
VM_TMP=$(mktemp -d "${TMPDIR:-/var/tmp}/beonux-guest.XXXXXX")
trap 'rm -rf "$VM_TMP"' EXIT
RAW_IMG="$VM_TMP/disk.raw"
zstd -d "$ZST_IMG" -o "$RAW_IMG"

OVMF_CODE=/usr/share/edk2/x64/OVMF_CODE.4m.fd
OVMF_VARS_SRC=/usr/share/edk2/x64/OVMF_VARS.4m.fd
if [[ ! -r "$OVMF_CODE" || ! -r "$OVMF_VARS_SRC" ]]; then
    OVMF_CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
    OVMF_VARS_SRC=/usr/share/OVMF/OVMF_VARS_4M.fd
fi
OVMF_VARS="$VM_TMP/vars.fd"
cp "$OVMF_VARS_SRC" "$OVMF_VARS"
if [[ $(uname -m) == x86_64 && -w /dev/kvm ]]; then
    acceleration=(-accel kvm -cpu host)
else
    acceleration=(-accel tcg -cpu max)
fi

QEMU_ARGS=(
    "-machine" "type=q35,hpet=off"
    "${acceleration[@]}"
    "-smp" "4"
    "-m" "4096M"
    "-device" "virtio-rng-pci"
    "-drive" "if=pflash,format=raw,readonly=on,file=${OVMF_CODE}"
    "-drive" "if=pflash,format=raw,file=${OVMF_VARS}"
    "-drive" "file=${RAW_IMG},format=raw,if=virtio"
    "-nic" "user,model=virtio-net-pci"
)

SWTPM_PID=""
QEMU_PID=""
cleanup() {
    if [ -n "$QEMU_PID" ]; then
        kill "$QEMU_PID" 2>/dev/null || true
        wait "$QEMU_PID" 2>/dev/null || true
    fi
    if [ -n "$SWTPM_PID" ]; then
        kill "$SWTPM_PID" 2>/dev/null || true
        wait "$SWTPM_PID" 2>/dev/null || true
    fi
    rm -rf "$VM_TMP"
}
trap cleanup EXIT INT TERM

if command -v swtpm >/dev/null 2>&1; then
    TPM_DIR="$VM_TMP/tpm"
    mkdir "$TPM_DIR"
    swtpm socket --tpm2 --tpmstate "dir=${TPM_DIR}" --ctrl "type=unixio,path=${TPM_DIR}/sock" &
    SWTPM_PID=$!
    for _ in {1..50}; do [[ -S "$TPM_DIR/sock" ]] && break; sleep 0.1; done
    test -S "$TPM_DIR/sock"
    QEMU_ARGS+=(
        "-chardev" "socket,id=chrtpm,path=${TPM_DIR}/sock"
        "-tpmdev" "emulator,id=tpm0,chardev=chrtpm"
        "-device" "tpm-tis,tpmdev=tpm0"
    )
    echo "[test-vm] swtpm detected: virtual TPM 2.0 enabled."
fi

if [ "$MODE" = "--headless" ]; then
    echo "[test-vm] Booting Beonux (${PROFILE}) headless over serial console..."
    timeout 180 qemu-system-x86_64 "${QEMU_ARGS[@]}" -nographic -serial mon:stdio
elif [ "$MODE" = "--capture" ]; then
    echo "[test-vm] Booting Beonux (${PROFILE}) with VirtIO-GPU (egl-headless + VNC capture mode)..."
    rm -f /tmp/beonux-serial.sock /tmp/beonux-qmp.sock /tmp/beonux-vnc.sock
    qemu-system-x86_64 "${QEMU_ARGS[@]}" \
        -device virtio-vga-gl \
        -display egl-headless \
        -vnc unix:/tmp/beonux-vnc.sock \
        -serial unix:/tmp/beonux-serial.sock,server,nowait \
        -qmp unix:/tmp/beonux-qmp.sock,server,nowait &
    QEMU_PID=$!
    wait "$QEMU_PID"
else
    echo "[test-vm] Booting Beonux (${PROFILE}) with VirtIO-GPU (virgl 3D)..."
    rm -f /tmp/beonux-serial.sock /tmp/beonux-qmp.sock
    qemu-system-x86_64 "${QEMU_ARGS[@]}" \
        -device virtio-vga-gl \
        -display sdl,gl=on \
        -serial unix:/tmp/beonux-serial.sock,server,nowait \
        -qmp unix:/tmp/beonux-qmp.sock,server,nowait &
    QEMU_PID=$!
    wait "$QEMU_PID"
fi
