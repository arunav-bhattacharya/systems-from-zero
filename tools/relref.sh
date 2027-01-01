#!/bin/bash
# tools/relref.sh <commit that is live> [<lesson id>...]: the newest commit, with each named lesson put back to its state in the live commit. For lessons that are not finished, or that have no yes.
# It makes one temporary commit object (no branch, no push, the working folder stays as it is) and writes its hash into build/release.ref.
# Then:  SFZ_REF=$(cat build/release.ref) tools/preview.sh "..."   or   SFZ_REF=... SFZ_NOCOMMIT=yes SFZ_RELEASE=yes tools/ship.sh "..." <ids>
set -eo pipefail; cd "$(git rev-parse --show-toplevel)"; L=$(git rev-parse --verify "$1^{commit}"); shift
[ $# = 0 ] || python3 tools/lessons.py check "$@" || exit 1
export GIT_INDEX_FILE=build/rel.idx; rm -f build/rel.idx; git read-tree HEAD
for i in "$@"; do P=("content/lessons/$i.json" "content/stage/$i"); git ls-files -z -- "${P[@]}" | git update-index -z --force-remove --stdin; git ls-tree -r "$L" -- "${P[@]}" | git update-index --index-info; done
T=$(git write-tree); rm -f build/rel.idx; unset GIT_INDEX_FILE
C=$(git -c user.email=arunav-bhattacharya@users.noreply.github.com commit-tree "$T" -p HEAD -m "temporary: for a build, back to $L: $*"); echo "$C" > build/release.ref
echo "build/release.ref: $C"; echo "lessons that are different from the live commit:"; git diff --name-only "$L" "$C" -- content | sed -E 's#content/(lessons|stage)/##; s#[./].*##' | sort -u | tr '\n' ' '; echo
