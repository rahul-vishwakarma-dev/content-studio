#!/usr/bin/env bash
# bash studio/oops_ahoy/kit.sh <film work dir> <kit dir>: the cartoon kit's working copy with the Oops Ahoy engine and one film in shorts/oops
set -euo pipefail
mkdir -p "$2/shorts"
if [ ! -d "$2/kit" ]; then
  cp -r .claude/skills/cartoon-shorts-kit/. "$2"; cp -r studio/oops_ahoy "$2/shorts/oops"
  (cd "$2"; npm ci --ignore-scripts --no-audit --no-fund --loglevel=error; npm run -s fetch-assets); mkdir -p "$2/public/fonts"; cp fonts/Montserrat-Variable.ttf "$2/public/fonts/"
fi
cp "$1"/{film,timeline,sheet}.json "$2/shorts/oops/"
cd "$2"; npx esbuild shorts/oops/checks.ts --bundle --platform=node --outfile=out/checks.cjs --log-level=error; node out/checks.cjs
