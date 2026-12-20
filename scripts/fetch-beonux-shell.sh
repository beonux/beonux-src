#!/usr/bin/env bash
# Fetch latest beonux/beonux-shell into mkosi.extra/usr/share/beonux/shell/
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHELL_DEST="${ROOT_DIR}/mkosi.extra/usr/share/beonux/shell"
REPO_URL="${BEONUX_SHELL_REPO:-https://github.com/beonux/beonux-shell.git}"
REF="${BEONUX_SHELL_REF:-feat/v0.0.1}"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[beonux-shell] Cloning ${REPO_URL} (${REF})..."
git clone --depth 1 --recurse-submodules --shallow-submodules --branch "$REF" "$REPO_URL" "${TMP_DIR}/beonux-shell"

if [ ! -d "${TMP_DIR}/beonux-shell/quickshell" ]; then
    echo "[beonux-shell] Repo has no quickshell/ directory yet; keeping existing ${SHELL_DEST}." >&2
    exit 1
fi

# Assemble the overlay before replacing the working image copy.
make -C "${TMP_DIR}/beonux-shell" beonux-shell
SOURCE="${TMP_DIR}/beonux-shell/build/shell"
test -f "$SOURCE/Common/Beonux.js"
test -f "$SOURCE/DCommon/Widgets/Symbols.js"
PLUGIN="${TMP_DIR}/beonux-shell/shell/PLUGINS/BeonuxAI"
if [[ -f "$PLUGIN/plugin.json" ]]; then
    mkdir -p "$SOURCE/PLUGINS"
    cp -a "$PLUGIN" "$SOURCE/PLUGINS/"
fi
rm -rf "${SHELL_DEST}"
mkdir -p "${SHELL_DEST}"
cp -a "$SOURCE/." "${SHELL_DEST}/"

echo "[beonux-shell] Synced into ${SHELL_DEST}."
