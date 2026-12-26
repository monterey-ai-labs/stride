#!/bin/sh
set -eu
for name in stride pico; do
  if [ "$name" = pico ]; then
    mode=p; f=98; sat=.88
  else
    mode=b; f=109; sat=1.02
  fi
  src=$(printf '.local/stridefilm/hero/%04d.png' "$f")
  if [ ! -s "$src" ]; then
    W=1792 SPP=12 SHOT=$mode FRAMES=$f OUT=hero /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/stridefilm/film.py
  fi
  ffmpeg -hide_banner -y -loglevel error -i "$src" -frames:v 1 -vf "scale=1600:900:flags=lanczos,format=yuvj444p,eq=contrast=1.028:saturation=$sat,unsharp=5:5:0.4" -q:v 2 "public/assets/$name.jpg"
done
