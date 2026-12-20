#!/usr/bin/env python3
"""The story video of net-02, "The link layer: Ethernet, MAC addresses and ARP": writes content/story/net-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/net02_stage.py): the same office floor, the
same people and the same objects, and it plays alone.

The plan:
- The place: an open-plan office floor, the link lan. It is Anna's first day, and she must give a paper to Priya at 10.10.1.20 (a ping from client to peer).
- The people: Anna (client) sends, Priya (peer) sits at her desk, and Leo stands at the centre and carries each paper (the switch).
- The stake: Anna knows the name of Priya (the IP address) but not her desk (the MAC), and a desk number changes when a container starts again.
- Steps 1 to 3 (part 1): the floor and the stake; a desk number has 48 bits, and two bits of its first byte say one card or a group, maker or software (MacAddress.kt); Docker gave two MACs in two starts, with the same two bits.
- Steps 4 to 6 (part 2): Leo learns each desk from the sender of a paper and keeps a list (the FDB); a paper to a known desk goes to one desk, a call to an unknown desk goes to every desk; the Linux bridge keeps a note for 300 seconds; Priya hears four calls and no paper (the capture on peer); the broadcast domain.
- Steps 7 to 12 (part 3): a seating chart breaks; Anna calls who-has 10.10.1.20 and only Priya answers, to Anna alone (the capture on client); a sequence diagram of the question, the answer and the ping; the 28 bytes of ARP, with an empty target MAC as the question (ArpPacket.kt); both sides note the other (ArpCache.receive); ARP checks nothing and reaches one link.
- Steps 13 to 15 (part 4): the note is trusted for 15 to 45 seconds, then STALE, then checked with up to 3 questions; the empty desk fails, and the error comes from Anna herself; at a failover, a standby desk takes the address and announces its desk (gratuitous ARP), and each note changes at once.
- Step 16: how to do it on your own computer: the lab commands, the 16 tests, the files.
- Step 17: the return.
- The first fix that fails: a printed seating chart (a file of IP and MAC pairs). It breaks at the first change: a new card, a new container, a new owner of an address.
- The turn: Anna asks the whole floor at the moment of need, only the owner answers, and both sides keep a note that expires on purpose.
- The real thing: ip link, bridge fdb, the tcpdump captures on peer and client, ip neigh, sysctl, ping, and MacAddress.kt, ArpPacket.kt and ArpCache.kt of the lab, in code panels.
- The cost or the limit: ARP checks nothing, so any card can answer for any address; an old note waits up to 45 seconds, so a failover must announce itself; ARP reaches one link only.
- The return: the next paper of Anna reaches the right desk. In your code, look for the address that moves at a failover, and read the From address of Destination Host Unreachable first.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net02_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-01/n2")
LESSON = json.loads((ROOT / "content/lessons/net-02.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "mac": (LAB / "solution/kotlin/sfz/net/l02/MacAddress.kt").read_text(),
    "pkt": (LAB / "solution/kotlin/sfz/net/l02/ArpPacket.kt").read_text(),
    "cache": (LAB / "solution/kotlin/sfz/net/l02/ArpCache.kt").read_text(),
    "tests": "\n".join(f.read_text() for f in (LAB / "test/kotlin/sfz/net/l02").glob("*.kt")),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake")) + "\n" + json.dumps(LESSON["lab"])
             ).replace("`", ""),
    "task": "cd labs && ./gradlew :net:test --tests 'sfz.net.l02.*'",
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


L_A, L_P, L_R, L_E, L_S = "la", "lp", "lr", "le", "ls"
BASE = ["leo", "router", "empty", "anna", "priya", "na", "np"]
START = {"na": {"total": "?", "fresh": False, "bad": False}, "np": {"total": "?", "fresh": False, "bad": False}}
NOTED = {"na": {"total": "be:b9", "fresh": False, "bad": False}, "np": {"total": "2e:01", "fresh": False, "bad": False}}
FLOOD = [[L_A, "ping", 0, "back"], [L_R, "ping", 800], [L_E, "ping", 800], [L_P, "ping", 800]]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the list in which Leo keeps the desks he learned (the FDB of the switch),
# and the standby desk that takes the address of Priya at a failover (it stands in the place of her desk)
things["fdb"] = {"kind": "NoteCard", "at": [7, -7], "phone": None, "name": "Leo's list",
                 "opts": {"title": "Leo's list", "rows": ["", "", ""], "blank": True}}
things["standby"] = {"kind": "ServiceDesk", "at": [10, 0], "phone": None, "name": "Standby, 10.10.1.20",
                     "opts": {"sign": "standby", "skin": "medium", "hair": "#3b2a20", "shirt": "green"}}
links = dict(STAGE["links"])
links[L_S] = ["leo", "standby", {"heads": "both"}]
HIDE_S = {L_S: "hide"}

SEQ_ARP = seq(["Anna", "Leo", "Priya", "Router desk"], [
    {"from": "Anna", "to": "Leo", "label": "who-has 10.10.1.20?"},
    {"from": "Leo", "to": "Priya", "label": "who-has (to each desk)"},
    {"from": "Leo", "to": "Router desk", "label": "who-has (to each desk)"},
    {"from": "Priya", "to": "Leo", "label": "is-at be:b9:23:3a:87:27", "kind": "reply"},
    {"from": "Leo", "to": "Anna", "label": "is-at (to Anna only)", "kind": "reply"},
    {"from": "Anna", "to": "Priya", "label": "ping"},
    {"from": "Priya", "to": "Anna", "label": "ping reply, no question", "kind": "reply"},
], label="ARP: one broadcast question, one answer to the asker, then the ping")

STORY = {
    "slug": "net-02", "lesson": "net-02", "section": 0,
    "title": "One question to the whole floor finds a desk: ARP",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: a name for each card
        {"part": 0, "title": "Anna knows Priya's name, but not her desk",
         "chips": ["`ping` from `client` to `peer`", "An IP address, then a MAC", "The desk number changes"],
         "show": BASE, "set": START, "links": HIDE_S,
         "beats": [
             {"say": "It is Anna's first day on an open office floor. She must give a paper to Priya at 10.10.1.20.",
              "voice": "It is Anna's first day on an open office floor. She must give a paper to Priya, at ten dot ten dot one dot twenty.",
              "mark": ["anna"], "notes": [["top", "a paper for 10.10.1.20", "sand"]]},
             {"say": "Leo stands at the centre of the floor and carries each paper to its desk.",
              "mark": ["leo"]},
             {"say": "Anna knows the name of Priya, but not the number of her desk. Leo needs the desk number.",
              "mark": ["priya"], "notes": [["right", "name known, desk unknown", "danger"]]},
             {"say": "In the code, the floor is one link, and the name is an IP address. The desk number is a MAC address.",
              "mark": ["anna", "priya"], "notes": [["top", "the desk: a MAC address", "sand"]]},
             {"say": "And a desk number changes without notice. Make a guess: how does Anna find the desk?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "Two bits of the first byte describe the card",
         "chips": ["`MacAddress.kt`", "48 bits: OUI, I/G bit, U/L bit", "A group address reaches many"],
         "show": BASE, "set": START, "links": HIDE_S,
         "code": {"title": "MacAddress.kt", "lines": cut("mac",
             "val firstOctet: Int get() =",
             "  ((bits shr 40) and 0xff).toInt()",
             "val isMulticast: Boolean",
             "  get() = firstOctet and 0x01 != 0",
             "val isLocallyAdministered: Boolean",
             "  get() = firstOctet and 0x02 != 0")},
         "beats": [
             {"say": "A MAC address names one network card on one link. It has 48 bits, written as six bytes in hex.",
              "voice": "A MAC address names one network card on one link. It has forty-eight bits, written as six bytes in hex.",
              "mark": ["priya"], "notes": [["right", "48 bits in hex", "plain"]]},
             {"say": "Each frame starts with the destination MAC, then the source MAC. A card keeps the frames for its own address.",
              "mark": ["anna"]},
             {"say": "The first 3 bytes are the OUI, a prefix that a maker gets. The maker numbers its cards with the other 3.",
              "voice": "The first three bytes are the O U I, a prefix that a maker gets. The maker numbers its cards with the other three.",
              "mark": ["priya"], "line": [0, 1], "notes": [["right", "OUI: the maker's prefix", "plain"]]},
             {"say": "Bit 0 of the first byte is the group bit. A 0 means one card, and a 1 means a group.",
              "voice": "Bit zero of the first byte is the group bit. A zero means one card, and a one means a group.",
              "mark": ["anna"], "line": [2, 3], "notes": [["left", "I/G bit: card or group", "plain"]]},
             {"say": "Bit 1 is the local bit. A 1 means that an administrator or a program chose the address.",
              "voice": "Bit one is the local bit. A one means that an administrator or a program chose the address.",
              "mark": ["anna"], "line": [4, 5], "notes": [["left", "U/L bit: software chose it", "plain"]]},
         ]},
        {"part": 0, "title": "Each start of the box gives a new MAC",
         "chips": ["`ip -br link show eth0`", "A new MAC, the same two bits", "A MAC is a poor id"],
         "show": BASE, "set": START, "links": HIDE_S,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_a",
             "fe:97:91:93:68:53",
             "first octet 254  I/G bit: 0  U/L bit: 1",
             "02:94:33:66:f7:06",
             "first octet 2  I/G bit: 0  U/L bit: 1")},
         "beats": [
             {"say": "Docker makes a virtual card for each container, and nobody buys an OUI for it.",
              "voice": "Docker makes a virtual card for each container, and nobody buys an O U I for it.",
              "mark": ["anna"]},
             {"say": "Anna starts the lab box two times. Make a guess: the same MAC, or a new one?",
              "mark": ["anna"]},
             {"say": "The first start gave a MAC with a first byte of 254. The second start gave a first byte of 2.",
              "voice": "The first start gave a MAC with a first byte of two hundred fifty-four. The second start gave a first byte of two.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "notes": [["top", "fe:97:91:93:68:53, then 02:94:...", "plain"]]},
             {"say": "The address changed, and the two bits stayed: one card, chosen by software.",
              "mark": ["anna"], "line": [1, 3], "notes": [["left", "I/G 0, U/L 1, twice", "mint"]]},
             {"say": "So a MAC is a poor name for a machine. How does a paper find a desk with a new number?",
              "mark": ["leo"], "notes": [["top", "a poor id", "danger"]]},
         ]},
        # ================= part 2: the switch learns
        {"part": 1, "title": "Leo learns each desk from the sender's paper",
         "chips": ["A switch and its FDB", "Learn the source, send to one port", "Unknown or broadcast: flood"],
         "show": BASE + ["fdb"], "set": START, "links": HIDE_S,
         "beats": [
             {"say": "Without Leo, each desk hears each paper, and only one desk can speak at a time.",
              "mark": ["leo"]},
             {"say": "Leo keeps a list. From each paper, he writes the desk of the sender and the side that it came from.",
              "mark": ["fdb"], "move": [[L_A, "req", 0, "back"]], "set": {"fdb": {"rows": ["Anna", "", ""]}},
              "notes": [["top", "learn the source desk", "plain"]]},
             {"say": "A paper for a desk on his list goes to that desk only.",
              "mark": ["router"], "set": {"fdb": {"rows": ["Anna", "router", ""]}},
              "move": [[L_A, "req", 0, "back"], [L_R, "req", 800]], "notes": [["left", "a known desk: one port", "mint"]]},
             {"say": "A paper for an unknown desk, or a call for everybody, goes to every desk. That is a flood.",
              "mark": ["leo"], "set": {"fdb": {"rows": ["Anna", "router", ""]}}, "move": FLOOD,
              "notes": [["top", "unknown or broadcast: flood", "danger"]]},
             {"say": "In the code, Leo is a switch, and his list is the FDB, the forwarding database.",
              "voice": "In the code, Leo is a switch, and his list is the F D B, the forwarding database.",
              "mark": ["fdb"], "set": {"fdb": {"rows": ["Anna", "router", ""]}},
              "notes": [["top", "Leo's list: the FDB", "sand"]]},
         ]},
        {"part": 1, "title": "The Linux bridge keeps each note for 300 seconds",
         "chips": ["`bridge fdb` in the lab box", "`ageing_time 30000`", "Old notes go away"],
         "show": BASE + ["fdb"], "set": dict(START, fdb={"rows": ["Anna", "router", ""]}), "links": HIDE_S,
         "code": {"title": "Output on the test Mac", "lines": cut("run_bridge",
             "ageing_time 30000",
             "ping ok",
             "72:53:71:25:40:2a dev va master br0",
             "c2:25:14:71:05:3b dev vb master br0")},
         "beats": [
             {"say": "Linux has a software switch: the Linux bridge. By default, it learns and floods.",
              "mark": ["leo"]},
             {"say": "A new bridge in the lab box printed thirty thousand, in hundredths of a second. So a note stays for 300 seconds.",
              "voice": "A new bridge in the lab box printed thirty thousand, in hundredths of a second. So a note stays for three hundred seconds.",
              "mark": ["fdb"], "line": [0], "notes": [["top", "30000 hundredths: 300 s", "plain"]]},
             {"say": "After one ping between two cards, the list showed two MAC addresses, each with its port.",
              "mark": ["fdb"], "line": [1, 2, 3], "notes": [["top", "two MACs, two ports", "mint"]]},
         ]},
        {"part": 1, "title": "Priya hears four calls, and not one paper",
         "chips": ["tcpdump on `peer`", "4 ARP broadcasts, 0 pings", "A broadcast reaches each desk"],
         "show": BASE + ["fdb"], "set": dict(START, fdb={"rows": ["Anna", "router", ""]}), "links": HIDE_S,
         "code": {"title": "tcpdump on peer", "lines": cut("box2 run_b_peer",
             "0a:33:bc:eb:df:6f > ff:ff:ff:ff:ff:ff,",
             "... Request who-has 10.10.1.2",
             "  tell 10.10.1.10, length 28",
             "... Request who-has 10.10.1.99",
             "  tell 10.10.1.10, length 28",
             "4 packets captured")},
         "beats": [
             {"say": "Priya listens to her side of the floor. Anna sends two pings to the router desk, and two to 10.10.1.99.",
              "voice": "Priya listens to her side of the floor. Anna sends two pings to the router desk, and two to ten dot ten dot one dot ninety-nine.",
              "mark": ["priya"], "move": [[L_A, "req", 0, "back"], [L_R, "req", 800]]},
             {"say": "Nobody sits at 10.10.1.99. Make a guess: which of these packets does Priya see?",
              "voice": "Nobody sits at ten dot ten dot one dot ninety-nine. Make a guess: which of these packets does Priya see?",
              "mark": ["empty"]},
             {"say": "Priya saw four calls, and no ping. Each call went to the broadcast address, all ones.",
              "mark": ["priya"], "line": [0, 5], "move": FLOOD, "notes": [["right", "4 calls, 0 pings", "plain"]]},
             {"say": "One call asked for the router desk. The call for 10.10.1.99 came three times, about one second apart.",
              "voice": "One call asked for the router desk. The call for ten dot ten dot one dot ninety-nine came three times, about one second apart.",
              "mark": ["empty"], "line": [1, 2, 3, 4], "move": FLOOD},
             {"say": "All the desks that one call reaches form a broadcast domain. A router does not pass a call on.",
              "mark": ["router"], "notes": [["top", "one broadcast domain", "sand"]]},
         ]},
        # ================= part 3: ARP
        {"part": 2, "title": "A printed chart breaks at the first desk change",
         "chips": ["A file of IP and MAC pairs", "A new card, container or owner", "The chart is wrong, quietly"],
         "show": BASE, "set": START, "links": HIDE_S,
         "code": {"title": "in a shell on client", "lines": cut("box3",
             "ip neigh flush all",
             "tcpdump -l -i eth0 -e -nn arp 2>/dev/null &",
             "sleep 1; ping -c 1 10.10.1.20 > /dev/null",
             "kill %1",
             "ip neigh show")},
         "beats": [
             {"say": "Anna tries a first fix: a printed chart of desks, with each name and its desk.",
              "mark": ["anna"], "notes": [["top", "first fix: a chart", "danger"]]},
             {"say": "The chart breaks at the first change: a new card, a new container, or a new owner of an address.",
              "mark": ["priya"], "notes": [["right", "the chart is now wrong", "danger"]]},
             {"say": "So Anna asks at the moment of need. A question at that moment is always correct.",
              "mark": ["anna"], "notes": [["top", "ask at need", "mint"]]},
             {"say": "In the lab, Anna first empties her notes. Then she listens on her own card and sends one ping to Priya.",
              "mark": ["na"], "line": [0, 1, 2], "set": {"na": {"total": "?"}}},
         ]},
        {"part": 2, "title": "Anna asks the whole floor, and only Priya answers",
         "chips": ["ARP, RFC 826", "Request who-has, then Reply is-at", "The answer goes to Anna only"],
         "show": BASE, "set": START, "links": HIDE_S,
         "code": {"title": "tcpdump on client", "lines": cut("box3 text",
             "2e:01:7c:79:cc:f0 > ff:ff:ff:ff:ff:ff,",
             "... Request who-has 10.10.1.20",
             "  tell 10.10.1.10, length 28",
             "be:b9:23:3a:87:27 > 2e:01:7c:79:cc:f0,",
             "... Reply 10.10.1.20 is-at be:b9:23:3a:87:27",
             "10.10.1.20 dev eth0 lladdr be:b9:23:3a:87:27",
             "  REACHABLE")},
         "beats": [
             {"say": "Anna calls across the floor: who has 10.10.1.20? Tell 10.10.1.10.",
              "voice": "Anna calls across the floor: who has ten dot ten dot one dot twenty? Tell ten dot ten dot one dot ten.",
              "mark": ["anna"], "line": [0, 1, 2], "move": FLOOD, "notes": [["top", "who-has 10.10.1.20?", "plain"]]},
             {"say": "Everybody hears the call. Only Priya waves, and she answers to Anna alone.",
              "mark": ["priya"], "line": [3, 4], "move": [[L_P, "back", 0, "back"], [L_A, "back", 800]],
              "notes": [["right", "is-at be:b9:23:3a:87:27", "mint"]]},
             {"say": "In the code, this is ARP, the Address Resolution Protocol of RFC 826.",
              "voice": "In the code, this is ARP, the address resolution protocol of R F C eight hundred twenty-six.",
              "mark": ["priya"], "notes": [["top", "ARP: RFC 826", "sand"]]},
             {"say": "Anna writes the desk on her sticky note. Her next papers leave at once, with no call.",
              "mark": ["na"], "line": [5, 6], "set": {"na": {"total": "be:b9", "fresh": True}},
              "move": [[L_A, "req", 0, "back"], [L_P, "req", 800]]},
         ]},
        {"part": 2, "title": "One question goes everywhere, one answer goes back",
         "chips": ["Broadcast question, unicast answer", "The ping follows the answer", "Priya asks nothing back"],
         "flat": {"svg": SEQ_ARP},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna sends her question to Leo.",
              "n": 1, "hi": ["m0"]},
             {"say": "The question goes to the broadcast address, so Leo takes it to every desk.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Only Priya answers. Her answer goes to the MAC of Anna, so Leo takes it to Anna alone.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Then the ping goes out. Priya answers the ping at once, with no question of her own.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 2, "title": "An empty field in 28 bytes is the question",
         "chips": ["`ArpPacket.kt`", "EtherType `0x0806`, 28 bytes", "Target MAC: all zeros"],
         "show": BASE, "set": dict(START, na={"total": "be:b9"}), "links": HIDE_S,
         "code": {"title": "ArpPacket.kt", "lines": cut("pkt",
             "offset  size  field",
             " 0      2     hardware type",
             "   1 = Ethernet",
             " 2      2     protocol type",
             " 6      2     operation",
             "   1 = request, 2 = reply",
             "18      6     target MAC",
             "all zeros in a request: that is the question")},
         "beats": [
             {"say": "The call of Anna is not an IP packet. It rides in an Ethernet frame with its own type.",
              "mark": ["anna"], "notes": [["top", "EtherType 0x0806", "plain"]]},
             {"say": "The message has 28 bytes. First come the hardware type, 1 for Ethernet, and the protocol type for IPv4.",
              "voice": "The message has twenty-eight bytes. First come the hardware type, one for Ethernet, and the protocol type for I P version four.",
              "mark": ["anna"], "line": [1, 2, 3]},
             {"say": "Then the operation: 1 for a question, and 2 for an answer.",
              "voice": "Then the operation: one for a question, and two for an answer.",
              "mark": ["anna"], "line": [4, 5]},
             {"say": "Then the MAC and IP of the sender and of the target. In a question, the target MAC is all zeros.",
              "mark": ["priya"], "line": [6, 7], "notes": [["right", "target MAC: all zeros", "mint"]]},
             {"say": "That empty field is the question, like a blank space for the desk on a form.",
              "mark": ["priya"], "line": [7]},
         ]},
        {"part": 2, "title": "Priya notes Anna from the question itself",
         "chips": ["`ArpCache.receive`", "Learn the sender, then reply", "Strangers are not added"],
         "show": BASE, "set": dict(START, na={"total": "be:b9"}), "links": HIDE_S,
         "code": {"title": "ArpCache.kt", "lines": cut("cache",
             "if (packet.targetIp != myIp) return null",
             "if (known == null) table[packet.senderIp] =",
             "  Entry(packet.senderMac, now)",
             "if (packet.op != ArpPacket.REQUEST)",
             "  return null",
             "return ArpPacket(",
             "  op = ArpPacket.REPLY,",
             "  senderMac = myMac, senderIp = myIp,")},
         "beats": [
             {"say": "Priya also writes Anna's desk on her own note. She reads it from the sender fields of the question.",
              "mark": ["np"], "line": [1, 2], "set": {"np": {"total": "2e:01", "fresh": True}},
              "notes": [["right", "peer: 10.10.1.10 DELAY", "plain"]]},
             {"say": "So Priya can answer the ping with no question of her own. That rule of RFC 826 makes ARP cheap.",
              "voice": "So Priya can answer the ping with no question of her own. That rule of R F C eight hundred twenty-six makes ARP cheap.",
              "mark": ["priya"], "move": [[L_P, "req", 0, "back"], [L_A, "req", 800]]},
             {"say": "In the code, the sticky note is the ARP cache. Linux calls it the neighbour table.",
              "mark": ["na", "np"], "notes": [["top", "sticky note: the ARP cache", "sand"]]},
             {"say": "In the lab code, a question for somebody else stops early. Only a question for Priya adds the sender.",
              "mark": ["np"], "line": [0, 1, 2]},
             {"say": "Then a question gets an answer, with the MAC and IP of Priya in the sender fields.",
              "mark": ["priya"], "line": [3, 4, 5, 6, 7]},
         ]},
        {"part": 2, "title": "ARP checks nothing, and it reaches one floor",
         "chips": ["Any card can answer", "The asker takes the answer", "Another network: ask the router"],
         "show": BASE, "set": NOTED, "links": HIDE_S,
         "code": {"title": "ArpCache.kt", "lines": cut("cache",
             "val known = table[packet.senderIp]",
             "if (known != null) {",
             "  known.mac = packet.senderMac",
             "  known.updatedAt = now",
             "}")},
         "beats": [
             {"say": "Now the limit. Any desk on the floor can wave and say: I am Priya.",
              "mark": ["empty"], "notes": [["top", "anybody can wave", "danger"]]},
             {"say": "ARP checks nothing. The asker takes the answer, and a known entry takes each new MAC that it hears.",
              "mark": ["na"], "line": [0, 1, 2, 3], "notes": [["left", "no check of the answer", "danger"]]},
             {"say": "And ARP reaches one floor only. For an address on another network, Anna asks for the desk of the router.",
              "mark": ["router"], "move": [[L_A, "ping", 0, "back"], [L_R, "back", 900, "back"], [L_A, "back", 1500]]},
             {"say": "And people change desks. How long can Anna trust her note?",
              "mark": ["na"]},
         ]},
        # ================= part 4: expiry, probes and announcements
        {"part": 3, "title": "Anna trusts her note for 15 to 45 seconds",
         "chips": ["`ip neigh` and `sysctl`", "REACHABLE, STALE, then 3 questions", "An old note can be wrong"],
         "show": BASE, "set": NOTED, "links": HIDE_S,
         "code": {"title": "in a shell on client", "lines": cut("box4",
             "10.10.1.20 dev eth0 lladdr 0e:ff:99:bc:74:b0",
             "  REACHABLE",
             "10.10.1.20 dev eth0 lladdr 0e:ff:99:bc:74:b0",
             "  STALE",
             "net.ipv4.neigh.eth0.base_reachable_time_ms",
             "net.ipv4.neigh.eth0.delay_first_probe_time",
             "net.ipv4.neigh.eth0.ucast_solicit")},
         "beats": [
             {"say": "An answer can become false at any moment. A card changes, or an address moves to a standby machine.",
              "mark": ["priya"]},
             {"say": "So the note expires on purpose. The base time is 30000 milliseconds, so an entry is valid for 15 to 45 seconds.",
              "voice": "So the note expires on purpose. The base time is thirty thousand milliseconds, so an entry is valid for fifteen to forty-five seconds.",
              "mark": ["na"], "line": [4], "notes": [["left", "valid: 15 to 45 s", "plain"]]},
             {"say": "After 50 seconds with no paper, the note of Anna said STALE. The kernel still uses a stale note.",
              "voice": "After fifty seconds with no paper, the note of Anna said stale. The kernel still uses a stale note.",
              "mark": ["na"], "line": [0, 1, 2, 3], "set": {"na": {"bad": True}}, "notes": [["left", "STALE, still used", "danger"]]},
             {"say": "At its next use, the kernel waits 5 seconds for a sign of life, a TCP ACK.",
              "voice": "At its next use, the kernel waits five seconds for a sign of life, a T C P ack.",
              "mark": ["na"], "line": [5], "set": {"na": {"bad": True}}},
             {"say": "Then it sends up to 3 questions to the old desk alone. With no answer, the entry fails.",
              "voice": "Then it sends up to three questions to the old desk alone. With no answer, the entry fails.",
              "mark": ["priya"], "line": [6], "set": {"na": {"bad": False, "fresh": True}},
              "move": [[L_A, "ping", 0, "back"], [L_P, "ping", 800]], "notes": [["left", "3 checks, one desk", "plain"]]},
         ]},
        {"part": 3, "title": "The error about the empty desk comes from Anna",
         "chips": ["`ping -c 3 10.10.1.99`", "From 10.10.1.10: Anna herself", "`FAILED` in the neighbour table"],
         "show": BASE, "set": NOTED, "links": HIDE_S,
         "code": {"title": "in a shell on client", "lines": cut("box4",
             "ping -c 3 10.10.1.99",
             "From 10.10.1.10 icmp_seq=1 Destination...",
             "From 10.10.1.10 icmp_seq=2 Destination...",
             "From 10.10.1.10 icmp_seq=3 Destination...",
             "10.10.1.99 dev eth0 FAILED")},
         "beats": [
             {"say": "Anna pings the empty desk three times. Make a guess: who sends the error?",
              "mark": ["empty"], "line": [0]},
             {"say": "The kernel calls three times, about one second apart. Nobody waves.",
              "mark": ["empty"], "move": FLOOD},
             {"say": "Each line says Destination Host Unreachable, from 10.10.1.10. That is the address of Anna herself.",
              "voice": "Each line says destination host unreachable, from ten dot ten dot one dot ten. That is the address of Anna herself.",
              "mark": ["anna"], "line": [1, 2, 3], "notes": [["left", "From 10.10.1.10: Anna", "danger"]]},
             {"say": "No other machine said anything. The kernel marked the entry as failed.",
              "mark": ["empty"], "line": [4], "notes": [["top", "10.10.1.99 FAILED", "plain"]]},
             {"say": "So read the From address first. If it is your own, the problem is on your own floor.",
              "mark": ["anna"], "notes": [["top", "read the From address first", "mint"]]},
         ]},
        {"part": 3, "title": "At a failover, the standby desk announces itself",
         "chips": ["An ARP announcement, RFC 5227", "Each note takes the new MAC", "A missed announcement: 45 s"],
         "show": BASE, "set": NOTED, "links": HIDE_S,
         "code": {"title": "ArpCache.kt", "lines": cut("cache",
             "If the sender's IP is already in the table",
             "(fresh or old), overwrite its MAC with the",
             "sender's MAC and reset its time.",
             "This is how a gratuitous ARP moves an IP",
             "to a new card.",
             "known.mac = packet.senderMac",
             "known.updatedAt = now")},
         "beats": [
             {"say": "One day the machine of Priya stops. A standby machine takes her address, 10.10.1.20.",
              "voice": "One day the machine of Priya stops. A standby machine takes her address, ten dot ten dot one dot twenty.",
              "mark": ["standby"], "remove": ["priya", "np"], "add": ["standby"], "links": {L_P: "hide", L_S: "solid"},
              "notes": [["right", "a standby takes 10.10.1.20", "plain"]]},
             {"say": "A failover cannot wait 45 seconds. So the standby desk calls out its own desk to the whole floor.",
              "voice": "A failover cannot wait forty-five seconds. So the standby desk calls out its own desk to the whole floor.",
              "mark": ["standby"], "links": {L_P: "hide", L_S: "solid"},
              "move": [[L_S, "ping", 0, "back"], [L_A, "ping", 800], [L_R, "ping", 800], [L_E, "ping", 800]]},
             {"say": "RFC 5227 calls it an ARP announcement. Many engineers call it gratuitous ARP.",
              "voice": "R F C five thousand two hundred twenty-seven calls it an ARP announcement. Many engineers call it gratuitous ARP.",
              "mark": ["standby"], "links": {L_P: "hide", L_S: "solid"}, "notes": [["top", "gratuitous ARP", "sand"]]},
             {"say": "Each machine with a note for that address takes the new MAC at once. That is the update rule of RFC 826.",
              "voice": "Each machine with a note for that address takes the new MAC at once. That is the update rule of R F C eight hundred twenty-six.",
              "mark": ["na"], "line": [3, 4, 5, 6], "links": {L_P: "hide", L_S: "solid"},
              "set": {"na": {"total": "new", "fresh": True}}, "notes": [["left", "the note takes it", "mint"]]},
             {"say": "A machine that misses the announcement keeps the old desk until its note goes stale, up to 45 seconds.",
              "voice": "A machine that misses the announcement keeps the old desk until its note goes stale, up to forty-five seconds.",
              "mark": ["na"], "links": {L_P: "hide", L_S: "solid"}, "notes": [["top", "missed: up to 45 s", "danger"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "16 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box2 box3",
             "cd labs",
             "docker compose -f env/net.yml up -d client peer router",
             "docker compose -f env/net.yml exec client bash",
             "ip neigh flush all",
             "sleep 1; ping -c 1 10.10.1.20 > /dev/null; sleep 1",
             "ip neigh show",
             "./gradlew :net:test --tests 'sfz.net.l02.*'",
             "all 16 tests failed",
             "net/src/main/kotlin/sfz/net/l02/MacAddress.kt",
             "net/src/main/kotlin/sfz/net/l02/ArpPacket.kt",
             "net/src/main/kotlin/sfz/net/l02/ArpCache.kt",
             "All 16 tests in MacAddressTest,",
             "  ArpPacketTest and ArpCacheTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start `client`, `peer` and `router` with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start client, peer and router with Docker.",
              "line": [0, 1]},
             {"say": "Open a shell on `client`, empty the neighbour table, ping Priya, and read the table again.",
              "voice": "Open a shell on client, empty the neighbour table, ping Priya, and read the table again.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 16 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all sixteen tests failed at first.",
              "line": [6, 7]},
             {"say": "Write the two bits in `MacAddress.kt`, and `decode` in `ArpPacket.kt`. Then write `lookup` and `receive` in `ArpCache.kt`.",
              "voice": "Write the two bits in MAC address dot K T, and decode in ARP packet dot K T. Then write lookup and receive in ARP cache dot K T.",
              "line": [8, 9, 10]},
             {"say": "Run the tests until all 16 pass. The names of the tests give the rules of RFC 826.",
              "voice": "Run the tests until all sixteen pass. The names of the tests give the rules of R F C eight hundred twenty-six.",
              "line": [11, 12]},
         ]},
        {"part": 3, "title": "Back on the floor, the paper finds its desk",
         "chips": ["`ip neigh show`", "Ask, note, expire, announce", "A moved address, a stale note"],
         "show": BASE, "set": NOTED, "links": HIDE_S,
         "code": {"title": "in a shell on client", "lines": cut("box3 box4",
             "ip neigh show",
             "10.10.1.20 dev eth0 lladdr be:b9:23:3a:87:27",
             "  REACHABLE")},
         "beats": [
             {"say": "The next morning, Anna has a new paper for Priya. She calls one time, Priya waves, and both write a note.",
              "mark": ["anna"], "line": [0, 1, 2], "set": {"na": {"total": "be:b9", "fresh": True}},
              "move": [[L_A, "ping", 0, "back"], [L_P, "back", 900, "back"], [L_A, "back", 1500]]},
             {"say": "Leo carries the paper to the right desk, and no other desk hears it.",
              "mark": ["priya"], "move": [[L_A, "req", 0, "back"], [L_P, "req", 800]],
              "notes": [["top", "the paper finds its desk", "mint"]]},
             {"say": "In your code, look for the address that moves at a failover. Does the new machine announce its MAC?",
              "mark": ["priya"], "notes": [["top", "which address moves?", "sand"]]},
             {"say": "And when ping says Destination Host Unreachable, read the From address first.",
              "voice": "And when ping says destination host unreachable, read the from address first.",
              "mark": ["anna"], "notes": [["top", "read the From address", "mint"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "anything", "string", "ping", "forwarding"}:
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
    out = ROOT / "content/story/net-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
