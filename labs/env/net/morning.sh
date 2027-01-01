#!/usr/bin/env bash
# The ticket shop of lesson net-12: an app (client), a load balancer (router) and two ticket servers (server).
#   bash env/net/morning.sh up            start the three hosts and the two ticket servers, ticket-a and ticket-b
#   bash env/net/morning.sh balancer l4 5   start the load balancer: l4 or l7, and the quiet seconds after which l4 forgets
#   bash env/net/morning.sh stop-b        stop ticket-b
#   bash env/net/morning.sh start-b       start ticket-b again
#   bash env/net/morning.sh down          stop and remove everything
# The app sends to http://10.10.1.2:8080. Run it from the labs folder.
set -euo pipefail
NET="docker compose -f env/net.yml"
D=/labs/net/src/demo/java/sfz/net/l12/demo
on() { $NET exec -T "$@" < /dev/null; }
ready() { on "$1" sh -c "until grep -q '$2' $3 2>/dev/null; do sleep 0.2; done"; }
ticket() { $NET exec -d server sh -c "exec java $D/Backend.java $1 $2 > /tmp/$2.log 2>&1"; ready server listening "/tmp/$2.log"; }
case "${1:-}" in
up)
  $NET up -d --force-recreate client router server
  ticket 8081 ticket-a; ticket 8082 ticket-b
  echo "ready: ticket-a and ticket-b" ;;
balancer)
  on router sh -c 'pkill java; rm -f /tmp/lb.log; true'
  $NET exec -d router sh -c "exec java -Dhealth=5 $D/Lb.java $2 8080 10.10.2.20:8081,10.10.2.20:8082 ${3:-} > /tmp/lb.log 2>&1"
  ready router ' on :8080' /tmp/lb.log; on router grep ' on :8080' /tmp/lb.log ;;
stop-b) on server sh -c "pkill -f 'Backend.java 808[2]'; while ss -ltn | grep -q :8082; do sleep 0.1; done"; echo "ticket-b is off" ;;
start-b) ticket 8082 ticket-b; echo "ticket-b is on" ;;
down) $NET down ;;
*) sed -n '2,8p' "$0"; exit 2 ;;
esac
