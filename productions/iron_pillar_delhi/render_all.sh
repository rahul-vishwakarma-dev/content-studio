#!/usr/bin/env bash
# Render every shot of iron_pillar_delhi in edit order (resumable: finished frames are skipped).
#   bash productions/iron_pillar_delhi/render_all.sh             full quality (SPP from env, default 20)
#   BUDGET=480 bash productions/iron_pillar_delhi/render_all.sh  stop cleanly after ~480 s (time-limited shells)
# Frames: out/toon3d/iron_pillar_delhi/frames/<shot>/NNNN.png
cd "$(dirname "$0")/../.."
PY=${PY:-python}
if [ -n "$BUDGET" ]; then export DEADLINE=$(( $(date +%s) + BUDGET )); fi
for s in 01 02 03 04 05 06 07 08; do
  if [ -n "$DEADLINE" ] && [ $(( DEADLINE - $(date +%s) )) -lt 90 ]; then echo "== budget used $(date +%H:%M:%S)"; exit 0; fi
  [ -f "out/toon3d/iron_pillar_delhi/frames/$s/.done" ] && continue
  echo "== shot $s $(date +%H:%M:%S)"
  $PY productions/iron_pillar_delhi/film.py shot "$s" 2>&1 | grep -v "EW initialization" | grep -E "^FRAME|^DEADLINE|Error|Traceback" | tail -n 2
  if [ -n "$DEADLINE" ] && [ ! -f "out/toon3d/iron_pillar_delhi/frames/$s/.done" ]; then echo "== budget used $(date +%H:%M:%S)"; exit 0; fi
done
echo "== all done $(date +%H:%M:%S)"
