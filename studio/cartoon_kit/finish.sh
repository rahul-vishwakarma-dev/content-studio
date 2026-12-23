#!/usr/bin/env bash
# bash studio/cartoon_kit/finish.sh <film> <frames dir>: a contact sheet of the stills, or the finished film with its sound.
set -euo pipefail
P="productions/$1"; F=$2; O="$P/out"; mkdir -p "$O"; N=$(ls "$F" | wc -l)
[ "$(jq -r .mode "$P/render.json")" != art ] || { cp "$F"/*.png "$O/"; exit; }
if [ "$(jq -r .mode "$P/render.json")" = stills ]; then
  ffmpeg -v error -y -pattern_type glob -i "$F/*.jpg" -vf "scale=360:-1,tile=6x$(((N + 5) / 6)):padding=6" -frames:v 1 -q:v 3 "$O/stills.jpg"; exit
fi
[ "$N" = "$(jq -r .frames "$P/timeline.json")" ] || { echo "missing frames: $N"; exit 1; }
ffmpeg -v error -y -framerate 30 -i "$F/%04d.jpg" -i "$P/voice/mix.m4a" -map 0:v -map 1:a -c:a copy -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -preset slow -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -shortest -movflags +faststart "$O/$1.mp4"
cp "$F/0000.jpg" "$O/thumbnail.jpg"
ffmpeg -v error -y -i "$O/$1.mp4" -vf "fps=2,scale=270:-1,tile=6x$((N / 90 + 1)):padding=6" -frames:v 1 -q:v 3 "$O/contact_sheet.jpg"
