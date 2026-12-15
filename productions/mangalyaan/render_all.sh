#!/usr/bin/env bash
# Render every shot of the Mangalyaan film in edit order (resumable: finished frames are skipped).
#   bash productions/mangalyaan/render_all.sh            full quality (SPP 20, 1080x1920)
# Frames: out/toon3d/mangalyaan/frames/<shot>/NNNN.png ; log: /tmp/mangalyaan_render.log
cd "$(dirname "$0")/../.."
PY=${PY:-python}
for s in 01 02 03 04 05 06 07 07b 08 09 10 11 12; do
  echo "== shot $s $(date +%H:%M:%S)"
  $PY productions/mangalyaan/film.py shot "$s" 2>&1 | grep -E "^FRAME|Error|Traceback" | tail -n 2
done
echo "== all done $(date +%H:%M:%S)"
