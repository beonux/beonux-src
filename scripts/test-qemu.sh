#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-znver4}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$(uname -s)" != "Linux" ]; then
    echo "[beonux] Run test-qemu.sh inside your Linux VM or bare-metal Linux host." >&2
    exit 1
fi

cd "$ROOT_DIR"
echo "[beonux] Booting Beonux (${PROFILE}) in QEMU with OVMF + VirtIO-GPU..."
mkosi \
    --profile="${PROFILE}" \
    --qemu-gui=yes \
    --qemu-mem=4G \
    --qemu-smp=4 \
    qemu
