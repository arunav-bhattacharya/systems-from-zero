#!/usr/bin/env bash
# When you do not split: one server with more processors, a table for each month, old payments in a file. And a copy.  bash one.sh > one.log 2>&1   (after up.sh; it stops the servers 2 to 4)
cd "$(dirname "$0")"; source lib.sh; build
say "1 a copy of server 1: its size, and its work, while server 1 saves as many payments as possible"
docker stop $N-2 $N-3 $N-4 > /dev/null
run Load one today 0 8
docker exec -u postgres $N-1 bash -c 'echo "host replication all all scram-sha-256" >> "$PGDATA/pg_hba.conf"; psql -qU sfz -c "SELECT pg_reload_conf()" > /dev/null'
docker run -d --name $N-copy --hostname copy --network $N --cpus 0.7 -m 700m --shm-size 128m -v $N-copy:/var/lib/postgresql -e PGPASSWORD=sfz --entrypoint bash $IMG -c 'mkdir -p $PGDATA; chown -R postgres:postgres /var/lib/postgresql; chmod 700 $PGDATA; gosu postgres pg_basebackup -h server-1 -U sfz -D $PGDATA -R -c fast; exec gosu postgres postgres -c shared_buffers=256MB -c max_connections=150' > /dev/null; sleep 20; ready copy
Q="SELECT tup_inserted FROM pg_stat_database WHERE datname = 'sfz'"; C() { docker exec $N-copy cat /sys/fs/cgroup/cpu.stat | head -n 1; }
A=$(C); KEEP=1 run Load one today 0 8; sleep 2; for c in 1 copy; do echo "after the test, $([ $c = 1 ] && echo server 1 || echo its copy): $(P $c -At -F ', ' -c "SELECT count(*) || ' new payments', pg_size_pretty(pg_database_size('sfz')) FROM by_date.payments WHERE id >= 3000000")"; done
echo "processor time of the copy for this, in microseconds: $A, later $(C)"; P 1 -q -c "DELETE FROM by_date.payments WHERE id >= 3000000"
docker rm -fv $N-copy > /dev/null; docker volume rm $N-copy > /dev/null; docker stop $N-1 > /dev/null
say "2 one server with all 2,000,000 payments: 1, 2 and 4 processors"
CPU=1 MEM=2g server big; sed 's/ WHERE extract(quarter.*;$/;/; /^INSERT INTO by_hash/d; /^INSERT INTO by_shop/d' make.sql | docker exec -i $N-big tee /tmp/make.sql > /dev/null; P big -q -v ON_ERROR_STOP=1 -v me=1 -f /tmp/make.sql; P big -q -c "VACUUM ANALYZE"
P big -At -F ', ' -c "SELECT count(*), pg_size_pretty(pg_total_relation_size('by_date.payments')) FROM by_date.payments"
for c in 1 2 4; do docker update --cpus $c $N-big > /dev/null; for r in 1 2; do CPU=$c WORKERS=64 run Load big today 0 8; done; done
say "3 a table for each month in one database: throw a month away"
P big -q <<'SQL'
CREATE TABLE months (LIKE by_date.payments) PARTITION BY RANGE (paid_at);
SELECT format('CREATE TABLE %I PARTITION OF months FOR VALUES FROM (%L) TO (%L)', 'm_' || to_char(d, 'YYYY_MM'), d, d + interval '1 month') FROM generate_series(timestamp '2025-10-01', '2026-10-01', '1 month') d \gexec
INSERT INTO months SELECT * FROM by_date.payments; ANALYZE months;
SQL
P big -c "EXPLAIN (COSTS OFF) SELECT sum(amount) FROM months WHERE paid_at >= '2026-03-03 00:00+00' AND paid_at < '2026-03-04 00:00+00'"
P big -c '\timing on' -c "DELETE FROM by_date.payments WHERE paid_at < '2025-11-01 00:00+00'" -c "DROP TABLE m_2025_10"
say "4 one month as a file"
P big -At -c "SELECT count(*), pg_size_pretty(pg_total_relation_size('by_date.payments') / 12) FROM m_2026_03"; docker exec $N-big bash -c "psql -U sfz -c \"COPY m_2026_03 TO STDOUT CSV\" | gzip | wc -c"
docker rm -fv $N-big > /dev/null; docker volume rm $N-big > /dev/null; docker start $N-1 $N-2 $N-3 $N-4 > /dev/null; for c in 1 2 3 4; do ready $c; done
echo; echo "== end of one.sh"
