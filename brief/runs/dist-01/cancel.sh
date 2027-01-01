#!/usr/bin/env bash
# Pay cash, too little money, one bill on two phones, and two errors with the number 28.  bash cancel.sh > cancel.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
send() { curl -sS -m ${3:-2} -d "{\"key\":\"$2\",${4:-}\"account\":\"frank\",\"to\":\"taxi 88\",\"amount\":40}" localhost:18080/$1 2>&1; }      # path, key, limit, more fields
say "1 cancel comes first, and the request of the phone comes late"
empty; mark; net slow-request; send pay 7f3a; net good; send cancel 7f3a; table; sleep 6; table; slog
say "2 the request comes first, and its answer gets lost. Then cancel"
empty; mark; net lose-answer; send pay 7f3a; net good; send cancel 7f3a; table; slog
say "3 cancel comes while the payment is at work (1 s)"
empty; mark; send pay 7f3a 4 '"work":1,' & sleep .3; send cancel 7f3a 4; wait; table; slog
say "4 cancel gets no answer: not safe yet. The same cancel again"
empty; mark; net lose-answer; send cancel 7f3a; net good; send cancel 7f3a; table; slog
say "5 a payment with another bank is open. The bank was paid, and then cancel"
empty; mark; net2 lose-answer; send card 7f3a 3; net2 good; send cancel 7f3a 3; slog; slog bank
say "6 a payment with another bank is open. The request to the bank is late, and cancel comes first"
mark; net2 slow-request; send card 8c21 3; net2 good; send cancel 8c21 3; sleep 6; slog; slog bank
say "7 cancel comes before the server has seen the payment with another bank"
mark; send cancel 91d0 3; send card 91d0 3; slog; slog bank
say "8 too little money, with the SQL of the page: UPDATE 0"
empty; sql -q -c "UPDATE accounts SET balance = 10 WHERE name = 'frank'"
sql -c "BEGIN" -c "INSERT INTO payments (key, account, paid_to, amount, state) VALUES ('7f3a', 'frank', 'taxi 88', 40, 'paid') ON CONFLICT (key) DO NOTHING RETURNING id" \
  -c "UPDATE accounts SET balance = balance - 40 WHERE name = 'frank' AND balance >= 40" -c "UPDATE payments SET state = 'refused' WHERE key = '7f3a'" -c "COMMIT" -c "SELECT id, key, state FROM payments"
say "9 one bill on two phones: two keys. Then a refused bill, and it can be paid later"
empty; mark; sql -c "\d payments" | grep one_payment; send pay 7f3a 2 '"bill":"2026-118",'; send pay b61c 2 '"bill":"2026-118",'; table
sql -q -c "UPDATE accounts SET balance = 10 WHERE name = 'frank'"; send pay c05e 2 '"bill":"2026-119",'; sql -q -c "UPDATE accounts SET balance = 200 WHERE name = 'frank'"; send pay d172 2 '"bill":"2026-119",'; table; slog
say "10 the same bill from 20 phones at the same moment"
empty; for i in $(seq 10 29); do send pay k$i 4 '"bill":"2026-120",' & done | sort | uniq -c; wait; table
say "11 the rule ON CONFLICT (key) alone does not catch the bill"
sql -c "INSERT INTO payments (key, bill, account, paid_to, amount, state) VALUES ('zz', '2026-120', 'frank', 'taxi 88', 40, 'paid') ON CONFLICT (key) DO NOTHING" 2>&1
say "12 two errors of curl with the number 28: no computer at this address, and a request with no answer"
curl -sS -m 2 -d x http://192.0.2.1/pay 2>&1; echo "error number $?"; empty; net lose-request; send pay 7f3a; net good
echo; echo "== end of cancel.sh"
