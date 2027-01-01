#!/usr/bin/env bash
# How far behind, and the prices of the cures. After film.sh, on the same databases.  bash brief/runs/repl-03/extra.sh > brief/runs/repl-03/extra.log 2>&1
cd "$(dirname "$0")"
P() { c=$1; shift; docker exec -i sfz-repl03-$c psql -X -U sfz "$@"; }
say() { echo; echo "== $*"; }
bench() { docker exec -e PGPASSWORD=sfz sfz-repl03-help pgbench -U sfz -n "$@" sfz 2>/dev/null; }   # the clients run in another container, so they take no processor from main
M="docker exec sfz-repl03-main psql -X -U sfz"
docker exec -i sfz-repl03-help sh -c 'cat > /tmp/pay.sql' <<'S'
\set c random(1, 2000000)
BEGIN;
INSERT INTO payments (card, amount) VALUES (:c, 10);
UPDATE cards SET balance = balance + 10 WHERE id = :c;
COMMIT;
S
docker exec -i sfz-repl03-help sh -c 'cat > /tmp/read.sql' <<'S'
\set c random(1, 2000000)
SELECT balance FROM cards WHERE id = :c;
S
# on a copy, never ALTER SYSTEM RESET ALL: the same file holds primary_conninfo, the address of main. Then the copy gets nothing any more
for c in copy_a copy_b; do P $c -q -c "ALTER SYSTEM RESET recovery_min_apply_delay" -c "SELECT pg_reload_conf()" > /dev/null; done
say "1 a quiet time: 400 payments in 20 seconds"
python3 probe.py 20 0.05 copy_a,copy_b
say "2 a large change: 2,000,000 cards in one command, three runs"
for i in 1 2 3; do python3 probe.py 20 0.1 copy_a,copy_b $M -c "UPDATE cards SET balance = balance"; P main -q -c "VACUUM cards" -c CHECKPOINT; sleep 5; done
say "3 a report of 60 seconds on copy A, and a cleaning on main. max_standby_streaming_delay = 30s (normal)"
(P copy_a -c '\timing on' -c "SELECT count(*), sum(balance), pg_sleep(60) FROM cards" 2>&1 | sed 's/^/   report: /') & sleep 1
python3 probe.py 45 0.5 copy_a,copy_b $M -c "UPDATE cards SET balance = balance WHERE id <= 1000" -c "VACUUM cards"; wait
say "3b the same with a report of 6 seconds: it ends by itself"
(P copy_a -c '\timing on' -c "SELECT count(*), sum(balance), pg_sleep(6) FROM cards" 2>&1 | sed 's/^/   report: /') & sleep 1
python3 probe.py 12 0.5 copy_a,copy_b $M -c "UPDATE cards SET balance = balance WHERE id <= 1000" -c "VACUUM cards"; wait
say "3c the same with hot_standby_feedback = on: the copy tells main what it still needs"
P copy_a -q -c "ALTER SYSTEM SET hot_standby_feedback = on" -c "SELECT pg_reload_conf()" > /dev/null; sleep 2
(P copy_a -c '\timing on' -c "SELECT count(*), sum(balance), pg_sleep(20) FROM cards" 2>&1 | sed 's/^/   report: /') & sleep 2
python3 probe.py 15 0.5 copy_a $M -c "UPDATE cards SET balance = balance WHERE id <= 1000" -c "VACUUM (VERBOSE) cards"; 
P main -c "SELECT n_dead_tup AS old_versions_left FROM pg_stat_user_tables WHERE relname = 'cards'"; wait
P copy_a -q -c "ALTER SYSTEM RESET hot_standby_feedback" -c "SELECT pg_reload_conf()" > /dev/null
say "4 one minute on main, then the copy: a report of 80 seconds, and no limit (max_standby_streaming_delay = -1)"
P copy_a -q -c "ALTER SYSTEM SET max_standby_streaming_delay = -1" -c "SELECT pg_reload_conf()" > /dev/null; P main -q -c "UPDATE cards SET balance = 0 WHERE id = 7"; sleep 1
(P copy_a -c "SELECT count(*), pg_sleep(80) FROM cards" > /dev/null) & sleep 1
P main -q -c "UPDATE cards SET balance = balance WHERE id <= 1000" -c "VACUUM cards" -c "UPDATE cards SET balance = 50 WHERE id = 7"
for s in 1 61 90; do sleep $((s - ${o:-0})); o=$s; echo "second $s: main $(P main -Atc "SELECT balance FROM cards WHERE id = 7"), copy A $(P copy_a -Atc "SELECT balance FROM cards WHERE id = 7")"; done; wait
P copy_a -q -c "ALTER SYSTEM RESET max_standby_streaming_delay" -c "SELECT pg_reload_conf()" > /dev/null
say "5 payments in a second with 8 clients. Main has one processor. First alone, then with 16 readers on main, then with these readers on copy A"
pays() { bench -h main -f /tmp/pay.sql -c 8 -T 10 | grep -E 'tps|latency average'; }
P copy_a -q -c "SELECT count(*) FROM cards" > /dev/null
echo "alone"; pays
echo "readers on main"; (bench -h main -f /tmp/read.sql -c 16 -T 14 | grep tps | sed 's/^/   readers: /') & sleep 2; pays; wait
echo "readers on copy A"; (bench -h copy_a -f /tmp/read.sql -c 16 -T 14 | grep tps | sed 's/^/   readers: /') & sleep 2; pays; wait
say "6 when to say paid: one client, 5 seconds each, the middle of all payments"
one() { bench -h main -f /tmp/pay.sql -c 1 -R 50 -T 8 -l --log-prefix=/tmp/l > /dev/null; docker exec sfz-repl03-help bash -c "cat /tmp/l* | awk '{print \$3/1000 - \$7/1000}' | sort -n | awk '{a[NR]=\$1} END {printf \"%s: middle %.1f ms, 99 of 100 within %.1f ms, longest %.1f ms\n\", \"$1\", a[int(NR/2)], a[int(NR*.99)], a[NR]}'; rm /tmp/l*"; }
set_() { P main -q -c "ALTER SYSTEM SET synchronous_standby_names = '$1'" -c "ALTER SYSTEM SET synchronous_commit = '$2'" -c "SELECT pg_reload_conf()" > /dev/null; sleep 1; }
for i in 1 2 3; do
set_ "" on; one "main only"
set_ "copy_a" on; one "copy A has it in its log (on)"
set_ "copy_a" remote_apply; one "copy A shows it (remote_apply)"
set_ "2 (copy_a, copy_b)" remote_apply; one "both copies show it (remote_apply)"
done
say "6b remote_apply, and the report of 20 seconds on copy A"
set_ "copy_a" remote_apply
(P copy_a -c "SELECT count(*), pg_sleep(20) FROM cards" > /dev/null) & sleep 1
P main -q -c "SET synchronous_commit = local" -c "UPDATE cards SET balance = balance WHERE id <= 1000" -c "VACUUM cards"
P main -c '\timing on' -c "INSERT INTO payments (card, amount) VALUES (7, 50)"; wait
say "6c remote_apply, and copy A is gone: the payment waits until somebody stops it"
docker stop -t 1 sfz-repl03-copy_a > /dev/null; sleep 1
docker exec sfz-repl03-main timeout -s INT 10 psql -X -U sfz -c '\timing on' -c "INSERT INTO payments (card, amount) VALUES (7, 50)"
docker start sfz-repl03-copy_a > /dev/null; for i in $(seq 40); do docker exec sfz-repl03-copy_a pg_isready -q -U sfz && break; sleep .5; done; sleep 2
P main -q -c "ALTER SYSTEM RESET synchronous_standby_names" -c "ALTER SYSTEM RESET synchronous_commit" -c "SELECT pg_reload_conf()" > /dev/null
P main -c "SELECT application_name, state, sync_state FROM pg_stat_replication ORDER BY 1"
