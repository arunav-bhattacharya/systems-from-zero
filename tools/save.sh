#!/bin/bash
# save.sh "message" LESSON ... [-- extra paths]: commits finished lessons, only on this computer. It stops when it finds private text, a key or a file over 1.5 MB. The name of a key header alone, between two backticks, is text and passes.
#   tools/save.sh "Film scenes of sql-03" sql-03 -- videos/films/cv.json
#   It refuses the branch main (main holds the site that is live), and it never pushes.
cd "$(dirname "$0")/.." || exit 1; m="${1:-}"; [ $# -gt 1 ] || { sed -n '2,4p' "$0"; exit 2; }; shift; [ "$(git branch --show-current)" != main ] || { echo "STOP: this is the branch main"; exit 1; }; ids=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do ids+=("$1"); shift; done; [ "$1" = "--" ] && shift
[ ${#ids[@]} = 0 ] || python3 tools/lessons.py check "${ids[@]}" || exit 2
for i in "${ids[@]}"; do
  k=${i//-/}; for p in videos/films/$i videos/films/checks/$i.txt brief/runs/$i content/lessons/$i.json content/stage/$i brief/stories/notes/$i.md brief/gen/$k*.py; do [ -e "$p" ] && git add "$p"; done
  python3 - "$i" <<'E' | while read -r f; do git add "$f"; done
import json, os, sys
p = f"content/lessons/{sys.argv[1]}.json"      # the folders with the lab files of the lesson come too (a module such as labs/sql belongs to many lessons)
if os.path.exists(p):
    for d in sorted({f.rsplit("/", 1)[0] for f in json.load(open(p)).get("lab", {}).get("files", []) if f.startswith("labs/")}): print(d)
E
done
for p in "$@"; do git add "$p"; done
git diff --cached --quiet && { echo "nothing new to save for ${ids[*]}"; exit 0; }
me=$(git config user.email); me=${me%%@*}; me=${me//./\\.}; me=${me//+/\\+}      # the private words come from the settings of git, so they do not stand here
bad=$(git diff --cached | grep -nE "^\+.*(/Users/[a-z]|${me:-no-mail}|BEGIN [A-Z ]*PRIVATE KEY-*([^-\`]|$)|AKIA[A-Z0-9]{9}[A-Z0-9]{7}|gh[pousr]_[A-Za-z0-9]{36})" | grep -vE "AKIA[A-Z0-9]*EXAMPLE" | cut -c1-160 | head -5); [ -n "$bad" ] && { echo "STOP, private text: $bad"; exit 1; }
big=$(git diff --cached --name-only --diff-filter=A | while read -r f; do s=$(stat -f %z "$f"); [ "$s" -gt 1500000 ] && echo "$f $s"; done); [ -n "$big" ] && { echo "STOP, large: $big"; exit 1; }
git -c user.email="${GIT_EMAIL:-arunav-bhattacharya@users.noreply.github.com}" commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git log -1 --format='%h %s' | cut -c1-100; git show --stat --format= HEAD | tail -1
