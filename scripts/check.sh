#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[check] Validating shell script syntax..."
for script in \
    mkosi.postinst \
    mkosi.extra/etc/profile.d/90-beonux-rust-userland.sh \
    mkosi.extra/usr/bin/beonux-ctl \
    mkosi.extra/usr/libexec/beonux-first-login \
    mkosi.extra/usr/libexec/beonux-create-account \
    mkosi.profiles/installer/extra/usr/bin/beonux-install \
    scripts/*.sh; do
    bash -n "$script"
done

bash scripts/check-image-policy.sh

echo "[check] Checking the implementation plan against the template..."
python3 scripts/check_plan.py docs/IMPLEMENTATION-PLAN.md

echo "[check] Validating PKGBUILD syntax..."
for recipe in packages/*/PKGBUILD; do bash -n "$recipe"; done

echo "[check] Verifying required mkosi & repart files..."
required_files=(
    "mkosi.conf"
    "mkosi.profiles/znver4/mkosi.conf"
    "mkosi.profiles/znver4/sandbox/etc/pacman.conf"
    "mkosi.profiles/x86-64-v3/mkosi.conf"
    "mkosi.profiles/x86-64-v4/mkosi.conf"
    "mkosi.profiles/nvidia/mkosi.conf"
    "mkosi.profiles/container/mkosi.conf"
    "mkosi.profiles/installer/mkosi.conf"
    "mkosi.profiles/installer/extra/usr/bin/beonux-install"
    "mkosi.repart/00-esp.conf"
    "mkosi.repart/10-root-verity.conf"
    "mkosi.repart/30-root.conf"
    "mkosi.extra/usr/lib/repart.d/40-var-luks.conf"
    "mkosi.extra/usr/lib/sysupdate.d/90-uki.transfer"
    "mkosi.extra/usr/lib/sysupdate.d/20-root-verity.transfer"
    "mkosi.extra/usr/lib/sysupdate.d/25-root-verity-sig.transfer"
    "mkosi.extra/usr/lib/sysupdate.d/30-root.transfer"
    "mkosi.extra/usr/lib/sysctl.d/99-beonux-hardening.conf"
    "mkosi.extra/etc/nftables.conf"
    "mkosi.extra/etc/ntpd-rs/ntp.toml"
    "mkosi.extra/usr/share/beonux/niri/config.kdl"
    "mkosi.extra/usr/share/beonux/kitty/kitty.conf"
    "mkosi.extra/usr/share/beonux/yazi/theme.toml"
    "mkosi.extra/usr/share/beonux/theme/kitty-beonux.conf"
    "mkosi.extra/usr/share/beonux/theme/starship.toml"
    "mkosi.extra/usr/share/beonux/mise/config.toml"
    "mkosi.extra/usr/bin/beonux-ctl"
    "mkosi.extra/usr/libexec/beonux-first-login"
)

for f in "${required_files[@]}"; do
    if [ ! -f "$f" ]; then
        echo "[check] FAIL: missing required file: $f" >&2
        exit 1
    fi
done

echo "[check] Verifying security, mise & Rust-first invariants..."
grep -q "sudo-rs" mkosi.conf
grep -q "ntpd-rs" mkosi.conf
grep -q "uutils-coreutils" mkosi.conf
grep -q "mise" mkosi.conf
grep -q "chezmoi" mkosi.conf
grep -q "kitty" mkosi.conf
grep -q "amd_pstate=active" mkosi.conf
grep -q "apparmor=1" mkosi.conf
grep -q "lockdown=integrity" mkosi.conf
grep -q "Verity=data" mkosi.repart/30-root.conf

echo "[check] Verifying Lean 4 proofs contain zero sorry/admit/axiom..."
test -f proofs/lean-toolchain && test -f proofs/lakefile.toml && test -f proofs/BeonuxProofs.lean
if grep -rnE '\b(sorry|admit|axiom)\b' proofs/BeonuxProofs.lean proofs/BeonuxProofs/; then
    echo "[check] FAIL: forbidden sorry/admit/axiom found in Lean proofs" >&2
    exit 1
fi

echo "[check] All Beonux repository checks passed."
