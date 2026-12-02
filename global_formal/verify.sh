#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
calibration_out=$(mktemp -d)
trap 'rm -rf -- "$calibration_out"' EXIT
lean --version
export LEAN_PATH="$calibration_out${LEAN_PATH:+:$LEAN_PATH}"
lean -DwarningAsError=true -R ../collatz_extension/lean -o "$calibration_out/UnitAncestorShell.olean" ../collatz_extension/lean/UnitAncestorShell.lean
lean -DwarningAsError=true -R ../global_audit -o "$calibration_out/ClimbShield.olean" ../global_audit/ClimbShield.lean
lean -DwarningAsError=true -o "$calibration_out/Calibration.olean" Calibration.lean
leanchecker -v Calibration
echo 'leanchecker replay passed'
leanexport Calibration -- Calibration.calibrated_mono Calibration.prefix_gain_gt_one Calibration.better_source_bound > "$calibration_out/calibration.ndjson"
con-ron --verified --jobs=2 "$calibration_out/calibration.ndjson"
