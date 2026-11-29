#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

files=0
failed=0
while IFS= read -r -d '' file; do
  printf 'Running %s\n' "$file"
  files=$((files + 1))
  case "$file" in
  *.py)
    if ! uv run "$file"; then
      failed=$((failed + 1))
    fi
    ;;
  *.test.mjs)
    if ! node --test "$file"; then
      failed=$((failed + 1))
    fi
    ;;
  esac
done < <(
  # Do not follow links; fixtures and installed dependencies are not test suites.
  find . -type d \( -name .git -o -name .venv -o -name node_modules \
    -o -name __pycache__ -o -name fixture -o -name fixtures -o -name __fixtures__ \) -prune \
    -o -type f \( -path '*/tests/test_*.py' -o -path '*/tests/*.test.mjs' \) -print0 |
    LC_ALL=C sort -z
)

if ((files == 0)); then
  printf 'FAIL: no test files found\n'
  exit 1
fi
if ((failed > 0)); then
  printf 'FAIL: %d of %d test files failed\n' "$failed" "$files"
  exit 1
fi
printf 'PASS: %d test files\n' "$files"
