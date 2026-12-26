#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="${ROOT_DIR}/mkosi.localrepo"

if [ "$(uname -s)" != "Linux" ]; then
    echo "build-dux-greeter.sh must run on Linux (Arch/CachyOS or Linux VM)." >&2
    exit 1
fi

mkdir -p "$REPO_DIR"
pushd "${ROOT_DIR}/packages/dux-greeter" >/dev/null
makepkg -sf --noconfirm
cp -f ./*.pkg.tar.zst "$REPO_DIR/"
popd >/dev/null

repo-add "${REPO_DIR}/beonux-local.db.tar.gz" "${REPO_DIR}"/*.pkg.tar.zst
echo "Built dux-greeter into ${REPO_DIR}"
