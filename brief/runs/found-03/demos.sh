#!/bin/bash
# The demos of the lab for found-03: each word of RetryStormDemo three times (the three outputs must be the same), and the other demos one time.
# Run: bash brief/runs/found-03/demos.sh > brief/runs/found-03/demos.log 2>&1
cd "$(dirname "$0")/../../../labs" || exit 1
demo() { ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l03.demo.$1Kt ${2:+-P args=$2}; }
echo "$(sysctl -n machdep.cpu.brand_string), macOS $(sw_vers -productVersion), $(java -version 2>&1 | head -1)"
for w in retry none pause budget skip both restart quarter; do
  echo "== RetryStormDemo $w"; one=$(demo RetryStormDemo $w); echo "$one"
  for i in 2 3; do [ "$(demo RetryStormDemo $w)" = "$one" ] && echo "run $i: the same" || echo "run $i: DIFFERENT"; done
done
echo "== TwoServersDemo"; demo TwoServersDemo
echo "== NightDemo"; demo NightDemo
echo "== DiskOddsDemo"; demo DiskOddsDemo
echo "== ErrorHandlerDemo"; demo ErrorHandlerDemo
echo "== end of demos.sh"
