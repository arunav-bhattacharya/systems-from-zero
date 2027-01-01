#!/usr/bin/env bash
# Is the question for the free tickets small? PostgreSQL 18 with 2 processors: one row by its key, alone, and with 100 connections. bash brief/runs/cache-06/free.sh > brief/runs/cache-06/free.log
N=sfz-cache06-free; docker rm -fv $N > /dev/null 2>&1
docker run -d --name $N --cpus 2 -m 1g -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz postgres:18 postgres -c max_connections=150 > /dev/null; trap 'docker rm -fv $N > /dev/null' EXIT
for n in $(seq 60); do docker exec $N pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .5; done
docker exec $N psql -q -U sfz -c "CREATE TABLE concerts AS SELECT g AS concert_no, 400 AS free FROM generate_series(1, 10000) g" -c "ALTER TABLE concerts ADD PRIMARY KEY (concert_no)" -c "VACUUM ANALYZE concerts"
docker exec $N sh -c 'echo "SELECT free FROM concerts WHERE concert_no = 7;" > /tmp/q.sql; cat /tmp/q.sql'
p() { docker exec $N pgbench -n -U sfz -f /tmp/q.sql "$@" sfz 2>&1 | grep -E 'actually|latency|tps'; }
echo "== one connection"; p -c 1 -t 2000
echo "== 100 connections, 5,000 questions, three runs"; for i in 1 2 3; do p -c 100 -j 2 -t 50; done
echo "== 100 connections, 10 seconds"; p -c 100 -j 2 -T 10
