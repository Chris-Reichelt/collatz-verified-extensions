#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
lean -DwarningAsError=true -o "$out/UnitAncestorShell.olean" UnitAncestorShell.lean
export LEAN_PATH="$out${LEAN_PATH:+:$LEAN_PATH}"
leanchecker -v UnitAncestorShell
echo 'leanchecker replay passed'
leanexport UnitAncestorShell -- \
  UnitAncestorShell.dyadic_shell_bound_of_scale \
  UnitAncestorShell.dyadic_shell_bound \
  UnitAncestorShell.cumulative_le_seven_shell > "$out/shell.ndjson"
con-ron --verified --jobs=2 "$out/shell.ndjson"
