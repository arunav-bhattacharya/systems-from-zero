#!/usr/bin/env bash
# One single query for the sum, and a change that lets the database calculate, both at Read Committed while others work.  bash extra.sh > extra.log 2>&1
cd "$(dirname "$0")"; source lib.sh; [ -n "$KEEP" ] || up
# a transfer of 1 dollar, in one direction or back
T='\set c random(1, 1000)
\set a 1 - 2 * random(0, 1)
BEGIN;
UPDATE accounts SET balance = balance + :a WHERE customer = :c AND name = '"'main'"';
UPDATE accounts SET balance = balance - :a WHERE customer = :c AND name = '"'savings'"';
COMMIT;'
docker exec -i $N sh -c 'cat > /tmp/t.sql' <<< "$T"; docker exec -i $N sh -c 'cat > /tmp/s.sql' <<< 'SELECT 1 / (CASE WHEN sum(balance) = 100000 THEN 1 ELSE 0 END) FROM accounts;'
docker exec -i $N sh -c 'cat > /tmp/p.sql' <<< "UPDATE ivy SET balance = balance + 20 WHERE name = 'main'; UPDATE ivy SET balance = balance - 10 WHERE name = 'main';"
say "1 one query for the sum, while 4 programs move money. A wrong sum gives an error (division by zero)"
docker exec $N pgbench -n -U sfz -d fernpay -c 4 -T 8 -f /tmp/t.sql > /tmp/$N.1 2>&1 &
sleep 2; docker exec $N pgbench -n -U sfz -d fernpay -t 2000 -f /tmp/s.sql 2>&1 | grep -E "actually|failed|ERROR|error"; wait; grep -E "actually|failed|ERROR" /tmp/$N.1; rm -f /tmp/$N.1
say "2 let the database calculate: 8 programs, each 250 times plus 20 and minus 10 on the main account of Ivy"
P -qAtc "UPDATE ivy SET balance = 50"; docker exec $N pgbench -n -U sfz -d fernpay -c 8 -t 250 -f /tmp/p.sql 2>&1 | grep -E "actually|failed"; echo "50 + 2000 x 10 = 20050"; P -Atc "SELECT balance FROM ivy WHERE name = 'main'"
echo; echo "== end of extra.sh"
