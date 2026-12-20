#!/usr/bin/env bash
# Beonux Performance & Size Benchmark Harness
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== Beonux Benchmark Suite ==="

echo "[bench 1] Rust beonux-ctl unit & parser micro-benchmark"
if command -v cargo >/dev/null 2>&1; then
    t0=$(python3 -c 'import time; print(time.perf_counter())')
    cargo test --manifest-path cli/beonux-ctl/Cargo.toml --release --quiet
    t1=$(python3 -c 'import time; print(time.perf_counter())')
    python3 -c "print(f'  beonux-ctl release build+test: {float($t1) - float($t0):.3f}s')"
else
    echo "  cargo not installed; skipping Rust bench."
fi

echo "[bench 2] Icon theme generation latency (3 themes, 171 SVGs)"
TMP_BENCH="$(mktemp -d)"
trap 'rm -rf "$TMP_BENCH"' EXIT
t0=$(python3 -c 'import time; print(time.perf_counter())')
python3 scripts/generate-icons.py "$TMP_BENCH/icons" >/dev/null
t1=$(python3 -c 'import time; print(time.perf_counter())')
python3 -c "print(f'  generate-icons.py: {(float($t1) - float($t0))*1000:.1f} ms')"

echo "[bench 3] Golden Ratio wallpaper render latency (1280x720 Dark + Light)"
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
    python3 -c "print(f'  generate-wallpapers.py (720p pair): {float($t1) - float($t0):.3f} s')"
else
    echo "  skipping wallpaper bench (numpy/pillow not found)"
fi

echo "=== Benchmarks Complete ==="
