#!/bin/bash
# usage: tools/build.sh ep02 [out.mp4]   -- timing (real voice takes in <ep>/vo/L01.wav etc. if present) -> frames -> audio -> mp4
set -e
EP=$1; OUT=${2:-$EP/$(basename $EP)_render.mp4}; HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(dirname "$HERE"); FR=${TMPDIR:-/tmp}/tk_frames_$(basename $EP)
ENC=${TMPDIR:-/tmp}/tk_encode
PW=${PW_MODULES:-$(npm root -g)/@playwright/cli/node_modules}
cd "$ROOT"
[ -x $ENC ] && [ $ENC -nt tools/encode.swift ] || swiftc -O -swift-version 5 -sdk /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk tools/encode.swift -o $ENC
python3 -I tools/timing.py $EP
rm -rf $FR; CHROME=1 NODE_PATH=$PW node engine/render.js $EP $FR 30
python3 -I tools/sfx.py $EP
$ENC $FR 30 $EP/audio.wav "$OUT"
