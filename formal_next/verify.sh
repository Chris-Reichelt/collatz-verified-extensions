#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
export LEAN_PATH="$out${LEAN_PATH:+:$LEAN_PATH}"
lean -DwarningAsError=true -R ../collatz_extension/lean -o "$out/UnitAncestorShell.olean" ../collatz_extension/lean/UnitAncestorShell.lean
lean -DwarningAsError=true -R ../collatz_research_lean -o "$out/ShellFive.olean" ../collatz_research_lean/ShellFive.lean
lean -DwarningAsError=true -o "$out/ClockShell.olean" ClockShell.lean
leanchecker -v ClockShell
echo 'leanchecker replay passed'
leanexport ClockShell -- ClockShell.one_step ClockShell.deadline_gap ClockShell.deadline_threshold ClockShell.four_bits ClockShell.above_step ClockShell.above_threshold ClockShell.above_four_bits > "$out/clock.ndjson"
con-ron --verified --jobs=2 "$out/clock.ndjson"
