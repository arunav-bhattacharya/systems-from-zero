"""Lesson net-01, the page of the film "The network" (brief/FILM.md). Run: python3 brief/gen/net01.py

The running example is the one of the film: a phone, a router and a ticket server in Docker (labs/env/net/cityline.sh), and one request of 90 bytes.
Each output is from a run on Linux, 31 December 2026 (brief/runs/net-01), or from arithmetic, or from a source that the text names.
The lab reads a frame that was caught for an older version of this lesson; its tests are unchanged.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import net01_figs as F
from net01_parts import ANALOGY, sections
from net01_stage import STAGE

lab = "labs/net/src"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


W = "F='name %{time_namelookup}  connection %{time_connect}  key %{time_appconnect}  answer %{time_total}\\n'"
TRIES = {
 "start": {"title": "One ticket, measured at both ends", "minutes": 5,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on.", "Run the box. `phone` is a short name for a command on the computer `client`.", "Compare the last line with the time of the log."],
  "code": sh("terminal", """
bash env/net/cityline.sh up
bash env/net/cityline.sh way 500
phone() { docker compose -f env/net.yml exec -T client "$@"; }

phone curl -s -w "%{time_total} seconds\\n" https://tickets.cityline.test/ticket
docker compose -f env/net.yml exec -T server tail -1 /tmp/tickets.log
"""),
  "expect": "```text\nticket 4711: platform 3\n2.029117 seconds\n02:20:52 /ticket 200 20 ms\n```\n\nThe phone waited two seconds, and the server worked 20 ms. Your last digits are different. On Linux with Docker, the router can need one more setting on your computer: `sudo sysctl -w net.bridge.bridge-nf-call-iptables=0`."},
 "name": {"title": "Two names, one connection", "minutes": 3,
  "steps": ["In the same terminal, ask for two names.", "The third command opens a connection and lists it. Find the port of the phone and the port of the server."],
  "code": sh("terminal", """
phone getent ahostsv4 tickets.cityline.test
phone getent ahostsv4 maps.cityline.test
phone bash -c 'exec 3<>/dev/tcp/10.10.2.20/80; ss -tn state established'
"""),
  "expect": "```text\n10.10.2.20      STREAM tickets.cityline.test\n10.10.2.21      STREAM maps.cityline.test\n\nRecv-Q Send-Q Local Address:Port    Peer Address:Port\n0      0         10.10.1.10:57274     10.10.2.20:80\n```\n\nThe box shows the first line of each name. The port 57274 is a free one that the system picked, so yours is different."},
 "way": {"title": "Who gets the packet first?", "minutes": 2,
  "steps": ["Ask the phone for the way to the server.", "Ask for the MAC address of the router, and then for the one of the phone itself."],
  "code": sh("terminal", """
phone ip route get 10.10.2.20
phone ip neigh show 10.10.1.2
phone ip -br link show eth0
"""),
  "expect": "```text\n10.10.2.20 via 10.10.1.2 dev eth0 src 10.10.1.10 uid 0\n    cache\n10.10.1.2 dev eth0 lladdr 52:2a:18:df:58:8c REACHABLE\neth0@if35        UP             92:04:2f:66:5a:55 <BROADCAST,MULTICAST,UP,LOWER_UP>\n```\n\nThe word after the MAC address can also be `STALE`: the phone did not use the address in the last seconds. Docker makes new MAC addresses at each start, so yours are different."},
 "frame": {"title": "One packet on both sides of the router", "minutes": 5,
  "steps": ["Take the long way out first, as in line 1.", "Run the rest. Two programs catch the packet with the request: one on the phone, one on the server.", "Compare the two lines: MAC addresses, `ttl`, `id`, IP addresses and ports."],
  "code": sh("terminal", """
