#!/usr/bin/env bash
# beonux Performance & Latency Benchmark Harness
# Benchmarks 100% of beonux functionalities: Rust CLI/parsers/i18n/boot-state,
# icon generator, wallpaper generator, plan validator, policy audit, and account flow.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== beonux Full-Coverage Benchmark Suite ==="

echo "[bench 1/6] Native Rust beonux-ctl micro-benchmarks (14 feature suites)"
if command -v cargo >/dev/null 2>&1; then
    cargo bench --manifest-path cli/beonux-ctl/Cargo.toml --bench beonux_bench
else
    echo "  FAIL: cargo is required for Rust benchmarks." >&2
    exit 1
fi

TMP_BENCH="$(mktemp -d)"
trap 'rm -rf "$TMP_BENCH"' EXIT

echo "[bench 2/6] Icon theme generation latency (3 themes, 171 SVGs)"
t0=$(python3 -c 'import time; print(time.perf_counter())')
python3 scripts/generate-icons.py "$TMP_BENCH/icons" >/dev/null
t1=$(python3 -c 'import time; print(time.perf_counter())')
python3 -c "ms = (float('$t1') - float('$t0')) * 1000; print(f'  generate-icons.py: {ms:.1f} ms'); assert ms < 5000, f'icon generation exceeded 5s budget: {ms:.1f} ms'"

echo "[bench 3/6] Golden Ratio wallpaper render latency (1280x720 Dusk + Porcelain)"
IMG_PY=""
for cand in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import numpy, PIL" 2>/dev/null; then
        IMG_PY="$cand"
        break
    fi
done
if [ -n "$IMG_PY" ]; then
    t0=$(python3 -c 'import time; print(time.perf_counter())')
    "$IMG_PY" scripts/generate-wallpapers.py "$TMP_BENCH/wp" 1280 720 >/dev/null
    t1=$(python3 -c 'import time; print(time.perf_counter())')
    python3 -c "s = float('$t1') - float('$t0'); print(f'  generate-wallpapers.py (720p pair): {s:.3f} s'); assert s < 15.0, f'wallpaper render exceeded 15s budget: {s:.3f} s'"
else
    echo "  skipping wallpaper bench (numpy/pillow not found)"
fi

echo "[bench 4/6] Implementation plan template verification latency"
t0=$(python3 -c 'import time; print(time.perf_counter())')
python3 scripts/check_plan.py docs/IMPLEMENTATION-PLAN.md >/dev/null
t1=$(python3 -c 'import time; print(time.perf_counter())')
python3 -c "ms = (float('$t1') - float('$t0')) * 1000; print(f'  check_plan.py: {ms:.1f} ms'); assert ms < 2000, f'check_plan exceeded 2s budget: {ms:.1f} ms'"

echo "[bench 5/6] Security & image policy audit latency (P0.13/P0.14)"
t0=$(python3 -c 'import time; print(time.perf_counter())')
bash scripts/check-image-policy.sh >/dev/null
t1=$(python3 -c 'import time; print(time.perf_counter())')
python3 -c "ms = (float('$t1') - float('$t0')) * 1000; print(f'  check-image-policy.sh: {ms:.1f} ms'); assert ms < 5000, f'policy check exceeded 5s budget: {ms:.1f} ms'"

echo "[bench 6/6] First-boot account derivation & localization (6 locales)"
t0=$(python3 -c 'import time; print(time.perf_counter())')
bash -c '
source mkosi.extra/usr/libexec/beonux-create-account
for loc in en-GB en-US fr-FR de-DE es-ES ja-JP; do
    i18n_msg welcome "$loc" >/dev/null
    derive_account_name "Zoë Ångström" >/dev/null
done
'
t1=$(python3 -c 'import time; print(time.perf_counter())')
python3 -c "ms = (float('$t1') - float('$t0')) * 1000; print(f'  beonux-create-account i18n (6 locales): {ms:.1f} ms'); assert ms < 2000, f'i18n bench exceeded 2s budget: {ms:.1f} ms'"

echo "=== Benchmarks Complete ==="
