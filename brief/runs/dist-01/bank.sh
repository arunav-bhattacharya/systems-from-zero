#!/usr/bin/env bash
# The server asks another bank, and gets no answer. The job finds the open payments.  bash bank.sh > bank.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
card() { curl -sS -m 3 -d "{\"key\":\"$1\",\"account\":\"frank\",\"to\":\"taxi 88\",\"amount\":40}" localhost:18080/card; }
orders() { sql -d bank -c "SELECT key, amount, state FROM orders ORDER BY at"; }
mine() { sql -c "SELECT id, key, amount, state FROM payments ORDER BY id"; }
say "1 the answer of the bank gets lost: the payment is open"
mark; net2 lose-answer; card 7f3a; slog; slog bank; mine; orders
say "2 the job runs while the network is still bad, and then again when it is good"
dc exec -T server python job.py 0 600; net2 good; dc exec -T server python job.py 0 600; mine; orders; dc exec -T server python job.py 0 600
say "3 the request to the bank gets lost: the bank does not know the payment. The job sends it again"
mark; net2 lose-request; card 8c21; net2 good; orders; dc exec -T server python job.py 0 600; slog bank; mine
say "4 too old: the job cancels the key, and then the first request comes late"
mark; net2 slow-request; card 91d0; net2 good; dc exec -T server python job.py 0 0; sleep 6; slog bank; mine; orders
say "5 the job cancels, but the bank was paid already: the bank wins"
mark; net2 lose-answer; card a4f7; net2 good; dc exec -T server python job.py 0 0; slog bank; mine
say "6 two jobs at the same time, and a person: 20 open payments"
net2 lose-answer; for i in $(seq 10 29); do card "k$i" > /dev/null & done; wait; net2 good
(dc exec -T server python job.py 0 600 > /dev/null) & (dc exec -T server python job.py 0 600 > /dev/null) & wait
sql -d bank -At -c "SELECT 'at the bank: ' || count(*) || ' payments with a key k..' FROM orders WHERE key LIKE 'k%' AND state = 'paid'"; sql -At -c "SELECT 'here: ' || state || ' ' || count(*) FROM payments WHERE key LIKE 'k%' GROUP BY state"
echo; echo "== end of bank.sh"
