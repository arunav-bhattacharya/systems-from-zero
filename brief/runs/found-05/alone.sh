#!/bin/bash
# Is one core as quick when the three others work too? The same program (one worker, 960 checks) alone, and then four of them at the same moment; five rounds.
# Nothing is shared between the four programs, so each difference comes from the computer. Run from the folder labs: bash ../brief/runs/found-05/alone.sh
J=$(ls ~/.gradle/caches/modules-2/files-2.1/org.jetbrains.kotlin/kotlin-stdlib/2*/*/kotlin-stdlib-2*.jar | grep -v sources | tail -1)
one() { java -cp "sim/build/classes/kotlin/demo:$J" sfz.found.l05.demo.PayoutNightDemoKt night 1 1 2>/dev/null | sed -n 's/^part 1.* \([0-9.]* s\)$/\1/p'; }
echo "machine: $(uname -sm), $(nproc 2>/dev/null || sysctl -n hw.ncpu) processors"
for r in 1 2 3 4 5; do echo "round $r, alone: $(one)"; echo "round $r, four at the same moment: $( (one & one & one & one & wait) | tr '\n' ' ')"; done
echo "== end of alone.sh"
