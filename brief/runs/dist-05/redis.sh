#!/usr/bin/env bash
# Redis itself goes away.  bash redis.sh > redis.log 2>&1
cd "$(dirname "$0")"; source lib.sh; dc up -d --wait > /dev/null 2>&1
r() { local w=$1; shift; echo "$w> $*"; dc exec -T $w redis-cli --no-raw "$@"; }
TAKE="if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then return redis.call('INCR', KEYS[2]) end return 0"
say "1 Redis dies and starts again, with its normal settings"; red FLUSHALL > /dev/null; red CONFIG GET save; red CONFIG GET appendonly
red SET number:invoices 32 > /dev/null; red SAVE > /dev/null
echo "server one takes the lock:"; dc exec -T redis redis-cli --no-raw EVAL "$TAKE" 2 lock:invoices number:invoices 6f1e 30000
dc kill redis > /dev/null 2>&1; dc up -d --wait redis > /dev/null 2>&1; echo "(Redis was killed and started again)"
r redis GET lock:invoices; echo "server two takes the lock:"; dc exec -T redis redis-cli --no-raw EVAL "$TAKE" 2 lock:invoices number:invoices 9c22 30000
say "2 the copy takes over, and the lock did not arrive there"; red FLUSHALL > /dev/null; red SET number:invoices 32 > /dev/null
until [ "$(dc exec -T copy redis-cli GET number:invoices)" = 32 ]; do sleep 1; done; r copy GET number:invoices
N=sfz-dist05; docker network disconnect ${N}_default $N-copy-1; echo "(a cable breaks: the copy does not hear Redis)"
echo "server one takes the lock:"; dc exec -T redis redis-cli --no-raw EVAL "$TAKE" 2 lock:invoices number:invoices 6f1e 30000
dc kill redis > /dev/null 2>&1; docker network connect --alias copy ${N}_default $N-copy-1; echo "(Redis dies, and the copy takes over)"
r copy REPLICAOF NO ONE; r copy GET lock:invoices; echo "server two takes the lock:"; dc exec -T copy redis-cli --no-raw EVAL "$TAKE" 2 lock:invoices number:invoices 9c22 30000
echo "the row of the job: server one, and then server two, both with 33:"; sql -c "TRUNCATE jobs" -c "INSERT INTO jobs VALUES ('2026-11', 0, 32, false)"
for u in 2300 2400; do dc exec -T db psql -U sfz -c "UPDATE jobs SET up_to = $u, number = 33 WHERE month = '2026-11' AND number <= 33"; done
dc up -d --wait redis > /dev/null 2>&1; dc exec -T copy redis-cli REPLICAOF redis 6379 > /dev/null; red FLUSHALL > /dev/null
echo "== end of redis.sh"
