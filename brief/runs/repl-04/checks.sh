#!/usr/bin/env bash
# Three edges of the stored log.  bash brief/runs/repl-04/checks.sh > brief/runs/repl-04/checks.log 2>&1
cd "$(dirname "$0")"; source lib.sh; down; net; main; L() { U store bash -c 'ls /store/log | grep -E "^.{24}$|history" | tr "\n" " "'; echo; }
P main -q -c "CREATE TABLE bank_accounts AS SELECT g AS shop_id FROM generate_series(1, 40000) g"
P main -q -c "ALTER SYSTEM SET archive_mode = on" -c "ALTER SYSTEM SET archive_command = 'test ! -f /store/log/%f && cp %p /store/log/%f'"    # in a file of the database, as in real life: so the backup has these lines too
U store pg_basebackup -h main -U sfz -D /store/backup -c fast
P main -q -c "INSERT INTO bank_accounts VALUES (0)"; sleep 1; T=$(P main -At -c "SELECT now()"); sleep 1; P main -c "DELETE FROM bank_accounts;"; P main -q -c "SELECT pg_switch_wal()" > /dev/null; sleep 2
restore() { docker rm -fv $N-restore > /dev/null 2>&1; docker volume rm $N-restore > /dev/null 2>&1; empty restore
  U restore bash -c "cp -a /store/backup/. \$PGDATA/; touch \$PGDATA/recovery.signal; cat >> \$PGDATA/postgresql.auto.conf" <<< "restore_command = 'cp /store/log/%f %p'
recovery_target_time = '$1'
$2"; go restore; sleep 4; }
say "1 the chosen time is later than the last COMMIT in the store"
restore "$(P main -At -c "SELECT now() + interval '1 minute'")"; docker logs $N-restore 2>&1 | grep -E "last completed|FATAL: *recovery"
say "2 after the pause, the restored database writes into the same store"
L; restore "$T"; P restore -c "SELECT count(*) FROM bank_accounts" -c "SHOW archive_mode" -c "SELECT pg_wal_replay_resume()"; sleep 2; P restore -c "SELECT pg_is_in_recovery()"; P restore -q -c "INSERT INTO bank_accounts VALUES (-1)" -c "SELECT pg_switch_wal()" > /dev/null; sleep 3; L
U store bash -c 'rm -f /store/log/00000002*'
say "3 the same with archive_mode = off"
restore "$T" "archive_mode = off"; P restore -c "SHOW archive_mode" -c "SELECT pg_wal_replay_resume()"; sleep 2; P restore -q -c "INSERT INTO bank_accounts VALUES (-1)" -c "SELECT pg_switch_wal()" > /dev/null; sleep 3; L
say "4 the store takes no pieces any more: main keeps them"
A="SELECT archived_count, failed_count, (SELECT count(*) FROM pg_ls_archive_statusdir() WHERE name LIKE '%.ready') AS waiting FROM pg_stat_archiver"
P main -c "$A"; docker exec $N-store chmod 500 /store/log
for i in 1 2 3; do P main -q -c "INSERT INTO bank_accounts SELECT g FROM generate_series(1, 50000) g" -c "SELECT pg_switch_wal()" > /dev/null; done; sleep 5; docker exec -u postgres $N-main bash -c 'touch /store/log/x' ; P main -c "$A"
docker exec $N-store chown root /store/log; for i in 1 2 3; do P main -q -c "INSERT INTO bank_accounts SELECT g FROM generate_series(1, 50000) g" -c "SELECT pg_switch_wal()" > /dev/null; done; sleep 8; P main -c "$A"
echo; echo "== end of checks.sh"
