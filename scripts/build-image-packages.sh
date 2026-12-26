#!/usr/bin/env bash
# Build the packages consumed by both local mkosi builds and GitHub Actions.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
export PKGDEST="$root/mkosi.localrepo"
mkdir -p "$PKGDEST"
packages=()
for recipe in "$root"/packages/*/PKGBUILD; do
    cd "$(dirname "$recipe")"
    # The image resolves target dependencies. This host only compiles.
    makepkg --force --noconfirm --nodeps
    package_list=$(makepkg --packagelist)
    while IFS= read -r archive; do
        test -s "$archive"
        packages+=("$archive")
    done <<< "$package_list"
done
repo-add "$PKGDEST/beonux-local.db.tar.gz" "${packages[@]}"
