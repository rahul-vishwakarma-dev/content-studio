#!/usr/bin/env bash
# Render every shot of the Mangalyaan film in edit order (resumable: finished frames are skipped).
#   bash productions/mangalyaan/render_all.sh            full quality (SPP 20, 1080x1920)
#   BUDGET=560 bash productions/mangalyaan/render_all.sh  stop cleanly after ~560 s (for time-limited shells)
# Frames: out/toon3d/mangalyaan/frames/<shot>/NNNN.png ; log: /tmp/mangalyaan_render.log
cd "$(dirname "$0")/../.."
PY=${PY:-python}
if [ -n "$BUDGET" ]; then export DEADLINE=$(( $(date +%s) + BUDGET )); fi
for s in 01 02 03 04 05 06 07 07b 08 09 10 11 12; do
  if [ -n "$DEADLINE" ] && [ $(( DEADLINE - $(date +%s) )) -lt 90 ]; then echo "== budget used $(date +%H:%M:%S)"; exit 0; fi
  [ -f "out/toon3d/mangalyaan/frames/$s/.done" ] && continue
  echo "== shot $s $(date +%H:%M:%S)"
  $PY productions/mangalyaan/film.py shot "$s" 2>&1 | grep -E "^FRAME|^DEADLINE|Error|Traceback" | tail -n 2
done
echo "== all done $(date +%H:%M:%S)"