bash env/net/cityline.sh way 0
look='tcp dst port 80 and tcp[tcpflags] & tcp-push != 0'
phone timeout 5 tcpdump -i eth0 -nn -e -v -c 1 "$look" 2>/dev/null > phone.txt &
docker compose -f env/net.yml exec -T server timeout 5 tcpdump -i eth0 -nn -e -v -c 1 "$look" 2>/dev/null > server.txt &
sleep 2; phone curl -s http://tickets.cityline.test/ticket; wait
head -2 phone.txt server.txt | cut -c1-160
rm phone.txt server.txt
"""),
  "expect": "```text\nticket 4711: platform 3\n==> phone.txt <==\n92:04:2f:66:5a:55 > 52:2a:18:df:58:8c, ethertype IPv4 (0x0800), length 156: (tos 0x0, ttl 64, id 23873, ...\n    10.10.1.10.57280 > 10.10.2.20.80: Flags [P.], ...\n\n==> server.txt <==\nc2:84:ea:a0:fa:1c > a2:fd:db:2d:5e:ed, ethertype IPv4 (0x0800), length 156: (tos 0x0, ttl 63, id 23873, ...\n    10.10.1.10.57280 > 10.10.2.20.80: Flags [P.], ...\n```\n\nA time stands in front of each line, and the lines are cut here. The `id` is equal, so it is the same packet."},
 "ping": {"title": "One round trip, short and long", "minutes": 2,
  "steps": ["Measure the short way.", "Make the way long, and measure again."],
  "code": sh("terminal", """
phone ping -c 3 10.10.2.20
bash env/net/cityline.sh way 500
phone ping -c 3 10.10.2.20
"""),
  "expect": "The last line of each `ping` has the smallest, the average and the largest time. With the long way:\n\n```text\nrtt min/avg/max/mdev = 500.533/500.687/500.868/0.137 ms\n```\n\nWithout it, the two computers are neighbours in Docker, and a round trip needs less than 1 ms."},
 "curl": {"title": "Four times in one line", "minutes": 3,
  "steps": ["The first line of the box names the four times. `-w` prints them.", "Run it, and subtract each number from the next one.", "Guess the four numbers for a round trip of 100 ms. Then test it with `way 100`."],
  "code": sh("terminal", W + """
U=https://tickets.cityline.test/ticket
phone curl -s -o /dev/null -w "$F" $U
phone curl -s -o /dev/null -w "$F" $U
phone curl -s -o /dev/null -w "$F" $U
"""),
  "expect": "```text\nname 0.501606  connection 1.002381  key 1.508075  answer 2.029117\nname 0.501430  connection 1.002038  key 1.506010  answer 2.027249\nname 0.501577  connection 1.002229  key 1.508197  answer 2.029200\n```\n\nWith 100 ms, the formula gives 4 x 100 + 20 = 420 ms."},
 "reuse": {"title": "Two requests, one connection", "minutes": 3,
  "steps": ["Guess which numbers of the second line are zero.", "Run the first command.", "Run the second command against a page of your own, from your own computer. Which part is the way, and which part is work?", "Stop the network with the last line."],
  "code": sh("terminal", """
