#!/bin/bash
# tools/cleanbuild.sh: build web/ from the committed HEAD, so lesson edits that are not committed stay out.
# It validates every lesson first and stops on an error. Then it copies the built web/ into the repo.
# The media are not copied out of git: the build reads the posters and captions in the working tree (web/video/), and it
# counts a concept video only when its four files are there (web/video/story/<id>.mp4, .jpg, .vtt, .json).
# web/video/ is never written: the MP4s there are the masters of the GitHub release.
set -eo pipefail
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}   # a Python with markdown and pygments
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); T="$R/build/clean"
rm -rf "${T:?}"; mkdir -p "$T"; cd "$R"; git archive HEAD -- . ':(exclude)web/video' | tar -x -C "$T"; cd "$T"
"$PY" site/validate.py --all > "$T/validate.log" 2>&1 || true
echo "validate: $(grep -c '^OK' "$T/validate.log") OK, $(grep -c '^ERR' "$T/validate.log" || true) ERR"
if grep -q "^ERR" "$T/validate.log"; then grep -A3 "^ERR" "$T/validate.log"; echo "STOP: a lesson does not pass, so no build"; exit 1; fi
OUT=$(SFZ_VIDEO="$R/web/video" SFZ_STORY_MEDIA="$R/web/video/story" "$PY" site/build.py | tail -2); echo "$OUT"
N=$(python3 -c "import json; print(sum(len(t['lessons']) for t in json.load(open('content/course.json'))['tracks']))")
echo "$OUT" | grep -q "$N/$N lessons ready" || { echo "STOP: not every lesson is ready"; exit 1; }
rsync -a --exclude video/ "$T/web/" "$R/web/"; rm -rf "${T:?}"
cd "$R"; echo "web files changed: $(git status --short web | wc -l)"
