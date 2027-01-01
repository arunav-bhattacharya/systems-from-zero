#!/usr/bin/env bash
# The runs of net-01, film and page. From labs/: bash ../brief/runs/net-01/film.sh > ../brief/runs/net-01/film.log
# The image in the cloud is Ubuntu 24.04 with the same tools as env/labbox (no JDK). On Linux with Docker, first: sysctl -w net.bridge.bridge-nf-call-iptables=0
set -u; NET="docker compose -f env/net.yml"
c() { echo "client\$ $1"; $NET exec -T client bash -c "$1" 2>&1; echo; }
bash env/net/cityline.sh up >/dev/null 2>&1
echo "## the four addresses"
c "getent ahostsv4 tickets.cityline.test | head -1"; c "getent ahostsv4 maps.cityline.test | head -1"
c "ip -br -4 addr show eth0"; c "ip -br link show eth0"; c "ip route get 10.10.2.20"
c "exec 3<>/dev/tcp/10.10.2.20/80; ss -tn state established; ip neigh show 10.10.1.2"
echo "## the frame of the request"
$NET exec -T server sh -c 'timeout 8 tcpdump -i eth0 -nn -e -v --immediate-mode -c 6 "tcp port 80" > /tmp/srv.txt 2>/dev/null' &
c "tcpdump -i eth0 -nn --immediate-mode -w /tmp/get.pcap 'tcp port 80' 2>/dev/null & sleep 1; curl -s http://tickets.cityline.test/ticket; sleep 1; kill %1; wait 2>/dev/null"; wait
c "curl -sv http://tickets.cityline.test/ticket 2>&1 | grep '^>'"
c "tcpdump -r /tmp/get.pcap -nn -e -XX 'tcp[tcpflags] & tcp-push != 0' -c 1 2>/dev/null"
c "tcpdump -r /tmp/get.pcap -nn -e -v 'tcp[tcpflags] & tcp-push != 0' -c 1 2>/dev/null"
echo "server: the same packet behind the router"; $NET exec -T server sh -c 'grep -A1 "length 1[0-9][0-9]:" /tmp/srv.txt | head -2'; echo
c "tcpdump -r /tmp/get.pcap -nn 2>/dev/null | cut -c1-150"
for w in 10 500; do echo "## one round trip: $w ms"; bash env/net/cityline.sh way $w
c "ping -c 3 tickets.cityline.test"
c "F='name %{time_namelookup}  connection %{time_connect}  key %{time_appconnect}  answer %{time_total}\n'; U=https://tickets.cityline.test/ticket; for i in 1 2 3; do curl -s -o /dev/null -w \"\$F\" \$U; done; echo two requests, one curl; curl -s -o /dev/null -o /dev/null -w \"\$F\" \$U \$U"; done
echo "## the log of the server"; $NET exec -T server sh -c 'tail -4 /tmp/tickets.log'
bash env/net/cityline.sh way 0 >/dev/null
