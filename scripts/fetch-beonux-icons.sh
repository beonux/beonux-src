#!/usr/bin/env bash
# Fetch the selected beonux-icons revision into mkosi.extra/usr/share/icons/
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ICONS_DEST="${ROOT_DIR}/mkosi.extra/usr/share/icons"
REPO_URL="${BEONUX_ICONS_REPO:-https://github.com/beonux/beonux-icons.git}"
REF="${BEONUX_ICONS_REF:-feat/v0.0.1}"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[beonux-icons] Cloning ${REPO_URL} (${REF})..."
git clone --depth 1 --branch "$REF" "$REPO_URL" "${TMP_DIR}/beonux-icons"

if [ ! -d "${TMP_DIR}/beonux-icons/themes" ]; then
    echo "[beonux-icons] Repo has no themes/ directory." >&2
    exit 1
fi

rm -rf "${ICONS_DEST}"
mkdir -p "${ICONS_DEST}"
cp -a "${TMP_DIR}/beonux-icons/themes/." "${ICONS_DEST}/"
echo "[beonux-icons] Synced into ${ICONS_DEST}."
