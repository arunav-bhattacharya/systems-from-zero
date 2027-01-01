#!/usr/bin/env bash
# The same night with each repair in turn. 30 and 40 seconds are real.  bash repairs.sh > repairs.log 2>&1
cd "$(dirname "$0")"; source lib.sh
dc up -d --wait > /dev/null 2>&1
say "1 no limit, and server one dies after 22 seconds"
night 5; on one nolimit; on two nolimit; on three nolimit; watch 150; at 22; sig one KILL; show
say "2 a limit, and server one dies after 22 seconds"
night 1; on one; on two; on three; watch 85; at 22; sig one KILL; show
say "3 the mark: server one deletes only its own lock"
night 1; on one mark; on two mark; on three mark; watch 75; show
say "4 the mark and the helper"
night 1; on one mark helper; on two mark helper; on three mark helper; watch 45; show
say "5 the mark and the helper, and server one stops for 60 seconds, from 02:00:22"
night 1; on one mark helper; on two mark helper; on three mark helper; watch 95; at 22.5; sig one STOP; at 82.5; sig one CONT; show
say "6 the same stop, with a number"
night 1; red SET number:invoices 32 > /dev/null; on one mark helper number; on two mark helper number; on three mark helper number; watch 85; at 22.5; sig one STOP; at 82.5; sig one CONT; show
sql -c "SELECT * FROM jobs"
say "7 server one dies after 22 seconds, with a number: the next one goes on"
night 1; red SET number:invoices 32 > /dev/null; on one mark helper number; on two mark helper number; on three mark helper number; watch 75; at 22.5; sig one KILL; show
say "8 Redis gives no answer from 02:00:12 to 02:00:52"
night 1; on one mark helper; watch 11; at 12; dc pause redis > /dev/null 2>&1; echo "02:00:12 test: Redis is stopped" > $T/test; at 52; dc unpause redis > /dev/null 2>&1; echo "02:00:52 test: Redis goes on" >> $T/test; show
echo "== end of repairs.sh"
