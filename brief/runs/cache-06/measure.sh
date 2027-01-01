#!/usr/bin/env bash
# The measurements of cache-06 with a Redis of its own. Run from anywhere: bash brief/runs/cache-06/measure.sh   -> film.log and measure.log (3 minutes)
cd "$(dirname "$0")/../../../labs" || exit 1; H=../brief/runs/cache-06; export REDIS_PORT=16379; N=sfz-cache06
docker rm -fv $N > /dev/null 2>&1; docker run -d --name $N --cpus 2 -p 127.0.0.1:$REDIS_PORT:6379 redis:8.10.3 > /dev/null; trap 'docker rm -fv $N > /dev/null' EXIT; sleep 2
d() { ./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo."$1" ${2:+-Pargs="$2"} 2>&1; }
{ date "+%d %B %Y"; docker exec $N redis-server --version; java -version 2>&1 | head -1
  echo "== PageDemo, three runs"; for i in 1 2 3; do d PageDemo; done
  echo "== SaleDemo, five runs each"; for a in "plain 1 4" "plain 100 1" "server 100 1" "server 100 4" "lock 100 4" "plain 5000 4" "server 5000 4" "lock 5000 4" "early 5000 4"; do for i in 1 2 3 4 5; do d SaleDemo "$a"; done; done
  echo "== the same in Kotlin"; d PageDemoKt; for a in "plain 100 1" "server 100 1" "server 100 4" "lock 100 4" "early 100 4" "plain 5000 4"; do d SaleDemoKt "$a"; done; } > $H/demos.log
[ "$1" = demos ] && exit   # only the demos
J=$(find ~/.gradle/caches/modules-2 \( -name 'jedis-8.0.2.jar' -o -name 'commons-pool2-*.jar' -o -name 'slf4j-api-2*.jar' -o -name 'json-2*.jar' -o -name 'gson-*.jar' \) ! -name '*sources*' | tr '\n' ':')
java -cp "$J" $H/Measure.java 2>&1 | grep -v SLF4J > $H/measure.log
