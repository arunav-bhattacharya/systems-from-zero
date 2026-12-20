#!/usr/bin/env python3
"""The story video of net-01, "What happens when you curl a URL": writes content/story/net-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/net01_stage.py): the same courier, the same
people and the same objects, and it plays alone.

The plan:
- The place: Anna's desk at the lab box. She sends one letter, the GET of curl, to example.com by courier: an envelope with the port, a box with the street address, and a label for the next depot.
- The people: Anna sends (the lab box), Ben works at the depot on the way (the router), and Nina answers at the far office (the server).
- The stake: the answer takes 44.8 ms, and Anna wants to blame Nina, the server.
- Steps 1 to 3 (part 1): one letter carries four addresses (a name, a port, an IP, a MAC), each with its own reach; the label names Ben, the gateway, while the box names Nina; L2, L3, L4 and L7.
- Steps 4 to 6 (part 2): the letter is 74 bytes; the TCP, IP and Ethernet wrappers make 106, 126 and 140 bytes (the tcpdump hex); Nina unwraps by EtherType 0x0800, protocol 6 and port 80 (decapsulate of the lab).
- Steps 7 and 8 (part 3): Ben puts a new label on the box and lowers the TTL from 64 to 63 (the SYN caught on both sides); a new TTL needs a new checksum (ipv4Checksum); no route back gives exit code 28.
- Steps 9 to 11 (part 4): a sequence diagram of the three waits (DNS, the TCP handshake, the TLS handshake); curl -w shows TLS done at 31.9 of 44.8 ms; two letters on one trip.
- Steps 12 to 14 (part 5): a sequence diagram of the 11 packets, 2 with data; the MTU of 1500 and the MSS of 1460; TCP numbers each byte, the code sees one stream, and write() returns before the bytes arrive.
- Step 15: how to do it: the lab box, curl -w, tcpdump, and the 12 tests of the lab.
- The first fix that fails: make Nina faster. Her part is only 12.9 ms of 44.8.
- The turn: pay for the three waits one time, and send the next letter on the same trip (a connection pool): the second request took 12.2 to 15.0 ms.
- The real thing: the output of ip, ss, ip neigh, tcpdump and curl -w from the lesson, and decapsulate and ipv4Checksum of the lab, in code panels.
- The cost or the limit: each new connection pays the three waits again; a letter travels as packets of at most 1460 bytes of data; a write() that returns is only a copy with the kernel.
- The return: the next slow page, Anna measures before she blames Nina. In your code, look for a new HTTP client in each request handler, and for a payment that counts as done when write() returns.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net01_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-01")
LESSON = json.loads((ROOT / "content/lessons/net-01.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "dec": (LAB / "solution/kotlin/sfz/net/l01/Decapsulate.kt").read_text(),
    "layers": (LAB / "solution/kotlin/sfz/net/l01/Layers.kt").read_text(),
    "tests": (LAB / "test/kotlin/sfz/net/l01/DecapsulateTest.kt").read_text(),
    "body": "\n".join(s["body"] for s in LESSON["sections"]),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake")) + "\n"
             + json.dumps(LESSON["lab"])).replace("`", ""),
    # the command of the lab, as the lab of the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && ./gradlew :net:test --tests 'sfz.net.l01.*'",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.txt"):
        SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A_B, B_N, A_D = "ab", "bn", "ad"     # Anna to Ben's depot, Ben's depot to Nina, Anna to the DNS book
BASE = ["watch", "ben", "anna", "nina", "sent", "got", "box"]
WAITS = BASE + ["dns", "pass"]
START = {"watch": {"value": 0}, "sent": {"total": "74"}, "got": {"total": "0"},
         "box": {"label": "depot", "tone": "sand"}}
HIDE_D = {A_D: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the book of names that Anna asks first (the DNS resolver, the same name book as the lesson on DNS),
# and the passport that Nina shows (the TLS certificate, the same passport as the lesson on TLS). A mirror pair.
things["dns"] = {"kind": "NameBook", "at": [-14, -7], "phone": None, "name": "DNS book", "tag": "over",
                 "opts": {"name": "dns"}}
things["pass"] = {"kind": "Passport", "at": [7, 14], "phone": None, "name": "Nina's passport", "tag": "over"}
links = json.loads(json.dumps(STAGE["links"]))
links[A_D] = ["anna", "dns", {"heads": "both"}]

SEQ_WAITS = seq(["Anna", "DNS", "Nina"], [
    {"from": "Anna", "to": "DNS", "label": "example.com?"},
    {"from": "DNS", "to": "Anna", "label": "172.66.147.243", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "SYN"},
    {"from": "Nina", "to": "Anna", "label": "SYN-ACK", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "ACK"},
    {"from": "Anna", "to": "Nina", "label": "TLS: keys"},
    {"from": "Nina", "to": "Anna", "label": "TLS: keys, certificate", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "GET /"},
], label="Three waits before the request leaves: DNS, the TCP handshake and the TLS handshake")

SEQ_WIRE = seq(["Anna", "Nina"], [
    {"from": "Anna", "to": "Nina", "label": "SYN"},
    {"from": "Nina", "to": "Anna", "label": "SYN-ACK", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "ACK"},
    {"from": "Anna", "to": "Nina", "label": "GET, 74 bytes"},
    {"from": "Nina", "to": "Anna", "label": "ack 75", "kind": "reply"},
    {"from": "Nina", "to": "Anna", "label": "200 OK, 936 bytes", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "ack 937"},
    {"from": "Anna", "to": "Nina", "label": "close: FIN, ACK, FIN, ACK", "kind": "async"},
], label="One curl on the wire: three packets open, two carry data, four close")

STORY = {
    "slug": "net-01", "lesson": "net-01", "section": 0,
    "title": "One letter, four addresses, three waits: what curl does",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"] + " A book of names stands behind Anna, and a passport stands behind Nina.",
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: four layers, four kinds of address
        {"part": 0, "title": "Anna waits 44.8 ms and blames the server",
         "chips": ["`curl` in the lab box", "One request to `example.com`", "Blame with no measure"],
         "show": BASE, "set": START, "links": HIDE_D,
         "beats": [
             {"say": "Anna works at her desk in the lab box. She sends one request to `example.com` with curl.",
              "voice": "Anna works at her desk in the lab box. She sends one request to example dot com with curl.",
              "mark": ["anna"], "notes": [["top", "one request: curl to example.com", "sand"]]},
             {"say": "Think of the request as a letter. A courier takes it through the depot of Ben to the office of Nina.",
              "mark": ["box"], "move": [[A_B, "req", 0], [B_N, "req", 1400]]},
             {"say": "In the code, Anna is the lab box, Ben is a router, and Nina is the server.",
              "mark": ["ben"], "notes": [["left", "Anna: the lab box", "sand"], ["right", "Nina: the server", "sand"]]},
             {"say": "The answer takes 44.8 ms. Anna blames Nina: the server is slow.",
              "voice": "The answer takes forty-four point eight milliseconds. Anna blames Nina: the server is slow.",
              "mark": ["nina"], "set": {"watch": {"value": 1}}, "notes": [["top", "44.8 ms: a slow server?", "danger"]]},
             {"say": "First she looks at one letter from near. Make a guess: how many addresses does it carry?",
              "mark": ["box"]},
         ]},
        {"part": 0, "title": "One letter carries four addresses, each with its reach",
         "chips": ["`getent`, `ss` and `ip neigh`", "A name, a port, an IP, a MAC", "Each address has a different reach"],
         "show": BASE, "set": START, "links": HIDE_D,
         "code": {"title": "Output in the lab box", "lines": cut("box1",
             "172.66.147.243  STREAM example.com",
             "Local Address:Port    Peer Address:Port",
             "172.26.0.2:41610 172.66.147.243:80",
             "default via 172.26.0.1 dev eth0",
             "172.26.0.1 lladdr 46:05:1f:a5:5e:28")},
         "beats": [
             {"say": "The letter carries four addresses. The name, `example.com`, is for people.",
              "voice": "The letter carries four addresses. The name, example dot com, is for people.",
              "mark": ["box"], "line": [0], "notes": [["top", "name, port, IP, MAC", "plain"]]},
             {"say": "DNS turns the name into an IP address before any packet leaves. The IP address names one computer across many links.",
              "voice": "DNS turns the name into an IP address before any packet leaves. The IP address names one computer across many links.",
              "mark": ["nina"], "line": [0, 2], "notes": [["right", "IP: 172.66.147.243", "plain"]]},
             {"say": "The port names one program on that computer. The kernel picked port 41610 for this connection, and curl did not choose it.",
              "voice": "The port names one program on that computer. The kernel picked port forty-one thousand six hundred ten for this connection, and curl did not choose it.",
              "mark": ["anna"], "line": [1, 2], "notes": [["left", "port 41610 to port 80", "plain"]]},
             {"say": "The MAC address names one network card. It works only on one link, between cards that send to each other directly.",
              "voice": "The MAC address names one network card. It works only on one link, between cards that send to each other directly.",
              "mark": ["ben"], "line": [4]},
             {"say": "In the story, the envelope carries the port, the box carries the IP address, and the label carries the MAC.",
              "mark": ["box"], "line": [2, 4], "notes": [["top", "envelope, box, label", "sand"]]},
         ]},
        {"part": 0, "title": "The label names Ben, and the box names Nina",
         "chips": ["`ip route show default`", "The MAC of the gateway", "Two machines on one packet"],
         "show": BASE, "set": START, "links": HIDE_D,
         "code": {"title": "Output in the lab box", "lines": cut("box1",
             "default via 172.26.0.1 dev eth0",
             "172.26.0.1 lladdr 46:05:1f:a5:5e:28",
             "172.26.0.2:41610 172.66.147.243:80")},
         "beats": [
             {"say": "Now read the label. It names the depot of Ben, not the office of Nina.",
              "mark": ["ben"], "line": [1], "move": [[A_B, "ping", 0]],
              "notes": [["left", "label: the MAC of 172.26.0.1", "sand"]]},
             {"say": "In the code, Ben is the default gateway: the router that gets each packet for another network.",
              "mark": ["ben"], "line": [0]},
             {"say": "The box still names Nina, many links away. So the two addresses of one packet point to two machines.",
              "mark": ["nina"], "line": [2], "notes": [["right", "box: the IP of Nina", "plain"]]},
             {"say": "Engineers also name the layers by number. L2 is the link, L3 is IP, L4 is TCP, L7 is the application.",
              "voice": "Engineers also name the layers by number. L two is the link, L three is IP, L four is TCP, L seven is the application.",
              "mark": ["box"], "notes": [["top", "L2, L3, L4, L7", "plain"]]},
             {"say": "So an L4 load balancer sees addresses and ports only. How do four addresses fit on one letter?",
              "voice": "So an L four load balancer sees addresses and ports only. How do four addresses fit on one letter?",
              "mark": ["box"]},
         ]},
        # ================= part 2: envelopes inside envelopes
        {"part": 1, "title": "The letter of curl is 74 bytes of text",
         "chips": ["curl writes to a socket", "A request of 74 bytes", "Each layer adds bytes"],
         "show": BASE, "set": START, "links": HIDE_D,
         "code": {"title": "The request of curl", "lines": cut("body",
             "GET / HTTP/1.1",
             "Host: example.com",
             "User-Agent: curl/8.5.0",
             "Accept: */*")},
         "beats": [
             {"say": "Anna writes the letter. curl writes it to a socket: the handle of the kernel for one connection.",
              "mark": ["anna"], "line": [0]},
             {"say": "The letter is four lines of text, 74 bytes in all.",
              "voice": "The letter is four lines of text, seventy-four bytes in all.",
              "mark": ["sent"], "line": [0, 1, 2, 3], "notes": [["left", "the letter: 74 bytes", "plain"]]},
             {"say": "Then the courier wraps it from the inside out. Each wrapper goes in front of the bytes inside it.",
              "mark": ["box"]},
             {"say": "In the code, the name of these wrappers is encapsulation. Make a guess: how many bytes leave the card?",
              "mark": ["box"], "notes": [["top", "wrappers: encapsulation", "sand"]]},
         ]},
        {"part": 1, "title": "Three wrappers turn 74 bytes into 140",
         "chips": ["The TCP, IP and Ethernet headers", "74, then 106, 126 and 140 bytes", "`GET` starts at byte 66"],
         "show": BASE, "set": START, "links": HIDE_D,
         "code": {"title": "tcpdump in the lab box", "lines": cut("box2",
             "ethertype IPv4 (0x0800), length 140",
             "4605 1fa5 5e28 9aea 0c5c 4baa 0800 4500",
             "007e 68f6 4000 4006 e531 ac1a 0002 ac42",
             "93f3 a28e 0050 d34a d167 9fcb c081 8018",
             "01f6 ecc2 0000 0101 080a 52f8 7f2c 2b0d",
             "dbc1 4745 5420 2f20 4854 5450 2f31 2e31",
             "..GET./.HTTP/1.1")},
         "beats": [
             {"say": "First, an envelope with the two ports: 106 bytes. In the code, the envelope is the TCP header of 32 bytes.",
              "voice": "First, an envelope with the two ports: one hundred six bytes. In the code, the envelope is the TCP header of thirty-two bytes.",
              "mark": ["sent"], "line": [3, 4], "set": {"sent": {"total": "106"}},
              "notes": [["left", "TCP adds 32 bytes: 106", "plain"]]},
             {"say": "Then a box with the two IP addresses, the TTL and a checksum. The IP header adds 20 bytes: 126.",
              "voice": "Then a box with the two IP addresses, the time to live and a checksum. The IP header adds twenty bytes: one hundred twenty-six.",
              "mark": ["box"], "line": [1, 2], "set": {"sent": {"total": "126"}},
              "notes": [["left", "IP adds 20 bytes: 126", "plain"]]},
             {"say": "Last, the label with the two MACs. The Ethernet header adds 14 bytes, and the frame is 140.",
              "voice": "Last, the label with the two MACs. The Ethernet header adds fourteen bytes, and the frame is one hundred forty.",
              "mark": ["box"], "line": [0, 1], "set": {"sent": {"total": "140"}},
              "notes": [["left", "Ethernet adds 14 bytes: 140", "plain"]]},
             {"say": "tcpdump caught this frame. The text `GET` starts at byte 66, after 14, 20 and 32 bytes of headers.",
              "voice": "TCP dump caught this frame. The text get starts at byte sixty-six, after fourteen, twenty and thirty-two bytes of headers.",
              "mark": ["sent"], "line": [5, 6], "set": {"sent": {"total": "140"}}},
             {"say": "Each unit has a name: an HTTP message, a TCP segment, an IP packet, an Ethernet frame.",
              "voice": "Each unit has a name: an H T T P message, a TCP segment, an IP packet, an Ethernet frame.",
              "mark": ["box"], "set": {"sent": {"total": "140"}},
              "notes": [["top", "message, segment, packet, frame", "plain"]]},
         ]},
        {"part": 1, "title": "Nina unwraps each layer and never guesses",
         "chips": ["`decapsulate` of the lab", "0x0800, then 6, then port 80", "A wrong type: refuse the frame"],
         "show": BASE, "set": dict(START, sent={"total": "140"}), "links": HIDE_D,
         "code": {"title": "Decapsulate.kt", "lines": cut("dec",
             "fun decapsulate(frame: ByteArray): Layers {",
             "  val eth = parseEthernet(frame)",
             "  require(eth.etherType == 0x0800) {",
             "  val ip = parseIpv4(eth.payload)",
             "  require(ip.protocol == 6) {",
             "  return Layers(eth, ip, parseTcp(...",
             "}")},
         "beats": [
             {"say": "Nina unwraps the frame from the outside in. One field of each wrapper names the thing inside it.",
              "mark": ["nina"], "move": [[A_B, "req", 0], [B_N, "req", 1400]]},
             {"say": "The EtherType is `0x0800`, so an IPv4 packet follows.",
              "voice": "The Ether type is hex zero eight zero zero, so an IP version four packet follows.",
              "mark": ["box"], "line": [1, 2], "notes": [["right", "EtherType 0x0800: IPv4", "plain"]]},
             {"say": "The protocol field of the IP header is 6, so a TCP segment follows. A 17 is UDP.",
              "voice": "The protocol field of the IP header is six, so a TCP segment follows. A seventeen is U D P.",
              "mark": ["box"], "line": [3, 4], "notes": [["right", "protocol 6: TCP", "plain"]]},
             {"say": "The TCP port is 80, so the web server gets the 74 bytes of the letter.",
              "voice": "The TCP port is eighty, so the web server gets the seventy-four bytes of the letter.",
              "mark": ["got"], "line": [5], "set": {"got": {"total": "74"}}, "notes": [["right", "port 80: the web server", "mint"]]},
             {"say": "In the lab, `decapsulate` follows these fields and refuses a frame that is not IPv4. Which field changes on the way?",
              "voice": "In the lab, decapsulate follows these fields and refuses a frame that is not IP version four. Which field changes on the way?",
              "mark": ["ben"], "line": [0, 2, 4], "set": {"got": {"total": "74"}}},
         ]},
        # ================= part 3: a router changes the outer envelope
        {"part": 2, "title": "Ben puts a new label on the box",
         "chips": ["tcpdump on `client` and `server`", "A new MAC pair, TTL 64 to 63", "No route back: exit 28"],
         "show": BASE, "set": dict(START, sent={"total": "140"}), "links": HIDE_D,
         "code": {"title": "One SYN, before and after the router", "lines": cut("box3",
             "de:71:06:bf:a2:30 > 4a:27:75:3e:b4:b2",
             "ttl 64, id 13698",
             "10.10.1.10.41754 > 10.10.2.20.8080",
             "da:e6:6c:e1:4d:93 > 52:fa:28:dc:5c:ab",
             "ttl 63, id 13698",
             "10.10.1.10.41754 > 10.10.2.20.8080")},
         "beats": [
             {"say": "In the lab network, Anna is `client`, Nina is `server`, and Ben is `router`, with a card on each link.",
              "voice": "In the lab network, Anna is client, Nina is server, and Ben is router, with a card on each link.",
              "mark": ["ben"], "notes": [["left", "client: 10.10.1.10", "plain"], ["right", "server: 10.10.2.20", "plain"]]},
             {"say": "Anna catches one box on both sides of the depot, and compares the two copies.",
              "mark": ["box"], "line": [0, 3], "move": [[A_B, "ping", 0], [B_N, "ping", 1500]]},
             {"say": "The label is new. Ben takes off the old label and puts on a label for the next link.",
              "mark": ["ben"], "line": [0, 3], "set": {"box": {"label": "Nina"}},
              "notes": [["top", "a new MAC pair", "plain"]]},
             {"say": "Ben lowers the TTL from 64 to 63.",
              "voice": "Ben lowers the time to live from sixty-four to sixty-three.",
              "mark": ["ben"], "line": [1, 4], "set": {"box": {"label": "Nina"}},
              "notes": [["top", "TTL 64, then 63", "plain"]]},
             {"say": "The IP addresses, the ports and the IP id 13698 stay the same. The inside of the box stays sealed.",
              "voice": "The IP addresses, the ports and the IP id, thirteen thousand six hundred ninety-eight, stay the same. The inside of the box stays sealed.",
              "mark": ["box"], "line": [2, 5], "set": {"box": {"label": "Nina"}},
              "notes": [["top", "IP and TCP unchanged", "mint"]]},
         ]},
        {"part": 2, "title": "A router reads two fields and writes a checksum",
         "chips": ["`ipv4Checksum` of the lab", "A new TTL, a new checksum", "No route back, so curl stops"],
         "show": BASE, "set": dict(START, sent={"total": "140"}, box={"label": "Nina", "tone": "sand"}), "links": HIDE_D,
         "code": {"title": "Decapsulate.kt", "lines": cut("dec",
             "fun ipv4Checksum(header: ByteArray): Int {",
             "  var sum = 0L",
             "for (i in 0 until header.size - 1 step 2) {",
             "    if (i == 10) continue",
             "    sum += (u8(header[i]) shl 8) or ...",
             "  }",
             "  return sum.inv().toInt() and 0xffff",
             "}")},
         "beats": [
             {"say": "A new TTL changes the IP header, so Ben also writes a new checksum.",
              "voice": "A new time to live changes the IP header, so Ben also writes a new checksum.",
              "mark": ["ben"], "line": [0, 6]},
             {"say": "The checksum is a sum over the header, with the old checksum field left out. The lab test checks that a router writes a new one.",
              "mark": ["ben"], "line": [2, 3, 4]},
             {"say": "So the router reads two things: the destination IP, to choose the next link, and the TTL.",
              "voice": "So the router reads two things: the destination IP, to choose the next link, and the time to live.",
              "mark": ["ben"], "notes": [["top", "Ben reads: IP and TTL", "plain"]]},
             {"say": "Ben never opens the envelope or the letter. So HTTP does not know if it crossed a cable, Wi-Fi or a mobile network.",
              "voice": "Ben never opens the envelope or the letter. So H T T P does not know if it crossed a cable, Wi-Fi or a mobile network.",
              "mark": ["box"], "notes": [["top", "each layer can change alone", "mint"]]},
             {"say": "In this run, Nina had no route back, so curl stopped with exit code 28. So where do the 44.8 ms go?",
              "voice": "In this run, Nina had no route back, so curl stopped with exit code twenty-eight. So where do the forty-four point eight milliseconds go?",
              "mark": ["nina"], "notes": [["right", "no route back: exit 28", "danger"]]},
         ]},
        # ================= part 4: three waits before the request leaves
        {"part": 3, "title": "Three waits come before the request leaves",
         "chips": ["DNS, TCP connect, TLS", "Two round trips, and a question", "Each new connection pays again"],
         "flat": {"svg": SEQ_WAITS},
         "beats": [
             {"say": "Anna starts her stopwatch. Make a guess: what part of the 44.8 ms does Nina use?",
              "voice": "Anna starts her stopwatch. Make a guess: what part of the forty-four point eight milliseconds does Nina use?",
              "n": 0},
             {"say": "Wait one is DNS. The kernel cannot write an IP header without an address, so curl asks a resolver.",
              "voice": "Wait one is DNS. The kernel cannot write an IP header without an address, so curl asks a resolver.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Wait two is the TCP handshake: SYN, SYN-ACK and ACK. It costs one round trip, the time for a message and its answer.",
              "voice": "Wait two is the TCP handshake: syn, syn-ack and ack. It costs one round trip, the time for a message and its answer.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Wait three is the TLS handshake. The two sides agree on keys, and Anna checks the certificate of Nina.",
              "voice": "Wait three is the TLS handshake. The two sides agree on keys, and Anna checks the certificate of Nina.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Only then does the request leave. The answer comes one round trip later, plus the work of Nina.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 3, "title": "TLS is done at 31.9 ms of 44.8",
         "chips": ["`curl -w` prints each step", "DNS, connect and TLS first", "The server part: 12.9 ms"],
         "show": WAITS, "set": START, "links": {},
         "code": {"title": "curl -w, the second run", "lines": cut("box4 body",
             "curl -s -o /dev/null -w \"$F\"",
             "dns 0.003227  connect 0.013966",
             "tls 0.031915  first byte 0.044815",
             "total 0.044835")},
         "beats": [
             {"say": "In the story, Anna asks a book of names, and Nina shows a passport. In the code, they are the resolver and the certificate.",
              "mark": ["dns"], "move": [[A_D, "req", 0], [A_D, "back", 900, "back"]],
              "notes": [["left", "DNS book: the resolver", "sand"], ["right", "passport: the certificate", "sand"]]},
             {"say": "`curl -w` prints the time of each step. Each number counts from the start, so it includes the steps before it.",
              "voice": "Curl dash W prints the time of each step. Each number counts from the start, so it includes the steps before it.",
              "mark": ["watch"], "line": [0], "set": {"watch": {"value": .1}}},
             {"say": "DNS ends first, then the TCP connect. The TLS handshake is done at 31.9 ms.",
              "voice": "DNS ends first, then the TCP connect. The TLS handshake is done at thirty-one point nine milliseconds.",
              "mark": ["pass"], "line": [1, 2], "set": {"watch": {"value": .7}},
              "move": [[A_B, "ping", 0], [B_N, "ping", 700], [B_N, "ping", 1600, "back"], [A_B, "ping", 2300, "back"]]},
             {"say": "The answer is complete at 44.8 ms. So the request, the work of Nina and the way back take only 12.9 ms.",
              "voice": "The answer is complete at forty-four point eight milliseconds. So the request, the work of Nina and the way back take only twelve point nine.",
              "mark": ["watch"], "line": [2, 3], "set": {"watch": {"value": 1}},
              "notes": [["top", "Nina: 12.9 ms of 44.8", "danger"]]},
             {"say": "The three waits took about seventy percent of the time. Measure before you blame the server.",
              "mark": ["watch"], "set": {"watch": {"value": 1}}, "notes": [["top", "measure before you blame", "mint"]]},
         ]},
        {"part": 3, "title": "Pay the waits one time, then reuse the trip",
         "chips": ["Two URLs in one curl", "Second request: DNS, connect, TLS 0", "A new connection pays again"],
         "show": WAITS, "set": dict(START, watch={"value": 1}), "links": {},
         "code": {"title": "Two URLs in one curl", "lines": cut("box4",
             "# two URLs in one curl: the second request",
             "dns 0.003493  connect 0.012312",
             "tls 0.030483  first byte 0.044640",
             "dns 0.000007  connect 0.000000",
             "tls 0.000000  first byte 0.013248")},
         "beats": [
             {"say": "Anna tries a first fix: a faster Nina. But the part of Nina is only 12.9 ms, so the fix saves little.",
              "voice": "Anna tries a first fix: a faster Nina. But the part of Nina is only twelve point nine milliseconds, so the fix saves little.",
              "mark": ["nina"], "notes": [["top", "first fix fails: faster Nina", "danger"]]},
             {"say": "The turn: pay for the setup one time. Anna keeps the trip open, and sends two letters on it.",
              "mark": ["anna"], "line": [0], "set": {"watch": {"value": 0}},
              "move": [[A_B, "req", 0], [B_N, "req", 700], [A_B, "req", 1600], [B_N, "req", 2300]]},
             {"say": "In three runs, the first request took 44.6, 43.0 and 48.0 ms.",
              "voice": "In three runs, the first request took forty-four point six, forty-three point zero and forty-eight point zero milliseconds.",
              "mark": ["watch"], "line": [1, 2], "set": {"watch": {"value": 1}}},
             {"say": "The second took 12.2 to 15.0 ms, with DNS, connect and TLS at 0.",
              "voice": "The second took twelve point two to fifteen point zero milliseconds, with DNS, connect and TLS at zero.",
              "mark": ["watch"], "line": [3, 4], "set": {"watch": {"value": .3}},
              "notes": [["top", "reused: 12.2 to 15.0 ms", "mint"]]},
             {"say": "In the code, a connection pool does the same. Only the first request on each connection pays the three waits.",
              "mark": ["anna"], "notes": [["left", "a pool: reuse the trip", "sand"]]},
         ]},
        # ================= part 5: packets on the wire, one stream in the code
        {"part": 4, "title": "One small request takes 11 packets",
         "chips": ["tcpdump of one curl", "11 packets, 2 with data", "Open and close cost packets"],
         "flat": {"svg": SEQ_WIRE},
         "beats": [
             {"say": "Now Anna looks at the wire. Does one letter travel in one piece?",
              "n": 0},
             {"say": "Three packets open the trip: SYN, SYN-ACK and ACK.",
              "voice": "Three packets open the trip: syn, syn-ack and ack.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "The request goes out, 74 bytes, and Nina acknowledges it.",
              "voice": "The request goes out, seventy-four bytes, and Nina acknowledges it.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The answer comes back, 936 bytes, and Anna acknowledges it.",
              "voice": "The answer comes back, nine hundred thirty-six bytes, and Anna acknowledges it.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Four packets close the trip. That makes 11 packets, and only 2 of them carry data.",
              "voice": "Four packets close the trip. That makes eleven packets, and only two of them carry data.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 4, "title": "A packet carries at most 1460 bytes of data",
         "chips": ["`mss` in the SYN", "MTU 1500, MSS 1460", "A big answer: many packets"],
         "show": BASE, "set": dict(START, got={"total": "936"}), "links": HIDE_D,
         "code": {"title": "tcpdump -r /tmp/get.pcap -nn", "lines": cut("box5",
             "Flags [S], seq 3544895846, win 64240",
             "options [mss 1460,...]",
             "Flags [S.], seq 2680930432, ack 3544895847",
             "options [mss 65495,...]")},
         "beats": [
             {"say": "Why packets at all? Each link has a limit on the size of one frame.",
              "mark": ["box"]},
             {"say": "The card of the box has an MTU of 1500: at most 1,500 bytes after the Ethernet header.",
              "voice": "The card of the box has an MTU of one thousand five hundred: at most one thousand five hundred bytes after the Ethernet header.",
              "mark": ["anna"], "notes": [["left", "MTU 1500", "plain"]]},
             {"say": "So the largest segment, the MSS, is 1500 minus 20 minus 20: 1460 bytes. The SYN of Anna says `mss 1460`.",
              "voice": "So the largest segment, the MSS, is one thousand five hundred minus twenty minus twenty: one thousand four hundred sixty bytes. The syn of Anna says MSS one thousand four hundred sixty.",
              "mark": ["sent"], "line": [0, 1], "notes": [["left", "MSS 1460 = 1500 - 20 - 20", "plain"]]},
             {"say": "Nina says `mss 65495`. The box reaches the internet through Docker Desktop, so the far end is no plain Ethernet card.",
              "voice": "Nina says MSS sixty-five thousand four hundred ninety-five. The box reaches the internet through Docker Desktop, so the far end is no plain Ethernet card.",
              "mark": ["nina"], "line": [2, 3], "notes": [["right", "mss 65495: not Ethernet", "plain"]]},
         ]},
        {"part": 4, "title": "The code sees one stream, and write() promises nothing",
         "chips": ["`write()` and `read()` on a socket", "TCP numbers each byte", "`write()` returns before arrival"],
         "show": BASE, "set": dict(START, got={"total": "936"}), "links": HIDE_D,
         "code": {"title": "tcpdump -r /tmp/get.pcap -nn", "lines": cut("box5",
             "Flags [P.], seq 1:75, ack 1",
             "Flags [.], ack 75",
             "Flags [P.], seq 1:937, ack 75",
             "Flags [.], ack 937")},
         "beats": [
             {"say": "TCP numbers each byte. The request is bytes 1 to 74, and Nina answers `ack 75`: the next byte that she expects.",
              "voice": "TCP numbers each byte. The request is bytes one to seventy-four, and Nina answers ack seventy-five: the next byte that she expects.",
              "mark": ["got"], "line": [0, 1], "move": [[A_B, "req", 0], [B_N, "req", 700], [B_N, "ping", 1500, "back"], [A_B, "ping", 2200, "back"]]},
             {"say": "TCP sends again what is lost. The code of Anna sees none of the packets.",
              "voice": "TCP sends again what is lost. The code of Anna sees none of the packets.",
              "mark": ["box"], "line": [2, 3]},
             {"say": "The code sees one stream of bytes. One `read()` can return a part of a message, or the end of one and the start of the next.",
              "voice": "The code sees one stream of bytes. One read can return a part of a message, or the end of one and the start of the next.",
              "mark": ["nina"], "notes": [["right", "one stream of bytes", "plain"]]},
             {"say": "So each protocol on TCP marks the end of its messages. HTTP does it with `Content-Length` or with chunks.",
              "voice": "So each protocol on TCP marks the end of its messages. H T T P does it with content length or with chunks.",
              "mark": ["nina"]},
             {"say": "When `write()` returns, the kernel only has a copy. Only an answer from Nina tells Anna that the letter arrived.",
              "voice": "When write returns, the kernel only has a copy. Only an answer from Nina tells Anna that the letter arrived.",
              "mark": ["anna"], "notes": [["left", "write() returns: only a copy", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, curl, tcpdump, Gradle", "12 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("text box1 box2 box4 box5 task dec",
             "docker compose -f env/labbox.yml run --rm box",
             "curl -s -o /dev/null -w \"$F\" https://example.com/",
             "tcpdump -r /tmp/get.pcap -nn",
             "exit",
             "cd labs",
             "./gradlew :net:test --tests 'sfz.net.l01.*'",
             "labs/net/src/main/kotlin/sfz/net/l01/Decapsulate.kt",
             "fun parseEthernet(frame: ByteArray): EthernetFrame {",
             "fun parseIpv4(packet: ByteArray): Ipv4Packet {",
             "fun parseTcp(segment: ByteArray): TcpSegment {",
             "fun ipv4Checksum(header: ByteArray): Int {",
             "fun decapsulate(frame: ByteArray): Layers {",
             "All 12 tests in DecapsulateTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box with Docker.",
              "line": [0]},
             {"say": "In the box, time your own request with `curl -w`, and read a capture with tcpdump.",
              "voice": "In the box, time your own request with curl dash W, and read a capture with TCP dump.",
              "line": [1, 2]},
             {"say": "Then leave the box and run the lab tests with Gradle. On the test Mac, all 12 tests failed at first.",
              "voice": "Then leave the box and run the lab tests with Gradle. On the test Mac, all twelve tests failed at first.",
              "line": [3, 4, 5]},
             {"say": "In `Decapsulate.kt`, write the three parsers, the checksum and `decapsulate`. Read each number with a `ByteBuffer`.",
              "voice": "In decapsulate dot K T, write the three parsers, the checksum and decapsulate. Read each number with a byte buffer.",
              "line": [6, 7, 8, 9, 10, 11]},
             {"say": "Run the tests until all 12 pass. With the reference answer, all 12 tests passed.",
              "voice": "Run the tests until all twelve pass. With the reference answer, all twelve tests passed.",
              "line": [12]},
         ]},
        {"part": 4, "title": "The next slow page, Anna measures first",
         "chips": ["One HTTP client for each service", "43 to 52 ms new, 12 to 15 ms reused", "A new client in each handler"],
         "show": BASE, "set": START, "links": HIDE_D,
         "code": {"title": "The fix, from the lesson", "lines": cut("text",
             "Make one client for the service,",
             "and let its pool keep the connections open.")},
         "beats": [
             {"say": "The next morning, a page is slow again. This time Anna measures before she blames Nina.",
              "mark": ["anna"], "set": {"watch": {"value": 1}}, "move": [[A_B, "req", 0], [B_N, "req", 1400]]},
             {"say": "A new HTTPS connection cost 43 to 52 ms. A request on an open connection cost 12 to 15 ms.",
              "voice": "A new H T T P S connection cost forty-three to fifty-two milliseconds. A request on an open connection cost twelve to fifteen.",
              "mark": ["watch"], "notes": [["top", "new 43-52 ms, reused 12-15", "mint"]]},
             {"say": "In your code, look for a new HTTP client in each request handler. Make one client, and let its pool keep the connections open.",
              "voice": "In your code, look for a new H T T P client in each request handler. Make one client, and let its pool keep the connections open.",
              "mark": ["anna"], "line": [0, 1], "notes": [["left", "one client, one pool", "mint"]]},
             {"say": "And when `write()` returns, wait for the answer of the other program before you call a payment done.",
              "voice": "And when write returns, wait for the answer of the other program before you call a payment done.",
              "mark": ["nina"], "notes": [["top", "an answer says done", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "ping"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            if bt.get("voice") and len(re.split(r"(?<=[.!?])\s+", bt["voice"])) != len(re.split(r"(?<=[.!?])\s+", bt["say"])):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have different sentence counts")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 and "=" not in n[1]:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
                if len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note over 44 characters: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif "show" in st and k not in st["show"] + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked but not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/net-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
