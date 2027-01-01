#!/usr/bin/env bash
# The real night, second by second (30 and 40 seconds are real here), and the same one with an error at the end.  bash night.sh > night.log 2>&1
cd "$(dirname "$0")"; source lib.sh
dc up -d --wait > /dev/null 2>&1; docker --version; dc exec -T redis redis-server --version; sql -c "SELECT version()"
say "1 the program of the night: a lock with a limit of 30 seconds, a job of 40"
night 1; watch 75; for s in one two three; do on $s; done; show
say "Paula, customer 1500: her invoices, and her letters at the print company"
sql -c "SELECT id, customer, month, amount, state FROM invoices WHERE customer = 1500"; sql -d print -c "SELECT id, customer, amount, sent_by FROM letters WHERE customer = 1500"
say "2 the same, and the print company refuses the last letters of server one"
night 1; watch 85; on one error; on two; on three; show
echo "== end of night.sh"
