#!/usr/bin/env bash
# The network of lesson net-01: a phone (client), a router, and a server with the names and the tickets (server).
#   bash env/net/cityline.sh up          start the three hosts, the names and the ticket server
#   bash env/net/cityline.sh way 500     one round trip from the client needs 500 ms, as on the platform (0: no delay)
#   bash env/net/cityline.sh down        stop and remove everything
# Run it from the labs folder.
set -euo pipefail
NET="docker compose -f env/net.yml"
on() { $NET exec -T "$@"; }
case "${1:-}" in
up)
  $NET up -d --force-recreate client router server
  on server ip route replace 10.10.1.0/24 via 10.10.2.2
  # a certificate that only this lab trusts
  on server sh -c 'openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 -keyout /tmp/t.key -out /tmp/t.pem -subj /CN=tickets.cityline.test -addext subjectAltName=DNS:tickets.cityline.test 2>/dev/null'
  on server cat /tmp/t.pem | on client sh -c 'cat > /usr/local/share/ca-certificates/cityline.crt && update-ca-certificates >/dev/null 2>&1'
  $NET exec -d server sh -c 'python3 /labs/env/net/tickets.py /tmp/t.pem /tmp/t.key > /tmp/tickets.log 2>&1'
  $NET exec -d server python3 /labs/env/net/dns.py auth 10.10.2.20 /labs/env/net/cityline.zone
  on client sh -c 'echo nameserver 10.10.2.20 > /etc/resolv.conf'
  sleep 1; echo "ready: tickets.cityline.test" ;;
way)
  on router sh -c 'pkill -f "[w]ay.py"; iptables -F FORWARD; true'
  if [ "${2:-0}" != 0 ]; then
    on router iptables -A FORWARD -s 10.10.1.0/24 -d 10.10.2.0/24 -j DROP
    $NET exec -d router python3 /labs/env/net/way.py "$2"; sleep 1
  fi
  echo "one round trip from the client: ${2:-0} ms more" ;;
down) $NET down ;;
*) sed -n '2,6p' "$0"; exit 2 ;;
esac
