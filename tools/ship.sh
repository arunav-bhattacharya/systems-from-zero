#!/bin/bash
# tools/ship.sh "<build message>" [<lesson id>...] [-- <media file>...]
#   Build web/ from HEAD (tools/cleanbuild.sh), check the first lesson's figures (wide and phone, light and dark),
#   commit web/, push the current branch, upload MP4s to the GitHub release "videos", deploy, and read each lesson back
#   from the live site. Commit your site/ and content/ changes first: the build reads the commit, not the working tree.
# MP4s on the release (DEPLOY.md):
#   - each finished concept video (web/video/story/<id>.mp4, .jpg, .vtt and .json all exist) that the release does not
#     have yet goes up as story-<id>.mp4;
#   - each media file named after "--" goes up too, and replaces the file of the same name (a remade video):
#     web/video/<slug>.mp4 as <slug>.mp4, web/video/story/<id>.mp4 as story-<id>.mp4.
# No edits while it runs (mistakes.md: a deploy once shipped a half-written file).
set -eo pipefail
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}
export NODE_PATH=${NODE_PATH:-$HOME/.cache/explainer-video/node_modules}       # playwright-core, for the page check
LIVE=${LIVE:-https://systems-from-zero.ai-arunav.workers.dev}
GH_REPO=arunav-bhattacharya/systems-from-zero
M="$1"; shift; IDS=(); MEDIA=()
while [ $# -gt 0 ]; do if [ "$1" = "--" ]; then shift; MEDIA=("$@"); break; fi; IDS+=("$1"); shift; done
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); cd "$R"; BRANCH=$(git branch --show-current)
bash tools/cleanbuild.sh
# a server left on the port by an earlier run serves an old web/ and makes the page check time out: stop here instead
SHIP_PORT=${SHIP_PORT:-8765}; export SHIP_PORT   # the port of the page check (tools/pagefig.cjs reads it); a story writer may hold 8765 for its stills
if lsof -ti tcp:$SHIP_PORT -sTCP:LISTEN > /dev/null 2>&1; then echo "STOP: port $SHIP_PORT is in use: stop that server, or set SHIP_PORT"; exit 1; fi
"$PY" -m http.server $SHIP_PORT --bind 127.0.0.1 --directory web > /dev/null 2>&1 & W=$!; trap 'kill $W 2>/dev/null' EXIT; sleep 2
[ -n "${IDS[0]}" ] && node tools/pagefig.cjs "${IDS[0]}" build/pagefig '.fig2, figure.fig'
git add web/index.html web/search.json web/lessons web/fonts web/_headers web/.assetsignore
[ -d web/stage ] && git add web/stage
git -c user.email="${GIT_EMAIL:-arunav-bhattacharya@users.noreply.github.com}" commit -q -m "Build the site: $M

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || echo "nothing new in web/"
git push -q origin "$BRANCH"
# the MP4s: the release holds one flat list of files, so a story video gets the prefix story-
UP=$(mktemp -d); trap 'kill $W 2>/dev/null; rm -rf "$UP"' EXIT
HAVE=$(gh release view videos --repo "$GH_REPO" --json assets -q '.assets[].name')
for f in web/video/story/*.mp4; do
  [ -f "$f" ] || continue; id=$(basename "$f" .mp4)
  for x in jpg vtt json; do [ -f "web/video/story/$id.$x" ] || continue 2; done   # only a finished video
  echo "$HAVE" | grep -qx "story-$id.mp4" || cp "$f" "$UP/story-$id.mp4"
done
for f in "${MEDIA[@]}"; do case "$f" in web/video/story/*.mp4) cp "$f" "$UP/story-$(basename "$f")" ;; web/video/*.mp4) cp "$f" "$UP/" ;; *) echo "not a video: $f"; exit 1 ;; esac; done
if ls "$UP"/*.mp4 > /dev/null 2>&1; then gh release upload videos "$UP"/*.mp4 --repo "$GH_REPO" --clobber; echo "uploaded: $(cd "$UP" && ls *.mp4 | tr '\n' ' ')"; fi
BIG=$(find web -type f -size +24M -not -name '*.mp4'); [ -z "$BIG" ] || { echo "OVER 24 MiB (Cloudflare limit is 25): $BIG"; exit 1; }
DEP=$(npx wrangler deploy 2>&1); echo "$DEP" | grep -E 'Uploaded [0-9]+ files|Deployed' | head -3
echo "$DEP" | grep -q 'Deployed' || { echo "DEPLOY FAILED"; echo "$DEP" | tail -12; exit 1; }
sleep 35   # mistakes.md: a live file can give 404 for some seconds after a deploy
for i in "${IDS[@]}"; do curl -s "$LIVE/lessons/$i.json?x=$RANDOM" | "$PY" -c "import json,sys; L=json.load(sys.stdin); S=L.get('stage') or {}; print('live $i format', L.get('format') or 1, 'parts', len(L['sections']), 'stage', len(S.get('steps', [])), 'voice', bool(S.get('voice')), 'concept video', bool(L.get('concept')))"; done

echo "check 206 on each new media folder (mistakes.md): curl -sI -H 'Range: bytes=0-1' $LIVE/video/<slug>.mp4 | head -1"
