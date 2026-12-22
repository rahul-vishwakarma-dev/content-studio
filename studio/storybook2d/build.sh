#!/usr/bin/env bash
# Render, encode (video only, no audio) and verify a storybook2d film.
# bash studio/storybook2d/build.sh <production folder> <out dir> <file name without .mp4> [frames]
set -euo pipefail
cd "$(dirname "$0")/../.."
PROD=$1; OUT=$2; NAME=$3; N=${4:-300}; FR=$(mktemp -d)
mkdir -p "$OUT"
node studio/storybook2d/render.mjs "$PROD" "$FR" --from 0 --to "$N"
[ "$(ls "$FR" | wc -l)" = "$N" ] || { echo "missing frames"; exit 1; }
ffmpeg -v error -y -framerate 30 -i "$FR/%04d.jpg" -an -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -preset slow -crf 15 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart "$OUT/$NAME.mp4"
ffmpeg -v error -y -i "$OUT/$NAME.mp4" -vf "fps=2,scale=270:-1,tile=5x4:padding=6:color=0x15130f" -frames:v 1 -q:v 2 "$OUT/contact_sheet.jpg"
ffprobe -v error -count_frames -show_entries format=filename,format_name,duration,size,bit_rate:stream=index,codec_type,codec_name,profile,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,nb_read_frames,duration,color_range,color_space,color_transfer,color_primaries "$OUT/$NAME.mp4" | sed "s#filename=.*/#filename=#" > "$OUT/render_metadata.txt"
cat "$OUT/render_metadata.txt"
for want in width=1080 height=1920 pix_fmt=yuv420p r_frame_rate=30/1 nb_read_frames=$N codec_name=h264 color_space=bt709; do grep -qx "$want" "$OUT/render_metadata.txt" || { echo "FAILED: $want"; exit 1; }; done
! grep -q codec_type=audio "$OUT/render_metadata.txt" || { echo "FAILED: audio stream"; exit 1; }
rm -rf "$FR"; echo "OK"
