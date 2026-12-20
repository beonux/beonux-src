#!/usr/bin/env bash
# Beonux Container Test Harness (Podman / systemd-nspawn)
# Verifies Beonux userland invariants inside an isolated OCI container in seconds.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ "$(uname -s)" = "Darwin" ]; then
    if command -v orb >/dev/null 2>&1; then
        exec orb bash -lc "cd '$ROOT_DIR' && bash scripts/test-container.sh"
    elif command -v limactl >/dev/null 2>&1; then
        VM="${BEONUX_LIMA_VM:-beonux-builder}"
        exec limactl shell "$VM" bash -lc "cd '$ROOT_DIR' && bash scripts/test-container.sh"
    fi
fi

if ! command -v podman >/dev/null 2>&1; then
    echo "[test-container] podman not installed; skipping live container smoke test." >&2
    exit 0
fi

OCI_DIR="$(find "${ROOT_DIR}/mkosi.output" -maxdepth 1 -type d -name 'beonux-container*' 2>/dev/null | head -n 1 || true)"
mkdir -p "${ROOT_DIR}/mkosi.localrepo"
if [ -z "$OCI_DIR" ] || [ ! -f "${OCI_DIR}/index.json" ]; then
    echo "[test-container] Building container profile via mkosi..."
    mkosi --profile=x86-64-v3,container --force build
    OCI_DIR="$(find "${ROOT_DIR}/mkosi.output" -maxdepth 1 -type d -name 'beonux-container*' 2>/dev/null | head -n 1 || true)"
fi

echo "[test-container] Running invariant checks inside Beonux OCI container (${OCI_DIR})..."
podman run --rm --network=none --arch=amd64 "oci:${OCI_DIR}" /usr/bin/bash -c "set -euo pipefail; test -f /usr/bin/sudo; /usr/bin/sudo --version; test -f /usr/bin/niri; test -f /usr/bin/kitty; test -f /usr/bin/mise; test -f /usr/bin/chezmoi; test -f /usr/bin/beonux-ctl; test -f /usr/share/beonux/wallpapers/beonux-dark.png; test -f /usr/share/beonux/wallpapers/beonux-light.png; test -f /usr/share/icons/Beonux/index.theme; test -f /etc/nftables.conf; grep -q 'policy drop' /etc/nftables.conf; beonux-ctl status || true; echo '[test-container] PASS: all Beonux container invariants verified.'"
