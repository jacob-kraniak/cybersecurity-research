#!/usr/bin/env bash
# Compare two saved line-based snapshot files. Offline only: no network.
set -eu
export LC_ALL=C

usage() {
  cat <<'EOF'
Usage: snapshot_diff.sh [--help] OLD_SNAPSHOT NEW_SNAPSHOT

Compare two local line-based snapshot files with comm -23.
Prints lines that were added (in NEW only) and removed (in OLD only).

Blank lines are ignored. A trailing CR is stripped so Windows
snapshots do not show up as changes. Lines are compared exactly
after that cleanup (sort -u). Normalize case and trailing dots
beforehand; see reference/DATA-MANAGEMENT.md.

Does not open a network connection and does not modify the inputs.
EOF
}

if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
  usage
  exit 0
fi

if [ "$#" -ne 2 ]; then
  usage >&2
  exit 2
fi

old=$1
new=$2

if [ ! -f "$old" ]; then
  echo "snapshot_diff.sh: not a file: $old" >&2
  exit 1
fi
if [ ! -f "$new" ]; then
  echo "snapshot_diff.sh: not a file: $new" >&2
  exit 1
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Strip CR, drop blank lines, sort unique. No case folding.
sed 's/\r$//' "$old" | sed '/^[[:space:]]*$/d' | sort -u >"$work/old"
sed 's/\r$//' "$new" | sed '/^[[:space:]]*$/d' | sort -u >"$work/new"

echo "# added (in NEW, not in OLD)"
added=$(comm -23 "$work/new" "$work/old" || true)
if [ -n "$added" ]; then
  printf '%s\n' "$added"
else
  echo "(none)"
fi

echo "# removed (in OLD, not in NEW)"
removed=$(comm -23 "$work/old" "$work/new" || true)
if [ -n "$removed" ]; then
  printf '%s\n' "$removed"
else
  echo "(none)"
fi
