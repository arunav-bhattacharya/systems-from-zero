#!/usr/bin/env bash
# The work by hand of the film txn-01, with two consoles.  bash film.sh > film.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up; source $L01/consoles.sh; consoles
both() { first "UPDATE ivy SET balance = 50;" > /dev/null; echo "(both accounts of Ivy have 50 dollars again)"; }
M="WHERE name = 'main'"; S="WHERE name = 'savings'"
move() { second "BEGIN;"; second "UPDATE ivy SET balance = balance - 20 WHERE name = '$1';"; second "UPDATE ivy SET balance = balance + 20 WHERE name = '$2';"; second "COMMIT;"; }
P -Atc "SELECT version()"; P -Atc "SHOW default_transaction_isolation"; P -Atc "SHOW synchronous_commit"
say "1 two reads, and a transfer from savings to main between them"
first "SELECT balance FROM ivy $M;"; move savings main; first "SELECT balance FROM ivy $S;"; echo "50 + 30 = 80"; first "SELECT sum(balance) FROM ivy;"
say "2 the other direction: from main to savings"; both
first "SELECT balance FROM ivy $M;"; move main savings; first "SELECT balance FROM ivy $S;"; echo "50 + 70 = 120"; first "SELECT sum(balance) FROM ivy;"
say "3 a transfer with no transaction, and the program is killed between the two changes"; both
first "UPDATE ivy SET balance = balance - 20 $S;"; kill_first; first "SELECT * FROM ivy ORDER BY name;"; first "SELECT sum(balance) FROM ivy;"
say "4 the same with BEGIN"; both
first "BEGIN;"; first "UPDATE ivy SET balance = balance - 20 $S;"; first "SELECT * FROM ivy ORDER BY name;"; kill_first; first "SELECT * FROM ivy ORDER BY name;"; first "SELECT sum(balance) FROM ivy;"
say "5 the computer of the database dies in the middle of a transaction, and after a COMMIT"
first "BEGIN;"; first "UPDATE ivy SET balance = balance - 20 $S;"; first "SELECT pg_switch_wal();" ; P -qAtc "CHECKPOINT"; echo "(the change is on the disk now too, with no COMMIT)"
docker kill $N > /dev/null; docker start $N > /dev/null; ready; docker logs $N 2>&1 | grep -E "interrupted|redo (starts|done)|not properly" | sed 's/^[0-9: .-]*UTC //' | tail -4
P -c "SELECT * FROM ivy ORDER BY name"
consoles; move savings main; docker kill $N > /dev/null; docker start $N > /dev/null; ready; echo "(killed after COMMIT)"; P -c "SELECT * FROM ivy ORDER BY name"; consoles
say "6 what the others see before COMMIT"; both
second "BEGIN;"; second "UPDATE ivy SET balance = balance - 20 $S;"; first "SELECT * FROM ivy ORDER BY name;"
first "BEGIN ISOLATION LEVEL READ UNCOMMITTED;"; first "SELECT * FROM ivy ORDER BY name;"; first "COMMIT;"
second "UPDATE ivy SET balance = balance + 20 $M;"; first "SELECT * FROM ivy ORDER BY name;"; second "COMMIT;"; first "SELECT * FROM ivy ORDER BY name;"
say "7 BEGIN around both reads is not enough"; both
first "BEGIN;"; first "SHOW transaction_isolation;"; first "SELECT balance FROM ivy $M;"; move savings main; first "SELECT balance FROM ivy $S;"; first "COMMIT;"; echo "50 + 30 = 80"
say "8 Repeatable Read"; both
first "BEGIN ISOLATION LEVEL REPEATABLE READ;"; first "SELECT balance FROM ivy $M;"; move savings main; first "SELECT balance FROM ivy $S;"; first "COMMIT;"; echo "50 + 50 = 100"; first "SELECT * FROM ivy ORDER BY name;"
say "9 the snapshot comes with the first query, and not with BEGIN"; both
first "BEGIN ISOLATION LEVEL REPEATABLE READ;"; move savings main; first "SELECT * FROM ivy ORDER BY name;"; move savings main; first "SELECT * FROM ivy ORDER BY name;"; first "COMMIT;"
say "10 the rules of a table"; both
first "UPDATE ivy SET balance = balance - 60 $S;"; first "BEGIN;"; first "UPDATE ivy SET balance = balance - 20 $S;"; first "UPDATE ivy SET balance = balance + 30 $M;"; first "COMMIT;"; first "SELECT sum(balance) FROM ivy;"
say "11 an error in a transaction"; both
first "BEGIN;"; first "UPDATE ivy SET balance = balance + 60 $M;"; first "UPDATE ivy SET balance = balance - 60 $S;"; first "SELECT * FROM ivy;"; first "COMMIT;"; first "SELECT * FROM ivy ORDER BY name;"
lost() { both; first "BEGIN ISOLATION LEVEL $1;"; first "SELECT balance FROM ivy $M;"; second "BEGIN ISOLATION LEVEL $1;"; second "SELECT balance FROM ivy $M;"
  first "UPDATE ivy SET balance = 70 $M;"; first "COMMIT;"; second "UPDATE ivy SET balance = 40 $M;"; second "\\echo :SQLSTATE"; second "COMMIT;"; first "SELECT balance FROM ivy $M;"; }
say "12 a lost change: one program adds 20, the other one takes 10 away. Right is 60"; for l in "READ COMMITTED" "REPEATABLE READ" "SERIALIZABLE"; do echo "-- $l"; lost "$l"; done
rule() { both; for c in first second; do $c "BEGIN ISOLATION LEVEL $1;"; $c "SELECT sum(balance) FROM ivy;"; done
  first "UPDATE ivy SET balance = balance - 40 $M;"; second "UPDATE ivy SET balance = balance - 40 $S;"; first "COMMIT;"; second "COMMIT;"; second "\\echo :SQLSTATE"; first "SELECT sum(balance) FROM ivy;"; }
say "13 two payments of 40, and a rule: 50 must stay in both accounts together"; for l in "READ COMMITTED" "REPEATABLE READ" "SERIALIZABLE"; do echo "-- $l"; rule "$l"; done
echo "-- the second one again, from BEGIN"; second "BEGIN ISOLATION LEVEL SERIALIZABLE;"; second "SELECT sum(balance) FROM ivy;"; echo "60 - 40 = 20: no"; second "ROLLBACK;"
say "14 new rows"; for l in "READ COMMITTED" "REPEATABLE READ"; do both; echo "-- $l"; first "BEGIN ISOLATION LEVEL $l;"; first "SELECT count(*) FROM ivy;"; second "INSERT INTO ivy VALUES ('travel', 0);"; first "SELECT count(*) FROM ivy;"; first "COMMIT;"; second "DELETE FROM ivy WHERE name = 'travel';"; done
say "15 the price: old versions of rows stay while a transaction at Repeatable Read is open"
first "BEGIN ISOLATION LEVEL REPEATABLE READ;"; first "SELECT count(*) FROM accounts;"
for i in 1 2 3 4 5; do P -qc "UPDATE accounts SET balance = balance"; done; P -c "VACUUM (VERBOSE) accounts" 2>&1 | grep -E "^tuples|dead"; P -Atc "SELECT pg_size_pretty(pg_table_size('accounts'))"
first "COMMIT;"; P -c "VACUUM (VERBOSE) accounts" 2>&1 | grep -E "^tuples|dead"
say "16 the same report as one single query"; P -c '\timing on' -c "SELECT sum(balance) FROM accounts"
echo; echo "== end of film.sh"
