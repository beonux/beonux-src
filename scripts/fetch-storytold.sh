#!/usr/bin/env bash
# Fetch latest Arch Linux (.pkg.tar.zst) releases for storytold Craft apps into mkosi.localrepo/
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="${ROOT_DIR}/mkosi.localrepo"
mkdir -p "${REPO_DIR}"

APPS=(
    wordcraft
    pdfcraft
    gridcraft
    deckcraft
    photocraft
    vectorcraft
    designcraft
    figcraft
    cadcraft
    filmcraft
    soundcraft
    loopcraft
    lightcraft
    effectcraft
    anicraft
    texturecraft
    materialcraft
    craft-launcher
)

for repo in "${APPS[@]}"; do
    tag="$(gh release list -R "storytold/${repo}" --exclude-pre-releases -L 1 --json tagName --jq '.[0].tagName' 2>/dev/null || true)"
    if [ -z "$tag" ]; then
        tag="$(gh release list -R "storytold/${repo}" -L 1 --json tagName --jq '.[0].tagName' 2>/dev/null || true)"
    fi
    [ -n "$tag" ] || continue
    asset="$(gh release view "$tag" -R "storytold/${repo}" --json assets --jq '.assets[].name' 2>/dev/null | grep 'linux-x86_64\.pkg\.tar\.zst$' | head -n1 || true)"
    [ -n "$asset" ] || continue
    if [ ! -f "${REPO_DIR}/${asset}" ]; then
        echo "[storytold] Downloading ${asset}..."
        gh release download "$tag" -R "storytold/${repo}" -p "$asset" -D "${REPO_DIR}"
    fi
done

shopt -s nullglob
PKGS=("${REPO_DIR}"/*.pkg.tar.zst)
if [ ${#PKGS[@]} -gt 0 ]; then
    repo-add "${REPO_DIR}/beonux-local.db.tar.gz" "${PKGS[@]}"
    echo "[storytold] Indexed ${#PKGS[@]} local packages into ${REPO_DIR}/beonux-local.db.tar.gz"
fi
