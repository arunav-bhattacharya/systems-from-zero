#!/usr/bin/env bash
# Can eight o'clock last for minutes? PostgreSQL 18 with 2 processors, 100 connections, and a query that needs 200 ms of work when it is alone.
# A server stops each query after 5 seconds, as the phone has gone. bash brief/runs/cache-06/heavy.sh > brief/runs/cache-06/heavy.log    (3 minutes)
N=sfz-cache06-pg; docker rm -fv $N > /dev/null 2>&1
docker run -d --name $N --cpus 2 -m 1g -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz postgres:18 postgres -c max_connections=150 > /dev/null; trap 'docker rm -fv $N > /dev/null' EXIT
for n in $(seq 60); do docker exec $N pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .5; done
p() { docker exec -e PGOPTIONS="$1" $N pgbench -n -U sfz -f /tmp/q.sql "${@:2}" sfz 2>&1; }
docker exec $N sh -c 'echo "SELECT pg_sleep(0.2);" > /tmp/q.sql'
echo "== 5,000 questions, 100 at a time, 200 ms each (pg_sleep: the time does not grow)"; p "" -c 100 -j 2 -t 50 | grep -E 'actually|latency|tps'
docker exec $N sh -c 'echo "SELECT count(md5(i::text)) FROM generate_series(1, 360000) i;" > /tmp/q.sql'
echo "== a query that needs the processor, alone"; p "-c jit=off" -c 1 -t 10 | grep -E 'actually|latency'
echo "== the same query, 100 at a time, no limit"; p "-c jit=off" -c 100 -j 2 -t 1 | grep -E 'actually|latency'
echo "== the same query, 100 at a time, each one stopped after 5 seconds, for two minutes"; T=$(date +%s); ok=0; all=0
while [ $(($(date +%s) - T)) -lt 120 ]; do o=$(p "-c jit=off -c statement_timeout=5s" -c 100 -j 2 -t 1); n=$(echo "$o" | sed -n 's/.*actually processed: \([0-9]*\).*/\1/p'); ok=$((ok + ${n:-0})); all=$((all + 100)); done
echo "after $(($(date +%s) - T)) s: $all questions began, $ok finished"
echo "$o" | grep "statement timeout" | head -1
