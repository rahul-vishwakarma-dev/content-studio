#!/usr/bin/env bash
# Runs on a GitHub runner. bash studio/cartoon_kit/render.sh <film> <chunk> <out dir>
# Builds the skill's "working copy" (kit + this film), runs its checks, then draws stills or one chunk of the film.
set -euo pipefail
FILM=$1; CHUNK=$2; mkdir -p "$3"; OUT=$(realpath "$3"); ROOT=$PWD; W=$(mktemp -d); J="$ROOT/productions/$FILM/render.json"
cp -r .claude/skills/cartoon-shorts-kit/. "$W"; mkdir -p "$W/shorts"; cp -r "productions/$FILM" "$W/shorts/$FILM"
cd "$W"; npm ci --ignore-scripts --no-audit --no-fund; npm run -s fetch-assets; mkdir -p public/fonts; cp "$ROOT"/fonts/{NotoSerifDevanagari,Montserrat}-Variable.ttf public/fonts/
[ ! -f "shorts/$FILM/checks.ts" ] || npx esbuild "shorts/$FILM/checks.ts" --bundle --platform=node --outfile=out/checks.cjs --log-level=error; [ ! -f out/checks.cjs ] || node out/checks.cjs || true
npx remotion browser ensure
S=$(jq -r '.scale // 1' "$J"); G0="--gl=swangle --timeout=240000 --scale=$S --log=error"; GL="$G0 --image-format=jpeg"
npx remotion bundle "shorts/$FILM/index.tsx" --out-dir="$W/bundle" --log=error
if [ "$(jq -r .mode "$J")" = art ]; then   # single pictures (channel banner, icon), one per composition named in "art"
  for c in $(jq -r '.art[]' "$J"); do npx remotion still "$W/bundle" "$c" "$OUT/$c.png" --image-format=png $G0; done
elif [ "$(jq -r .mode "$J")" = stills ]; then
  for f in $(jq -r '.frames[]' "$J"); do npx remotion still "$W/bundle" Film "$OUT/$(printf %04d "$f").jpg" --frame="$f" $GL --jpeg-quality=90; done
else
  # each chunk starts 4 frames early and drops them: the first frames of a browser tab can come out with another light
  N=$(jq -r .frames "$ROOT/productions/$FILM/timeline.json"); C=$(jq -r .chunks "$J"); A=$((N * CHUNK / C)); Z=$((N * (CHUNK + 1) / C - 1)); E=$((A > 4 ? A - 4 : 0)); S0=$(date +%s)
  npx remotion render "$W/bundle" Film "$W/seq" --sequence --frames="$E-$Z" --concurrency=2 --jpeg-quality=95 $GL
  echo "chunk $CHUNK: frames $E-$Z in $(($(date +%s) - S0)) s"; i=0
  for p in $(ls "$W/seq" | sort -V); do n=$((E + i)); i=$((i + 1)); [ "$n" -lt "$A" ] || cp "$W/seq/$p" "$OUT/$(printf %04d "$n").jpg"; done
fi
