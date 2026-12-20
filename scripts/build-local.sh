#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-znver4}"
VERSION="${2:-0.0.1}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$(uname -s)" = "Darwin" ]; then
    if command -v orb >/dev/null 2>&1; then
        echo "[beonux] macOS host detected; delegating mkosi build to OrbStack..."
        exec orb bash -lc "cd '$ROOT_DIR' && bash scripts/build-local.sh '$PROFILE' '$VERSION'"
    elif command -v limactl >/dev/null 2>&1; then
        VM="${BEONUX_LIMA_VM:-beonux-builder}"
        echo "[beonux] macOS host detected; delegating mkosi build to Lima (${VM})..."
        exec limactl shell "$VM" bash -lc "cd '$ROOT_DIR' && bash scripts/build-local.sh '$PROFILE' '$VERSION'"
    else
        echo "[beonux] mkosi requires Linux. Install OrbStack or Lima on macOS, or run via GitHub Actions." >&2
        exit 1
    fi
fi

cd "$ROOT_DIR"
mkdir -p mkosi.localrepo

if command -v cargo >/dev/null 2>&1; then
    echo "[beonux] Building native Rust beonux-ctl..."
    cargo build --release --manifest-path cli/beonux-ctl/Cargo.toml
    mkdir -p mkosi.extra/usr/local/bin
    install -Dm0755 cli/beonux-ctl/target/release/beonux-ctl mkosi.extra/usr/local/bin/beonux-ctl-preview
fi

if ! compgen -G "mkosi.localrepo/dux-greeter-*.pkg.tar.zst" >/dev/null && command -v makepkg >/dev/null 2>&1; then
    echo "[beonux] Building dux-greeter into mkosi.localrepo/..."
    bash scripts/build-dux-greeter.sh
fi

if [ ! -f mkosi.key ] || [ ! -f mkosi.crt ]; then
    echo "[beonux] Generating ephemeral local signing keypair for dev UKI/verity..."
    mkosi genkey
fi

if [ -d /var/lib/pacman/sync ]; then
    echo "[beonux] Syncing pacman repo DBs for CachyOS Package Manager..."
    mkdir -p mkosi.extra/var/lib/pacman/sync
    cp -a /var/lib/pacman/sync/*.db mkosi.extra/var/lib/pacman/sync/ 2>/dev/null || true
fi

echo "[beonux] Building profile='${PROFILE}' version='${VERSION}'..."
mkosi \
    --profile="${PROFILE}" \
    --image-version="${VERSION}" \
    --force \
    build
