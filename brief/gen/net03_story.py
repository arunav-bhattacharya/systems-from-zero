#!/usr/bin/env python3
"""The story video of net-03, "IP addresses, subnets and NAT": writes content/story/net-03.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/net03_stage.py): the same office phone system, the same people and the
same objects, and it plays alone.

The plan:
- The place: your office, with its own phone system. Each desk has an extension, and one switchboard in the middle connects the calls.
- The people: Anna (client) and Ben (peer) sit inside, on one floor. Nina (server), a supplier, sits outside. The switchboard (the router) is a thing, with a paper list of open calls (conntrack).
- The stake: Anna calls Nina, and the call times out after 3003 ms. Nobody says why.
- Steps 1 to 3 (part 1): Anna reads her own number 192.168.80.2/20: 20 floor bits, 12 desk bits, 4,096 desks, mask 255.255.240.0; the edge inside the third byte (90 in, 96 out); Cidr.contains in the lab.
- Steps 4 and 5 (part 2): 10.10.1.10/24: Ben is on her floor, so she calls him herself; Nina is on another floor, so the call goes to the switchboard; the routing table and ip route get; the longest prefix; a wrong /16 mask breaks it quietly.
- Steps 6 to 9 (part 3): Nina hears the call, but she has no way back to a private number (RFC 1918, AddressKind); the switchboard shows its main number 10.10.2.2 (MASQUERADE, hello from server two times); two calls from line 41000; the router gives Ben line 42405 (the capture on the router); a sequence diagram of the rewrite and the answers.
- Steps 10 to 13 (part 4): the list is conntrack, with both directions of each call; nobody outside can call in (Network is unreachable, Connection refused, NatTable.inbound, DNAT); the list forgets (432000 s, 120 s, 30 s, 431997 s left); a cloud NAT forgets after 350 s and a later packet gets an RST (NatTable.expire).
- Step 14: how to do it on your computer: the lab network, the NAT rule, the 17 tests of the lab.
- The first fix that fails: the switchboard changes only the number. Anna and Ben both call from line 41000, so an answer to 41000 has two owners.
- The turn: the switchboard changes the number and the line together, and writes each call in its list, so each answer finds its desk.
- The real thing: ipaddress in Python, Cidr.kt, ip route and ip route get, AddressKind.kt, the iptables MASQUERADE rule, the capture on the router, conntrack -L, NatTable.kt, the sysctl timeouts, in code panels.
- The cost or the limit: nobody outside can call in without a direct line (DNAT), and the list forgets a quiet call with no message to either end: 350 s on an AWS NAT gateway.
- The return: the next morning, the call to Nina works, and the pool sends a keepalive. In your code, look for a pool with idle connections that live longer than the NAT timeout.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net03_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-01/n3")
LESSON = json.loads((ROOT / "content/lessons/net-03.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "cidr": (LAB / "solution/kotlin/sfz/net/l03/Cidr.kt").read_text(),
    "nat": (LAB / "solution/kotlin/sfz/net/l03/NatTable.kt").read_text(),
    "kind": (LAB / "solution/kotlin/sfz/net/l03/AddressKind.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && ./gradlew :net:test --tests 'sfz.net.l03.*'",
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


S_A, S_B, S_N = "sa", "sb", "sn"
BASE = ["swb", "ben", "calls", "anna", "nina"]
FREE = {"calls": {"lines": ["free", "free", "free"]}}
TWO = {"calls": {"lines": ["line", "line", "free"]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the timer of each line in the list of open calls (the conntrack timeouts)
things["clock"] = {"kind": "AlarmClock", "at": [5, 12], "phone": None, "name": "Idle timer"}

SEQ_NAT = seq(["Anna", "Ben", "Router", "Nina"], [
    {"from": "Anna", "to": "Router", "label": "from 10.10.1.10:41000"},
    {"from": "Router", "to": "Nina", "label": "from 10.10.2.2:41000"},
    {"from": "Ben", "to": "Router", "label": "from 10.10.1.20:41000"},
    {"from": "Router", "to": "Nina", "label": "from 10.10.2.2:42405"},
    {"from": "Nina", "to": "Router", "label": "to 10.10.2.2:41000", "kind": "reply"},
    {"from": "Router", "to": "Anna", "label": "to 10.10.1.10:41000", "kind": "reply"},
    {"from": "Nina", "to": "Router", "label": "to 10.10.2.2:42405", "kind": "reply"},
    {"from": "Router", "to": "Ben", "label": "to 10.10.1.20:41000", "kind": "reply"},
], label="NAT: two calls from port 41000 leave as one address with two ports, and each answer is rewritten back")

STORY = {
    "slug": "net-03", "lesson": "net-03", "section": 0,
    "title": "One main number, a line for each call: subnets and NAT",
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
        # ================= part 1: network bits and host bits
        {"part": 0, "title": "Anna calls a supplier, and the call times out",
         "chips": ["`curl` from `client` to `server`", "Timed out after 3003 ms", "No error says why"],
         "show": BASE, "set": FREE,
         "code": {"title": "from the labs folder", "lines": cut("box3",
             "curl -sS -m 3 http://10.10.2.20:8080/",
             "curl: (28) Connection timed out after",
             "  3003 milliseconds")},
         "beats": [
             {"say": "Your office has its own phone system. Anna and Ben sit inside, on one floor, each at a desk.",
              "mark": ["anna"], "notes": [["left", "inside: Anna and Ben", "sand"]]},
             {"say": "Nina, a supplier, sits outside the office. In the middle stands the switchboard, with a list of open calls.",
              "mark": ["swb"], "notes": [["right", "outside: Nina", "sand"]]},
             {"say": "Anna calls Nina. The call times out after 3003 milliseconds, and nobody says why.",
              "voice": "Anna calls Nina. The call times out after three thousand three milliseconds, and nobody says why.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]],
              "notes": [["top", "timed out: 3003 ms", "danger"]]},
             {"say": "In the code, the office is the lab network. Each desk is a computer, and the switchboard is the router.",
              "mark": ["swb"], "notes": [["top", "switchboard: the router", "sand"]]},
             {"say": "Make a guess: is Nina on the floor of Anna? First, Anna reads her own number.",
              "mark": ["nina"]},
         ]},
        {"part": 0, "title": "The first 20 bits name the floor",
         "chips": ["`ipaddress` in Python", "/20: mask 255.255.240.0", "Docker can give a new block"],
         "show": BASE, "set": FREE,
         "code": {"title": "in the lab box", "lines": cut("box1 run_a run_a2",
             "ip -4 -br addr show eth0",
             "...UP             192.168.80.2/20",
             "ipaddress.ip_interface(\"192.168.80.2/20\")",
             "  ...network; print(n, n.netmask,",
             "  n.broadcast_address, n.num_addresses)",
             "192.168.80.0/20 255.255.240.0",
             "  ...192.168.95.255 4096")},
         "beats": [
             {"say": "In the lab box, Anna has the number 192.168.80.2/20.",
              "voice": "In the lab box, Anna has the number one hundred ninety-two dot one hundred sixty-eight dot eighty dot two, slash twenty.",
              "mark": ["anna"], "line": [0, 1], "notes": [["left", "192.168.80.2/20", "plain"]]},
             {"say": "An address has 32 bits. The /20 says that the first 20 bits name the floor.",
              "voice": "An address has thirty-two bits. The slash twenty says that the first twenty bits name the floor.",
              "mark": ["anna"], "notes": [["top", "20 bits: the floor", "plain"]]},
             {"say": "The last 12 bits number the desks on that floor. Two to the power 12 is 4,096 desks.",
              "voice": "The last twelve bits number the desks on that floor. Two to the power twelve is four thousand ninety-six desks.",
              "mark": ["anna"], "notes": [["top", "12 bits: 4,096 desks", "plain"]]},
             {"say": "In the code, the floor is the network, and the desk is the host. The /20 is the prefix length.",
              "voice": "In the code, the floor is the network, and the desk is the host. The slash twenty is the prefix length.",
              "mark": ["anna"], "notes": [["top", "floor: network, desk: host", "sand"]]},
             {"say": "Python agrees. The mask is 255.255.240.0, and the block has 4096.",
              "voice": "Python agrees. The mask is two hundred fifty-five dot two hundred fifty-five dot two hundred forty dot zero, and the block has four thousand ninety-six.",
              "mark": ["anna"], "line": [2, 3, 4, 5, 6]},
         ]},
        {"part": 0, "title": "The edge of a /20 falls inside a byte",
         "chips": ["`Cidr.contains` in the lab", "90 is in, 96 is out", "Compare bits, not bytes"],
         "show": BASE, "set": FREE,
         "code": {"title": "in the lab box, and Cidr.kt", "lines": cut("box1 cidr",
             "ipaddress.ip_address(\"192.168.90.9\")",
             "in ipaddress.ip_network(\"192.168.80.0/20\"))",
             "True",
             "ipaddress.ip_address(\"192.168.96.1\")",
             "False",
             "operator fun contains(addr: Int): Boolean =",
             "  addr and mask == network")},
         "beats": [
             {"say": "The edge of a /20 falls inside the third byte. In bits, 80 is 0101 0000.",
              "voice": "The edge of a slash twenty falls inside the third byte. In bits, eighty is zero one zero one, zero zero zero zero.",
              "mark": ["anna"], "notes": [["left", "80 = 0101 0000", "plain"]]},
             {"say": "The first four bits of that byte belong to the floor, and the last four belong to the desk.",
              "mark": ["anna"]},
             {"say": "So 192.168.90.9 is on her floor. But 192.168.96.1 is not: 96 changes a floor bit.",
              "voice": "So the address with ninety is on her floor. But the address with ninety-six is not: ninety-six changes a floor bit.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4], "notes": [["left", "90: True, 96: False", "plain"]]},
             {"say": "In the lab code, `contains` keeps only the network bits with the mask, and compares them.",
              "voice": "In the lab code, contains keeps only the network bits with the mask, and compares them.",
              "mark": ["anna"], "line": [5, 6]},
             {"say": "Now Anna knows her floor. Where does a call to another floor go?",
              "mark": ["swb"]},
         ]},
        # ================= part 2: same subnet or not
        {"part": 1, "title": "Anna calls her own floor herself",
         "chips": ["`ip route` on `client`", "10.10.1.0/24 has no via", "A wrong mask fails quietly"],
         "show": BASE, "set": FREE,
         "code": {"title": "from the labs folder", "lines": cut("box2",
             "ip route",
             "default via 10.10.1.1 dev eth0",
             "10.10.1.0/24 dev eth0 proto kernel ...",
             "10.10.2.0/24 via 10.10.1.2 dev eth0")},
         "beats": [
             {"say": "On the lab floor, Anna is 10.10.1.10/24. So her floor is 10.10.1.0.",
              "voice": "On the lab floor, Anna is ten dot ten dot one dot ten, slash twenty-four. So her floor is ten dot ten dot one dot zero.",
              "mark": ["anna"], "notes": [["left", "client: 10.10.1.10/24", "plain"]]},
             {"say": "For each call, the kernel compares the number with her mask. Ben, at 10.10.1.20, sits on her floor.",
              "voice": "For each call, the kernel compares the number with her mask. Ben, at ten dot ten dot one dot twenty, sits on her floor.",
              "mark": ["ben"], "notes": [["left", "Ben: the same floor", "mint"]]},
             {"say": "So Anna asks ARP for the desk of Ben, and calls him herself.",
              "mark": ["ben"]},
             {"say": "Nina, at 10.10.2.20, is on another floor. So Anna sends the call to the switchboard, at 10.10.1.2.",
              "voice": "Nina, at ten dot ten dot two dot twenty, is on another floor. So Anna sends the call to the switchboard, at ten dot ten dot one dot two.",
              "mark": ["swb"], "move": [[S_A, "req", 0, "back"], [S_N, "req", 1100]],
              "notes": [["right", "Nina: another floor", "plain"]]},
             {"say": "The IP header still names Nina. In the code, the routing table makes that choice.",
              "mark": ["anna"], "line": [0, 1, 2, 3]},
         ]},
        {"part": 1, "title": "The longest prefix wins, and a wrong mask fails",
         "chips": ["`ip route get` names the line", "Direct, via 10.10.1.2, via 10.10.1.1", "A /16 mask: no answer"],
         "show": BASE, "set": FREE,
         "code": {"title": "Output on the test Mac", "lines": cut("box2",
             "ip route get 10.10.1.20",
             "10.10.1.20 dev eth0 src 10.10.1.10 uid 0",
             "ip route get 10.10.2.20",
             "10.10.2.20 via 10.10.1.2 dev eth0 ...",
             "ip route get 1.1.1.1",
             "1.1.1.1 via 10.10.1.1 dev eth0 ...")},
         "beats": [
             {"say": "Make a guess: which way does each call take? The kernel tells you with `ip route get`.",
              "voice": "Make a guess: which way does each call take? The kernel tells you with I P route get.",
              "mark": ["anna"]},
             {"say": "The call to Ben goes on the link, with no via. The call to Nina goes via the switchboard.",
              "mark": ["ben"], "line": [0, 1, 2, 3]},
             {"say": "Another number, such as 1.1.1.1, takes the default route to 10.10.1.1, the gateway of Docker.",
              "voice": "Another number, such as one dot one dot one dot one, takes the default route to the gateway of Docker.",
              "mark": ["anna"], "line": [4, 5]},
             {"say": "The number of Nina fits the /24 and the default /0. The kernel takes the longest prefix.",
              "voice": "The number of Nina fits the slash twenty-four and the default slash zero. The kernel takes the longest prefix.",
              "mark": ["swb"], "line": [2, 3], "notes": [["top", "the longest prefix wins", "mint"]]},
             {"say": "A wrong mask breaks this quietly. With /16, Nina looks local, Anna asks ARP for her, and nobody answers.",
              "voice": "A wrong mask breaks this quietly. With slash sixteen, Nina looks local, Anna asks ARP for her, and nobody answers.",
              "mark": ["nina"], "notes": [["right", "/16: nobody answers", "danger"]]},
         ]},
        # ================= part 3: private blocks and NAT
        {"part": 2, "title": "Nina hears the call, but cannot answer back",
         "chips": ["RFC 1918 private blocks", "10/8, 172.16/12, 192.168/16", "No route back to `lan`"],
         "show": BASE, "set": FREE,
         "code": {"title": "AddressKind.kt", "lines": cut("kind",
             "\"10.0.0.0/8\", \"172.16.0.0/12\",",
             "\"192.168.0.0/16\")",
             "fun of(addr: Int): AddressKind = when {",
             "  privateBlocks.any { addr in it } ...",
             "    ...-> PRIVATE",
             "  else -> PUBLIC")},
         "beats": [
             {"say": "Back to the call. It reaches Nina through the switchboard, and her answer goes to 10.10.1.10.",
              "voice": "Back to the call. It reaches Nina through the switchboard, and her answer goes to ten dot ten dot one dot ten.",
              "mark": ["nina"], "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]]},
             {"say": "But Nina has no route back to the inside floor. The answer goes nowhere, and the call times out.",
              "mark": ["nina"], "move": [[S_N, "kill", 0, "back"]], "notes": [["right", "no route back", "danger"]]},
             {"say": "Why not give Nina a route? Because the number of Anna is private, from one of the three blocks of RFC 1918.",
              "voice": "Why not give Nina a route? Because the number of Anna is private, from one of the three blocks of R F C one thousand nine hundred eighteen.",
              "mark": ["anna"], "line": [0, 1], "notes": [["left", "a private number", "plain"]]},
             {"say": "Anybody can use these blocks inside a network, and routers of internet providers filter them out.",
              "mark": ["anna"], "line": [2, 3, 4]},
             {"say": "Many networks use 192.168.1.23, so a server can never answer it directly. Each call out needs a public number.",
              "voice": "Many networks use the same private number, so a server can never answer it directly. Each call out needs a public number.",
              "mark": ["swb"]},
         ]},
        {"part": 2, "title": "The switchboard shows its main number on each call",
         "chips": ["`iptables ... MASQUERADE`", "Nina sees only 10.10.2.2", "Both calls use line 41000"],
         "show": BASE, "set": FREE,
         "code": {"title": "from the labs folder", "lines": cut("box3 text",
             "iptables -t nat -A POSTROUTING",
             "  -s 10.10.1.0/24 -d 10.10.2.0/24",
             "  -j MASQUERADE",
             "hello from server",
             "hello from server",
             "server-1  | 10.10.2.2 - - ...",
             "server-1  | 10.10.2.2 - - ...")},
         "beats": [
             {"say": "So the switchboard writes its main number, 10.10.2.2, on each call that leaves.",
              "voice": "So the switchboard writes its main number, ten dot ten dot two dot two, on each call that leaves.",
              "mark": ["swb"], "set": {"swb": {"ring": True}}, "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]],
              "notes": [["top", "main number: 10.10.2.2", "sand"]]},
             {"say": "In the code, one iptables rule on the router turns this on. Linux calls it masquerade.",
              "voice": "In the code, one I P tables rule on the router turns this on. Linux calls it masquerade.",
              "mark": ["swb"], "line": [0, 1, 2]},
             {"say": "Nina answers the main number, and the answer comes back. Anna and Ben each get hello from server.",
              "mark": ["anna", "ben"], "line": [3, 4], "move": [[S_N, "back", 0, "back"], [S_A, "back", 900], [S_B, "back", 900]]},
             {"say": "The log of Nina shows two calls, both from 10.10.2.2. She never sees an inside number.",
              "voice": "The log of Nina shows two calls, both from ten dot ten dot two dot two. She never sees an inside number.",
              "mark": ["nina"], "line": [5, 6]},
             {"say": "But Anna and Ben both call from line 41000. Make a guess: what goes wrong?",
              "voice": "But Anna and Ben both call from line forty-one thousand. Make a guess: what goes wrong?",
              "mark": ["ben"], "notes": [["left", "both from line 41000", "danger"]]},
         ]},
        {"part": 2, "title": "Two calls from line 41000 need two lines",
         "chips": ["tcpdump on `router`", "41000 kept, 41000 to 42405", "Only the number: two owners"],
         "show": BASE, "set": FREE,
         "code": {"title": "tcpdump on router", "lines": cut("box3 text run_rtr",
             "eth0  In  IP 10.10.1.10.41000 > ...",
             "eth2  Out IP 10.10.2.2.41000 > ...",
             "eth0  In  IP 10.10.1.20.41000 > ...",
             "eth2  Out IP 10.10.2.2.42405 > ...")},
         "beats": [
             {"say": "First fix: the switchboard changes only the number. Then both calls leave as 10.10.2.2, line 41000.",
              "voice": "First fix: the switchboard changes only the number. Then both calls leave as ten dot ten dot two dot two, line forty-one thousand.",
              "mark": ["calls"], "set": {"calls": {"lines": ["clash", "clash", "free"]}},
              "notes": [["right", "one line, two calls", "danger"]]},
             {"say": "An answer to line 41000 now has two owners. The switchboard cannot tell Anna from Ben.",
              "voice": "An answer to line forty-one thousand now has two owners. The switchboard cannot tell Anna from Ben.",
              "mark": ["calls"], "set": {"calls": {"lines": ["clash", "clash", "free"]}}},
             {"say": "So it changes the line too. Anna keeps 41000, and Ben gets 42405, a free line.",
              "voice": "So it changes the line too. Anna keeps forty-one thousand, and Ben gets forty-two thousand four hundred five, a free line.",
              "mark": ["calls"], "set": {"calls": {"lines": ["new", "new", "free"]}},
              "move": [[S_B, "req", 0, "back"], [S_N, "req", 900]], "notes": [["right", "lines 41000 and 42405", "mint"]]},
             {"say": "The capture on the router shows each call two times: in on the inside card, out on the outside card.",
              "mark": ["swb"], "set": {"calls": {"lines": ["new", "new", "free"]}}, "line": [0, 1, 2, 3]},
             {"say": "The number and the line change together. That is NAT, network address translation, as in nearly each home router.",
              "mark": ["swb"], "set": {"calls": {"lines": ["new", "new", "free"]}},
              "notes": [["top", "NAT: number and line", "sand"]]},
         ]},
        {"part": 2, "title": "Each call goes out rewritten, each answer comes back",
         "chips": ["Masquerade: address and port", "Two inside calls, two outside ports", "The list must keep each pair"],
         "flat": {"svg": SEQ_NAT},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna calls from 10.10.1.10, port 41000.",
              "voice": "Here is the order, from top to bottom. Anna calls from ten dot ten dot one dot ten, port forty-one thousand.",
              "n": 1, "hi": ["m0"]},
             {"say": "The router sends it on from 10.10.2.2. It keeps port 41000, because the port is free.",
              "voice": "The router sends it on from ten dot ten dot two dot two. It keeps port forty-one thousand, because the port is free.",
              "n": 2, "hi": ["m1"]},
             {"say": "Ben calls from port 41000 too. The router gives his call port 42405.",
              "voice": "Ben calls from port forty-one thousand too. The router gives his call port forty-two thousand four hundred five.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The answer to port 41000 comes back, and the router rewrites it to Anna.",
              "voice": "The answer to port forty-one thousand comes back, and the router rewrites it to Anna.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The answer to port 42405 goes back to Ben, on his own port 41000. Each answer finds its desk.",
              "voice": "The answer to port forty-two thousand four hundred five goes back to Ben, on his own port forty-one thousand. Each answer finds its desk.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        # ================= part 4: what the router remembers, and when it forgets
        {"part": 3, "title": "The list of open calls holds both directions",
         "chips": ["`conntrack -L` on `router`", "One line: the call and its answer", "Each line has a timer"],
         "show": BASE, "set": dict(TWO),
         "code": {"title": "conntrack on router", "lines": cut("box3",
             "TIME_WAIT src=10.10.1.10 dst=10.10.2.20",
             "  sport=41000 dport=8080",
             "  src=10.10.2.20 dst=10.10.2.2",
             "  sport=8080 dport=41000 [ASSURED]",
             "TIME_WAIT src=10.10.1.20 dst=10.10.2.20",
             "  sport=8080 dport=42405 [ASSURED]")},
         "beats": [
             {"say": "In the code, the list of open calls is conntrack, the connection tracking table of Linux.",
              "mark": ["calls"], "notes": [["right", "the list: conntrack", "sand"]]},
             {"say": "The first half of a line is the call as Anna sent it. It comes from 10.10.1.10, port 41000.",
              "voice": "The first half of a line is the call as Anna sent it. It comes from ten dot ten dot one dot ten, port forty-one thousand.",
              "mark": ["calls"], "line": [0, 1]},
             {"say": "The second half is the answer that the router expects. It goes to 10.10.2.2, port 41000.",
              "voice": "The second half is the answer that the router expects. It goes to ten dot ten dot two dot two, port forty-one thousand.",
              "mark": ["calls"], "line": [2, 3]},
             {"say": "The line of Ben expects its answer on port 42405. When an answer comes, the router rewrites it back.",
              "voice": "The line of Ben expects its answer on port forty-two thousand four hundred five. When an answer comes, the router rewrites it back.",
              "mark": ["calls"], "line": [4, 5]},
             {"say": "So the switchboard knows each call that somebody inside started. What about a call from outside?",
              "mark": ["nina"]},
         ]},
        {"part": 3, "title": "Nobody outside can start a call in",
         "chips": ["`NatTable.inbound` in the lab", "Unreachable, then refused", "A direct line needs DNAT"],
         "show": BASE, "set": dict(TWO),
         "code": {"title": "from server, and NatTable.kt", "lines": cut("box4 nat",
             "ip route get 10.10.1.10",
             "RTNETLINK answers: Network is unreachable",
             "curl -sv -m 3 http://10.10.2.2:41000/",
             "...port 41000 from 10.10.2.20 port 44348",
             "  failed: Connection refused",
             "val m = byPort[packet.dstPort]",
             "  ?: return null")},
         "beats": [
             {"say": "Now Nina tries to call Anna first. She has no route to the inside number.",
              "mark": ["nina"], "line": [0, 1], "notes": [["right", "Network is unreachable", "danger"]]},
             {"say": "So she calls the main number, port 41000. The router finds no open call for it, and refuses it.",
              "voice": "So she calls the main number, port forty-one thousand. The router finds no open call for it, and refuses it.",
              "mark": ["swb"], "line": [2, 3, 4], "move": [[S_N, "kill", 0, "back"]],
              "notes": [["top", "Connection refused", "danger"]]},
             {"say": "In the lab code, `inbound` drops a packet when no mapping owns its port.",
              "voice": "In the lab code, inbound drops a packet when no mapping owns its port.",
              "mark": ["calls"], "line": [5, 6]},
             {"say": "That is the first cost of NAT. Nothing gets in that nobody inside asked for.",
              "mark": ["swb"]},
             {"say": "To let a call in, you add a direct line: a port forward, which Linux calls DNAT. A load balancer with a public address also works.",
              "voice": "To let a call in, you add a direct line: a port forward, which Linux calls D NAT. A load balancer with a public address also works.",
              "mark": ["swb"], "notes": [["top", "direct line: DNAT", "mint"]]},
         ]},
        {"part": 3, "title": "The list forgets a quiet call, with no message",
         "chips": ["`sysctl` conntrack timeouts", "432000 s TCP, 120 s, 30 s UDP", "No message to either end"],
         "show": BASE + ["clock"], "set": dict(TWO),
         "code": {"title": "from the labs folder", "lines": cut("box4",
             "...tcp_timeout_established = 432000",
             "...tcp_timeout_time_wait = 120",
             "...udp_timeout = 30",
             "6 431997 ESTABLISHED src=10.10.1.10 ...")},
         "beats": [
             {"say": "The second cost: the list forgets. Each line has a timer, and each packet starts it again.",
              "mark": ["clock"], "notes": [["right", "each line: a timer", "plain"]]},
             {"say": "On the router, an open TCP call stays for 432000 seconds without traffic. That is 5 days.",
              "voice": "On the router, an open T C P call stays for four hundred thirty-two thousand seconds without traffic. That is five days.",
              "mark": ["clock"], "line": [0]},
             {"say": "A closed call stays for 120 seconds, and a UDP flow stays for 30.",
              "voice": "A closed call stays for one hundred twenty seconds, and a U D P flow stays for thirty.",
              "mark": ["clock"], "line": [1, 2]},
             {"say": "Anna holds a call open, and conntrack shows 431997 seconds left.",
              "voice": "Anna holds a call open, and conntrack shows four hundred thirty-one thousand nine hundred ninety-seven seconds left.",
              "mark": ["calls"], "line": [3]},
             {"say": "When the timer ends, the router drops the line. It sends no message to Anna or to Nina.",
              "mark": ["calls"], "set": {"calls": {"lines": ["torn", "line", "free"]}, "clock": {"ringing": True}},
              "notes": [["top", "dropped, with no message", "danger"]]},
         ]},
        {"part": 3, "title": "A cloud NAT forgets a call after 350 seconds",
         "chips": ["`NatTable.expire` in the lab", "AWS NAT gateway: 350 s idle", "The next packet gets an RST"],
         "show": BASE + ["clock"], "set": dict(TWO),
         "code": {"title": "NatTable.kt", "lines": cut("nat",
             "private fun expire() {",
             "  val now = clock()",
             "  val idle = byInside.values.filter {",
             "    now - it.lastSeen >= idleTimeoutMillis }",
             "  for (m in idle) {",
             "    byInside.remove(m.inside)",
             "    byPort.remove(m.publicPort)")},
         "beats": [
             {"say": "A cloud NAT is less patient. On an AWS NAT gateway, a call that is idle for 350 seconds times out.",
              "voice": "A cloud NAT is less patient. On an A W S NAT gateway, a call that is idle for three hundred fifty seconds times out.",
              "mark": ["clock"], "notes": [["right", "AWS: idle 350 s", "danger"]]},
             {"say": "A later packet on that call gets an RST, a reset, and not a normal close.",
              "voice": "A later packet on that call gets a reset, and not a normal close.",
              "mark": ["swb"], "move": [[S_A, "req", 0, "back"], [S_A, "kill", 900]]},
             {"say": "In the lab code, `expire` finds each mapping that is idle too long. It removes the mapping and frees its port.",
              "voice": "In the lab code, expire finds each mapping that is idle too long. It removes the mapping and frees its port.",
              "mark": ["calls"], "line": [0, 1, 2, 3, 4, 5, 6], "set": {"calls": {"lines": ["torn", "line", "free"]}}},
             {"say": "Anna's service keeps a pool of database connections to Nina. At night, nobody uses them.",
              "mark": ["anna"]},
             {"say": "In the morning, the first query of the pool gets a reset.",
              "mark": ["anna"], "move": [[S_A, "req", 0, "back"], [S_A, "kill", 900]]},
             {"say": "The database never closed the connection. The NAT forgot it.",
              "mark": ["anna"], "set": {"calls": {"lines": ["torn", "line", "free"]}, "clock": {"ringing": True}},
              "move": [[S_A, "req", 0, "back"], [S_A, "kill", 900]], "notes": [["left", "the NAT forgot it", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "17 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("task text box2 box3 box4",
             "docker compose -f env/net.yml up -d client ...",
             "docker compose -f env/net.yml exec router iptables ...",
             "docker compose -f env/net.yml exec router conntrack ...",
             "./gradlew :net:test --tests 'sfz.net.l03.*'",
             "On the test Mac, all 17 tests failed.",
             "src/main/kotlin/sfz/net/l03/Cidr.kt",
             "src/main/kotlin/sfz/net/l03/AddressKind.kt",
             "src/main/kotlin/sfz/net/l03/NatTable.kt",
             "./gradlew :net:test --tests 'sfz.net.l03.*'",
             "All 17 tests in CidrTest and NatTableTest pass.",
             "docker compose -f env/net.yml down")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab network with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab network with Docker.",
              "line": [0]},
             {"say": "Add the NAT rule on the router, call the server, and read the list with conntrack.",
              "line": [1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 17 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all seventeen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write the CIDR calculator and the address blocks. Then write the NAT table in `NatTable.kt`.",
              "voice": "Write the C I D R calculator and the address blocks. Then write the NAT table in NAT table dot K T.",
              "line": [5, 6, 7]},
             {"say": "Run the tests again until all 17 pass. The NAT tests replay Anna and Ben on port 41000.",
              "voice": "Run the tests again until all seventeen pass. The NAT tests replay Anna and Ben on port forty-one thousand.",
              "line": [8, 9]},
             {"say": "Last, stop the network.",
              "line": [10]},
         ]},
        {"part": 3, "title": "Back at the office, each answer finds its desk",
         "chips": ["A pool behind a NAT", "Keepalive below 350 s", "Idle connections outlive the NAT"],
         "show": BASE, "set": dict(TWO),
         "code": {"title": "on your router", "lines": cut("box3 box4",
             "conntrack -L -p tcp --dport 8080",
             "...nf_conntrack_tcp_timeout_established")},
         "beats": [
             {"say": "Back at the office. The switchboard shows its main number, gives each call a line, and keeps its list.",
              "mark": ["swb"], "move": [[S_A, "req", 0], [S_B, "req", 300], [S_N, "back", 1300, "back"]],
              "notes": [["top", "each answer finds its desk", "mint"]]},
             {"say": "Partners of your service see the address of the NAT gateway. So that address goes on their allow list.",
              "mark": ["nina"]},
             {"say": "In your code, look for a connection pool with idle connections. Do they live longer than the NAT timeout?",
              "mark": ["anna"], "notes": [["left", "idle longer than the NAT?", "sand"]]},
             {"say": "Set TCP keepalive, or the idle limit of the pool, below the timeout. On an AWS NAT gateway, that is under 350 seconds.",
              "voice": "Set T C P keepalive, or the idle limit of the pool, below the timeout. On an A W S NAT gateway, that is under three hundred fifty seconds.",
              "mark": ["anna"], "notes": [["top", "keepalive below 350 s", "mint"]]},
             {"say": "On a Linux router, `conntrack -L` shows each open call, with the seconds that are left.",
              "voice": "On a Linux router, conntrack dash L shows each open call, with the seconds that are left.",
              "mark": ["calls"], "line": [0, 1]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "routing", "tracking", "mapping"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/net-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
