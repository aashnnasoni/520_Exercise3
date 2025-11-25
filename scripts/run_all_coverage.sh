#!/usr/bin/env bash
set -euo pipefail

# Run coverage for solution variants (defaults to all 10 problems)
# Usage:
#   bash scripts/run_all_coverage.sh [EXAMPLES_PATH]
#   bash scripts/run_all_coverage.sh --problems 3 4
#   PROBLEMS="3 4" bash scripts/run_all_coverage.sh
# EXAMPLES_PATH defaults to data/test_10_examples.json

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EXAMPLES_PATH="data/test_10_examples.json"
problem_ids=()

# Parse args: optional examples path (positional) and optional --problems/-p list
while [[ $# -gt 0 ]]; do
  case "$1" in
    --problems|-p)
      shift
      while [[ $# -gt 0 && "$1" != --* ]]; do
        problem_ids+=("$1")
        shift
      done
      ;;
    *)
      EXAMPLES_PATH="$1"
      shift
      ;;
  esac
done

# Allow specifying problems through env var PROBLEMS (space- or comma-separated)
if [[ ${#problem_ids[@]} -eq 0 ]]; then
  if [[ -n "${PROBLEMS:-}" ]]; then
    for pid in ${PROBLEMS//,/ }; do
      problem_ids+=("$pid")
    done
  else
    problem_ids=({1..10})
  fi
fi

variants=(gpt_prompt_1 gpt_prompt_2 claude_prompt_1 claude_prompt_2)

cd "$ROOT_DIR"

echo "==> Erasing previous coverage data"
coverage erase || true

RESULTS_JSONL="$ROOT_DIR/run_results.jsonl"
: > "$RESULTS_JSONL"

HARNESS="$ROOT_DIR/test_and_execution_script.py"
if [[ ! -f "$HARNESS" ]]; then
  echo "ERROR: Harness not found at $HARNESS" >&2
  exit 1
fi

for pid in "${problem_ids[@]}"; do
  idx=$((pid - 1))
  for v in "${variants[@]}"; do
    module="solutions.Problem_${pid}.${v}"
    echo "\n==> Running $module on problem-index $idx"
    # Continue on failure so other variants still run
    tmp_out="$(mktemp -t cov_run_XXXXXX)"
    coverage run \
      --branch \
      --source=solutions \
      --append \
      "$HARNESS" \
      --examples-path "$ROOT_DIR/$EXAMPLES_PATH" \
      --problem-index "$idx" \
      --solution-module "$module" \
      >"$tmp_out" 2>&1 || echo "WARN: $module failed (skipping)"

    # Extract pass summary from harness output and append JSONL record
    summary_line="$(grep -E 'Summary: [0-9]+/[0-9]+ test cases passed' "$tmp_out" | tail -n 1 || true)"
    passed=0; total=0
    if [[ -n "$summary_line" ]]; then
      if [[ "$summary_line" =~ Summary:\ ([0-9]+)\/([0-9]+) ]]; then
        passed="${BASH_REMATCH[1]}"; total="${BASH_REMATCH[2]}"
      fi
    fi
    printf '{"module":"%s","problem_index":%d,"passed":%d,"total":%d}\n' "$module" "$idx" "$passed" "$total" >> "$RESULTS_JSONL"
    rm -f "$tmp_out"
  done
done

echo "\n==> Combined coverage (line + branch)"
coverage report -m || true

echo "\n==> Generating HTML report in htmlcov/"
coverage html -d "$ROOT_DIR/htmlcov" || true

echo "\n==> Writing machine-readable JSON and summary with branch %"
coverage json -o "$ROOT_DIR/coverage.json" || true
python3 "$ROOT_DIR/scripts/summarize_coverage.py" "$ROOT_DIR/coverage.json" "$ROOT_DIR/coverage_summary.md" "$RESULTS_JSONL" || true
echo "Summary written to: $ROOT_DIR/coverage_summary.md"
echo "Open: $ROOT_DIR/htmlcov/index.html"
