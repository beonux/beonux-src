#!/usr/bin/env bash
# Beonux VM Test Harness: QEMU + KVM + OVMF (UEFI) + swtpm (TPM 2.0) + VirtIO-GPU
# Supports both interactive GUI mode (-display sdl,gl=on) and --headless serial mode.
set -euo pipefail

PROFILE="${1:-znver4}"
MODE="${2:---gui}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$(uname -s)" = "Darwin" ]; then
    if command -v orb >/dev/null 2>&1; then
        exec orb bash -lc "cd '$ROOT_DIR' && bash scripts/test-vm.sh '$PROFILE' '$MODE'"
    elif command -v limactl >/dev/null 2>&1; then
        VM="${BEONUX_LIMA_VM:-beonux-builder}"
        exec limactl shell "$VM" bash -lc "cd '$ROOT_DIR' && bash scripts/test-vm.sh '$PROFILE' '$MODE'"
    else
        echo "[test-vm] Requires Linux KVM/QEMU (or OrbStack/Lima on macOS)." >&2
        exit 1
    fi
fi

cd "$ROOT_DIR"

ZST_IMG="$(ls -1t mkosi.output/beonux-"${PROFILE}"_*.raw.zst 2>/dev/null | head -n1 || true)"
RAW_IMG="/tmp/beonux-${PROFILE}.raw"
if [ -n "$ZST_IMG" ]; then
    if [ ! -f "$RAW_IMG" ] || [ "$ZST_IMG" -nt "$RAW_IMG" ]; then
        echo "[test-vm] Decompressing ${ZST_IMG} -> ${RAW_IMG}..."
        zstd -d -f "$ZST_IMG" -o "$RAW_IMG"
    fi
else
    echo "[test-vm] No mkosi.output/beonux-${PROFILE}_*.raw.zst found. Run 'make build PROFILE=${PROFILE}' first." >&2
    exit 1
fi

OVMF_CODE="/usr/share/edk2/x64/OVMF_CODE.4m.fd"
OVMF_VARS_SRC="/usr/share/edk2/x64/OVMF_VARS.4m.fd"
OVMF_VARS="/tmp/beonux-${PROFILE}-ovmf-vars.fd"
cp -f "$OVMF_VARS_SRC" "$OVMF_VARS"

QEMU_ARGS=(
    "-machine" "type=q35,hpet=off"
    "-enable-kvm"
    "-cpu" "host"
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
    fi
}
trap cleanup EXIT INT TERM

if command -v swtpm >/dev/null 2>&1; then
    TPM_DIR="/tmp/beonux-${PROFILE}-tpm"
    rm -rf "$TPM_DIR" && mkdir -p "$TPM_DIR"
    swtpm socket --tpm2 --tpmstate "dir=${TPM_DIR}" --ctrl "type=unixio,path=${TPM_DIR}/sock" --daemon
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
