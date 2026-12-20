"""Lesson net-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net02.py

The running example: `client` (10.10.1.10) wants to send to `peer` (10.10.1.20) on the link `lan` of env/net.yml, and
knows only its IP address. Each number and each output comes from a run in Linux on the test Mac (Apple M2 Max, Docker
29.5.3), or from a source that the text names. The runs are listed in brief/retrofit/net-02.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, flow, figure

lab = "labs/net/src"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


NET = "docker compose -f env/net.yml"
RFC826 = "https://www.rfc-editor.org/rfc/rfc826.html"

# ------------------------------------------------------------------ part 1
S0 = """Read the first byte of a MAC address. Two of its bits tell you if it is one card or a group, and if a maker or software chose it.

A MAC address names a network card on one link. It has 48 bits, written as six bytes in hex. Each frame starts with the destination MAC and then the source MAC. A card keeps the frames for its own address, for the broadcast address `ff:ff:ff:ff:ff:ff` and for the groups that it listens to.

RFC 7042 gives the layout:

- The first 3 bytes are the OUI, a prefix that the IEEE Registration Authority gives to a maker. The maker numbers its cards with the other 3 bytes.
- Bit 0 of the first byte is the group bit (I/G). 0 is one card. 1 is a group of cards, such as multicast.
- Bit 1 is the local bit (U/L). With a 0, the owner of an OUI gave the address. With a 1, an administrator or a program chose it.

Software makes many cards. Docker makes a virtual card for each container, and nobody buys an OUI for it. So Docker sets the local bit and picks the other bits at random. A random local address must be unique on its own link only.

On the test Mac, two starts of the lab box gave two different MACs:

```text
fe:97:91:93:68:53    first octet 254  I/G bit: 0  U/L bit: 1
02:94:33:66:f7:06    first octet 2    I/G bit: 0  U/L bit: 1
```

The addresses changed, and the two bits stayed the same: one card, chosen by software. So a MAC is a poor id for a machine. A container that starts again has a new MAC, and a phone with private Wi-Fi addresses shows a different MAC to each network.

