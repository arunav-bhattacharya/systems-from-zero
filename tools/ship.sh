#!/bin/bash
# tools/ship.sh [--dry] "<build message>" [<lesson id>...] [-- <media file>...]
#   Build web/ from HEAD (tools/cleanbuild.sh), check the first lesson's figures (wide and phone, light and dark),
#   commit web/, push the current branch, upload MP4s to the GitHub release "videos", deploy, and ask the live site for all lessons.
# Release:   SFZ_RELEASE=yes tools/ship.sh "Films of the track txn" txn-07
# Dry run:   tools/ship.sh --dry "x" txn-07      all the checks, and no commit, no push, no upload, no deploy. The build goes to build/dry-web/
# It refuses the branch main: main holds the old site. It stops before anything leaves this Mac when a film that is live is missing here, because each deploy replaces all files of the site (tools/livefilms.py).
# SFZ_REF=<commit>: build from this older commit (newer pages wait for a yes). Then web/ in git must already be this build, and nothing is committed: if a file in web/ is different, it stops before the deploy.
# SFZ_NOCOMMIT=yes (only with SFZ_REF): the owner wants no commit of web/. The build is deployed, nothing is committed or pushed, and after the check web/ is as in git again.
# Commit your site/ and content/ changes first: the build reads the commit, not the working tree.
# The films with chapters (web/video/film) and the tracks (web/scores/*.mp3) are not in git (.gitignore). They go directly to Cloudflare, large films in pieces (tools/filmcut.py). Their copies: tools/filmstore.py.
# MP4s on the release (DEPLOY.md), only the older videos:
#   - each finished concept video (web/video/story/<id>.mp4, .jpg, .vtt and .json all exist) that the release does not
#     have yet goes up as story-<id>.mp4;
#   - each media file named after "--" goes up too, and replaces the file of the same name (a remade video):
#     web/video/<slug>.mp4 as <slug>.mp4, web/video/story/<id>.mp4 as story-<id>.mp4.
# No edits while it runs (mistakes.md: a deploy once shipped a half-written file).
set -eo pipefail
DRY=; [ "${1:-}" = --dry ] && { DRY=1; shift; }
[ -n "${1:-}" ] || { sed -n '2,8p' "$0"; exit 2; }
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}
export NODE_PATH=${NODE_PATH:-$HOME/.cache/explainer-video/node_modules}       # playwright-core, for the page check
LIVE=${LIVE:-https://systems-from-zero.ai-arunav.workers.dev}
GH_REPO=arunav-bhattacharya/systems-from-zero
M="$1"; shift; IDS=(); MEDIA=()
while [ $# -gt 0 ]; do if [ "$1" = "--" ]; then shift; MEDIA=("$@"); break; fi; IDS+=("$1"); shift; done
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); cd "$R"; BRANCH=$(git branch --show-current)
[ -n "$BRANCH" ] || { echo "STOP: no branch (detached HEAD)"; exit 1; }
[ "$BRANCH" != main ] || { echo "STOP: this is the branch main. It holds the old site, and a deploy from here would replace the new one. Go to the branch with the films"; exit 1; }
[ -n "$DRY" ] || [ "${SFZ_RELEASE:-}" = yes ] || { echo "STOP: this changes the live site. Start it with SFZ_RELEASE=yes, or use --dry"; exit 1; }
[ ${#IDS[@]} = 0 ] || python3 tools/lessons.py check "${IDS[@]}" || exit 1
for f in "${MEDIA[@]}"; do case "$f" in web/video/story/*.mp4|web/video/*.mp4) [ -f "$f" ] || { echo "STOP: $f is not there"; exit 1; } ;; *) echo "STOP: not a video: $f"; exit 1 ;; esac; done
echo "== films that are live ($LIVE)"; python3 tools/livefilms.py "$LIVE" || exit 1      # before the build, because the build and the pieces need the films
echo "== build from the commit"; WEB=web; [ -n "$DRY" ] && WEB=build/dry-web
bash tools/cleanbuild.sh ${DRY:+--dry}
python3 tools/livefilms.py --built "$WEB" || exit 1
echo "== pieces and limits"; python3 tools/filmcut.py "$WEB"; python3 tools/uploadcheck.py "$WEB" || exit 1
python3 tools/filmstore.py list | grep -v "two copies" || true      # a film with no second copy is named; it does not stop the release
# a server left on the port by an earlier run serves an old web/ and makes the page check time out: stop here instead
SHIP_PORT=${SHIP_PORT:-8765}; export SHIP_PORT   # the port of the page check (tools/pagefig.cjs reads it); a story writer may hold 8765 for its stills
if lsof -ti tcp:$SHIP_PORT -sTCP:LISTEN > /dev/null 2>&1; then echo "STOP: port $SHIP_PORT is in use: stop that server, or set SHIP_PORT"; exit 1; fi
python3 tools/serve.py "$WEB" $SHIP_PORT > /dev/null 2>&1 & W=$!; UP=$(mktemp -d); trap 'kill $W 2>/dev/null; rm -rf "$UP"' EXIT; sleep 2
if [ -n "${IDS[0]:-}" ]; then echo "== the pages here"; node tools/pagefig.cjs "${IDS[0]}" build/pagefig '.fig2, figure.fig'; node tools/pagecheck.cjs "http://127.0.0.1:$SHIP_PORT" "${IDS[@]}" || exit 1; fi
if [ -n "$DRY" ]; then echo "DRY RUN: all checks are good. Nothing was committed, pushed, uploaded or deployed (branch $BRANCH, $(git status --short site content | wc -l | tr -d ' ') files in site/ and content/ are not committed, so they are not in this build)"; exit 0; fi

if [ -n "${SFZ_REF:-}" ]; then
  git diff --quiet "$SFZ_REF" -- site/worker.js site/filmjoin.js wrangler.jsonc || { echo "STOP: the worker is not the one of $SFZ_REF"; exit 1; }
  [ "${SFZ_NOCOMMIT:-}" = yes ] || [ -z "$(git status --short web)" ] || { echo "STOP: web/ is not the build of $SFZ_REF:"; git status --short web | head; exit 1; }
fi
if [ -n "${SFZ_REF:-}" ] && [ "${SFZ_NOCOMMIT:-}" = yes ]; then echo "web/: no commit, $(git status --short web | wc -l | tr -d ' ') files are different from git"; else
git add web/index.html web/search.json web/lessons web/fonts web/_headers web/.assetsignore
for d in web/stage web/film web/scores; do [ -d "$d" ] && git add "$d"; done      # .gitignore keeps the mp3 of web/scores and all of web/video/film out
git -c user.email="${GIT_EMAIL:-arunav-bhattacharya@users.noreply.github.com}" commit -q -m "Build the site: $M

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" || echo "nothing new in web/"
git push -q origin "$BRANCH"
fi
# the older MP4s: the release holds one flat list of files, so a story video gets the prefix story-
HAVE=$(gh release view videos --repo "$GH_REPO" --json assets -q '.assets[].name')
for f in web/video/story/*.mp4; do
  [ -f "$f" ] || continue; id=$(basename "$f" .mp4)
  for x in jpg vtt json; do [ -f "web/video/story/$id.$x" ] || continue 2; done   # only a finished video
  echo "$HAVE" | grep -qx "story-$id.mp4" || cp "$f" "$UP/story-$id.mp4"
done
for f in "${MEDIA[@]}"; do case "$f" in web/video/story/*.mp4) cp "$f" "$UP/story-$(basename "$f")" ;; web/video/*.mp4) cp "$f" "$UP/" ;; esac; done
if ls "$UP"/*.mp4 > /dev/null 2>&1; then gh release upload videos "$UP"/*.mp4 --repo "$GH_REPO" --clobber; echo "uploaded: $(cd "$UP" && ls *.mp4 | tr '\n' ' ')"; fi
DEP=$(npx wrangler deploy 2>&1) || true; echo "$DEP" | grep -E 'Uploaded [0-9]+ files|Deployed' | head -3 || true
echo "$DEP" | grep -q 'Deployed' || { echo "DEPLOY FAILED"; echo "$DEP" | sed -E 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<mail>/g' | tail -12; exit 1; }
sleep 35   # mistakes.md: a live file can give 404 for some seconds after a deploy
echo "== the live site, all lessons"; python3 tools/sitecheck.py "$LIVE" || { echo "LIVE CHECK FAILED: see the lines above. Some files can need a minute: python3 tools/sitecheck.py $LIVE"; exit 1; }
if [ -n "${SFZ_REF:-}" ] && [ "${SFZ_NOCOMMIT:-}" = yes ]; then git restore web; git clean -fdq web/stage web/film web/lessons; echo "web/ is as in git again"; fi
