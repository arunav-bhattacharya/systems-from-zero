#!/usr/bin/env bash
# The points of the fresh reader, and the search of step 23. On a fresh set of databases.  bash brief/runs/repl-03/checks.sh > brief/runs/repl-03/checks.log 2>&1
cd "$(dirname "$0")"; bash down.sh > /dev/null 2>&1; bash up.sh
P() { c=$1; shift; docker exec -i sfz-repl03-$c psql -X -U sfz "$@"; }
say() { echo; echo "== $*"; }
delay() { P $1 -q -c "ALTER SYSTEM SET recovery_min_apply_delay = '$2'" -c "SELECT pg_reload_conf()" > /dev/null; sleep 1; }
now_() { P main -Atc "SELECT extract(epoch FROM clock_timestamp())"; }
T='(id bigint PRIMARY KEY, card bigint, amount int, at timestamptz DEFAULT clock_timestamp())'; R='(id bigint PRIMARY KEY, payment bigint, amount int, at timestamptz DEFAULT clock_timestamp())'
P main -q -c "CREATE TABLE payments $T" -c "CREATE TABLE refunds $R" -c "CREATE TABLE cards (id bigint PRIMARY KEY, balance int)" -c "INSERT INTO cards VALUES (7, 0)"
P help -q -c "CREATE TABLE refunds $R"; sleep 1
say "1 two copies of one log, A is 3 s behind: payments from A, refunds from B"
delay copy_a 3s
P main -q -c "INSERT INTO payments VALUES (51, 58, 20)"; TOKEN=$(P main -Atc "SELECT pg_current_wal_insert_lsn()"); sleep 3.5
P main -q -c "INSERT INTO payments VALUES (52, 59, 20)" -c "INSERT INTO refunds VALUES (1, 52, 20)"; sleep .3
for c in copy_a copy_b; do echo "$c at the token $TOKEN or later: $(P $c -Atc "SELECT pg_last_wal_replay_lsn() >= '$TOKEN'")"; done
echo "copy_a, payment 52: $(P copy_a -Atc "SELECT count(*) FROM payments WHERE id = 52")   copy_b, refund for 52: $(P copy_b -Atc "SELECT count(*) FROM refunds WHERE payment = 52")"; delay copy_a 0; sleep 1
say "2 two queries on one copy, first the payments, 2 s later the refunds"
for level in "READ COMMITTED" "REPEATABLE READ"; do
  n=$((${n:-60} + 1))
  (sleep 1; P main -q -c "INSERT INTO payments VALUES ($n, 58, 20)" -c "INSERT INTO refunds VALUES ($n, $n, 20)") &
  P copy_b -Atq -F ' ' -c "BEGIN ISOLATION LEVEL $level; SELECT '$level: payments', count(*) FROM payments WHERE id = $n; SELECT pg_sleep(2); SELECT '$level: refunds', count(*) FROM refunds WHERE payment = $n; COMMIT" | grep -v '^$'; wait
done
echo "one query: $(P copy_b -Atc "SELECT (SELECT count(*) FROM payments WHERE id = $n) || ' payment, ' || (SELECT count(*) FROM refunds WHERE payment = $n) || ' refund'")"
say "3 main answers: the position before and after the rows are read. Somebody pays in between"
B=$(P main -Atc "SELECT pg_current_wal_insert_lsn()"); P main -q -c "UPDATE cards SET balance = 50 WHERE id = 7"; echo "read on main: $(P main -Atc "SELECT balance FROM cards WHERE id = 7")"; A=$(P main -Atc "SELECT pg_current_wal_insert_lsn()")
echo "before $B, after $A"; P main -c "SELECT '$B'::pg_lsn < '$A'::pg_lsn AS before_is_too_low"
say "4 two main databases: how many seconds after the payment is the look?"
delay copy_a 3s; t=$(now_); P main -q -c "INSERT INTO payments VALUES (71, 58, 20)"; sleep 1; P help -q -c "INSERT INTO refunds VALUES (1, 71, 20)"; sleep .2
look() { echo "$(P main -Atc "SELECT round((extract(epoch FROM clock_timestamp()) - $t)::numeric, 1)") s: payment $(P copy_a -Atc "SELECT count(*) FROM payments WHERE id = 71"), refund $(P help_copy -Atc "SELECT count(*) FROM refunds WHERE payment = 71")"; }
look; sleep 3; look; delay copy_a 0
say "11 who else paid two times? the payments of that evening"
P main <<'SQL'
CREATE SCHEMA evening; SET search_path = evening;
CREATE TABLE payments (id bigint PRIMARY KEY, card bigint NOT NULL, amount int NOT NULL, at timestamptz NOT NULL);
INSERT INTO payments VALUES
  (8998, 91, 30, '2026-12-14 17:05:02+00'), (8999, 91, 10, '2026-12-14 17:05:05+00'), (9000, 95, 25, '2026-12-14 17:05:08+00'),
  (9001, 7, 50, '2026-12-14 17:05:10+00'), (9002, 7, 50, '2026-12-14 17:05:50+00'), (9003, 88, 20, '2026-12-14 17:05:55+00'), (9004, 88, 20, '2026-12-14 17:06:45+00');
SELECT a.card, a.amount, a.id AS one, b.id AS two, b.at - a.at AS apart
FROM payments a
JOIN payments b ON b.card = a.card AND b.amount = a.amount
  AND b.at > a.at AND b.at <= a.at + interval '2 minutes'
WHERE a.at BETWEEN '2026-12-14 17:05:00+00' AND '2026-12-14 17:06:00+00'
ORDER BY a.at;
CREATE TABLE refunds (payment bigint PRIMARY KEY REFERENCES payments, amount int NOT NULL);
INSERT INTO refunds VALUES (9002, 50); SELECT * FROM refunds; SELECT id, card, amount FROM payments WHERE card = 7 ORDER BY id;
SQL
say "12 ALTER SYSTEM RESET ALL on a copy"
addr() { P copy_b -Atc "SELECT CASE WHEN current_setting('primary_conninfo') = '' THEN 'primary_conninfo is empty' ELSE 'primary_conninfo is set' END"; }
addr; P copy_b -q -c "ALTER SYSTEM RESET ALL" -c "SELECT pg_reload_conf()" > /dev/null; sleep 2; addr
P main -q -c "INSERT INTO payments VALUES (99, 7, 1)"; sleep 3; echo "payment 99 on copy B after 3 s: $(P copy_b -Atc "SELECT count(*) FROM payments WHERE id = 99")"
P main -c "SELECT application_name, state FROM pg_stat_replication ORDER BY 1"
bash down.sh > /dev/null
