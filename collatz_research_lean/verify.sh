#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
base=${1:-../collatz_extension/lean/UnitAncestorShell.lean}
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
lean -DwarningAsError=true -R "$(dirname "$base")" -o "$out/UnitAncestorShell.olean" "$base"
export LEAN_PATH="$out${LEAN_PATH:+:$LEAN_PATH}"
lean -DwarningAsError=true -o "$out/ShellFive.olean" ShellFive.lean
lean -DwarningAsError=true -o "$out/ShellOptimal.olean" ShellOptimal.lean
lean -DwarningAsError=true -o "$out/ExcursionCore.olean" ExcursionCore.lean
lean -DwarningAsError=true -o "$out/CutoffExample.olean" CutoffExample.lean
leanchecker -v ShellFive ShellOptimal ExcursionCore CutoffExample
echo 'leanchecker replay passed'
leanexport ShellFive ShellOptimal ExcursionCore CutoffExample -- \
  ShellFive.additive_bound ShellFive.closed_five ShellFive.ancestor_five ShellFive.exceptional_five \
  ShellFive.five_row_obstruction ExcursionCore.finite_crossing \
  ShellFive.CutoffExample.closed_at_1000 ShellFive.CutoffExample.totals \
  ShellFive.CutoffExample.constant_lower > "$out/shell.ndjson"
con-ron --verified --jobs=2 "$out/shell.ndjson"
python3 check_shell.py
