#!/bin/sh
# ./render_all.sh BLENDER_PYTHON OUTDIR   (skips shots already rendered, so it can be restarted)
cd "$(dirname "$0")"; mkdir -p "$2"
for s in sandwich diamond door loot camera flash desk garden car district center; do
  [ -s "$2/$s.png" ] || "$1" shots.py $s "$2/$s.png" 1920 56 >"$2/$s.log" 2>&1; echo "$s done $(date +%T)"; done
[ -s "$2/forest.png" ] || "$1" forest_test.py "$2/forest.png" 1920 64 >"$2/forest.log" 2>&1; echo forest done
