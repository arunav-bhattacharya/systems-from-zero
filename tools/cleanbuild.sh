#!/bin/bash
# tools/cleanbuild.sh [--dry]: build web/ from the committed HEAD, so lesson edits that are not committed stay out.
# It validates every lesson first and stops on an error. Then it copies the built web/ into the repo. With --dry the result goes to build/dry-web/ instead (web/ stays as it is), with links to the media of web/.
# The media are not in git: the build reads the posters and captions in the working tree (web/video/), and it
# counts a concept video only when its four files are there (web/video/story/<id>.mp4, .jpg, .vtt, .json).
# The films with chapters (web/video/film/) come in through a link, because site/build.py looks for them beside its own web/ folder. The build writes there only the pictures of the chapters (film/<id>/part-N.jpg).
# SFZ_REF=<commit> builds from an older commit: a release of one lesson, while newer pages wait for the yes of the owner.
# The MP4s in web/video/ are never written: they are the masters.
set -eo pipefail; unset SFZ_WEB SFZ_CONTENT SFZ_FILMS      # the builder reads them: with one of them set, the pages go to another folder
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}   # a Python with markdown and pygments
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); T="$R/build/clean"; OUT="$R/web"; [ "${1:-}" = --dry ] && OUT="$R/build/dry-web"
rm -rf "${T:?}"; mkdir -p "$T"; cd "$R"; git archive "${SFZ_REF:-HEAD}" -- . ':(exclude)web/video' | tar -x -C "$T"
mkdir -p "$T/web/video" "$R/web/video/film"; ln -s "$R/web/video/film" "$T/web/video/film"
# git archive gives each file the time of the commit. build.py makes the pictures of the chapters again when a lesson is newer than they are, so a lesson that did not change keeps its real time (else: 8 pictures for each of 158 films, at each build)
for f in content/lessons/*.json; do cmp -s "$f" "$T/$f" && touch -r "$f" "$T/$f"; done
cd "$T"
"$PY" site/validate.py --all > "$T/validate.log" 2>&1 || true
echo "validate: $(grep -c '^OK' "$T/validate.log") OK, $(grep -c '^ERR' "$T/validate.log" || true) ERR"
if grep -q "^ERR" "$T/validate.log"; then grep -A3 "^ERR" "$T/validate.log"; echo "STOP: a lesson does not pass, so no build"; exit 1; fi
grep -q '^OK' "$T/validate.log" || { tail -5 "$T/validate.log"; echo "STOP: the check of the lessons did not run"; exit 1; }
SFZ_VIDEO="$R/web/video" SFZ_STORY_MEDIA="$R/web/video/story" "$PY" site/build.py > "$T/build.log" 2>&1 || { tail -12 "$T/build.log"; echo "STOP: the build stopped"; exit 1; }
tail -2 "$T/build.log"; grep "^film .*shows no film" "$T/build.log" || true
N=$(python3 -c "import json; print(sum(len(t['lessons']) for t in json.load(open('content/course.json'))['tracks']))")
grep -q "$N/$N lessons ready" "$T/build.log" || { echo "STOP: not every lesson is ready"; exit 1; }
if [ "$OUT" = "$R/web" ]; then rsync -a --exclude video/ "$T/web/" "$OUT/"
else rm -rf "${OUT:?}"; mkdir -p "$OUT"; rsync -a --exclude video/ "$T/web/" "$OUT/"; ln -s "$R/web/video" "$OUT/video"; for f in "$R"/web/scores/*.mp3; do [ -f "$f" ] && ln -s "$f" "$OUT/scores/"; done; fi
rm -rf "${T:?}"; cd "$R"; [ "$OUT" = "$R/web" ] && echo "web files changed: $(git status --short web | wc -l)" || echo "built: build/dry-web"
