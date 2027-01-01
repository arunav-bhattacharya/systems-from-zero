#!/usr/bin/env bash
# 1,000 sales with a limit of five tries, and a sum with a row lock.  bash limit.sh > limit.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
say "1 all sales take the same plant, and a sale stops after five tries"; demo SalesKt "one 3 5"
say "2 the sales take 200 plants, and a sale stops after five tries"; demo SalesKt "many 3 5"
say "3 a sum with SKIP LOCKED"; P -c "SELECT sum(n) FROM plants FOR UPDATE SKIP LOCKED"
echo "-- the rows are read first, and then added up, while another transaction holds the row of the rose"
source $L02/consoles.sh; consoles; first "BEGIN;"; first "UPDATE plants SET n = n - 3 WHERE id = 7;"
second "SELECT sum(n) FROM plants;"; second "SELECT sum(n) FROM (SELECT n FROM plants FOR UPDATE SKIP LOCKED) x;"; first "ROLLBACK;"; close_consoles
echo; echo "== end of limit.sh"
