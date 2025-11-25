#!/usr/bin/env bash
set -euo pipefail

# Run coverage on benchmark + spec-guided tests (defaults to all 10 problems).
# Usage:
#   bash scripts/run_benchmark_and_spec_coverage.sh [--problems 3 4]
#   PROBLEMS="3 4" bash scripts/run_benchmark_and_spec_coverage.sh

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
problem_ids=()

# Parse args: optional --problems/-p list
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
      echo "Unknown arg: $1" >&2
      exit 2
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

# Choose coverage command (prefers `coverage`, falls back to `python3 -m coverage`)
coverage_cmd=(coverage)
if ! command -v "${coverage_cmd[0]}" >/dev/null 2>&1; then
  coverage_cmd=(python3 -m coverage)
fi
if ! "${coverage_cmd[@]}" --version >/dev/null 2>&1; then
  echo "ERROR: coverage is not installed. Install with: python3 -m pip install coverage" >&2
  exit 1
fi

# Determine python executable used by coverage (for pytest check)
python_for_coverage="${coverage_cmd[0]}"
if [[ "${coverage_cmd[0]}" == "coverage" ]]; then
  cov_path="$(command -v coverage)"
  python_for_coverage="$(head -n 1 "$cov_path" | sed 's/^#!//')"
fi

if ! "$python_for_coverage" -m pytest --version >/dev/null 2>&1; then
  echo "ERROR: pytest is not installed for interpreter $python_for_coverage. Install with: $python_for_coverage -m pip install pytest" >&2
  exit 1
fi

cd "$ROOT_DIR"

# Collect benchmark + spec-guided tests for the requested problems (skip llm_generated)
selected_tests=()
for pid in "${problem_ids[@]}"; do
  pid_fmt=$(printf "%02d" "$pid")
  while IFS= read -r testfile; do
    selected_tests+=("$testfile")
  done < <(
    find "$ROOT_DIR/tests" \
      -path "$ROOT_DIR/tests/llm_generated/*" -prune -o \
      \( -path "$ROOT_DIR/tests/benchmark/*" -o -path "$ROOT_DIR/tests/spec_guided/*" -o -path "$ROOT_DIR/tests/*" \) \
      -type f \( -name "*problem_${pid_fmt}*.py" -o -name "*problem_${pid}*.py" \) -print | sort
  )
done

# Deduplicate while preserving spaces
if [[ ${#selected_tests[@]} -gt 0 ]]; then
  deduped_tests=()
  while IFS= read -r line; do
    deduped_tests+=("$line")
  done < <(printf "%s\n" "${selected_tests[@]}" | sort -u)
  selected_tests=("${deduped_tests[@]}")
fi

if [[ ${#selected_tests[@]} -eq 0 ]]; then
  echo "ERROR: No tests found for problems: ${problem_ids[*]}" >&2
  exit 1
fi

# Restrict reports to the selected problems
include_globs=()
for pid in "${problem_ids[@]}"; do
  include_globs+=("solutions/Problem_${pid}/*")
done
include_arg=()
if [[ ${#include_globs[@]} -gt 0 ]]; then
  include_arg+=(--include "$(IFS=,; echo "${include_globs[*]}")")
fi

echo "==> Erasing previous coverage data"
"${coverage_cmd[@]}" erase || true

echo "==> Running pytest for problems: ${problem_ids[*]}"
set +e
"${coverage_cmd[@]}" run \
  --branch \
  --source=solutions \
  -m pytest "${selected_tests[@]}"
pytest_status=$?
set -e
if [[ $pytest_status -ne 0 ]]; then
  echo "WARN: pytest exited with status $pytest_status; continuing to generate coverage reports." >&2
fi

echo "\n==> Combined coverage (line + branch)"
"${coverage_cmd[@]}" report -m "${include_arg[@]}" || true

echo "\n==> Generating HTML report in htmlcov/"
"${coverage_cmd[@]}" html -d "$ROOT_DIR/htmlcov" "${include_arg[@]}" || true

echo "\n==> Writing machine-readable JSON and summary with branch %"
"${coverage_cmd[@]}" json -o "$ROOT_DIR/coverage.json" "${include_arg[@]}" || true
python3 "$ROOT_DIR/scripts/summarize_coverage.py" "$ROOT_DIR/coverage.json" "$ROOT_DIR/coverage_summary.md" || true
echo "Summary written to: $ROOT_DIR/coverage_summary.md"
echo "Open: $ROOT_DIR/htmlcov/index.html"
