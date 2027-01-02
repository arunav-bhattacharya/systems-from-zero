#!/bin/bash
# For a quiet Mac with 8 cores or more: the small night with 1, 2, 4, 8 and 16 workers, and the cost of two workers on one sum. About 15 minutes.
# Run from the folder labs, with all other programs closed: bash ../brief/runs/found-05/mac.sh
{
python3 ../brief/runs/found-05/night.py 7 1 2 4 8 16
P="./gradlew :sim:demo --console=plain -q -P main=sfz.found.l05.demo.PayoutNightDemoKt"
for i in 1 2 3; do echo "== add 1 2 4 8, run $i"; $P -P "args=add 1 2 4 8" 2>/dev/null; done
for i in 1 2 3 4 5; do echo "== same, run $i"; $P -P args=same 2>/dev/null; done
echo "== end of mac.sh"
} | tee ../brief/runs/found-05/mac.log
