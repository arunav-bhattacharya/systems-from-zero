#!/usr/bin/env bash
# The commands of the film in redis-cli, with a Redis of its own: the end of a key, the lock, 10,000 ends, "nothing". bash brief/runs/cache-06/lock.sh > brief/runs/cache-06/lock.log
N=sfz-cache06-cli; docker rm -fv $N > /dev/null 2>&1; docker run -d --name $N --cpus 1 redis:8.10.3 > /dev/null; trap 'docker rm -fv $N > /dev/null' EXIT; sleep 2
r() { echo "127.0.0.1:6379> $*"; docker exec $N redis-cli --no-raw "$@"; }
docker exec $N redis-server --version
echo "== the page, with an end"; r SET concert:7 "Concert 7, City Hall, 45 euros" EX 3600; r TTL concert:7; r GET concert:7
echo "== an end after 2 seconds"; r SET concert:7 "Concert 7, City Hall, 45 euros" EX 2; sleep 2.1; r GET concert:7
echo "== the lock"; r SET lock:concert:7 server-3 NX PX 5000; r SET lock:concert:7 server-1 NX PX 5000; r GET lock:concert:7; r PTTL lock:concert:7
echo "== 5 seconds later, server 3 is dead"; sleep 5; r SET lock:concert:7 server-1 NX PX 5000
echo "== server 3 comes back and deletes only its own lock"; r DELEX lock:concert:7 IFEQ server-3; r GET lock:concert:7; r DELEX lock:concert:7 IFEQ server-1; r GET lock:concert:7
echo "== DELEX in the documentation of the server"; docker exec $N redis-cli COMMAND DOCS DELEX | head -6
echo "== nothing, kept for 60 seconds"; r SET concert:999 "<no such concert>" EX 60; r GET concert:999; r TTL concert:999; r GET concert:998
echo "== 10,000 ends"
docker exec $N redis-cli EVAL "for i = 1, 10000 do redis.call('SET', 'same:' .. i, 'x', 'EX', 3600) redis.call('SET', 'spread:' .. i, 'x', 'EX', math.random(3240, 3960)) end" 0
for k in same spread; do echo "$k: entries that end in each minute"; docker exec $N redis-cli EVAL "local h, o = {}, {} for i = 1, 10000 do local m = math.floor(redis.call('TTL', KEYS[1] .. i) / 60) h[m] = (h[m] or 0) + 1 end for m = 0, 70 do if h[m] then o[#o + 1] = 'minute ' .. m .. ': ' .. h[m] end end return o" 1 $k:; done
echo "== delete the copy after a change of the price"; r DEL concert:7; r GET concert:7