phone curl -s -o /dev/null -o /dev/null -w "$F" $U $U
curl -s -o /dev/null -w "$F" https://example.com/
bash env/net/cityline.sh down
"""),
  "expect": "```text\nname 0.501284  connection 1.001956  key 1.505802  answer 2.026600\nname 0.000015  connection 0.000000  key 0.000000  answer 0.521036\n```\n\nThe third line depends on your network. Divide the first three steps by the number of trips, and you know your round trip."},
}
REFS = {
 "dns": [{"title": "RFC 1034: Domain names, concepts", "url": "https://www.rfc-editor.org/rfc/rfc1034.html", "kind": "docs"}],
 "ip": [{"title": "RFC 791: Internet Protocol", "url": "https://www.rfc-editor.org/rfc/rfc791.html", "kind": "docs"}],
 "tcpdump": [{"title": "tcpdump(1) man page", "url": "https://www.tcpdump.org/manpages/tcpdump.1.html", "kind": "docs"}],
 "tcp": [{"title": "RFC 9293: Transmission Control Protocol", "url": "https://www.rfc-editor.org/rfc/rfc9293.html", "kind": "docs"},
         {"title": "RFC 8446: TLS 1.3", "url": "https://www.rfc-editor.org/rfc/rfc8446.html", "kind": "docs"}],
 "curl": [{"title": "curl man page: --write-out", "url": "https://curl.se/docs/manpage.html", "kind": "docs"}],
}
FIGS = {"frame": F.FRAME, "trips": F.TRIPS, "times": F.TIMES, "reuse": F.REUSE}

L = {
 "id": "net-01",
 "format": 2,
 "title": "What happens when you curl a URL",
 "film": "net-01",
 "terminal": {"dir": "labs"},
 "minutes": 60,
 "lead": "Ivo buys a ticket on the platform, and his phone waits two seconds. The log of the server says 20 milliseconds. Three other trips go over the network before his request can leave.",
 "goal": "By the end, you can follow one request from a name to the answer, and read each address in its packet. You can also measure the trips before a request, and save three of them.",
 "before": [
  {"id": "found-02", "idea": "A response time is work plus wait, so you measure each part before you blame one."}
 ],
 "warmup": {
  "q": "The server needs 20 ms for a ticket. One trip to the server and back needs 500 ms. The app opens a new connection, with a name and encryption. How long does the user wait?",
  "options": ["About 520 ms, one trip and the work", "About 1,000 ms, because the connection needs one more trip",
              "About 2,000 ms", "About 20 ms, because the server is quick"],
  "answer": 2,
  "why": "Our run gave 2,029 ms. The name, the connection and the key need one trip each, and then the request needs its own trip: 4 x 500 + 20 = 2,020 ms."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "Your HTTP client keeps a pool of open connections, so only the first call on each connection pays for the name, TCP and TLS. A load balancer at L4 works with IP addresses and ports, and one at L7 reads the path of the request. When a call is slow, `curl -w` with the same address shows which step is long. In a service mesh, each call goes through one more proxy, and so through one more connection.",
 "mistake": "The usual mistake is a new HTTP client for each request. Each new client has no open connection, so each request pays for up to four round trips. With 500 ms for one trip, this is 2,027 ms in place of 521 ms. Make one client for the full program, and let it keep its connections.",
 "compare": {
  "title": "A client for each click, or one client for the app",
  "a": {"label": "New client each time: 2,027 ms", "lang": "kotlin", "title": "up to four trips", "src": "fun ticket(): String {\n    val client = HttpClient.newHttpClient()\n    return client.send(request, ofString()).body()\n}"},
  "b": {"label": "One client: 521 ms after the first", "lang": "kotlin", "title": "one trip", "src": "val client = HttpClient.newHttpClient()\n\nfun ticket(): String {\n    return client.send(request, ofString()).body()\n}"},
  "note": "A sketch with the HTTP client of Java, not a file of the lab. The times are from curl, with a round trip of 500 ms. Only the place of one line is different."
 },
 "worked": {
  "title": "Read a packet by hand",
  "steps": [
   {"say": "Take the packet of 156 bytes. Bytes 0 to 13 are the Ethernet header: two MAC addresses, and the kind of the thing inside.", "lang": "text",
    "code": "52 2a 18 df 58 8c   to:   the card of the router\n92 04 2f 66 5a 55   from: the card of the phone\n08 00               an IP packet follows"},
   {"say": "IP starts at byte 14. The first byte, `45`, holds two numbers: version 4, and a header of 5 words of 4 bytes, so 20 bytes.", "lang": "text",
    "code": "45           version 4, header 5 x 4 = 20 bytes\n00 8e        length 142 = 20 IP + 32 TCP + 90 text\n5d 41        id 23873\n40           TTL 64\n06           protocol 6: TCP follows\n0a 0a 01 0a  from 10.10.1.10\n0a 0a 02 14  to   10.10.2.20"},
   {"say": "TCP starts at byte 14 + 20 = 34, with the two ports. The left digit of byte 46 is the length of the header in words: 8, so 32 bytes.", "lang": "text",
    "code": "df c0        from port 57280\n00 50        to port 80\n80           header 8 x 4 = 32 bytes\n18           flags PSH + ACK: text is inside"},
   {"say": "The text starts at 14 + 20 + 32 = 66, which is `0x42`. `47 45 54 20` is `GET` and a space. The lab asks you to write this walk as code.", "lang": "text",
    "code": "0x0040:  8f7b 4745 5420 2f74 6963 6b65 7420 4854  .{GET./ticket.HT\n              ^ byte 0x42 = 66: 'G'"}
  ]
 },
 "lab": {
  "title": "Peel a captured frame layer by layer",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l01/Decapsulate.kt", f"{lab}/main/kotlin/sfz/net/l01/Layers.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. In the start state, all 12 tests fail. The frame of the tests is in `src/test/resources/sfz/net/l01/http-get.txt`.",
   "Read `Layers.kt`. It has one class for each layer, and the comment of each field names its bytes.",
   "In `Decapsulate.kt`, write `parseEthernet`, `parseIpv4` and `parseTcp`. Read the numbers with a `ByteBuffer`, and widen each one.",
   "Write `ipv4Checksum`. The test compares it with `cae1`, the checksum in the frame of the lab.",
   "Write `decapsulate`: check the EtherType and the protocol before you parse the next layer. Run the tests until all 12 pass."
  ],
  "hints": [
   "`ByteBuffer.wrap(bytes).getShort(12).toInt() and 0xffff` reads bytes 12 and 13 as a number that is never negative.",
   "Read a sequence number with `getInt(4).toLong() and 0xffffffffL`: it is larger than the largest `Int`.",
   "Cut the IP payload at the total length, not at the end of the array. One test adds the zero bytes that Ethernet puts after a short packet."
  ],
  "done_when": "All 12 tests in `DecapsulateTest` pass."
 },
 "drill": {
  "title": "The way of one request, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. (1) Write the three headers from the outside in, with their sizes and their addresses. (2) Write the four trips of a new connection, with the reason for each. (3) A round trip needs 80 ms, and the work 30 ms. Calculate the time with a new connection, and with an open one.",
  "answer": {"lang": "text", "src": "(1) Ethernet  14 bytes   MAC addresses, new on each cable\n    IP        20 bytes   IP addresses, the same on the full way\n    TCP       32 bytes   ports\n(2) name: the network sends only to numbers\n    connection: both sides count the bytes\n    key: routers on the way must not read the text\n    request: the question itself\n(3) new:  4 x 80 + 30 = 350 ms\n    open: 1 x 80 + 30 = 110 ms\n"}
 },
 "recap": [
  "DNS gives the IP address for a name. The IP address leads to a computer, and the port to a program on it.",
  "A packet goes from cable to cable. Each router writes new MAC addresses and lowers the TTL, and the IP addresses stay the same.",
  "A new HTTPS connection needs three round trips before the request: the name, TCP and TLS 1.3.",
  "With 500 ms for a trip, a ticket needed 2,027 ms on a new connection and 521 ms on an open one. So keep one client."
 ],
 "quiz": [
  {"q": "For a slow page, `curl -w` prints `dns 0.004  connect 0.030  tls 0.058  first byte 0.250`. How long did the request, the server work and the way back take?",
   "options": ["250 ms", "26 ms", "192 ms", "58 ms"],
   "answer": 2,
   "why": "Each number counts from the start. TLS was done at 58 ms, and the first byte came at 250 ms. So the last step took 192 ms, and 250 ms also counts the three steps before it."},
  {"q": "A packet goes from your laptop through three routers to a web server, and no box on the way changes addresses. What is the same when it arrives?",
   "options": ["The destination MAC address", "The destination IP address and port", "The source MAC address", "The TTL"],
   "answer": 1,
   "why": "Each router writes a new Ethernet header for the next link, so the two MACs change at each hop. Each router also lowers the TTL by one. The IP addresses and the ports go from end to end."},
  {"q": "A team says that its load balancer works at L4. What can it use to choose a server?",
   "options": ["The client IP address and port, and the destination port", "The path of the HTTP request, such as `/checkout`",
               "A header of the HTTP request with the user id", "The body of the request"],
   "answer": 0,
   "why": "L4 is the transport layer. An L4 load balancer sees IP addresses and ports, and passes the TCP connection on. The path, the headers and the body are at L7."},
  {"q": "A kernel gets a frame with EtherType `0x0800`, IP protocol `17` and destination port `53`. Where do the bytes go?",
   "options": ["To a program that waits for TCP on port 53", "To the web server, which gets each packet",
               "To the kernel, which reads the payload to find the protocol", "To the program that gets UDP on port 53, often a DNS server"],
   "answer": 3,
   "why": "Each header names the thing inside it: `0x0800` is IPv4, 17 is UDP, and port 53 picks the program. The kernel follows the fields and never reads the payload to guess."},
  {"q": "A phone is far away, and one round trip needs 200 ms. The server needs 50 ms. Requests go over HTTPS with TLS 1.3. What does an open connection save?",
   "options": ["150 ms", "200 ms, one trip", "600 ms, three trips", "Nothing, because the server is the slow part"],
   "answer": 2,
   "why": "A new connection needs 4 x 200 + 50 = 850 ms. An open one needs 200 + 50 = 250 ms. The name, the connection and the key are three trips of 200 ms."}
 ],
 "terms": [
  {"term": "DNS", "plain": "The system that gives the IP address for a name."},
  {"term": "IP address", "plain": "The number of a computer. It stays the same on the full way of a packet."},
  {"term": "Port", "plain": "The number of one program on a computer, such as 80 for a web server."},
  {"term": "Packet", "plain": "A piece of a message with its headers. On most cables it has at most 1,500 bytes."},
  {"term": "MAC address", "plain": "The number of a network card. It works only on one cable."},
  {"term": "Router", "plain": "A computer that gives packets from one network to another one."},
  {"term": "Round trip", "plain": "The time for a message to reach the other side and for its answer to come back."},
  {"term": "Keep-alive", "plain": "A connection that stays open for the next request."}
 ],
 "explain_back": {
  "prompt": "The payments service says that it answers in 50 ms. A teammate measures 450 ms on a phone, and asks why. Explain where the time goes, and what to change.",
  "answer": "The service measures only its own work. Before the request leaves, the phone asks for the name, makes a TCP connection and agrees on a key. Each of them is one round trip, and the request is trip number four. So 400 ms for four trips means 100 ms for one trip. If the app keeps one client with open connections, the next calls need 100 + 50 = 150 ms. I check this with curl and its four times."
 },
 "deeper": {
  "minutes": 6,
  "body": "Why does tcpdump say that a TCP checksum is wrong? The system leaves this sum for the network card to finish. tcpdump copies the packet before that. In our run, the phone showed `incorrect`, and the server still took the packet.\n\nTwo ways save even more trips. TLS 1.3 can send a request together with its first message when the two sides know each other from an earlier connection (0-RTT, RFC 8446). Such a request can arrive two times if somebody copies it, so use it only to read. QUIC, under HTTP/3, makes the connection and the key in one round trip (RFC 9000 and 9001).\n\nThe router of this lesson is a small Python program when the way is long: `env/net/way.py`. It holds each packet, lowers the TTL and sends it on. Without the long way, the Linux kernel does this work."
 },
 "sources": [
  {"title": "RFC 9293: Transmission Control Protocol", "url": "https://www.rfc-editor.org/rfc/rfc9293.html"},
  {"title": "RFC 8446: The TLS Protocol Version 1.3", "url": "https://www.rfc-editor.org/rfc/rfc8446.html"},
  {"title": "RFC 9000: QUIC", "url": "https://www.rfc-editor.org/rfc/rfc9000.html"},
  {"title": "tcpdump(1) man page", "url": "https://www.tcpdump.org/manpages/tcpdump.1.html"},
  {"title": "curl man page", "url": "https://curl.se/docs/manpage.html"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/net-01.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
