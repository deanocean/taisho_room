#!/bin/bash
# bash bake.sh SCALE QUALITY   e.g. 1 8 for the final light maps.  PY = python with bpy, numpy, scipy, pillow, opencv
cd "$(dirname "$0")"; PY=${PY:-python3}; b(){ $PY bake.py "$@" 2>&1 | grep "BAKED\|PREP\|PANO\|EXPORT\|Err\|err"; }
[ -n "$3" ] || b prep; b export; [ -n "$3" ] || b pano $((16*$2))
for l in day lamp ceil; do b room $l $((8*$2)) $1; b furn $l $((8*$2)) $1; b books $l $((4*$2)) $1; b cloth $l $((12*$2)) $1; b small $l $((12*$2)) $1; b top $l $((12*$2)) $1; b extra $l $((10*$2)) $1; b cush $l $((16*$2)) $1; done
$PY post.py 2>&1 | grep "noise\|Error"; echo BAKEDONE
