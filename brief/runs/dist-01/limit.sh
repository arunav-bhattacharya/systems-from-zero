#!/usr/bin/env bash
# 50 payments in each second for 20 seconds, directly to the server. In the middle, the program of the server stops for 4 seconds. Three runs.  bash limit.sh > limit.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
say "0 no stop"; dc exec -T phone python limit.py
for i in 1 2 3; do empty; say "run $i, a stop of 4 seconds"; (sleep 6; dc pause server > /dev/null 2>&1; sleep 4; dc unpause server > /dev/null 2>&1) & dc exec -T phone python limit.py; wait; sql -At -c "SELECT 'in the table: ' || count(*) || ' payments' FROM payments"; done
echo; echo "== end of limit.sh"
