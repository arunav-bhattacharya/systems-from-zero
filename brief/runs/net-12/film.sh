#!/usr/bin/env bash
# Each output that the film of net-12 shows. Run from the labs folder: bash ../brief/runs/net-12/film.sh > ../brief/runs/net-12/film.log 2>&1
NET="docker compose -f env/net.yml"; M="bash env/net/morning.sh"; D=/labs/net/src/demo/java/sfz/net/l12/demo
app() { echo "app\$ $*"; $NET exec -T client "$@" < /dev/null; }
log() { echo "-- the log of the balancer"; $NET exec -T router cat /tmp/lb.log < /dev/null; }
$M up 2>&1 | tail -1
echo "== 1 one address, two servers (L4)"; $M balancer l4
for i in 1 2 3 4; do app curl -s http://10.10.1.2:8080/ticket; done
echo "== 2 the app keeps one connection: L4"; app java $D/Caller.java http://10.10.1.2:8080/ticket GET 0,0.5,1,1.5
echo "== 3 the same app: L7"; $M balancer l7; app java $D/Caller.java http://10.10.1.2:8080/ticket GET 0,0.5,1,1.5
echo "== 4 X-Forwarded-For, also a false one"; app curl -s http://10.10.1.2:8080/ticket; app curl -s -H 'X-Forwarded-For: 203.0.113.7' http://10.10.1.2:8080/ticket
echo "== 5 ticket-b dies"; $M balancer l4; sleep 1; $M stop-b
for i in 1 2 3 4; do app curl -sS http://10.10.1.2:8080/ticket; done; sleep 10
for i in 1 2 3 4; do app curl -sS http://10.10.1.2:8080/ticket; done
$M start-b; sleep 6; log
echo "== 6 a quiet night of 7 seconds, the balancer forgets after 5"
$M balancer l4 5; app java $D/Caller.java http://10.10.1.2:8080/ticket POST 0,2,9; log
echo "== 7 the same as GET"; app java $D/Caller.java http://10.10.1.2:8080/ticket GET 0,2,9
echo "== 8 the pool closes first: 4 seconds"; $M balancer l4 5
app java -Djdk.httpclient.keepalive.timeout=4 $D/Caller.java http://10.10.1.2:8080/ticket POST 0,2,9; log
echo "== 9 four calls with limits"; app java $D/Timeouts.java 10.10.1.99
$M down 2>&1 | tail -1
