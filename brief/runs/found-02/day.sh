#!/usr/bin/env bash
# The small commands of the film of found-02. Run: bash brief/runs/found-02/day.sh > brief/runs/found-02/day.log
# It makes an example log: 100 payments, 98 of 50 ms and 2 of 8000 ms. Payment pay-042 is the one of Sarah.
set -eu; cd "$(mktemp -d)"
run() { echo "\$ $1"; bash -c "$1"; echo; }
for i in $(seq -w 1 100); do ms=50; if [ "$i" = 042 ] || [ "$i" = 077 ]; then ms=8000; fi; echo "pay-$i work=50 wait=$((ms - 50)) ms=$ms"; done > payments.log
cut -d= -f4 payments.log > times.txt
{ yes 50 | head -98; yes 8000 | head -2; } > server-a.txt; { yes 50 | head -97; yes 8000 | head -3; } > server-b.txt
run "grep pay-042 payments.log"
run "wc -l < times.txt"
run "awk '{sum += \$1} END {print sum / NR}' times.txt"
run "sort -n times.txt | sed -n '50p;99p'"
run "sort -n server-a.txt | uniq -c"
run "sort -n server-b.txt | uniq -c"
run "cat server-a.txt server-b.txt | sort -n | uniq -c"
run "cat server-a.txt server-b.txt | sort -n | sed -n '198p'"
run "echo 'scale=4; 0.99^100' | bc 2>/dev/null || awk 'BEGIN {print 0.99^100}'"
