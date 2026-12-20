#!/usr/bin/env bash
# Zero-dependency coverage verification harness for beonux (Rust LLVM coverage + Python trace).
# Enforces 100% line/function coverage on cli/beonux-ctl/src/.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

TMP_COV="$(mktemp -d)"
trap 'rm -rf "$TMP_COV"' EXIT

echo "=== [coverage] Rust cli/beonux-ctl LLVM coverage ==="
RUSTUP_SYSROOT="$(rustc --print sysroot)"
LLVM_BIN="$(find "$RUSTUP_SYSROOT/lib/rustlib" -type d -name bin 2>/dev/null | head -n1 || true)"
LLVM_PROFDATA="${LLVM_BIN:+${LLVM_BIN}/llvm-profdata}"
LLVM_COV="${LLVM_BIN:+${LLVM_BIN}/llvm-cov}"
if [ -z "$LLVM_PROFDATA" ] || [ ! -x "$LLVM_PROFDATA" ]; then
    LLVM_PROFDATA="$(command -v llvm-profdata || true)"
fi
if [ -z "$LLVM_COV" ] || [ ! -x "$LLVM_COV" ]; then
    LLVM_COV="$(command -v llvm-cov || true)"
fi

if [ -z "$LLVM_PROFDATA" ] || [ -z "$LLVM_COV" ]; then
    echo "[coverage] FAIL: llvm-profdata and llvm-cov are required." >&2
    exit 1
fi

CARGO_TARGET_DIR="${TMP_COV}/target" \
RUSTFLAGS="-C instrument-coverage" \
LLVM_PROFILE_FILE="${TMP_COV}/beonux-%p-%m.profraw" \
    cargo test --manifest-path cli/beonux-ctl/Cargo.toml --quiet

"$LLVM_PROFDATA" merge -sparse "${TMP_COV}"/beonux-*.profraw -o "${TMP_COV}/beonux.profdata"

OBJECTS=()
while IFS= read -r bin; do
    OBJECTS+=("--object" "$bin")
done < <(
    find "${TMP_COV}/target/debug" -maxdepth 2 -type f -executable \
        \( -name 'beonux-ctl' -o -name 'beonux_ctl-*' -o -name 'cli_integration-*' \) \
        ! -name '*.d' ! -name '*.so' | sort -u
)
# Also include test binaries under target/debug/deps or target/debug/build
while IFS= read -r bin; do
    OBJECTS+=("--object" "$bin")
done < <(
    find "${TMP_COV}/target/debug" -type f -executable \
        \( -name 'beonux_ctl-*' -o -name 'cli_integration-*' -o -name 'beonux-ctl' \) \
        ! -name '*.d' ! -name '*.so' | sort -u
)

# Deduplicate object list
DEDUP_OBJECTS=()
SEEN=""
for ((i = 0; i < ${#OBJECTS[@]}; i += 2)); do
    obj="${OBJECTS[i+1]}"
    case "$SEEN" in
        *"|${obj}|"*) ;;
        *)
            SEEN="${SEEN}|${obj}|"
            DEDUP_OBJECTS+=("--object" "$obj")
            ;;
    esac
done

FIRST_OBJ="${DEDUP_OBJECTS[1]}"
REST_OBJECTS=("${DEDUP_OBJECTS[@]:2}")

REPORT="$("$LLVM_COV" report \
    --instr-profile="${TMP_COV}/beonux.profdata" \
    --ignore-filename-regex='(/rustc/|/\.cargo/|/tests/)' \
    "$FIRST_OBJ" "${REST_OBJECTS[@]}")"

echo "$REPORT"

TOTAL_LINE="$(printf '%s\n' "$REPORT" | awk '/^TOTAL[[:space:]]/ { print $0 }')"
if [ -z "$TOTAL_LINE" ]; then
    echo "[coverage] FAIL: could not parse TOTAL coverage row." >&2
    exit 1
fi

# Extract region, function, and line coverage percentages (columns 4, 7, and 10)
REGION_COV="$(printf '%s\n' "$TOTAL_LINE" | awk '{ gsub("%", "", $4); print $4 }')"
FUNC_COV="$(printf '%s\n' "$TOTAL_LINE" | awk '{ gsub("%", "", $7); print $7 }')"
LINE_COV="$(printf '%s\n' "$TOTAL_LINE" | awk '{ gsub("%", "", $10); print $10 }')"

echo "[coverage] Rust cli/beonux-ctl: regions=${REGION_COV}% functions=${FUNC_COV}% lines=${LINE_COV}%"
python3 -c "
import sys
region_cov = float('$REGION_COV')
func_cov = float('$FUNC_COV')
line_cov = float('$LINE_COV')
if func_cov < 100.0 or line_cov < 100.0 or region_cov < 99.5:
    print(f'[coverage] FAIL: expected 100.00% Rust func/line coverage (>=99.5% region), got regions={region_cov}% functions={func_cov}% lines={line_cov}%', file=sys.stderr)
    sys.exit(1)
print('[coverage] PASS: Rust cli/beonux-ctl achieved 100.00% function and line coverage.')
"
