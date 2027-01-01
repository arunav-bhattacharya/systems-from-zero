#!/usr/bin/env bash
# Find the payments of the past that were made two times, and give the money back.  bash repair.sh > repair.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
say "1 nine payments of one day, from before the key"
sql -q <<'SQL'
INSERT INTO accounts VALUES ('grace', 100), ('tom', 100), ('ivy', 100);
UPDATE accounts SET balance = 120 WHERE name = 'frank';   -- 200, and two times 40 is gone
INSERT INTO payments (account, paid_to, amount, state, at) VALUES
 ('grace', 'taxi 12', 40, 'paid', '2026-11-09 08:10:05'), ('tom', 'kiosk 7', 4, 'paid', '2026-11-09 08:31:40'), ('tom', 'kiosk 7', 4, 'paid', '2026-11-09 08:32:25'),
 ('ivy', 'taxi 30', 25, 'paid', '2026-11-09 12:15:00'), ('frank', 'taxi 88', 40, 'paid', '2026-11-09 14:02:11'), ('frank', 'taxi 88', 40, 'paid', '2026-11-09 14:02:31'),
 ('grace', 'taxi 30', 40, 'paid', '2026-11-09 18:40:12'), ('ivy', 'taxi 30', 25, 'refused', '2026-11-09 19:01:10'), ('ivy', 'taxi 30', 25, 'paid', '2026-11-09 19:01:30');
SQL
sql -c "SELECT id, account, paid_to, amount, state, at::time(0) FROM payments ORDER BY id"
say "2 the same account, the same receiver, the same amount, and not more than five minutes between them"
sql <<'SQL'
SELECT a.id AS first, b.id AS later, a.account, a.paid_to,
       a.amount, b.at - a.at AS between
FROM payments a JOIN payments b
  ON  b.account = a.account AND b.paid_to = a.paid_to
  AND b.amount = a.amount   AND b.id > a.id
  AND b.at - a.at < interval '5 minutes'
WHERE a.state = 'paid' AND b.state = 'paid'
ORDER BY a.id;
SQL
say "3 Frank says yes, Tom had two coffees. Give 40 back to Frank, with a key that comes from the payment. Run it two times"
back() { sql <<'SQL'
BEGIN;
WITH back AS (
  INSERT INTO payments (key, account, paid_to, amount, state)
  VALUES ('back-8006', 'taxi 88', 'frank', 40, 'paid')
  ON CONFLICT (key) DO NOTHING
  RETURNING paid_to, amount)
UPDATE accounts SET balance = balance + back.amount
FROM back WHERE name = back.paid_to;
COMMIT;
SELECT balance FROM accounts WHERE name = 'frank';
SQL
}
sql -At -c "SELECT 'balance of Frank before: ' || balance FROM accounts WHERE name = 'frank'"; back; back
echo; echo "== end of repair.sh"
