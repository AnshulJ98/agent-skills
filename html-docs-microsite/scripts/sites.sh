#!/usr/bin/env bash
# sites.sh [--check]: build every site in this repo, or say which built files are stale.
# Run from the repo root; sites.txt lists "<source-folder> <output-file>" per line.
# Paths with spaces are not supported. Blank lines and # comments are skipped.
# Children come before sites that link to them: missing linked sites fail the build.
set -euo pipefail

script="${BASH_SOURCE[0]}"
while [ -L "$script" ]; do
  dir="$(cd -P "$(dirname "$script")" && pwd)"
  script="$(readlink "$script")"
  case "$script" in
  /*) ;;
  *) script="$dir/$script" ;;
  esac
done
BUILD="$(cd -P "$(dirname "$script")" && pwd)/build.py"

check=0
case "${1:-}" in
"") ;;
--check) check=1 ;;
*)
  echo "usage: sites.sh [--check]" >&2
  exit 2
  ;;
esac

if [ ! -f ./sites.txt ]; then
  echo "missing sites.txt in repo root" >&2
  exit 2
fi

stale=0
tmp=""
trap 'if [ -n "$tmp" ]; then rm -f "$tmp"; fi' EXIT
while IFS= read -r site || [ -n "$site" ]; do
  read -r src out <<<"$site"
  case "$src" in
  "" | \#*) continue ;;
  esac
  if [ "$check" = 0 ]; then
    uv run "$BUILD" "$src" "$out"
    continue
  fi
  # Built beside the real file, so relative links come out the same.
  tmp="$(dirname "$out")/.check-$(basename "$out")"
  # The builder's progress lines go to stderr; show them only when it fails.
  log="$(uv run "$BUILD" "$src" "$tmp" 2>&1)" || {
    rc=$?
    printf '%s\n' "$log" >&2
    exit "$rc"
  }
  if ! cmp -s "$tmp" "$out"; then
    echo "stale: $out"
    stale=1
  fi
  rm -f "$tmp"
  tmp=""
done <./sites.txt
exit "$stale"
