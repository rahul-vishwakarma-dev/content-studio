#!/usr/bin/env bash
# Render every shot of the Terracotta Army film in edit order (resumable: finished frames are skipped).
#   SPP=8 BUDGET=570 PY=~/bpyenv/bin/python bash productions/terracotta_army/render_all.sh   (repeat until "all done")
cd "$(dirname "$0")/../.."
PY=${PY:-python}
if [ -n "$BUDGET" ]; then export DEADLINE=$(( $(date +%s) + BUDGET )); fi
for s in 01 01b 02 02b 03 04 05 06 07 08; do
  if [ -n "$DEADLINE" ] && [ $(( DEADLINE - $(date +%s) )) -lt 60 ]; then echo "== budget used $(date +%H:%M:%S)"; exit 0; fi
  [ -f "out/toon3d/terracotta_army/frames/$s/.done" ] && continue
  echo "== shot $s $(date +%H:%M:%S)"
  $PY productions/terracotta_army/film.py shot "$s" 2>&1 | grep -E "^FRAME|^DEADLINE|Error|Traceback" | tail -n 2
done
echo "== all done $(date +%H:%M:%S)"
