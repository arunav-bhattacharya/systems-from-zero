#!/usr/bin/env bash
# 1,000 sales with 20 programs, with no cure and with each cure; a counter; and the list of jobs.  bash load.sh > load.log 2>&1
cd "$(dirname "$0")"; source lib.sh; [ -n "$KEEP" ] || up
say "1 all sales take the same plant"; demo SalesKt "one 3"
say "2 the sales take 200 plants"; demo SalesKt "many 3"
say "3 a counter: the program calculates, or the database calculates"; demo SalesKt "views 3"
say "4 six jobs of one second, three workers"; demo JobsKt 3
echo; echo "== end of load.sh"