Next action: start the lab box, and read the two bits of your own MAC."""


def bits(wide):
    W, cw, gap = (700, 60, 6) if wide else (340, 34, 4)
    s = Svg(W, 150 if wide else 140, "The first byte fe of the MAC fe:97:91:93:68:53 is 1111 1110 in bits. Bit 0, the group bit, is 0: one "
                                     "card. Bit 1, the local bit, is 1: software chose the address.")
    s.text(W / 2, 18, "first byte fe = 1111 1110" if wide else "first byte fe", "cap mute")
    x0 = (W - (8 * cw + 7 * gap)) / 2
    for i, b in enumerate("11111110"):
        x = x0 + i * (cw + gap)
        hue = "acc" if i == 6 else ("lilac" if i == 7 else "stone")
        s.card(x, 30, cw, 40, b, hue)
    right = x0 + 8 * cw + 7 * gap
    s.text(right, 96, "bit 1, U/L = 1: software chose it" if wide else "U/L = 1: software chose it", "lbl", "end")
    s.text(right, 124, "bit 0, I/G = 0: one card" if wide else "I/G = 0: one card", "lbl", "end")
    return s.svg()


FIG0 = figure(
    "Two bits of the first byte say: one card, and a software address",
    "The first byte of one MAC of the lab box, in bits, from bit 7 on the left to bit 0 on the right.",
    bits(True), bits(False),
    "The MAC `fe:97:91:93:68:53` from a run on the test Mac. The bit names come from RFC 7042.")

TRY0 = sh("in the lab box", r"""
ip -br link show eth0
mac=$(cat /sys/class/net/eth0/address); echo $mac
o=$((16#${mac:0:2})); echo "first octet $o  I/G bit: $((o & 1))  U/L bit: $(((o >> 1) & 1))"
""")

# ------------------------------------------------------------------ part 2
S1 = """A switch learns the port of each MAC from the source address of the frames, and then sends each frame out of one port. A frame for an unknown MAC, or for the broadcast address, goes out of each port.

A link of many cards needs a switch. Without one, each card hears each frame, and only one card can send at a time. The switch has a table of MAC addresses, the FDB (forwarding database):

1. A frame comes in. The switch writes its source MAC and the port that it came from.
2. If the destination MAC is in the table, the switch sends the frame out of that port only.
3. If not, or if the destination is `ff:ff:ff:ff:ff:ff`, the switch floods it: out of each port except the port it came from.

The kernel docs give these rules for the Linux bridge, the software switch of Linux. Learning and flooding are on by default, and an entry stays for 300 seconds. On the test Mac, a new bridge in the lab box printed `ageing_time 30000`, in hundredths of a second. After one ping between two cards, `bridge fdb` listed the two MACs, each with its port.

The lab network runs on Docker bridge networks. The box listened on `peer` while `client` sent two pings to `router` and two to `10.10.1.99`, an address that nobody has. Peer printed four lines, all ARP broadcasts:

```text
0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.2 tell 10.10.1.10, length 28
0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.99 tell 10.10.1.10, length 28
```

The last line came three times, about one second apart. No ping reached peer: the switch sent each ping to the port of router only.

All the cards that one broadcast reaches form a broadcast domain. A router does not pass a broadcast on, so a large network is cut into subnets. The lesson on IP addresses and subnets explains them.

Next action: start the lab network, and listen on `peer` with the box."""


def sw_panel(bcast):
    def draw(s, x, y):
        s.card(x + 0, y + 50, 75, 40, "client", "sky")
        s.card(x + 95, y + 50, 80, 40, "switch", "stone")
        s.card(x + 195, y + 6, 125, 40, "router", "lilac")
        if bcast:
            s.card(x + 195, y + 96, 125, 46, "peer", "lilac", sub="gets a copy")
        else:
            s.card(x + 195, y + 96, 125, 46, "peer", "acc", sub="hears nothing")
        s.line(x + 77, y + 70, x + 91, y + 70, "ln", True)
        s.line(x + 177, y + 62, x + 191, y + 40, "ln", True)
        if bcast:
            s.line(x + 177, y + 78, x + 191, y + 102, "ln", True)
    return draw


L1 = ("Two versions of one switch. A broadcast from client goes out to router and to peer. A ping to the MAC of router "
      "goes to router only, and peer hears nothing.")
V1 = [("Broadcast, to ff:ff:ff:ff:ff:ff", sw_panel(True)), ("Ping, to the MAC of router", sw_panel(False))]
FIG1 = figure(
    "The switch floods a broadcast, and sends a frame for a known MAC to one port",
    "Where one frame from `client` goes, in the two cases. An arrow is the frame.",
    compare(L1, 150, *V1), compare(L1, 150, *V1, wide=False),
    "From tcpdump on `peer` in `env/net.yml`, in Linux on the test Mac: four ARP broadcasts arrived, and no ping.")

TRY1 = sh("two terminals, from the labs folder", r"""
docker compose -f env/net.yml up -d client peer router

# terminal 1: listen on peer
docker compose -f env/net.yml exec peer tcpdump -i eth0 -e -nn 'arp or icmp'

# terminal 2: forget the neighbours, then ping router and an address that nobody has
docker compose -f env/net.yml exec client ip neigh flush all
docker compose -f env/net.yml exec client ping -c 2 10.10.1.2
docker compose -f env/net.yml exec client ping -c 2 10.10.1.99
""")

# ------------------------------------------------------------------ part 3 (the video "arp" sits here)
S2 = """To find the MAC of 10.10.1.20, `client` broadcasts one ARP question to the link. Only the owner of that IP address answers, and it sends the answer to the MAC of `client` alone.

This is ARP, the Address Resolution Protocol of RFC 826. A file of IP and MAC pairs breaks at the first change: a new card, a new container, or a new owner of an address. A question at the moment of need is always correct.

The ARP message rides in an Ethernet frame with EtherType `0x0806`, not in IP. tcpdump printed `length 28` for each message. RFC 826 gives its fields in order. First come the hardware type (1 for Ethernet), the protocol type (`0x0800` for IPv4) and the two address lengths (6 and 4). Then come the operation (1 for a question, 2 for an answer) and the MAC and IP of the sender and of the target. In a question, the target MAC is all zeros. That empty field is the question.

On the test Mac, `client` emptied its cache and sent one ping to `peer`. Its capture showed this:

```text
2e:01:7c:79:cc:f0 > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.20 tell 10.10.1.10, length 28
be:b9:23:3a:87:27 > 2e:01:7c:79:cc:f0, ethertype ARP (0x0806), length 42: Reply 10.10.1.20 is-at be:b9:23:3a:87:27, length 28
```

The question was in the capture of `client` two times. The capture of `peer` in the switch box showed each question once.

Two rules of RFC 826 make ARP cheap:

1. The asker keeps the answer in its cache, which Linux calls the neighbour table. Then the next packets leave at once.
2. The target adds the asker to its own table, from the sender fields of the question. So `peer` can answer the ping with no question of its own. After the run, `peer` listed `10.10.1.10 dev eth0 lladdr 2e:01:7c:79:cc:f0 DELAY`.

ARP checks nothing. Any card on the link can answer for any IP address, and the asker takes the answer. ARP reaches one link only. For an address on another network, `client` asks for the MAC of the router.

Next action: open a shell on `client`, and run the box."""


def arp_msg(wide):
    s = Svg(700, 214, "Anatomy of the 28-byte ARP question: hardware type 1, protocol type 0x0800, lengths 6 and 4, operation 1, "
                      "sender MAC 2e:01:7c:79:cc:f0, sender IP 10.10.1.10, target MAC all zeros, target IP 10.10.1.20.") if wide else \
        Svg(340, 384, "Anatomy of the 28-byte ARP question: types, lengths, operation 1, the sender MAC and IP, and the target "
                      "MAC of zeros with the target IP 10.10.1.20.")
    if wide:
        s.text(350, 18, "one ARP question, 28 bytes", "cap mute")
        for i, (t, sub) in enumerate([("1", "hardware: Ethernet"), ("0x0800", "protocol: IPv4"), ("6, 4", "address lengths"), ("1", "operation: question")]):
            s.card(10 + i * 172, 30, 162, 50, t, "stone", sub=sub)
        s.card(10, 90, 334, 50, "2e:01:7c:79:cc:f0", "sky", sub="sender MAC, 6 bytes")
        s.card(356, 90, 334, 50, "10.10.1.10", "sky", sub="sender IP, 4 bytes")
        s.card(10, 150, 334, 50, "00:00:00:00:00:00", "acc", sub="target MAC: the question")
        s.card(356, 150, 334, 50, "10.10.1.20", "lilac", sub="target IP, 4 bytes")
        return s.svg()
    s.text(170, 16, "one ARP question, 28 bytes", "cap mute")
    rows = [("1, 0x0800", "types: Ethernet, IPv4", "stone"), ("6, 4", "address lengths", "stone"), ("1", "operation: question", "stone"),
            ("2e:01:7c:79:cc:f0", "sender MAC", "sky"), ("10.10.1.10", "sender IP", "sky"),
            ("00:00:00:00:00:00", "target MAC: the question", "acc"), ("10.10.1.20", "target IP", "lilac")]
    for i, (t, sub, hue) in enumerate(rows):
        s.card(20, 28 + i * 50, 300, 44, t, hue, sub=sub)
    return s.svg()


FIG2 = figure(
    "The ARP question carries the asker and a target MAC of zeros",
    "The fields of the question of `client`, in the order of RFC 826.",
    arp_msg(True), arp_msg(False),
    "The addresses come from the capture on `client` in Linux on the test Mac. The field order and the values 1, 0x0800, 6 and 4 come from RFC 826.")

TRY2 = sh("in a shell on client", r"""
ip neigh flush all
tcpdump -l -i eth0 -e -nn arp 2>/dev/null &
sleep 1; ping -c 1 10.10.1.20 > /dev/null; sleep 1
kill %1
ip neigh show
""")

# ------------------------------------------------------------------ part 4
S3 = """Linux trusts an ARP answer for 15 to 45 seconds. Then the entry is STALE, and at its next use the kernel checks the old MAC with a question to that one card.

An answer can stop being true at any moment. A card is changed, a virtual machine moves, or an IP address moves to a standby machine. So the neighbour table forgets on purpose. The `arp(7)` man page gives the rules and the defaults, and `sysctl` on `client` printed the same values:

- An entry is valid for a random time between half and one and a half times `base_reachable_time_ms`, which is 30000. That is 15 to 45 seconds.
- After that, the entry is STALE. The kernel still uses it.
- When the kernel sends to a STALE entry, it waits `delay_first_probe_time`, 5 seconds, for a sign of life, such as an ACK of TCP.
- Then it sends up to `ucast_solicit`, 3, questions to the old MAC. With no answer, the entry fails.

On the test Mac, the entry for `peer` was REACHABLE, and after 50 seconds with no traffic it was STALE.

An address that nobody has fails faster. The ping to 10.10.1.99 printed this:

```text
From 10.10.1.10 icmp_seq=1 Destination Host Unreachable
From 10.10.1.10 icmp_seq=2 Destination Host Unreachable
From 10.10.1.10 icmp_seq=3 Destination Host Unreachable
```

Read the `From` address: it is the address of `client` itself. No other machine said anything. The kernel broadcast its questions about one second apart, heard nothing, and marked the entry `FAILED`.

A failover cannot wait 45 seconds. When a standby machine takes a floating IP, it broadcasts an ARP message about its own address. RFC 5227 calls it an ARP announcement, the packet that many engineers call gratuitous ARP. Each machine with an entry for that IP takes the new MAC at once, by the update rule of RFC 826.

Next action: run the box on `client`, and watch the entry for `peer` change state."""

FIG3 = figure(
    "An old entry is checked with a question to one card before the kernel drops it",
    "The states of one entry of the neighbour table, from left to right.",
    flow("Flow in five states: REACHABLE for 15 to 45 seconds, STALE but still used, DELAY of 5 seconds for a sign of life, "
         "PROBE with up to 3 questions to the old MAC, and FAILED when no answer comes.",
         [("REACHABLE", "15 to 45 s", "mint"), ("STALE", "still used", "butter"), ("DELAY", "5 s", "stone"),
          ("PROBE", "3 questions", "acc"), ("FAILED", "no answer", "stone")]),
    flow("Flow: REACHABLE for 15 to 45 seconds, STALE, DELAY of 5 seconds, PROBE with up to 3 questions to the old MAC, FAILED.",
         [("REACHABLE", "trusted for 15 to 45 s", "mint"), ("STALE", "still used", "butter"), ("DELAY", "5 s for a sign of life", "stone"),
          ("PROBE", "up to 3 questions to the old MAC", "acc"), ("FAILED", "no answer", "stone")], wide=False),
    "The times are the defaults of arp(7), and `sysctl` printed them on the test Mac. An answer in PROBE makes the entry REACHABLE again. The runs showed REACHABLE, STALE, DELAY and FAILED.")

TRY3 = sh("in a shell on client", r"""
ip neigh show; sleep 50; ip neigh show
ping -c 3 10.10.1.99
ip neigh show 10.10.1.99
sysctl net.ipv4.neigh.eth0.base_reachable_time_ms net.ipv4.neigh.eth0.delay_first_probe_time net.ipv4.neigh.eth0.ucast_solicit
""")

L = {
 "id": "net-02",
 "format": 2,
 "title": "The link layer: Ethernet, MAC addresses and ARP",
 "minutes": 0,
 "goal": "By the end, you can read the two flag bits of a MAC address and say what a switch does with each frame. You can also follow one ARP exchange, and read `Destination Host Unreachable` from your own address.",
 "before": [
  {"id": "net-01", "idea": "A frame carries the MAC of the next card on the link, and the IP header carries the far computer."}
 ],
 "warmup": {
  "q": "`client` pings 10.10.1.99 on its own link, and no machine has that address. Ping prints `Destination Host Unreachable`. Which address is in the `From` part of that line?",
  "options": ["10.10.1.99, the address that it pinged", "10.10.1.2, the router of the link",
              "10.10.1.10, the address of client itself", "No address: ping prints a timeout"],
  "answer": 2,
  "why": "On the test Mac, each line was `From 10.10.1.10 icmp_seq=1 Destination Host Unreachable`. No machine answered the ARP question, so the kernel of `client` made the error itself."
 },
 "sections": [
  {"h": "A name for each card on the link: reading a MAC address", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 7042: IANA Considerations and IETF Protocol Usage for IEEE 802 Parameters", "url": "https://www.rfc-editor.org/rfc/rfc7042.html", "kind": "docs"}],
   "try": {"title": "Read the two bits of your MAC", "minutes": 3,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`. Run the three lines of the box.",
              "Type `exit`, start the box again, and run the lines again.",
              "Before the second run, predict: the same MAC, or a new one? The same two bits?"],
    "code": TRY0,
    "expect": "On the test Mac, two runs:\n\n```text\neth0@if284       UP             fe:97:91:93:68:53 <BROADCAST,MULTICAST,UP,LOWER_UP>\nfe:97:91:93:68:53\nfirst octet 254  I/G bit: 0  U/L bit: 1\n\neth0@if286       UP             02:94:33:66:f7:06 <BROADCAST,MULTICAST,UP,LOWER_UP>\n02:94:33:66:f7:06\nfirst octet 2  I/G bit: 0  U/L bit: 1\n```\n\nA new MAC in each run, and the same two bits. Your MACs can be different."}},
  {"h": "A switch learns where each card sits, so frames stop going everywhere", "body": S1, "figure": FIG1,
   "refs": [{"title": "Linux kernel docs: Ethernet Bridging", "url": "https://docs.kernel.org/networking/bridge.html", "kind": "docs"}],
   "try": {"title": "Listen on a third machine", "minutes": 4,
    "steps": ["From the `labs` folder, start `client`, `peer` and `router` with the first line of the box.",
              "In terminal 1, start tcpdump on `peer`.",
              "In terminal 2, run the three lines. Predict first: which of these packets does `peer` see?",
              "Stop tcpdump with Ctrl-C. Keep the network for the next boxes."],
    "code": TRY1,
    "expect": "Peer prints four ARP lines and no ping. On the test Mac:\n\n```text\n0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.2 tell 10.10.1.10, length 28\n0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.99 tell 10.10.1.10, length 28\n0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.99 tell 10.10.1.10, length 28\n0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.99 tell 10.10.1.10, length 28\n```\n\nThe two pings to `router` got answers, and `peer` saw none of the four ping packets. Your MACs can be different."}},
  {"h": "ARP: asking the whole link who owns an IP address", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 826: An Ethernet Address Resolution Protocol", "url": RFC826, "kind": "docs"}],
   "try": {"title": "Watch one ARP exchange", "minutes": 4,
    "steps": ["Open a shell on `client`: `docker compose -f env/net.yml exec client bash`.",
              "Run the lines of the box. They empty the cache, capture ARP during one ping, and show the cache.",
              "Type `exit`. Predict: does `peer` know the MAC of `client`? Check with `docker compose -f env/net.yml exec peer ip neigh show`."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\n2e:01:7c:79:cc:f0 > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.20 tell 10.10.1.10, length 28\n2e:01:7c:79:cc:f0 > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 10.10.1.20 tell 10.10.1.10, length 28\nbe:b9:23:3a:87:27 > 2e:01:7c:79:cc:f0, ethertype ARP (0x0806), length 42: Reply 10.10.1.20 is-at be:b9:23:3a:87:27, length 28\n\n10.10.1.20 dev eth0 lladdr be:b9:23:3a:87:27 REACHABLE\n```\n\n`peer` shows `10.10.1.10 dev eth0 lladdr 2e:01:7c:79:cc:f0 DELAY`: it learned `client` from the question. Your MACs can be different."}},
  {"h": "When the answer goes out of date: expiry, probes and announcements", "body": S3, "figure": FIG3,
   "refs": [{"title": "arp(7): Linux ARP kernel module", "url": "https://man7.org/linux/man-pages/man7/arp.7.html", "kind": "docs"},
            {"title": "RFC 5227: IPv4 Address Conflict Detection", "url": "https://www.rfc-editor.org/rfc/rfc5227.html", "kind": "docs"}],
   "try": {"title": "Watch an entry go stale", "minutes": 3,
    "steps": ["Open a shell on `client` again, and run the first line. It waits 50 seconds.",
              "Run the ping to 10.10.1.99. Read the address in `From`.",
              "Run the last two lines, and compare the values with the list of the part. Then stop the network: `docker compose -f env/net.yml down`."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\n10.10.1.20 dev eth0 lladdr 0e:ff:99:bc:74:b0 REACHABLE\n10.10.1.20 dev eth0 lladdr 0e:ff:99:bc:74:b0 STALE\nFrom 10.10.1.10 icmp_seq=1 Destination Host Unreachable\nFrom 10.10.1.10 icmp_seq=2 Destination Host Unreachable\nFrom 10.10.1.10 icmp_seq=3 Destination Host Unreachable\n10.10.1.99 dev eth0 FAILED\n```\n\n`sysctl` prints 30000, 5 and 3. Your MACs can be different."}}
 ],
 "analogy": "You join a new office and must give a paper to Priya, but you do not know her desk. You call across the floor: \"Priya, where do you sit?\" Everybody hears it, and only Priya waves. You write her desk on a sticky note, and she also notes yours. After some weeks you check again, because people change desks. The picture breaks on trust: anybody can wave and say \"I am Priya\", and ARP takes that answer with no check.",
 "in_your_world": "You meet ARP when a failover works at once for some clients and after 45 seconds for others. The fast clients took the announcement. When `ping` prints `Destination Host Unreachable` from your own address, the problem is on your link.",
 "mistake": "The usual mistake is to read `Destination Host Unreachable` as a router or firewall problem. Read the `From` address first. If it is your own address, no machine answered ARP, and the problem is on your own link. Check `ip neigh show` for a FAILED entry, and check the address and the network of the target.",
 "worked": {
  "title": "Diagnose `Destination Host Unreachable` from client",
  "steps": [
   {"say": "A program on `client` cannot reach 10.10.1.99. The errors come from 10.10.1.10, the address of `client`. So no other machine answered.", "lang": "text",
    "code": "$ ping -c 3 10.10.1.99\nFrom 10.10.1.10 icmp_seq=1 Destination Host Unreachable\nFrom 10.10.1.10 icmp_seq=2 Destination Host Unreachable\nFrom 10.10.1.10 icmp_seq=3 Destination Host Unreachable"},
   {"say": "Look at the neighbour table. FAILED means that the kernel asked and nobody answered.", "lang": "text",
    "code": "$ ip neigh show 10.10.1.99\n10.10.1.99 dev eth0 FAILED"},
   {"say": "Look at the wire from `peer`. Three ARP broadcasts about one second apart, and no answer.", "lang": "text",
    "code": "03:13:38.290978 0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff ... Request who-has 10.10.1.99 tell 10.10.1.10\n03:13:39.319300 0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff ... Request who-has 10.10.1.99 tell 10.10.1.10\n03:13:40.333898 0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff ... Request who-has 10.10.1.99 tell 10.10.1.10"},
   {"say": "So the problem is on the link. The machine is off, is on another link, or has another address. For an address on another network, the question is for the router, and the same error means that the router did not answer.", "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Build an ARP cache that follows RFC 826",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l02/MacAddress.kt", f"{lab}/main/kotlin/sfz/net/l02/ArpPacket.kt", f"{lab}/main/kotlin/sfz/net/l02/ArpCache.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 tests failed. Two decode a recorded question and answer in `src/test/resources/sfz/net/l02/`.",
   "In `MacAddress.kt`, write `isBroadcast`, `isMulticast` and `isLocallyAdministered`. Each one tests `bits` or `firstOctet`.",
   "In `ArpPacket.kt`, write `decode`, the mirror of `encode`. Check the two types and the two lengths first.",
   "In `ArpCache.kt`, write `lookup` with its time limit. Then write `receive` with the four rules of its comment, in the order of RFC 826.",
   "Run the tests until all 16 pass. Then read the names of the tests in `ArpCacheTest`: they give the rules of RFC 826."
  ],
  "hints": [
   "`firstOctet and 0x01 != 0` means `(firstOctet and 0x01) != 0`: in Kotlin, `and` binds tighter than `!=`.",
   "In `receive`, check the table with `table[packet.senderIp]`, not with `lookup()`. An old entry is still in the table, and it still gets the update.",
   "`lookup` rejects an entry when `clock() - updatedAt` equals the time limit, not only when it is greater."
  ],
  "done_when": "All 16 tests in `MacAddressTest`, `ArpPacketTest` and `ArpCacheTest` pass."
 },
 "drill": {
  "title": "Write the exchange from memory",
  "minutes": 4,
  "prompt": "Machine A (10.10.1.10, MAC `aa:..`) pings machine B (10.10.1.20, MAC `bb:..`) on one switch. All caches are empty. Write each frame until the first ping leaves: its Ethernet destination, its ARP fields, and the cache of each machine after it.",
  "answer": {"lang": "text",
             "src": "1. aa:.. > ff:ff:ff:ff:ff:ff   ARP question: who-has 10.10.1.20 tell 10.10.1.10\n   fields: sender aa:.. / 10.10.1.10, target 00:00:00:00:00:00 / 10.10.1.20\n   switch: learns the port of aa:.., floods the frame\n   A: empty, the ping waits     B: 10.10.1.10 at aa:.. (from the question)\n\n2. bb:.. > aa:..   ARP answer: 10.10.1.20 is-at bb:..\n   switch: learns the port of bb:.., sends the frame to the port of A only\n   A: 10.10.1.20 at bb:..       B: no change\n\n3. aa:.. > bb:..   the ping, in an IPv4 packet\n"}
 },
 "recap": [
  "A MAC address names one card on one link. Two bits of its first byte say one card or a group, and maker or software.",
  "A switch learns the port of each source MAC and sends a frame to one port, but it floods broadcasts and unknown MACs.",
  "ARP finds a MAC with one broadcast question and one direct answer, and the target learns the asker from the question.",
  "Linux trusts an answer for 15 to 45 seconds and then checks the old MAC, and a moved IP is announced at once."
 ],
 "quiz": [
  {"q": "A MAC address starts with `fe`. What do the two low bits of that byte say?",
   "options": ["A group address that a maker chose", "One card, with an address that software chose",
               "One card, with an address from a maker", "The broadcast address of the link"],
   "answer": 1,
   "why": "`fe` is 1111 1110. Bit 0, the group bit, is 0: one card. Bit 1, the local bit, is 1: a local administrator or a program chose it, as Docker does."},
  {"q": "A switch starts with an empty table, and A sends a frame to the MAC of B. What does the switch do?",
   "options": ["It drops the frame, because B is unknown", "It asks ARP for the port of B",
               "It sends the frame out of each port except the port of A", "It keeps the frame until B sends something"],
   "answer": 2,
   "why": "A switch floods a frame for an unknown MAC. It learns the port of A from the source MAC. When B answers, it learns the port of B, and the next frames go to one port."},
  {"q": "`client` pings `peer` for the first time on one link. How many ARP messages go before the first echo reply leaves `peer`?",
   "options": ["Two: the question of client and the answer of peer", "Four: each side asks and answers",
               "One: the answer of peer", "None: the switch knows the MACs"],
   "answer": 0,
   "why": "`peer` adds the sender of the question to its own table, by RFC 826. So it can send the echo reply with no question of its own. On the test Mac, `peer` listed `client` as DELAY after the ping."},
  {"q": "A database moves its floating IP to the standby machine. Some clients reach the new machine at once, and some only after 30 seconds or more. What did the new machine forget to do?",
   "options": ["Change its MAC to the old MAC", "Wait 45 seconds before it took the address",
               "Send a ping to each client", "Broadcast an ARP announcement of the address"],
   "answer": 3,
   "why": "With an announcement, each machine with an entry for the IP takes the new MAC at once. Without one, a client keeps the old MAC until its entry goes stale and a probe to the old card fails."},
  {"q": "A packet for 10.10.2.20 leaves `client`, and the route is `via 10.10.1.2`. Which IP address does the ARP question of `client` ask about?",
   "options": ["10.10.2.20, the server", "10.10.1.2, the router", "10.10.1.10, client itself", "None: ARP does not run for another network"],
   "answer": 1,
   "why": "ARP reaches one link only. The frame goes to the next card on the link, the router, so `client` asks for the MAC of 10.10.1.2. The IP header still names 10.10.2.20.",
   "from": "net-01"}
 ],
 "terms": [
  {"term": "MAC address", "plain": "The 48-bit address of a network card on one link."},
  {"term": "Local bit (U/L)", "plain": "Bit 1 of the first byte of a MAC: 1 means that software or an administrator chose the address."},
  {"term": "Switch", "plain": "A box that learns the port of each MAC and sends each frame to the right port."},
  {"term": "Flooding", "plain": "A switch sends a frame out of each port, for a broadcast or an unknown MAC."},
  {"term": "Broadcast domain", "plain": "All the cards that one broadcast reaches: in practice, one subnet."},
  {"term": "ARP", "plain": "The protocol that finds the MAC of an IP address on the same link."},
  {"term": "Neighbour table", "plain": "The ARP cache of Linux, shown by `ip neigh`."},
  {"term": "ARP announcement", "plain": "A broadcast in which a machine states its own IP and MAC, also called gratuitous ARP."}
 ],
 "explain_back": {
  "prompt": "A teammate sees `Destination Host Unreachable` from a container to a database on the same Docker network, and suspects a firewall. Explain what that line means and how to check.",
  "answer": "Read the `From` address first. If it is the address of the container, the kernel of the container made the error: it broadcast ARP questions for the database IP and got no answer. Check `ip neigh show` for a FAILED entry, then check that the database runs, has that IP address and is on the same network."
 },
 "deeper": {
  "minutes": 6,
  "body": "ARP checks nothing, so a machine on the link can answer for the IP of the router and get the traffic of its neighbours. That is ARP spoofing.\n\nRFC 5227 also defines the ARP probe: before a machine takes an address, it asks for it with a sender IP of zeros. An answer means that another machine has the address already."
 },
 "sources": [
  {"title": "RFC 826: An Ethernet Address Resolution Protocol", "url": RFC826},
  {"title": "RFC 5227: IPv4 Address Conflict Detection", "url": "https://www.rfc-editor.org/rfc/rfc5227.html"},
  {"title": "RFC 7042: IEEE 802 parameters", "url": "https://www.rfc-editor.org/rfc/rfc7042.html"},
  {"title": "arp(7) man page", "url": "https://man7.org/linux/man-pages/man7/arp.7.html"},
  {"title": "Linux kernel docs: Ethernet Bridging", "url": "https://docs.kernel.org/networking/bridge.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/net02_stage.py), added by another agent
from net02_stage import STAGE
L["stage"] = STAGE

VIDEO_MIN = 4.0
words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"]) + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + 1 \
    + L["drill"]["minutes"] + VIDEO_MIN
L["minutes"] = int(5 * round(t / 5))
out = ROOT / "content/lessons/net-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
