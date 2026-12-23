#!/usr/bin/env bash
# Frames to finished film: sound mix, captions, encode, checks.  finish.sh <production> <frames> <out dir>
set -euo pipefail
PROD=$1; IN=$2; OUT=$3; CAP=$(mktemp -d); mkdir -p "$OUT"
python3 studio/storybook2d/mix.py "$PROD"
N=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['frames'])" "$PROD/voice/track.json")
[ "$(ls "$IN" | wc -l)" = "$N" ] || { echo "missing frames: $(ls "$IN" | wc -l) of $N"; exit 1; }
node studio/cutaway3d/overlay.mjs "$PROD" "$IN" "$CAP" "$OUT/thumbnail.jpg"
ffmpeg -v error -y -framerate 30 -i "$CAP/%04d.jpg" -i "$PROD/voice/mix.m4a" -map 0:v -map 1:a -c:a copy -t "$(python3 -c "print($N / 30)")" \
  -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 18 -profile:v high \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart "$OUT/film.mp4"
ffmpeg -v error -y -i "$OUT/film.mp4" -vf "fps=2,scale=240:-1,tile=9x$(( (N / 15 + 9) / 9 )):padding=5" -frames:v 1 -q:v 3 "$OUT/contact_sheet.jpg"
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration "$OUT/film.mp4" | tee "$OUT/render_metadata.txt"
for want in width=1080 height=1920 "nb_read_frames=$N" codec_name=aac; do grep -qx "$want" "$OUT/render_metadata.txt" || { echo "FAILED: $want"; exit 1; }; done
