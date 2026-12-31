#!/bin/bash
# tools/cleanbuild.sh: build web/ from the committed HEAD, so lesson edits that are not committed stay out.
# It validates every lesson first and stops on an error. Then it copies the built web/ into the repo.
set -eo pipefail
PY=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}   # a Python with markdown and pygments
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); T="$R/build/clean"
rm -rf "${T:?}"; mkdir -p "$T"; cd "$R"; git archive HEAD | tar -x -C "$T"; cd "$T"
"$PY" site/validate.py --all > "$T/validate.log" 2>&1 || true
echo "validate: $(grep -c '^OK' "$T/validate.log") OK, $(grep -c '^ERR' "$T/validate.log" || true) ERR"
if grep -q "^ERR" "$T/validate.log"; then grep -A3 "^ERR" "$T/validate.log"; echo "STOP: a lesson does not pass, so no build"; exit 1; fi
"$PY" site/build.py | tail -1
rsync -a "$T/web/" "$R/web/"; rm -rf "${T:?}"   # the copy of the repo is about 5 GB: remove it
cd "$R"; echo "web files changed: $(git status --short web | wc -l)"
