#!/bin/bash
# The three demos of the lab: one time each, and OneFileDemo four more times, and with five million lines. Run: bash brief/runs/found-01/demos.sh > brief/runs/found-01/demos.log 2>&1
cd "$(dirname "$0")/../../../labs"
demo() { ./gradlew :sim:demo -Pmain=sfz.found.l01.demo.$1Kt --console=plain -q $2; }
echo "$(sysctl -n machdep.cpu.brand_string), macOS $(sw_vers -productVersion), $(java -version 2>&1 | head -1)"
echo "== SalesDayDemo"; demo SalesDayDemo
echo "== RebuildDemo"; demo RebuildDemo
for i in 1 2 3 4 5; do echo "== OneFileDemo, run $i"; demo OneFileDemo; done
echo "== OneFileDemo, 5,000,000 lines"; demo OneFileDemo -Pargs=5000000
echo "== end of demos.sh"
