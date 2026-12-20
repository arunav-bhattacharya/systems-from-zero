#!/usr/bin/env python3
"""The story video of net-04, "Routing, ICMP and traceroute": writes content/story/net-04.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/net04_stage.py): the same courier between depots, the same people and
the same objects, and it plays alone.

The plan:
- The place: the courier between depots. Anna at the client office sends a box to Nina at the ledger office, 10.10.4.40, through Ben's depot (router), a tunnel and depot 2 (router2). A national hub (the gateway of Docker) stands behind Ben.
- The people: Anna sends (client), Ben works at the first depot (router), Nina gets the box (ledger). Depot 2 and the hub have no names.
- The stake: the box for Nina goes to the hub, the wrong way, and later a big file from Nina hangs at 0 bytes.
- Steps 1 to 4 (part 1): the place and the stake; three lines of Anna's list fit 10.10.1.20, the first fit fails, the /24 wins; RoutingTable.lookup and RFC 4632; each depot decides alone, and Ben's default sends the box for dc to the hub (ip route get).
- Steps 5 to 8 (part 2): a loop between Ben and depot 2; the TTL drops by one at each depot (tcpdump on router2: 4, 3, 2, 1, the same IP id); Ben reports Time to live exceeded with ICMP, protocol 1, 8 bits, 255, Linux 64, 63 crossings in 0.13 ms; Node.handle and its six checks in order (a large code step).
- Steps 9 to 12 (part 3): probes with TTL 1, 2, 3 draw the path, and the first trace shows the hub and stars; a sequence diagram of the trace after Ben's new line (Time Exceeded, Time Exceeded, Port Unreachable); Traceroute.kt matches the answer by the port; stars do not prove a dead depot.
- Steps 13 to 19 (part 4): the small page arrives and the file of 300,000 bytes hangs; the tunnel MTU 1400, full boxes of 1,500 with DF, the note that a firewall drops; a sequence diagram of path MTU discovery; without the rule, 300000 bytes and mtu 1400 for 599 s (mtu_expires 600); ping -M do and tracepath; how to do it; the return.
- The first fix that fails: take the first line that fits. The first fit is the default, so the box goes to the hub.
- The turn: the most exact line wins, Ben gets the line for dc, the TTL ends a loop, and the reports of dead boxes draw the path.
- The real thing: ip route and ip route get output, RoutingTable.lookup, the tcpdump of router2, Node.handle, Traceroute.kt, the traces, curl, ip route get on ledger, ping -M do and tracepath, in code panels.
- The cost or the limit: a loop with steady traffic fills the link; stars can hide a depot that forwards; a firewall that drops each ICMP message breaks path MTU discovery, and big downloads hang while small checks pass.
- The return: Ben's list has the line for dc and no rule drops the note, so the box and the big file arrive. In your code, look for the line that the kernel uses (ip route get), the hop where the path leaves (traceroute -n), and a blocked ICMP message when small requests work and a big one hangs.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net04_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
RAW = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-01/n4")
LESSON = json.loads((ROOT / "content/lessons/net-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "table": (LAB / "solution/kotlin/sfz/net/l04/RoutingTable.kt").read_text(),
    "router": (LAB / "solution/kotlin/sfz/net/l04/Router.kt").read_text(),
    "trace": (LAB / "solution/kotlin/sfz/net/l04/Traceroute.kt").read_text(),
    "tests": "\n".join(f.read_text() for f in (LAB / "test/kotlin/sfz/net/l04").glob("*.kt")),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"], ensure_ascii=False)).replace("`", ""),
    "files": "\n".join(LESSON["lab"]["files"]) + "\n" + LESSON["lab"]["run"],
    "measured": (ROOT / "brief/retrofit/net-04.md").read_text(),
}
if RAW.exists():   # the raw measured output, when this computer still has it
    for f in RAW.glob("*.txt"):
        SRC["raw_" + f.stem] = f.read_text()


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


A_B, B_H, B_D, D_N = "ab", "bh", "bd", "dn"
ALL = ["ben", "hub", "rb", "anna", "d2", "nina", "ra", "gate"]
OLD = ["/0 hub", "", ""]
LOOP = ["/0 hub", "9.0/24 d2", ""]
NEW = ["/0 hub", "/24 dc", ""]
START = {"rb": {"rows": OLD}, "gate": {"state": "open"}}
FIXED = {"rb": {"rows": NEW}, "gate": {"state": "open"}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_TRACE = seq(["Anna", "Ben", "Depot 2", "Nina"], [
    {"from": "Anna", "to": "Ben", "label": "TTL 1, port 33434"},
    {"from": "Ben", "to": "Anna", "label": "Time Exceeded", "kind": "reply"},
    {"from": "Anna", "to": "Depot 2", "label": "TTL 2, port + 1"},
    {"from": "Depot 2", "to": "Anna", "label": "Time Exceeded", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "TTL 3, port + 2"},
    {"from": "Nina", "to": "Anna", "label": "Port Unreachable", "kind": "reply"},
], label="Traceroute: each probe dies one router further, and the destination answers Port Unreachable")

SEQ_PMTU = seq(["Anna", "Depot 2", "Nina"], [
    {"from": "Anna", "to": "Nina", "label": "GET settlement.csv"},
    {"from": "Nina", "to": "Depot 2", "label": "1,500 bytes, DF set"},
    {"from": "Depot 2", "to": "Nina", "label": "Frag needed, mtu 1400", "kind": "reply"},
    {"from": "Nina", "to": "Anna", "label": "boxes of 1,400 bytes"},
], label="Path MTU discovery: a full packet with DF, Fragmentation Needed with the next MTU, then smaller packets")

STORY = {
    "slug": "net-04", "lesson": "net-04", "section": 0,
    "title": "A box between depots: routes, TTL, traceroute and the path MTU",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: the most exact line wins
        {"part": 0, "title": "A box for Nina goes the wrong way",
         "chips": ["`client` sends to `ledger`", "Anna, Ben's depot, a tunnel, depot 2", "The box goes to the hub"],
         "show": ALL, "set": START,
         "beats": [
             {"say": "Anna works at the client office. She sends a box to Nina at the ledger office, 10.10.4.40.",
              "voice": "Anna works at the client office. She sends a box to Nina at the ledger office, ten dot ten dot four dot forty.",
              "mark": ["anna"], "notes": [["top", "client to ledger, 10.10.4.40", "sand"]]},
             {"say": "The box goes through Ben's depot, a tunnel and depot 2. Ben works at the first depot.",
              "voice": "The box goes through Ben's depot, a tunnel and depot two. Ben works at the first depot.",
              "mark": ["ben"], "move": [[A_B, "req", 0], [B_D, "req", 1000], [D_N, "req", 2000]]},
             {"say": "In the code, a depot is a router, and the box is an IP packet. Nina's office is the ledger server.",
              "mark": ["d2"], "notes": [["top", "a depot is a router", "sand"]]},
             {"say": "Today the box goes to the national hub, the wrong way. Later, a big file from Nina stops at zero bytes.",
              "mark": ["hub"], "move": [[A_B, "req", 0], [B_H, "req", 900]],
              "notes": [["top", "the wrong way: the hub", "danger"]]},
             {"say": "Make a guess: who picks the way of the box?",
              "mark": ["ra"]},
         ]},
        {"part": 0, "title": "Three lines fit, and the most exact one wins",
         "chips": ["`ip route` on `client`", "The /24 beats the /16 and the /0", "The first fit is the default"],
         "show": ALL, "set": START,
         "code": {"title": "ip route on client", "lines": cut("box1",
             "default via 10.10.1.1 dev eth0",
             "10.10.0.0/16 via 10.10.1.2 dev eth0",
             "10.10.1.0/24 dev eth0 proto kernel ...",
             "10.10.2.0/24 via 10.10.1.2 dev eth0")},
         "beats": [
             {"say": "Anna keeps a list of routes with four lines. Each line names a block of addresses and the next depot.",
              "mark": ["ra"], "line": [0, 1, 2, 3], "notes": [["left", "Anna's list of routes", "sand"]]},
             {"say": "Take a box for 10.10.1.20, a desk in her own office. It fits three lines: /0, /16 and /24.",
              "voice": "Take a box for ten dot ten dot one dot twenty, a desk in her own office. It fits three lines: slash zero, slash sixteen and slash twenty-four.",
              "mark": ["ra"], "line": [0, 1, 2]},
             {"say": "A first fix: take the first line that fits. That line is the default, and the box goes to the hub.",
              "mark": ["hub"], "line": [0], "move": [[A_B, "req", 0], [B_H, "req", 900]],
              "notes": [["top", "first fit: the hub, wrong", "danger"]]},
             {"say": "The kernel takes the /24, the line with the most bits. The box stays in the office, with no via.",
              "voice": "The kernel takes the slash twenty-four, the line with the most bits. The box stays in the office, with no via.",
              "mark": ["ra"], "line": [2], "notes": [["left", "10.10.1.20 dev eth0: the /24", "mint"]]},
             {"say": "This rule is longest prefix match. The longest prefix describes the destination with the most bits.",
              "mark": ["ra"], "line": [2], "notes": [["top", "longest prefix match", "sand"]]},
         ]},
        {"part": 0, "title": "The lookup keeps each fit and takes the longest",
         "chips": ["`RoutingTable.lookup`", "`filter`, then `maxByOrNull`", "The order of lines does not matter"],
         "show": ALL, "set": START,
         "code": {"title": "RoutingTable.kt", "lines": cut("table tests",
             "fun lookup(dst: Int): Route? =",
             "  routes.filter { dst in it.prefix }",
             "    .maxByOrNull { it.prefix.length }",
             "",
             "`the most specific matching route wins`",
             "`the order of the lines does not matter`",
             "`a host route beats everything`")},
         "beats": [
             {"say": "In the lab, you write this rule in Kotlin. `filter` keeps each route that contains the destination.",
              "voice": "In the lab, you write this rule in Kotlin. Filter keeps each route that contains the destination.",
              "mark": ["ra"], "line": [0, 1]},
             {"say": "`maxByOrNull` takes the route with the longest prefix. So the order of the lines does not matter.",
              "voice": "Max by or null takes the route with the longest prefix. So the order of the lines does not matter.",
              "mark": ["ra"], "line": [2, 5]},
             {"say": "RFC 4632 states the same rule for the whole internet: the longest match wins.",
              "voice": "R F C four thousand six hundred thirty-two states the same rule for the whole internet: the longest match wins.",
              "mark": ["ra"], "line": [4]},
             {"say": "For Nina at 10.10.4.40, only the /0 and the /16 fit. The /16 wins, so the box goes to Ben.",
              "voice": "For Nina at ten dot ten dot four dot forty, only slash zero and slash sixteen fit. Slash sixteen wins, so the box goes to Ben.",
              "mark": ["ben"], "move": [[A_B, "req", 0]], "notes": [["top", "10.10.4.40 via 10.10.1.2", "plain"]]},
             {"say": "And 1.1.1.1 fits only the /0, so it goes to the hub.",
              "voice": "And one dot one dot one dot one fits only slash zero, so it goes to the hub.",
              "mark": ["hub"], "move": [[A_B, "req", 0], [B_H, "req", 900]]},
         ]},
        {"part": 0, "title": "Ben decides alone, and his list knows no dc",
         "chips": ["`ip route get` on `client` and `router`", "Each router decides from the destination",
                   "`router`: 10.10.4.40 via the hub"],
         "show": ALL, "set": START,
         "code": {"title": "ip route get: client, then router", "lines": cut("box1",
             "10.10.1.20 dev eth0 src 10.10.1.10 uid 0",
             "10.10.4.40 via 10.10.1.2 dev eth0 ...",
             "1.1.1.1 via 10.10.1.1 dev eth0 ...",
             "",
             "10.10.4.40 via 10.10.1.1 dev eth0 ...")},
         "beats": [
             {"say": "`ip route get` asks the kernel which line it uses. On Anna's side, the three answers follow the rule.",
              "voice": "I P route get asks the kernel which line it uses. On Anna's side, the three answers follow the rule.",
              "mark": ["ra"], "line": [0, 1, 2]},
             {"say": "Now the box is at Ben's depot. Ben reads only the destination on the box.",
              "mark": ["ben"], "move": [[A_B, "req", 0]]},
             {"say": "Each depot decides alone. It does not know the full path, and it forgets the box after it sends it on.",
              "mark": ["ben"], "notes": [["top", "each router decides alone", "plain"]]},
             {"say": "In the code, that step is forwarding. The depot that gets the box next is the next hop.",
              "mark": ["d2"]},
             {"say": "But Ben's list has no line for `dc`, the ledger network. His default sends the box to the hub.",
              "voice": "But Ben's list has no line for D C, the ledger network. His default sends the box to the hub.",
              "mark": ["rb"], "line": [4], "move": [[A_B, "req", 0], [B_H, "req", 900]],
              "notes": [["top", "router: 10.10.4.40 via 10.10.1.1", "danger"]]},
         ]},
        # ================= part 2: a loop, and the TTL
        {"part": 1, "title": "Two depots send one block back and forth",
         "chips": ["`ip route add` on two routers", "Each points at the other", "Nothing in a table says stop"],
         "show": ALL, "set": {"rb": {"rows": LOOP}, "gate": {"state": "open"}},
         "code": {"title": "router, router2, then client", "lines": cut("box2",
             "ip route add 10.10.9.0/24 via 10.10.3.3",
             "ip route add 10.10.9.0/24 via 10.10.3.2",
             "ping -c 1 -t 5 10.10.9.9",
             "ping -c 1 10.10.9.9")},
         "beats": [
             {"say": "A loop is a second way to fail. In the lab, Ben sends the block 10.10.9.0/24 to depot 2.",
              "voice": "A loop is a second way to fail. In the lab, Ben sends the block ten dot ten dot nine dot zero slash twenty-four to depot two.",
              "mark": ["rb"], "line": [0], "move": [[B_D, "req", 0]], "notes": [["left", "Ben: 10.10.9.0/24 to depot 2", "plain"]]},
             {"say": "Depot 2 sends the same block back to Ben. Each depot thinks that the other is the way.",
              "voice": "Depot two sends the same block back to Ben. Each depot thinks that the other is the way.",
              "mark": ["d2"], "line": [1], "move": [[B_D, "req", 0, "back"]],
              "notes": [["right", "depot 2: back to Ben", "danger"]]},
             {"say": "Nothing in either list says stop. Anna sends one box into the loop: what stops it?",
              "mark": ["anna"], "line": [2], "move": [[A_B, "req", 0]]},
         ]},
        {"part": 1, "title": "Each depot lowers the TTL, and the box dies",
         "chips": ["tcpdump on `router2`", "TTL 4, 3, 2, 1, the same IP id", "A loop with traffic fills the link"],
         "show": ALL, "set": {"rb": {"rows": LOOP}, "gate": {"state": "open"}},
         "code": {"title": "tcpdump on router2", "lines": cut("raw_r2",
             "eth1  In  IP (tos 0x0, ttl 4, id 51460",
             "eth1  Out IP (tos 0x0, ttl 3, id 51460",
             "eth1  In  IP (tos 0x0, ttl 2, id 51460",
             "eth1  Out IP (tos 0x0, ttl 1, id 51460",
             "10.10.1.10 > 10.10.9.9: ICMP echo request")},
         "beats": [
             {"say": "Each box carries a counter: the time to live, or TTL. Each depot lowers it by one.",
              "voice": "Each box carries a counter: the time to live, or T T L. Each depot lowers it by one.",
              "mark": ["ben"], "notes": [["top", "TTL: time to live", "sand"]]},
             {"say": "Anna sends the box with TTL 5. Depot 2 sees it four times: 4, 3, 2 and 1.",
              "voice": "Anna sends the box with a T T L of five. Depot two sees it four times: four, three, two and one.",
              "mark": ["d2"], "line": [0, 1, 2, 3],
              "move": [[A_B, "req", 0], [B_D, "req", 700], [B_D, "req", 1500, "back"], [B_D, "req", 2300],
                       [B_D, "req", 3100, "back"]],
              "notes": [["right", "ttl 4, 3, 2, 1", "plain"]]},
             {"say": "The IP id stays 51460 in each copy. So it is one box, and not four.",
              "voice": "The I P id stays fifty-one thousand four hundred sixty in each copy. So it is one box, and not four.",
              "mark": ["d2"], "line": [0, 1, 2, 3, 4]},
             {"say": "With TTL 1, the box may not cross another link. Ben drops it.",
              "voice": "With a T T L of one, the box may not cross another link. Ben drops it.",
              "mark": ["ben"], "notes": [["left", "TTL 1: Ben drops it", "danger"]]},
         ]},
        {"part": 1, "title": "Ben writes back, and the address names the place",
         "chips": ["ICMP Time Exceeded", "From 10.10.1.2, then from 10.10.3.3", "TTL 64: 63 crossings in 0.13 ms"],
         "show": ALL, "set": {"rb": {"rows": LOOP}, "gate": {"state": "open"}},
         "code": {"title": "ping, then Router.kt", "lines": cut("box2 router",
             "From 10.10.1.2 icmp_seq=1 Time to live...",
             "From 10.10.3.3 icmp_seq=1 Time to live...",
             "",
             "if (packet.ttl <= 1) return error(",
             "    Icmp.TIME_EXCEEDED, 0, packet)")},
         "beats": [
             {"say": "Ben does not drop the box in silence. He sends Anna a report: Time to live exceeded.",
              "mark": ["ben"], "line": [0], "move": [[A_B, "back", 0, "back"]],
              "notes": [["top", "Time to live exceeded", "danger"]]},
             {"say": "In the code, the report is ICMP, the error and test messages of IP. It rides inside an IP packet, protocol 1.",
              "voice": "In the code, the report is I C M P, the error and test messages of I P. It rides inside an I P packet, protocol one.",
              "mark": ["ben"], "line": [3, 4], "notes": [["top", "ICMP: protocol 1", "plain"]]},
             {"say": "RFC 791 gives the TTL 8 bits, so 255 is the most. Linux starts it at 64.",
              "voice": "R F C seven hundred ninety-one gives the T T L eight bits, so two hundred fifty-five is the most. Linux starts it at sixty-four.",
              "mark": ["anna"]},
             {"say": "With TTL 64, the box crossed the tunnel 63 times in 0.13 ms. Then depot 2 wrote back.",
              "voice": "With sixty-four, the box crossed the tunnel sixty-three times in zero point one three milliseconds. Then depot two wrote back.",
              "mark": ["d2"], "line": [1], "move": [[B_D, "back", 0, "back"], [A_B, "back", 900, "back"]],
              "notes": [["right", "63 crossings in 0.13 ms", "plain"]]},
             {"say": "The address on the report tells Anna where the box died. Can she use that on purpose?",
              "mark": ["anna"]},
         ]},
        {"part": 1, "title": "Each router checks six things, in order",
         "chips": ["`Node.handle`", "Deliver, drop, TTL, route, MTU, forward", "TTL before the route lookup"],
         "flat": {"code": {"title": "Router.kt", "lines": cut("router",
             "fun handle(packet: Packet): Action {",
             "    if (owns(packet.dst)) return Deliver(packet)",
             "    if (!forwarding) return Drop",
             "    if (packet.ttl <= 1) return error(",
             "        Icmp.TIME_EXCEEDED, 0, packet)",
             "    val route = table.lookup(packet.dst)",
             "        ?: return error(Icmp.DEST_UNREACHABLE,",
             "            Icmp.NET_UNREACHABLE, packet)",
             "    val out = iface(route.dev)",
             "    if (packet.size > out.mtu) {",
             "        return error(Icmp.DEST_UNREACHABLE,",
             "            Icmp.FRAG_NEEDED, packet, out.mtu)",
             "    return Forward(packet.copy(ttl = packet.ttl - 1),",
             "        route.dev, route.via ?: packet.dst)")}},
         "beats": [
             {"say": "In the lab, each depot runs `Node.handle`. It checks six things in a fixed order.",
              "voice": "In the lab, each depot runs node dot handle. It checks six things in a fixed order.",
              "line": [0]},
             {"say": "A box for the depot itself is delivered first, also with TTL 1. A host never passes a box on.",
              "voice": "A box for the depot itself is delivered first, also with a T T L of one. A host never passes a box on.",
              "line": [1, 2]},
             {"say": "Then the TTL check: at 1 or less, the reply is Time Exceeded. It comes before the route lookup.",
              "voice": "Then the T T L check: at one or less, the reply is time exceeded. It comes before the route lookup.",
              "line": [3, 4]},
             {"say": "No route gives Net Unreachable. A box too big for the next link gives Fragmentation Needed, with that MTU.",
              "voice": "No route gives net unreachable. A box too big for the next link gives fragmentation needed, with that M T U.",
              "line": [5, 6, 7, 8, 9, 10, 11]},
             {"say": "Else the depot forwards a copy with the TTL one lower, to the next hop.",
              "voice": "Else the depot forwards a copy with the T T L one lower, to the next hop.",
              "line": [12, 13]},
         ]},
        # ================= part 3: traceroute
        {"part": 2, "title": "Boxes that die one depot further draw the path",
         "chips": ["traceroute from `client` to `ledger`", "Hop 1 Ben, hop 2 the hub, then stars",
                   "The path leaves at hop 2"],
         "show": ALL, "set": START,
         "code": {"title": "traceroute to ledger", "lines": cut("box3",
             "traceroute -n -w 1 -m 5 10.10.4.40",
             " 1  10.10.1.2  0.238 ms  0.187 ms  0.178 ms",
             " 2  10.10.1.1  0.168 ms  0.123 ms  0.110 ms",
             " 3  * * *")},
         "beats": [
             {"say": "Anna has an idea. She sends a box with TTL 1, then 2, then 3, on purpose.",
              "voice": "Anna has an idea. She sends a box with a T T L of one, then two, then three, on purpose.",
              "mark": ["anna"], "line": [0], "move": [[A_B, "req", 0], [A_B, "back", 900, "back"]]},
             {"say": "Each depot that drops a box writes back from its own address. The list of addresses is the path.",
              "mark": ["ben"]},
             {"say": "The first trace shows Ben at hop 1 and the hub at hop 2. Then come stars.",
              "voice": "The first trace shows Ben at hop one and the hub at hop two. Then come stars.",
              "mark": ["hub"], "line": [1, 2, 3], "move": [[A_B, "req", 0], [B_H, "req", 800], [B_H, "back", 1600, "back"]],
              "notes": [["top", "hop 2: the hub", "danger"]]},
             {"say": "So the box goes the wrong way at hop 2. Ben's default route sent it to the hub.",
              "voice": "So the box goes the wrong way at hop two. Ben's default route sent it to the hub.",
              "mark": ["rb"], "line": [2]},
             {"say": "In the code, this tool is traceroute.",
              "mark": ["anna"], "notes": [["top", "traceroute", "sand"]]},
         ]},
        {"part": 2, "title": "With Ben's new line, the trace reaches Nina",
         "chips": ["UDP probes from port 33434", "Time Exceeded, then Port Unreachable", "3 probes a hop, 30 hops"],
         "flat": {"svg": SEQ_TRACE},
         "beats": [
             {"say": "Ben adds the line for `dc`, and Anna traces again. Her first probe has TTL 1 and port 33434.",
              "voice": "Ben adds the line for D C, and Anna traces again. Her first probe has a T T L of one and port thirty-three thousand four hundred thirty-four.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ben drops it and answers Time Exceeded. Each probe uses the next port, so Anna knows which probe it was.",
              "voice": "Ben drops it and answers time exceeded. Each probe uses the next port, so Anna knows which probe it was.",
              "n": 2, "hi": ["m1"]},
             {"say": "The probe with TTL 2 dies at depot 2, and depot 2 answers.",
              "voice": "The probe with a T T L of two dies at depot two, and depot two answers.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The probe with TTL 3 reaches Nina. No program listens on its port, so Nina answers Port Unreachable.",
              "voice": "The probe with a T T L of three reaches Nina. No program listens on its port, so Nina answers port unreachable.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "That answer ends the trace. Linux traceroute sends 3 UDP probes for each hop, up to 30 hops.",
              "voice": "That answer ends the trace. Linux traceroute sends three U D P probes for each hop, up to thirty hops.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 2, "title": "The port in the report names the probe",
         "chips": ["`traceroute` in `Traceroute.kt`", "One port for each TTL", "A stray answer is a star"],
         "show": ALL, "set": FIXED,
         "code": {"title": "Traceroute.kt", "lines": cut("trace",
             "for (ttl in 1..maxHops) {",
             "  val port = TRACEROUTE_BASE_PORT + ttl - 1",
             "  val answer = send(Packet(src, dst, ttl,...",
             "  val quoted = error?.original?.body as? Udp",
             "  ...|| quoted?.dstPort != port) {",
             "    hops += Hop(ttl, null)",
             "  hops += Hop(ttl, answer.src,...",
             "  if (error.type == Icmp.DEST_UNREACHABLE)")},
         "beats": [
             {"say": "In the lab, you write traceroute. Each TTL gets its own port, from 33434 up.",
              "voice": "In the lab, you write traceroute. Each T T L gets its own port, from thirty-three thousand four hundred thirty-four up.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "Each probe is a small UDP box of 60 bytes, sent toward Nina.",
              "voice": "Each probe is a small U D P box of sixty bytes, sent toward Nina.",
              "mark": ["anna"], "line": [2], "move": [[A_B, "req", 0], [B_D, "req", 800], [D_N, "req", 1600]]},
             {"say": "An answer counts only if the box inside it names the port of this probe. Else the hop is a star.",
              "mark": ["anna"], "line": [3, 4, 5], "move": [[A_B, "back", 0, "back"]]},
             {"say": "Time Exceeded adds a hop, and the loop goes on. Destination Unreachable adds the last hop and stops.",
              "voice": "Time exceeded adds a hop, and the loop goes on. Destination unreachable adds the last hop and stops.",
              "mark": ["nina"], "line": [6, 7], "notes": [["top", "ledger: Port Unreachable", "mint"]]},
         ]},
        {"part": 2, "title": "Stars do not prove a dead depot",
         "chips": ["traceroute to `server`", "Stars, then hop 2 after a route back", "A router can drop ICMP"],
         "callout": ["insight", "Rule", "Read the last hop that answers, and the line after it."],
         "show": ALL, "set": FIXED,
         "code": {"title": "traceroute to server", "lines": cut("box3",
             " 1  10.10.1.2  0.044 ms * *",
             " 2  * * *",
             "ip route add 10.10.1.0/24 via 10.10.2.2",
             " 1  10.10.1.2  0.247 ms * *",
             " 2  10.10.2.20  0.187 ms  0.150 ms  0.135 ms")},
         "beats": [
             {"say": "A line of stars does not prove a dead depot. Anna traces to a second office, the server.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "Stars come from hop 2 on, but the probes get there. The server has no route back, so its answers go nowhere.",
              "voice": "Stars come from hop two on, but the probes get there. The server has no route back, so its answers go nowhere.",
              "mark": ["anna"], "line": [1], "notes": [["top", "no way back: only stars", "danger"]]},
             {"say": "After a route back on the server, hop 2 answers. Hop 1 answered only one probe of three.",
              "voice": "After a route back on the server, hop two answers. Hop one answered only one probe of three.",
              "mark": ["ben"], "line": [2, 3, 4]},
             {"say": "In the code, a router can drop or limit ICMP and still forward your boxes.",
              "voice": "In the code, a router can drop or limit I C M P and still forward your boxes.",
              "mark": ["d2"]},
             {"say": "So read the last hop that answers, and the line after it. Then Anna asks Nina for a big file.",
              "mark": ["nina"]},
         ]},
        # ================= part 4: path MTU discovery
        {"part": 3, "title": "The small page arrives, and the big file hangs",
         "chips": ["`curl` from `client` to `ledger`", "hello from ledger, then 0 of 300000",
                   "Small works, big hangs"],
         "show": ALL, "set": dict(FIXED, gate={"state": "closed"}),
         "code": {"title": "curl from client", "lines": cut("box4",
             "hello from ledger",
             "curl: (28) Operation timed out after 5011...",
             "  ...with 0 out of 300000 bytes received")},
         "beats": [
             {"say": "The path is right now, and the small page from Nina arrives: hello from ledger.",
              "mark": ["anna"], "line": [0],
              "move": [[D_N, "req", 0, "back"], [B_D, "req", 800, "back"], [A_B, "req", 1600, "back"]],
              "notes": [["top", "hello from ledger", "mint"]]},
             {"say": "Then Anna asks for a file of 300,000 bytes. After 5011 ms, curl stops with 0 bytes.",
              "voice": "Then Anna asks for a file of three hundred thousand bytes. After five thousand eleven milliseconds, curl stops with zero bytes.",
              "mark": ["anna"], "line": [1, 2], "notes": [["left", "0 out of 300000 bytes", "danger"]]},
             {"say": "Small requests work, and a big one hangs. Make a guess: what is different about a big file?",
              "mark": ["nina"]},
         ]},
        {"part": 3, "title": "The tunnel is smaller, and the note is dropped",
         "chips": ["The drop rule on `router2`", "Tunnel MTU 1400, Ethernet 1500", "Fragmentation Needed never arrives"],
         "show": ALL, "set": FIXED,
         "code": {"title": "the drop rule on router2", "lines": cut("box4",
             "iptables -A OUTPUT -p icmp",
             "  --icmp-type fragmentation-needed -j DROP")},
         "beats": [
             {"say": "Each link has an MTU, the largest packet that it carries. Ethernet carries 1,500 bytes.",
              "voice": "Each link has an M T U, the largest packet that it carries. Ethernet carries one thousand five hundred bytes.",
              "mark": ["nina"], "notes": [["top", "MTU: the largest packet", "sand"]]},
             {"say": "The tunnel carries only 1,400, as a VPN link does when it adds its own header.",
              "voice": "The tunnel carries only one thousand four hundred, as a V P N link does when it adds its own header.",
              "mark": ["d2"], "notes": [["right", "tunnel MTU 1400", "plain"]]},
             {"say": "Nina knows only the MTU of her own link. She sends full boxes of 1,500 bytes, marked do not fragment.",
              "voice": "Nina knows only the M T U of her own link. She sends full boxes of one thousand five hundred bytes, marked do not fragment.",
              "mark": ["nina"], "move": [[D_N, "heavy", 0, "back"]]},
             {"say": "Depot 2 cannot cut the box. It drops the box and sends Nina a note: too big for the next link.",
              "voice": "Depot two cannot cut the box. It drops the box and sends Nina a note: too big for the next link.",
              "mark": ["d2"], "move": [[D_N, "heavy", 0, "back"], [D_N, "back", 1000]]},
             {"say": "But a firewall rule on depot 2 drops each note. Nina never learns the size.",
              "voice": "But a firewall rule on depot two drops each note. Nina never learns the size.",
              "mark": ["gate"], "line": [0, 1], "set": {"gate": {"state": "closed"}},
              "move": [[D_N, "heavy", 0, "back"], [D_N, "kill", 1000]],
              "notes": [["right", "Fragmentation Needed: dropped", "danger"]]},
         ]},
        {"part": 3, "title": "Path MTU discovery needs one note to come back",
         "chips": ["RFC 1191: the DF bit", "Frag needed, with mtu 1400", "No note: the big boxes never pass"],
         "flat": {"svg": SEQ_PMTU},
         "beats": [
             {"say": "Here is the order without the firewall rule. Anna asks Nina for the file.",
              "n": 1, "hi": ["m0"]},
             {"say": "Nina sends a full box of 1,500 bytes, marked do not fragment.",
              "voice": "Nina sends a full box of one thousand five hundred bytes, marked do not fragment.",
              "n": 2, "hi": ["m1"]},
             {"say": "Depot 2 drops it and sends back Fragmentation Needed, with the MTU of the next link: 1400.",
              "voice": "Depot two drops it and sends back fragmentation needed, with the M T U of the next link: one thousand four hundred.",
              "n": 3, "hi": ["m2"]},
             {"say": "Nina sends smaller boxes, and the file arrives. RFC 1191 calls this path MTU discovery.",
              "voice": "Nina sends smaller boxes, and the file arrives. R F C one thousand one hundred ninety-one calls this path M T U discovery.",
              "n": 4, "hi": ["m3"]},
             {"say": "With the firewall rule, the note never arrives. So the big boxes never pass.",
              "n": 4, "hi": ["m2"]},
         ]},
        {"part": 3, "title": "Without the rule, Nina keeps 1400 for ten minutes",
         "chips": ["`ip route get` on `ledger`", "300000 bytes; mtu 1400 for 600 s", "A firewall that blocks each ICMP"],
         "show": ALL, "set": FIXED,
         "code": {"title": "curl, then ledger", "lines": cut("box4",
             "300000 bytes",
             "10.10.1.10 via 10.10.4.3 dev eth0 ...",
             "    cache expires 599sec mtu 1400",
             "net.ipv4.route.mtu_expires = 600")},
         "beats": [
             {"say": "The drop rule goes. Now the same download gets all 300,000 bytes.",
              "voice": "The drop rule goes. Now the same download gets all three hundred thousand bytes.",
              "mark": ["anna"], "line": [0],
              "move": [[D_N, "back", 0], [D_N, "req", 900, "back"], [B_D, "req", 1600, "back"], [A_B, "req", 2300, "back"]],
              "notes": [["left", "300000 bytes", "mint"]]},
             {"say": "Nina keeps what she learned. Her route back to Anna says mtu 1400, and it expires in 599 seconds.",
              "voice": "Nina keeps what she learned. Her route back to Anna says M T U one thousand four hundred, and it expires in five hundred ninety-nine seconds.",
              "mark": ["nina"], "line": [1, 2], "notes": [["right", "cache expires 599sec mtu 1400", "mint"]]},
             {"say": "The kernel keeps a learned MTU for 600 seconds, the value of `mtu_expires`. RFC 1191 suggests about ten minutes.",
              "voice": "The kernel keeps a learned M T U for six hundred seconds, the value of M T U expires. R F C one thousand one hundred ninety-one suggests about ten minutes.",
              "mark": ["nina"], "line": [3]},
             {"say": "The cost: a firewall that blocks each ICMP message breaks path MTU discovery. Health checks pass, and big downloads hang.",
              "voice": "The cost: a firewall that blocks each I C M P message breaks path M T U discovery. Health checks pass, and big downloads hang.",
              "mark": ["gate"], "notes": [["top", "blocked ICMP: big downloads hang", "danger"]]},
         ]},
        {"part": 3, "title": "Anna finds the path MTU from her side",
         "chips": ["`ping -M do` and `tracepath`", "Frag needed (mtu = 1400)", "1472 fails, 1372 passes"],
         "show": ALL, "set": FIXED,
         "code": {"title": "ping and tracepath on client", "lines": cut("box4",
             "ping -M do -s 1472 -c 2 10.10.4.40",
             "...Frag needed and DF set (mtu = 1400)",
             "ping -M do -s 1372 -c 1 10.10.4.40",
             "1380 bytes from 10.10.4.40: icmp_seq=1...",
             "tracepath -n 10.10.4.40",
             "     Resume: pmtu 1400 hops 3 back 3")},
         "beats": [
             {"say": "Anna can find the MTU of the path from her side. `ping -M do -s 1472` sends 1,500 bytes, marked do not fragment.",
              "voice": "Anna can find the M T U of the path from her side. The ping with dash M do and dash S one thousand four hundred seventy-two sends one thousand five hundred bytes, marked do not fragment.",
              "mark": ["anna"], "line": [0], "move": [[A_B, "heavy", 0]]},
             {"say": "Ben answers: Frag needed and DF set, with mtu 1400.",
              "voice": "Ben answers: frag needed and D F set, with M T U one thousand four hundred.",
              "mark": ["ben"], "line": [1], "move": [[A_B, "back", 0, "back"]],
              "notes": [["top", "Frag needed (mtu = 1400)", "plain"]]},
             {"say": "With 1372 bytes of data, the box of 1,400 bytes passes.",
              "voice": "With one thousand three hundred seventy-two bytes of data, the box of one thousand four hundred bytes passes.",
              "mark": ["nina"], "line": [2, 3], "move": [[A_B, "req", 0], [B_D, "req", 800], [D_N, "req", 1600]]},
             {"say": "`tracepath` does the search for her: pmtu 1400, in 3 hops.",
              "voice": "Trace path does the search for her: path M T U one thousand four hundred, in three hops.",
              "mark": ["anna"], "line": [4, 5], "notes": [["left", "pmtu 1400, 3 hops", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "28 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("box1 box3 box4 files text measured",
             "docker compose -f env/net.yml up -d client peer router ...",
             "...exec client traceroute -n 10.10.4.40",
             "...exec client tracepath -n 10.10.4.40",
             "./gradlew :net:test --tests 'sfz.net.l04.*'",
             "On the test Mac, all 28 tests failed.",
             "labs/net/src/main/kotlin/sfz/net/l04/RoutingTable.kt",
             "labs/net/src/main/kotlin/sfz/net/l04/Router.kt",
             "labs/net/src/main/kotlin/sfz/net/l04/Traceroute.kt",
             "labs/net/src/main/kotlin/sfz/net/l04/IcmpReport.kt",
             "./gradlew :net:test --tests 'sfz.net.l04.*'",
             "solution 28/28 pass",
             "docker compose -f env/net.yml down")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the six machines of the lab network with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the six machines of the lab network with Docker.",
              "line": [0]},
             {"say": "Trace to the ledger, and find the size of the path with `tracepath`.",
              "voice": "Trace to the ledger, and find the size of the path with trace path.",
              "line": [1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 28 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all twenty-eight tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `lookup`, `Node.handle`, `traceroute` and the ICMP parser in these four files.",
              "voice": "Write lookup, node dot handle, traceroute and the I C M P parser in these four files.",
              "line": [5, 6, 7, 8]},
             {"say": "Run the tests again: with the reference answer, all 28 passed. Then stop the network.",
              "voice": "Run the tests again: with the reference answer, all twenty-eight passed. Then stop the network.",
              "line": [9, 10, 11]},
         ]},
        {"part": 3, "title": "Back at the depots, the box and file arrive",
         "chips": ["`ip route get` and `traceroute -n`", "The exact line wins, the TTL ends loops",
                   "A blocked ICMP message"],
         "callout": ["warn", "Rule", "When small requests work and a big one hangs, look for a blocked ICMP message."],
         "show": ALL, "set": FIXED,
         "code": {"title": "in your service", "lines": cut("text",
             "ip route get <address>",
             "traceroute -n",
             "ping -M do -s 1472")},
         "beats": [
             {"say": "Back at the depots: Ben's list has the line for `dc`, and no rule drops the note.",
              "voice": "Back at the depots: Ben's list has the line for D C, and no rule drops the note.",
              "mark": ["rb"]},
             {"say": "Anna's box goes through Ben and depot 2 to Nina, and the big file arrives whole.",
              "voice": "Anna's box goes through Ben and depot two to Nina, and the big file arrives whole.",
              "mark": ["nina"], "move": [[A_B, "req", 0], [B_D, "req", 800], [D_N, "req", 1600],
                                         [D_N, "req", 2600, "back"], [B_D, "req", 3400, "back"], [A_B, "req", 4200, "back"]],
              "notes": [["top", "300000 bytes arrive", "mint"]]},
             {"say": "Each depot reads only the destination, and the most exact line wins. The TTL ends each loop.",
              "voice": "Each depot reads only the destination, and the most exact line wins. The T T L ends each loop.",
              "mark": ["ben"]},
             {"say": "When a service cannot reach a dependency, ask the kernel first. Run `ip route get`, then `traceroute -n`.",
              "voice": "When a service cannot reach a dependency, ask the kernel first. Run I P route get, then traceroute dash N.",
              "mark": ["ra"], "line": [0, 1]},
             {"say": "And when small requests work and a big one hangs, look for a blocked ICMP message.",
              "voice": "And when small requests work and a big one hangs, look for a blocked I C M P message.",
              "mark": ["gate"], "line": [2], "notes": [["right", "look for a blocked ICMP", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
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
                if w.lower() not in {"nothing", "thing", "string", "forwarding", "ping"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            if len(re.split(r"(?<=[.!?])\s+", t.strip())) > 2:
                bad.append(f"step {s + 1} beat {b + 1}: more than two sentences")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
                if len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note over 44 characters: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/net-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
