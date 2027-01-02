#!/bin/bash
# The demos of the film and the page of found-05. Run from the folder labs: bash ../brief/runs/found-05/demos.sh
# Its parts need no quiet computer. The times of the small night are in night.log (night.py). ScalingDemo and QuorumDemo count, and do not measure.
demo() { ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l05.demo.$1Kt "-Pargs=$2" 2>/dev/null; }
echo "machine: $(uname -sm), $(nproc) processors, $(java -version 2>&1 | grep -v Picked | head -1)"
for a in "cut 2" "cut 4" stop; do echo "== PayoutNightDemo $a"; demo PayoutNightDemo "$a"; done
for i in 1 2 3 4 5 6 7 8; do echo "== PayoutNightDemo same, run $i"; demo PayoutNightDemo same; done
if command -v taskset >/dev/null; then      # Linux only: taskset -c 0 lets a program use only one core. Started without Gradle, because a child of Gradle does not get this limit
J=$(ls ~/.gradle/caches/modules-2/files-2.1/org.jetbrains.kotlin/kotlin-stdlib/2*/*/kotlin-stdlib-2*.jar | grep -v sources | tail -1)
for i in 1 2 3 4 5 6 7 8; do echo "== PayoutNightDemo same on only one core, run $i"; taskset -c 0 java -cp "sim/build/classes/kotlin/demo:$J" sfz.found.l05.demo.PayoutNightDemoKt same 2>/dev/null; done; fi
echo "== ScalingDemo"; demo ScalingDemo
echo "== ScalingDemo 0 20 (talks are free)"; demo ScalingDemo "0 20"
echo "== ScalingDemo 2 20 (a talk of 2 ms)"; demo ScalingDemo "2 20"
echo "== ScalingDemo 0.5 200 (a start of 200 ms)"; demo ScalingDemo "0.5 200"
echo "== QuorumDemo"; demo QuorumDemo
echo "== end of demos.sh"
