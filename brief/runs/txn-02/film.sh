#!/usr/bin/env bash
# The work by hand of the film txn-02, with two or three consoles.  bash film.sh > film.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up; source $L02/consoles.sh; consoles
ten() { first "UPDATE plants SET n = 10, version = 1;" > /dev/null; echo "(the rose has 10 plants again, version 1)"; }
R="WHERE id = 7"
P -Atc "SELECT version()"; P -Atc "SHOW default_transaction_isolation"; P -Atc "SHOW deadlock_timeout"
say "1 two programs, one command at a time"; ten
first "SELECT n FROM plants $R;"; second "SELECT n FROM plants $R;"; first "UPDATE plants SET n = 7 $R;"; second "UPDATE plants SET n = 8 $R;"; first "SELECT n FROM plants $R;"
say "2 the same in two transactions: the lock comes too late"; ten
first "BEGIN;"; second "BEGIN;"; first "SELECT n FROM plants $R;"; second "SELECT n FROM plants $R;"; first "UPDATE plants SET n = 7 $R;"
second_waits "UPDATE plants SET n = 8 $R;"
echo "-- who waits for whom"; P -c "SELECT wait_event_type, wait_event, query FROM pg_stat_activity WHERE datname = 'greenleaf' AND wait_event_type = 'Lock'"
first "COMMIT;"; second_goes_on; second "COMMIT;"; first "SELECT n FROM plants $R;"
say "3 cure one: the database calculates"; ten
first "BEGIN;"; second "BEGIN;"; first "UPDATE plants SET n = n - 3 $R;"; second_waits "UPDATE plants SET n = n - 2 $R;"; first "COMMIT;"; second_goes_on; second "SELECT n FROM plants $R;"; second "COMMIT;"
say "4 what does the second console see while it waits? Read Committed: a query sees its snapshot, an UPDATE takes the newest row"; ten
first "BEGIN;"; first "UPDATE plants SET n = n - 3 $R;"; second "SELECT n FROM plants $R;"; second_waits "UPDATE plants SET n = n - 2 $R RETURNING n;"; first "COMMIT;"; second_goes_on
say "5 the first one takes its change back"; ten
first "BEGIN;"; first "UPDATE plants SET n = n - 3 $R;"; second_waits "UPDATE plants SET n = n - 2 $R RETURNING n;"; first "ROLLBACK;"; second_goes_on
say "6 not below zero: five are left, and a customer wants six"; first "UPDATE plants SET n = 5 $R;" > /dev/null; echo "(the rose has 5 plants)"
first "UPDATE plants SET n = n - 6 $R;"; first "UPDATE plants SET n = n - 6 $R AND n >= 6;"; first "UPDATE plants SET n = n - 2 $R AND n >= 2;"; first "SELECT n FROM plants $R;"
say "7 two customers want the last plants: 5 are left, and both want 3"; first "UPDATE plants SET n = 5 $R;" > /dev/null; echo "(the rose has 5 plants)"
first "BEGIN;"; first "UPDATE plants SET n = n - 3 $R AND n >= 3;"; second_waits "UPDATE plants SET n = n - 3 $R AND n >= 3;"; first "COMMIT;"; second_goes_on; second "SELECT n FROM plants $R;"
say "8 cure two: lock at the read. A plain read does not wait"; ten
first "BEGIN;"; first "SELECT n FROM plants $R FOR UPDATE;"; second "BEGIN;"; second_waits "SELECT n FROM plants $R FOR UPDATE;"
third "SELECT n FROM plants $R;"; third "UPDATE plants SET n = n - 1 WHERE id = 8;"
first "UPDATE plants SET n = 7 $R;"; first "COMMIT;"; second_goes_on; second "UPDATE plants SET n = 5 $R;"; second "COMMIT;"; first "SELECT n FROM plants $R;"
say "9 a lock at the read does not help if the other program does not ask for it"; ten
second "SELECT n FROM plants $R;"; first "BEGIN;"; first "SELECT n FROM plants $R FOR UPDATE;"; second_waits "UPDATE plants SET n = 8 $R;"; first "UPDATE plants SET n = 7 $R;"; first "COMMIT;"; second_goes_on; first "SELECT n FROM plants $R;"
say "10 cure three: a version"; ten
first "SELECT n, version FROM plants $R;"; second "SELECT n, version FROM plants $R;"
first "UPDATE plants SET n = 7, version = 2 $R AND version = 1;"; second "UPDATE plants SET n = 8, version = 2 $R AND version = 1;"
second "SELECT n, version FROM plants $R;"; second "UPDATE plants SET n = 5, version = 3 $R AND version = 2;"; first "SELECT n, version FROM plants $R;"
say "11 the version also holds when both save in the same moment"; ten
first "BEGIN;"; first "UPDATE plants SET n = 7, version = 2 $R AND version = 1;"; second_waits "UPDATE plants SET n = 8, version = 2 $R AND version = 1;"; first "COMMIT;"; second_goes_on
say "12 cure four: Repeatable Read refuses"; ten
first "BEGIN ISOLATION LEVEL REPEATABLE READ;"; first "SELECT n FROM plants $R;"; second "BEGIN ISOLATION LEVEL REPEATABLE READ;"; second "SELECT n FROM plants $R;"
first "UPDATE plants SET n = 7 $R;"; second_waits "UPDATE plants SET n = 8 $R;"; first "COMMIT;"; second_goes_on; second "\\echo :SQLSTATE"; second "ROLLBACK;"
echo "-- again, from BEGIN"; second "BEGIN ISOLATION LEVEL REPEATABLE READ;"; second "SELECT n FROM plants $R;"; second "UPDATE plants SET n = 5 $R;"; second "COMMIT;"; first "SELECT n FROM plants $R;"
say "13 two moves in the opposite direction: a deadlock"; ten; second "\\timing on" > /dev/null
first "SELECT id, name, n FROM plants ORDER BY id;"
first "BEGIN;"; first "UPDATE plants SET n = n - 4 WHERE id = 7;"; second "BEGIN;"; second "UPDATE plants SET n = n - 3 WHERE id = 8;"
first "\\timing on" > /dev/null; first_waits "UPDATE plants SET n = n + 4 WHERE id = 8;"; _send second "UPDATE plants SET n = n + 3 WHERE id = 7;"; echo "second> UPDATE plants SET n = n + 3 WHERE id = 7;"; first_goes_on; echo "second> (its answer)"; _answer second; first "\\echo :SQLSTATE"
first "ROLLBACK;"; second "COMMIT;"; first "\\timing off" > /dev/null; second "\\timing off" > /dev/null; first "SELECT id, name, n FROM plants ORDER BY id;"
echo "-- the first one again"; first "BEGIN;"; first "UPDATE plants SET n = n - 4 WHERE id = 7;"; first "UPDATE plants SET n = n + 4 WHERE id = 8;"; first "COMMIT;"; first "SELECT id, name, n FROM plants ORDER BY id;"
say "14 the same order: always the smaller id first"; ten
first "BEGIN;"; first "UPDATE plants SET n = n - 4 WHERE id = 7;"; second "BEGIN;"; second_waits "UPDATE plants SET n = n + 3 WHERE id = 7;"; first "UPDATE plants SET n = n + 4 WHERE id = 8;"; first "COMMIT;"; second_goes_on; second "UPDATE plants SET n = n - 3 WHERE id = 8;"; second "COMMIT;"; first "SELECT id, name, n FROM plants ORDER BY id;"
say "15 jobs by hand: with a plain SELECT, all three read job 1"
NEXT="SELECT id, what FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1"
for c in first second third; do $c "$NEXT;"; done
say "16 SKIP LOCKED: each one takes the next free one, and nobody waits"
for c in first second third; do $c "BEGIN;"; $c "$NEXT FOR UPDATE SKIP LOCKED;"; done
echo "-- the worker of the first console dies"; kill_first; first "BEGIN;"; first "$NEXT FOR UPDATE SKIP LOCKED;"; first "UPDATE jobs SET state = 'done' WHERE id = 1;"; first "COMMIT;"
second "UPDATE jobs SET state = 'done' WHERE id = 2;"; second "COMMIT;"; third "ROLLBACK;"; first "SELECT id, state FROM jobs ORDER BY id;"
say "17 a long job: taken until a time (here 2 seconds), in a short transaction"
P -qc "UPDATE jobs SET state = 'open'"
take() { echo "UPDATE jobs SET worker = '$1', taken_until = now() + interval '2 seconds' WHERE id = (SELECT id FROM jobs WHERE state = 'open' AND (taken_until IS NULL OR taken_until < now()) ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING id, worker;"; }
first "$(take A)"; second "$(take B)"; echo "(2 seconds go by, and both are still at work)"; sleep 2.1; third "$(take C)"
first "UPDATE jobs SET state = 'done' WHERE id = 1 AND worker = 'A';"; third "UPDATE jobs SET state = 'done' WHERE id = 1 AND worker = 'C';"
echo "-- both A and C send bill 1, with its key"; first "CREATE TABLE mails (key text PRIMARY KEY);" > /dev/null
first "INSERT INTO mails VALUES ('bill 1') ON CONFLICT DO NOTHING;"; third "INSERT INTO mails VALUES ('bill 1') ON CONFLICT DO NOTHING;"
say "18 a worker that holds its transaction for a long job stops the clean-up of old rows"
P -qc "UPDATE jobs SET state = 'open', taken_until = NULL"
first "BEGIN;"; first "$NEXT FOR UPDATE SKIP LOCKED;"
P -qc "CREATE TABLE other AS SELECT i FROM generate_series(1, 10000) i"; P -qc "UPDATE other SET i = i"
P -c "VACUUM (VERBOSE) other" 2>&1 | grep -E "^tuples"; first "COMMIT;"; P -c "VACUUM (VERBOSE) other" 2>&1 | grep -E "^tuples"
say "19 a worker that dies after the mail and before COMMIT: the job runs again"
first "BEGIN;"; first "$NEXT FOR UPDATE SKIP LOCKED;"; echo "(the first worker sends bill 1)"; kill_first; second "$NEXT FOR UPDATE SKIP LOCKED;"; echo "(the second worker sends bill 1 again)"
close_consoles
echo; echo "== end of film.sh"
