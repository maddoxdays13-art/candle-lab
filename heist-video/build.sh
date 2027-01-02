#!/bin/sh -e
# ./build.sh CLIPDIR (filled by voice.py) FONT_NPM_DIR OUTPUT.mp4   (needs: pip kokoro-onnx soundfile; npm @fontsource/oswald @fontsource/inter; ffmpeg; playwright)
cd "$(dirname "$0")"; mkdir -p /tmp/heist
python3 tts.py "$1"; OUT=/tmp/heist node render.js "$2"; python3 sound.py
printf "file part%d.mp4\n" 0 1 2 3 > /tmp/heist/list.txt
ffmpeg -y -loglevel error -f concat -i /tmp/heist/list.txt -i /tmp/heist/mix.wav -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
