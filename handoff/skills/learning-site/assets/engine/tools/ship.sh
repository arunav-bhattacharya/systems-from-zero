#!/bin/bash
# tools/ship.sh "<build message>" <lesson id>...: build from HEAD, check one page, commit web/, push, cut large films, deploy, check live.
# Commit your site/ and content/ changes (and new video files) first: the build reads the commit, not the working tree.
# The first lesson id gets a page check (wide and phone, light and dark); each id is then read back from the live site.
set -eo pipefail
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}
export NODE_PATH=${NODE_PATH:-$HOME/.cache/explainer-video/node_modules}       # playwright-core, for the page check
LIVE=${LIVE:?set LIVE to the live address of the site, for example https://my-course.workers.dev}
BRANCH=$(git branch --show-current)
M="$1"; shift; R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); cd "$R"
bash tools/cleanbuild.sh
"$PY" -m http.server 8765 --bind 127.0.0.1 --directory web > /dev/null 2>&1 & W=$!; trap 'kill $W' EXIT; sleep 2
[ -n "$1" ] && node tools/pagefig.cjs "$1" build/pagefig .fig2
git add web
git ${GIT_EMAIL:+-c user.email=$GIT_EMAIL} commit -q -m "$M

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || echo "nothing new in web/"
git push -q origin "$BRANCH"; "$PY" tools/filmcut.py; npx wrangler deploy 2>&1 | tail -1; sleep 35
for i in "$@"; do curl -s "$LIVE/lessons/$i.json?x=$RANDOM" | "$PY" -c "import json,sys; L=json.load(sys.stdin); S=L.get('stage') or {}; print('live $i format', L.get('format'), 'parts', len(L['sections']), 'stage', len(S.get('steps', [])), 'voice', bool(S.get('voice')))"; done
