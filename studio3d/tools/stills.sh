#!/bin/bash
# usage: tools/stills.sh "0 100 200" scale -> out/sheet.jpg (contact sheet)
cd "$(dirname "$0")/.."
for f in $1; do npx remotion still src/index.ts Amarnath out/f$f.png --frame=$f --scale=${2:-0.3} --log=error 2>&1 | tail -3; done
python3 - "$1" <<'P'
import sys
from PIL import Image
fs=sys.argv[1].split(); ims=[Image.open(f'out/f{f}.png') for f in fs]
w,h=ims[0].size; c=Image.new('RGB',(w*len(ims),h))
for k,im in enumerate(ims): c.paste(im,(k*w,0))
c.save('out/sheet.jpg', quality=88)
P
