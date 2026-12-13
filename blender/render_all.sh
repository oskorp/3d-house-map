#!/bin/sh
# Renders every still and panorama for all three styles into ../renders/<style>/ and ../panos/<style>/
BL="$1"; ROOT="$(cd "$(dirname "$0")/.." && pwd -W)"
TMP="$ROOT/blender/out"
for st in trad minimal lux; do
  "$BL" -b --factory-startup -P "$ROOT/blender/build.py" -- --style=$st --shots=living,living2,living3,bed2,master,kitchen,bath,entrance,overview --samples=150 --out="$TMP" 2>&1 | grep -E "RENDERED|Error|Traceback"
  "$BL" -b --factory-startup -P "$ROOT/blender/build.py" -- --style=$st --shots=pano_living,pano_bed2,pano_master,pano_kitchen --samples=110 --out="$TMP" 2>&1 | grep -E "RENDERED|Error|Traceback"
done
echo ALLDONE
