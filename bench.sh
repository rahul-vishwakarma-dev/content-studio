# same command on both machines: 15 frames of each shot at production settings
set -eo pipefail
export SPP=4; F=out/toon3d/terracotta_tomb/frames; mkdir -p bench
nproc
for s in 04 E1; do
  echo "$(date +%T) START $s"
  python productions/terracotta_tomb/film.py shot $s 0 15 | grep --line-buffered -E 'look|FRAME' | while read -r l; do echo "$(date +%T) $l"; done
  cp $F/$s/0000.png bench/${s}_00.png; cp $F/$s/0014.png bench/${s}_14.png
done
