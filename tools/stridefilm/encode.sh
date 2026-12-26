#!/bin/sh
set -eu
src=.local/stridefilm
dest=public/assets
mkdir -p "$dest"
name="${1:-stride}"
case "$name" in
  stride) count=288; final=0288; poster=0109; volume=1 ;;
  pico) count=132; final=0132; poster=0098; volume=4 ;;
  *) exit 2 ;;
esac
test -s "$src/$name-master/$final.jpg"
ffmpeg -y -hide_banner -loglevel error -framerate 24 -start_number 1 -i "$src/$name-master/%04d.jpg" -i "$src/$name.wav" -map 0:v -map 1:a -vf 'scale=1280:720:out_color_matrix=bt709:out_range=tv,format=yuv420p' -af "volume=${volume}dB" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 17.5 -profile:v high -g 48 -c:a aac -b:a 192k -movflags +faststart -shortest "$src/$name.mp4"
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$src/$name.mp4")" = "$count"
ffmpeg -loglevel error -xerror -i "$src/$name.mp4" -f null -
cp "$src/$name.mp4" "$dest/$name.mp4"
if [ ! -s "$dest/$name.jpg" ]; then cp "$src/$name-master/$poster.jpg" "$dest/$name.jpg"; fi
ls -l "$dest/$name.mp4" "$dest/$name.jpg"
