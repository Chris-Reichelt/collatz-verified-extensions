#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
export LEAN_PATH="$out${LEAN_PATH:+:$LEAN_PATH}"
lean -DwarningAsError=true -R ../collatz_extension/lean -o "$out/UnitAncestorShell.olean" ../collatz_extension/lean/UnitAncestorShell.lean
lean -DwarningAsError=true -o "$out/ClimbShield.olean" ClimbShield.lean
lean -DwarningAsError=true -o "$out/GainLocalization.olean" GainLocalization.lean
leanchecker -v ClimbShield GainLocalization
echo 'leanchecker replay passed'
leanexport ClimbShield GainLocalization -- ClimbShield.coupled_shield ClimbShield.congruence_shield GainLocalization.source_cube_le > "$out/shield.ndjson"
con-ron --verified --jobs=2 "$out/shield.ndjson"
python3 check_shield.py > "$out/check.log"
cmp "$out/check.log" check_shield.log
echo 'finite tests match recorded log'
