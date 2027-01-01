#!/usr/bin/env bash
# Render every shot in edit order (resumable).  SPP=4 BUDGET=570 PY=~/bpyenv/bin/python bash productions/<film>/render_all.sh
cd "$(dirname "$0")/../.."
F=$(basename "$(dirname "$0")"); PY=${PY:-python}
if [ -n "$BUDGET" ]; then export DEADLINE=$(( $(date +%s) + BUDGET )); fi
for s in $($PY productions/$F/film.py list | awk 'NF>3 && $3 ~ /s$/ {print $1}'); do
  if [ -n "$DEADLINE" ] && [ $(( DEADLINE - $(date +%s) )) -lt 60 ]; then echo "== budget used $(date +%H:%M:%S)"; exit 0; fi
  [ -f "out/toon3d/$F/frames/$s/.done" ] && continue
  echo "== shot $s $(date +%H:%M:%S)"
  $PY productions/$F/film.py shot "$s" 2>&1 | grep -E "^FRAME|^DEADLINE|Error|Traceback" | tail -n 2
done
echo "== all done $(date +%H:%M:%S)"
