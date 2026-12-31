#!/bin/bash
# extra.sh: facts for the page "Two-phase commit" that the film does not show. Needs Docker and the image postgres:18. The log is extra.log
#   the lines that PREPARE and COMMIT PREPARED leave in the log of the database, the locks of a prepared change, an error in an open transaction, a statement with no BEGIN
set -u; cd "$(dirname "$0")"; N=sfz-txn-07-x; trap 'docker rm -f -v $N >/dev/null 2>&1' EXIT; docker rm -f -v $N >/dev/null 2>&1
docker run -d --name $N -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz postgres:18 -c max_prepared_transactions=10 >/dev/null || exit 1
for i in $(seq 60); do docker exec $N pg_isready -h 127.0.0.1 -U sfz >/dev/null 2>&1 && break; sleep 0.5; done
q() { docker exec -i $N psql -U sfz -d "${DB:-wallets}" "$@" 2>&1; }
lsn() { q -Atc "SELECT pg_current_wal_insert_lsn()"; }
dump() { docker exec -u postgres $N sh -c "pg_waldump -p \$PGDATA/pg_wal -s $1 -e $2" 2>&1 | grep -v -E 'FPI_FOR_HINT|RUNNING_XACTS' | sed -E 's/, blkref.*//; s/ prev [0-9A-F\/]+,//'; }
DB=sfz q -q -c "CREATE DATABASE wallets" >/dev/null
q -q -c "CREATE TABLE wallets (id text PRIMARY KEY, balance_minor bigint NOT NULL CHECK (balance_minor >= 0)); INSERT INTO wallets VALUES ('w-17', 10000), ('w-18', 5000)" -c "CHECKPOINT" >/dev/null
q -q -c "UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17'" >/dev/null
{
echo "== block size, and the settings of the log"; q -c "SELECT name, setting, unit FROM pg_settings WHERE name IN ('block_size', 'synchronous_commit', 'fsync', 'lock_timeout', 'max_prepared_transactions') ORDER BY name"
echo "== the lines of a PREPARE and of a COMMIT PREPARED in the log of the database (pg_waldump)"
a=$(lsn); q -q -c "BEGIN; UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17'; PREPARE TRANSACTION 'txf-1@wallets'" >/dev/null; b=$(lsn); dump $a $b
echo "== the locks of the prepared change"
q -c "SELECT locktype, relation::regclass AS relation, mode, granted, pid FROM pg_locks WHERE pid IS NULL ORDER BY locktype, mode"
echo "== a normal read does not wait"; q -c "SELECT * FROM wallets ORDER BY id"
echo "== who blocks the next payment?"
q -c "SET lock_timeout = '3s'; UPDATE wallets SET balance_minor = balance_minor - 500 WHERE id = 'w-17'" > coffee.tmp & sleep 1.2
q -c "SELECT pid, pg_blocking_pids(pid) AS blocked_by, wait_event FROM pg_stat_activity WHERE wait_event_type = 'Lock'"; wait %1; cat coffee.tmp; rm coffee.tmp
c=$(lsn); q -q -c "COMMIT PREPARED 'txf-1@wallets'"; d=$(lsn); echo "== COMMIT PREPARED in the log"; dump $c $d; q -c "SELECT * FROM wallets ORDER BY id"
echo "== an error in an open transaction"; printf "BEGIN;\nUPDATE wallets SET balance_minor = balance_minor - 1000 WHERE id = 'w-17';\nUPDATE wallets SET balance_minor = balance_minor - 9000 WHERE id = 'w-17';\nSELECT * FROM wallets;\nCOMMIT;\nSELECT * FROM wallets ORDER BY id;\n" | q -a
echo "== a statement with no BEGIN is a transaction of its own"; q -c "UPDATE wallets SET balance_minor = balance_minor - 1000 WHERE id = 'w-17'" -c "ROLLBACK" -c "SELECT * FROM wallets ORDER BY id"
} > extra.log 2>&1; cat extra.log
