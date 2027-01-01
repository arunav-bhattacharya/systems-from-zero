#!/usr/bin/env bash
# The programs of this lesson. bash brief/runs/enc-03/demos.sh > brief/runs/enc-03/demos.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-enc03-demos; export SFZ_PG_URL=jdbc:postgresql://localhost:55404/sfz
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/enc-03/up.sh $C 55404 || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
d() { echo "## $*"; (cd labs && ./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.$1 ${2:+-Pargs="$2"}); }
for k in "" Kt; do
  for a in old keep field "old two" "keep two" "field two"; do d SaveDemo$k "$a"; done
  d CopiesDemo$k; d CopiesDemo$k keep
  [ -z "$k" ] && for i in 1 2 3; do d SwitchDemo; done
done
