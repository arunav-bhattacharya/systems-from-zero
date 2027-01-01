#!/usr/bin/env bash
# The lock, one command at a time.  bash lock.sh > lock.log 2>&1
cd "$(dirname "$0")"; source lib.sh
c() { local n=$1; shift; echo "server $n> $*"; dc exec -T redis redis-cli --no-raw "$@"; }
dc up -d --wait > /dev/null 2>&1; red FLUSHALL > /dev/null
say "1 only if nobody has it"; c one SET lock:invoices one NX; c two SET lock:invoices two NX; c two GET lock:invoices; c one PTTL lock:invoices
echo "(server one dies here. One minute later:)"; c two SET lock:invoices two NX; c one DEL lock:invoices; c two SET lock:invoices two NX
say "2 the limit in a command of its own, and a crash between the two"; red DEL lock:invoices > /dev/null
c one SET lock:invoices one NX; echo "(server one dies here, before: PEXPIRE lock:invoices 30000)"; c two PTTL lock:invoices
say "3 both in one command"; red DEL lock:invoices > /dev/null
c one SET lock:invoices one NX PX 30000; c two SET lock:invoices two NX PX 30000; c two PTTL lock:invoices; sleep 30; echo "(30 seconds later)"; c two PTTL lock:invoices; c two SET lock:invoices two NX PX 30000
say "4 the mark: a random text"; red DEL lock:invoices > /dev/null
c one SET lock:invoices 6f1e NX PX 3000; c one GET lock:invoices; sleep 3.1; echo "(three seconds later: the limit is over)"; c two SET lock:invoices 9c22 NX PX 30000; echo "(server one saw its mark before, so:)"; c one DEL lock:invoices; c two GET lock:invoices
say "5 look and delete in one script"
S="if redis.call('GET', KEYS[1]) == ARGV[1] then return redis.call('DEL', KEYS[1]) end return 0"
c two SET lock:invoices 9c22 NX PX 30000; c one EVAL "$S" 1 lock:invoices 6f1e; c two GET lock:invoices; c two EVAL "$S" 1 lock:invoices 9c22; c two GET lock:invoices
say "6 the new command of Redis 8.4, and 30 seconds again"
c two SET lock:invoices 9c22 NX PX 2000; c one DELEX lock:invoices IFEQ 6f1e; c two SET lock:invoices 9c22 IFEQ 9c22 PX 30000; c two PTTL lock:invoices; c one SET lock:invoices 6f1e IFEQ 6f1e PX 30000; c two DELEX lock:invoices IFEQ 9c22
say "7 a number for each holder"
S="if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then return redis.call('INCR', KEYS[2]) end return 0"
red SET number:invoices 32 > /dev/null; echo "(32 nights before)"
c one EVAL "$S" 2 lock:invoices number:invoices 6f1e 2000; c two EVAL "$S" 2 lock:invoices number:invoices 9c22 2000; sleep 2.1; echo "(two seconds later)"; c two EVAL "$S" 2 lock:invoices number:invoices 9c22 2000
red FLUSHALL > /dev/null
echo "== end of lock.sh"
