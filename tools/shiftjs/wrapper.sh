#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT=""
INPUTS=()

usage() {
  printf 'Usage: %s (-o|--out) DIR [FILE.swift|DIR ...]\n' "${0##*/}"
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    -o|--out)
      if [ "$#" -lt 2 ]; then
        printf 'error: %s requires a directory\n' "$1" >&2
        usage >&2
        exit 2
      fi
      OUT="$2"
      shift 2
      ;;
    --out=*|-o=*)
      OUT="${1#*=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      INPUTS+=("$@")
      break
      ;;
    -*)
      printf 'error: unknown option: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
    *)
      INPUTS+=("$1")
      shift
      ;;
  esac
done

if [ -z "$OUT" ]; then
  printf 'error: --out DIR is required\n' >&2
  usage >&2
  exit 2
fi

if [ "${#INPUTS[@]}" -eq 0 ]; then
  printf 'error: no Swift files or directories given\n' >&2
  usage >&2
  exit 2
fi

for cmd in node npm; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    printf 'error: %s is required but was not found in PATH\n' "$cmd" >&2
    exit 1
  fi
done

if [ ! -d "$HERE/node_modules/shift.js" ]; then
  npm install --prefix "$HERE" shift.js
fi

if [ -x "$HERE/node_modules/.bin/shift.js" ]; then
  SHIFT=("$HERE/node_modules/.bin/shift.js")
elif [ -f "$HERE/node_modules/shift.js/command.js" ]; then
  SHIFT=(node "$HERE/node_modules/shift.js/command.js")
else
  printf 'error: shift.js installation not found in %s\n' "$HERE/node_modules" >&2
  exit 1
fi

for input in "${INPUTS[@]}"; do
  if [ ! -e "$input" ]; then
    printf 'error: input not found: %s\n' "$input" >&2
    exit 1
  fi
done

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p "$OUT"

count=0
while IFS= read -r -d '' src; do
  count=$((count + 1))
  dest="$STAGE/$count"
  mkdir -p "$dest"
  cp "$src" "$dest/$(basename "$src")"
done < <(
  for input in "${INPUTS[@]}"; do
    if [ -d "$input" ]; then
      find "$input" -type f -name '*.swift' -print0
    elif [ -f "$input" ]; then
      case "$input" in
        *.swift) printf '%s\0' "$input" ;;
      esac
    fi
  done
)

if [ "$count" -eq 0 ]; then
  printf 'error: no .swift files found in the given inputs\n' >&2
  exit 1
fi

"${SHIFT[@]}" "$STAGE"

generated=0
while IFS= read -r -d '' js; do
  cp "$js" "$OUT/$(basename "$js")"
  generated=$((generated + 1))
done < <(find "$STAGE" -type f -name '*.js' -print0)

if [ "$generated" -eq 0 ]; then
  printf 'error: shift.js produced no JavaScript files\n' >&2
  exit 1
fi

printf 'wrote %d JavaScript file(s) to %s\n' "$generated" "$OUT"
