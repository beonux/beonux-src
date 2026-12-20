#!/usr/bin/env bash
# Fetch latest sebastienrousseau/beonux-shell into mkosi.extra/usr/share/beonux/shell/
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHELL_DEST="${ROOT_DIR}/mkosi.extra/usr/share/beonux/shell"
REPO_URL="${BEONUX_SHELL_REPO:-https://github.com/sebastienrousseau/beonux-shell.git}"
REF="${BEONUX_SHELL_REF:-feat/v0.0.1}"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[beonux-shell] Cloning ${REPO_URL} (${REF})..."
git clone --depth 1 --recurse-submodules --shallow-submodules --branch "$REF" "$REPO_URL" "${TMP_DIR}/beonux-shell"

if [ ! -d "${TMP_DIR}/beonux-shell/quickshell" ]; then
    echo "[beonux-shell] Repo has no quickshell/ directory yet; keeping existing ${SHELL_DEST}." >&2
    exit 1
fi

rm -rf "${SHELL_DEST}"
mkdir -p "${SHELL_DEST}"
cp -a "${TMP_DIR}/beonux-shell/quickshell/." "${SHELL_DEST}/"

if [ -d "${TMP_DIR}/beonux-shell/dux-qml-common" ] && [ ! -d "${SHELL_DEST}/DCommon" ]; then
    cp -a "${TMP_DIR}/beonux-shell/dux-qml-common" "${SHELL_DEST}/DCommon"
fi

echo "[beonux-shell] Synced into ${SHELL_DEST}."
