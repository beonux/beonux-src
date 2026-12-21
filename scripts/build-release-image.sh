#!/usr/bin/env bash
# Build one release tier on an x86 Linux host with the release signer's credentials.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
profile=${1:?usage: build-release-image.sh PROFILE VERSION EMPTY_OUTPUT_DIRECTORY}
version=${2:?missing version}
out=$(realpath -m "${3:?missing output directory}")
case "$profile" in x86-64-v3) id=beonux-v3 ;; znver4) id=beonux-znver4 ;; *) echo "Unsupported release tier: $profile" >&2; exit 1 ;; esac
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-dev\.[0-9]+)?$ ]]
[[ $(uname -sm) == "Linux x86_64" ]] || { echo "Use a compatible x86-64 Linux builder." >&2; exit 1; }
: "${BEONUX_BOOT_KEY:?set the boot signing key path}" "${BEONUX_BOOT_CERT:?set the boot certificate path}"
: "${BEONUX_VERITY_KEY:?set the verity key path}" "${BEONUX_VERITY_CERT:?set the verity certificate path}"
: "${BEONUX_RELEASE_FINGERPRINT:?set the approved OpenPGP primary fingerprint}"
fingerprint=${BEONUX_RELEASE_FINGERPRINT^^}
[[ "$fingerprint" =~ ^([0-9A-F]{40}|[0-9A-F]{64})$ ]]
mkdir -p "$out"
[[ -z $(ls -A "$out") ]] || { echo "Use an empty output directory for each build." >&2; exit 1; }
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/etc/systemd" "$stage/usr/share/beonux/keys"
gpg --batch --export "$fingerprint" > "$stage/etc/systemd/import-pubring.gpg"
test -s "$stage/etc/systemd/import-pubring.gpg"
gpg --batch --armor --export "$fingerprint" > "$stage/usr/share/beonux/keys/beonux-release.pub"

mkosi=$(command -v mkosi)
cd "$root"
bash scripts/build-image-packages.sh
sudo "$mkosi" --profile="$profile" --image-version="$version" --output-directory="$out" \
    --secure-boot=yes --secure-boot-auto-enroll=no --secure-boot-key="$BEONUX_BOOT_KEY" \
    --secure-boot-certificate="$BEONUX_BOOT_CERT" --verity-key="$BEONUX_VERITY_KEY" \
    --verity-certificate="$BEONUX_VERITY_CERT" --extra-tree="$stage" build

stem="${id}_${version}"
sudo chown -R "$(id -u):$(id -g)" "$out"
python3 scripts/image-sbom.py "$out/$stem.manifest" "$out/$stem.cdx.json"
disk="$stage/disk.raw"
zstd -q -d --sparse "$out/$stem.raw.zst" -o "$disk"
sfdisk --json "$disk" > "$out/$stem.gpt.json"
(cd "$out" && python3 "$root/scripts/check-image-layout.py" "$stem.manifest" "$stem.gpt.json")
python3 "$root/scripts/check-first-boot.py" "$disk" "$out/boot-evidence"
