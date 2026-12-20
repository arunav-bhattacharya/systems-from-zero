#!/usr/bin/env python3
"""The story video of net-09, "DNS: how a name becomes an address": writes content/story/net-09.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/net09_stage.py): the same floor of directory
enquiries, the same people and the same objects, and it plays alone.

The plan:
- The place: directory enquiries, on the morning that the ledger moves to a new address. Your payments app finds the ledger by its name, and it calls directory enquiries for the number.
- The people: Ben, your payments app (the program and its stub resolver), and Anna, the operator of directory enquiries (the recursive resolver), with three phone books (root, com, the company book) and a card for each number (a cached copy).
- The stake: the owner moves the ledger from .40 to .41 and tells nobody, and Ben keeps on calling the old address.
- Steps 1 and 2 (part 1): the move, the people and the guess; a name read from the right, each book (zone) knows only who keeps the next one (delegation, NS records), only the company book is authoritative; a record has a name, a type, a TTL and data.
- Steps 3 to 5 (part 2): the stub inside Ben (getaddrinfo, /etc/hosts, /etc/resolv.conf, the RD flag); a sequence diagram of the walk (two referrals with glue, one answer with AA); the real dig +trace output, 74 to 106 ms, a com server with no answer section, referrals kept two days.
- Steps 6 and 7 (part 3): one question and its answer from near, in a tcpdump capture (29 and 61 bytes, the ID 4064, the flags, the counts, the labels); the pointer c0 0c and readName of the lab; a TTL of 30 from 1.1.1.1 in place of 300.
- Steps 8 to 11 (part 4): the move in the lab (.40 with a TTL of 30, the authority says .41 at once, Anna says .40 with 29 and 14 s left, then .41); the resolver log and why nothing travels; lower the TTL one old TTL before the move; a "no" is a copy too (NXDOMAIN, the SOA, min of 3600 and 60, ResolverCache.put).
- Steps 12 and 13 (part 5): Ben's own card, the JVM cache (30 s, 10 s for a failure, 20 or 21 s after the change, within 1 s with the cache off); the open line of the pool, the maximum connection lifetime, three clocks.
- Step 14: how to do it on your own computer. Step 15: the return.
- The first fix that fails: change the record and wait for it to "propagate". Nothing travels: each card lives its full TTL, and the change of the address and the TTL in one step keeps each old copy for its full old life.
- The turn: lower the TTL one old TTL before the move, and give each pool a maximum connection lifetime. Then each copy runs out on a clock that you know.
- The real thing: dig +trace, dig +norecurse, the tcpdump capture, the resolver log, the JvmCache output, readName of DnsCodec.kt and put of ResolverCache.kt, in code panels.
- The cost or the limit: a short TTL means more walks; the JVM keeps its own 30 s whatever the TTL; a pooled connection never asks DNS again.
- The return: the next move of the ledger, and three known clocks. In your code, look for each copy of an address that your service keeps, and the clock that ends each one: compare dig +norecurse at one server of the zone with plain dig.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net09_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
LESSON = json.loads((ROOT / "content/lessons/net-09.json").read_text())
NOTE = (ROOT / "brief/retrofit/net-09.md").read_text()


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _tabs(s):
    """dig puts tabs between the fields of a record: one space for each run of tabs, so that a line fits the panel."""
    return re.sub(r"\t+", " ", s)


SRC = {
    "codec": (LAB / "solution/kotlin/sfz/net/l09/DnsCodec.kt").read_text(),
    "cache": (LAB / "solution/kotlin/sfz/net/l09/ResolverCache.kt").read_text(),
    "jvm": (LAB / "demo/java/sfz/net/l09/demo/JvmCache.java").read_text(),
    "box2": _tabs(_try_text(1)), "box3": _try_text(2), "box4": _tabs(_try_text(3)), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", "") + "\n" + NOTE.replace("`", ""),
}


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


BA, AR, AC, AO, BO = "ba", "ar", "ac", "ao", "bo"
BASE = ["anna", "root", "com", "corp", "ben", "card", "bcard", "clock"]
NOPOOL = {BO: "hide"}
CARD40 = {"card": {"total": ".40"}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a stopwatch for the time of one walk of the tree
things["watch"] = {"kind": "Stopwatch", "at": [8, -8], "phone": None, "name": "One walk", "opts": {"value": 0}}

SEQ_WALK = seq(["Anna", "Root", "com", "Company"], [
    {"from": "Anna", "to": "Root", "label": "example.com A?"},
    {"from": "Root", "to": "Anna", "label": "referral, glue", "kind": "reply"},
    {"from": "Anna", "to": "com", "label": "example.com A?"},
    {"from": "com", "to": "Anna", "label": "referral: hera, elliott", "kind": "reply"},
    {"from": "Anna", "to": "Company", "label": "example.com A?"},
    {"from": "Company", "to": "Anna", "label": "AA: two A records, TTL 300", "kind": "reply"},
], label="The walk of a recursive resolver: two referrals, then one authoritative answer")

STORY = {
    "slug": "net-09", "lesson": "net-09", "section": 0,
    "title": "The ledger moves, and each copy of its address runs out alone",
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
        # ================= part 1: a name is read from the right, one owner at each dot
        {"part": 0, "title": "This morning the ledger moves to a new address",
         "chips": ["Ben: your payments app", "Anna: directory enquiries", "Three phone books, one card"],
         "show": BASE, "links": NOPOOL,
         "beats": [
             {"say": "It is the morning of a move. Today the ledger server of your payments app goes to a new address.",
              "mark": ["corp"], "notes": [["top", "the ledger moves today", "sand"]]},
             {"say": "Ben is your payments app. He knows the ledger only by its name, `ledger.pay.test`.",
              "voice": "Ben is your payments app. He knows the ledger only by its name, ledger dot pay dot test.",
              "mark": ["ben"], "notes": [["left", "only a name", "sand"]]},
             {"say": "For the number of a name, Ben calls directory enquiries. Anna, the operator, finds it for him.",
              "mark": ["anna"], "move": [[BA, "req", 0]], "notes": [["top", "Anna: the operator", "sand"]]},
             {"say": "Anna reads three phone books: the root book, the com book and the company book.",
              "mark": ["root", "com", "corp"]},
             {"say": "Then she writes the number on a card, with an expiry time, and reads the card for the next caller.",
              "mark": ["card"], "set": CARD40, "move": [[BA, "back", 0, "back"]]},
             {"say": "The owner moves the ledger and tells nobody. Make a guess: how long does Ben call the old address?",
              "mark": ["ben"], "set": CARD40, "notes": [["top", "the owner tells nobody", "danger"]]},
         ]},
        {"part": 0, "title": "Each book knows only who keeps the next one",
         "chips": ["`www.example.com.`, read from the right", "A zone, a delegation, NS records",
                   "Only the last book is authoritative"],
         "show": BASE, "links": NOPOOL,
         "code": {"title": "dig +trace, from one run", "lines": cut("box2",
             "com. 172800 IN NS b.gtld-servers.net.",
             "...(g.root-servers.net) in 44 ms",
             "...172800 IN NS hera.ns.cloudflare.com.",
             "...(f.gtld-servers.net) in 20 ms",
             "example.com. 300 IN A 104.20.23.154",
             "...(hera.ns.cloudflare.com) in 13 ms")},
         "beats": [
             {"say": "In the code, the phone books are DNS, the Domain Name System. It turns a name into an IP address.",
              "voice": "In the code, the phone books are D N S, the Domain Name System. It turns a name into an I P address.",
              "mark": ["anna"], "notes": [["top", "DNS: name to address", "sand"]]},
             {"say": "Read a name from the right. In `www.example.com.`, the last dot is the root, then comes `com`.",
              "voice": "Read a name from the right. In W W W dot example dot com dot, the last dot is the root, then comes com.",
              "mark": ["root"], "notes": [["left", "the last dot: the root", "plain"]]},
             {"say": "The root book knows only who keeps `com`. On the test Mac, it named 13 servers for `com`.",
              "voice": "The root book knows only who keeps com. On the test Mac, it named thirteen servers for com.",
              "mark": ["root"], "line": [0, 1], "move": [[AR, "req", 0], [AR, "msg", 900, "back"]]},
             {"say": "The `com` book knows only who keeps `example.com`: two servers of Cloudflare, `hera` and `elliott`.",
              "voice": "The com book knows only who keeps example dot com: two servers of Cloudflare, Hera and Elliott.",
              "mark": ["com"], "line": [2, 3], "move": [[AC, "req", 0], [AC, "msg", 900, "back"]],
              "notes": [["right", "com: who keeps example.com", "plain"]]},
             {"say": "Only the company book has the address. It gave an A record, an IPv4 address, with a TTL of 300.",
              "voice": "Only the company book has the address. It gave an A record, an I P version four address, with a T T L of three hundred.",
              "mark": ["corp"], "line": [4, 5], "move": [[AO, "req", 0], [AO, "back", 900, "back"]]},
             {"say": "TTL means time to live: the number of seconds that anyone can keep a copy.",
              "voice": "T T L means time to live: the number of seconds that anyone can keep a copy.",
              "mark": ["card"], "notes": [["top", "TTL: seconds per copy", "plain"]]},
             {"say": "In the code, each book is a zone. A parent zone hands a child zone to other servers with NS records.",
              "voice": "In the code, each book is a zone. A parent zone hands a child zone to other servers with N S records.",
              "mark": ["root", "com"], "notes": [["top", "a book: a zone", "sand"]]},
             {"say": "That hand-over is a delegation. The servers of the company zone are authoritative: their answer is the original.",
              "mark": ["corp"], "notes": [["right", "authoritative: the original", "mint"]]},
         ]},
        # ================= part 2: the stub asks one question, the resolver walks the tree
        {"part": 1, "title": "Ben asks one question, and Anna does the walk",
         "chips": ["The stub resolver, inside your app", "`/etc/hosts` first, then one resolver",
                   "The RD flag: do the whole job"],
         "show": BASE, "links": NOPOOL,
         "code": {"title": "JvmCache.java and the lab box", "lines": cut("jvm text box2",
             "now = InetAddress.getByName(name)",
             "grep hosts /etc/nsswitch.conf",
             "hosts: files dns",
             "...from 127.0.0.11#53(127.0.0.11)")},
         "beats": [
             {"say": "Ben has a small helper inside him: the stub resolver. In Java, `InetAddress.getByName` calls it.",
              "voice": "Ben has a small helper inside him: the stub resolver. In Java, I net address dot get by name calls it.",
              "mark": ["ben"], "line": [0], "notes": [["left", "the stub: inside your app", "sand"]]},
             {"say": "On Linux, the stub is `getaddrinfo` in the C library. First it reads the file `/etc/hosts`.",
              "voice": "On Linux, the stub is get adder info, in the C library. First it reads the file slash E T C slash hosts.",
              "mark": ["ben"], "line": [1, 2]},
             {"say": "Then it asks the one resolver in `/etc/resolv.conf`. In the lab box, that is `127.0.0.11`, the resolver of Docker.",
              "voice": "Then it asks the one resolver in slash E T C slash resolve dot conf. In the lab box, that is one hundred twenty-seven dot zero dot zero dot eleven, the resolver of Docker.",
              "mark": ["anna"], "line": [3], "move": [[BA, "req", 0]]},
             {"say": "The question of Ben has the RD flag, recursion desired. It means: do the whole job for me.",
              "voice": "The question of Ben has the R D flag, recursion desired. It means: do the whole job for me.",
              "mark": ["ben"], "notes": [["left", "RD: recursion desired", "plain"]]},
             {"say": "Anna is the recursive resolver. She does the walk, and she keeps a copy of each answer.",
              "mark": ["anna", "card"], "notes": [["top", "Anna: the recursive resolver", "sand"]]},
             {"say": "To the books, Anna sends iterative queries, with no RD flag. Each book answers only with what it knows.",
              "voice": "To the books, Anna sends iterative queries, with no R D flag. Each book answers only with what it knows.",
              "mark": ["root", "com", "corp"]},
         ]},
        {"part": 1, "title": "Two referrals, then one answer with the address",
         "chips": ["Iterative queries, no RD", "A referral and its glue", "The answer has the AA flag"],
         "flat": {"svg": SEQ_WALK},
         "beats": [
             {"say": "Anna asks the root book: what is the A record of `example.com`?",
              "voice": "Anna asks the root book: what is the A record of example dot com?",
              "n": 1, "hi": ["m0"]},
             {"say": "The root gives no address, only a referral: I do not know, but these servers do.",
              "n": 2, "hi": ["m1"]},
             {"say": "The referral names the 13 `com` servers. The glue gives their addresses, so Anna needs no extra lookup for them.",
              "voice": "The referral names the thirteen com servers. The glue gives their addresses, so Anna needs no extra lookup for them.",
              "n": 2, "hi": ["m1"]},
             {"say": "Anna asks a `com` server the same question. It refers her to `hera` and `elliott`.",
              "voice": "Anna asks a com server the same question. It refers her to Hera and Elliott.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Anna asks `hera`. It answers with the AA flag, authoritative, and two A records with a TTL of 300.",
              "voice": "Anna asks Hera. It answers with the A A flag, authoritative, and two A records with a T T L of three hundred.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Then Anna gives the address to Ben. Ben asked one question, and Anna asked three.",
              "n": 6, "hi": ["p:Anna"]},
         ]},
        {"part": 1, "title": "One full walk took 74 to 106 ms",
         "chips": ["`dig +trace` plays the resolver", "Root, com, company: three trips", "Referrals keep two days"],
         "show": BASE + ["watch"], "links": NOPOOL,
         "code": {"title": "in the lab box", "lines": cut("box2",
             "dig +trace +nodnssec example.com A",
             "dig +norecurse @a.gtld-servers.net ...",
             ";; flags: qr; QUERY: 1, ...",
             "...ANSWER: 0, AUTHORITY: 2, ADDITIONAL: 13")},
         "beats": [
             {"say": "On your computer, `dig +trace` plays the part of Anna. It asks each book in turn and prints each answer.",
              "voice": "On your computer, dig plus trace plays the part of Anna. It asks each book in turn and prints each answer.",
              "mark": ["anna"], "line": [0], "notes": [["top", "dig +trace: the walk", "plain"]]},
             {"say": "On the test Mac, the root step took 44 to 52 ms. The `com` step took 19 to 44 ms.",
              "voice": "On the test Mac, the root step took forty-four to fifty-two milliseconds. The com step took nineteen to forty-four milliseconds.",
              "mark": ["root", "com"], "set": {"watch": {"value": 0.55}},
              "move": [[AR, "req", 0], [AR, "msg", 700, "back"], [AC, "req", 1400], [AC, "msg", 2100, "back"]]},
             {"say": "The company step took 9 to 13 ms. The walk took 74 to 106 ms in all.",
              "voice": "The company step took nine to thirteen milliseconds. The walk took seventy-four to one hundred six milliseconds in all.",
              "mark": ["watch"], "set": {"watch": {"value": 0.8}}, "move": [[AO, "req", 0], [AO, "back", 700, "back"]],
              "notes": [["top", "one walk: 74-106 ms", "plain"]]},
             {"say": "Now make a guess: if you ask a `com` server directly, does it give an answer section?",
              "voice": "Now make a guess: if you ask a com server directly, does it give an answer section?",
              "mark": ["com"], "line": [1], "set": {"watch": {"value": 0.8}}},
             {"say": "No, its answer section is empty. The referral is in the authority section, and the glue is in the additional section.",
              "mark": ["com"], "line": [2, 3], "set": {"watch": {"value": 0.8}},
              "notes": [["right", "ANSWER: 0", "danger"]]},
             {"say": "Its flags are only `qr`, a response. It has no `aa`, because it does not own `example.com`.",
              "voice": "Its flags are only Q R, a response. It has no A A, because it does not own example dot com.",
              "mark": ["com"], "line": [2], "set": {"watch": {"value": 0.8}}},
             {"say": "Anna does not walk the tree for each lookup. The referrals of the root and `com` keep for two days.",
              "voice": "Anna does not walk the tree for each lookup. The referrals of the root and com keep for two days.",
              "mark": ["root"], "set": {"watch": {"value": 0.8}},
              "notes": [["left", "referrals: 172,800 s", "plain"]]},
             {"say": "So Anna answers most questions from her copies, in one short trip.",
              "mark": ["card"], "set": {"watch": {"value": 0.1}}, "move": [[BA, "req", 0], [BA, "back", 600, "back"]]},
         ]},
        # ================= part 3: one message, from near
        {"part": 2, "title": "The answer copies the ID of its question",
         "chips": ["A 12-byte header, then the question", "Query 29 bytes, answer 61 bytes",
                   "UDP: only the ID matches"],
         "flat": {"code": {"title": "tcpdump of one lookup, cut", "lines": cut("box3",
             "172.24.0.2.48512 > 1.1.1.1.53: 4064+ A? example.com. (29)",
             "0x0020:  0101 bd80 0035 0025 ae52 0fe0 0100 0001",
             "0x0030:  0000 0000 0000 0765 7861 6d70 6c65 0363",
             "0x0040:  6f6d 0000 0100 01",
             "1.1.1.1.53 > 172.24.0.2.48512: 4064 2/0/0 ...",
             "0x0020:  0002 0035 bd80 0045 ed81 0fe0 8180 0001",
             "0x0030:  0002 0000 0000 0765 7861 6d70 6c65 0363",
             "0x0040:  6f6d 0000 0100 01c0 0c00 0100 0100 0000",
             "0x0050:  1e00 0468 1417 9ac0 0c00 0100 0100 0000",
             "0x0060:  1e00 04ac 4293 f3")}},
         "beats": [
             {"say": "Now look at one question and its answer from near. The lab box sent them to `1.1.1.1`, a public resolver.",
              "voice": "Now look at one question and its answer from near. The lab box sent them to one dot one dot one dot one, a public resolver.",
              "line": [0, 4]},
             {"say": "The question was 29 bytes, and the answer was 61 bytes. Each message starts with a header of 12 bytes.",
              "voice": "The question was twenty-nine bytes, and the answer was sixty-one bytes. Each message starts with a header of twelve bytes.",
              "line": [0, 4]},
             {"say": "The first two bytes are the ID, `0fe0`, or 4064. The answer copies it.",
              "voice": "The first two bytes are the I D: four thousand sixty-four. The answer copies it.",
              "line": [1, 5]},
             {"say": "UDP has no connection. So the ID is how a client matches an answer to its question.",
              "voice": "U D P has no connection. So the I D is how a client matches an answer to its question.",
              "line": [1, 5]},
             {"say": "The question has only the flag RD. The answer adds QR, a response, and RA, recursion available.",
              "voice": "The question has only the flag R D. The answer adds Q R, a response, and R A, recursion available.",
              "line": [1, 5]},
             {"say": "Four counts follow. The answer says: one question, two answers, and zero records in the two other lists.",
              "line": [5, 6]},
             {"say": "The name goes as labels: a length byte, then the characters. `example.com` is 7, example, 3, com, 0.",
              "voice": "The name goes as labels: a length byte, then the characters. Example dot com is seven, example, three, com, zero.",
              "line": [2, 3]},
             {"say": "No dot goes on the wire, and the zero byte is the root.",
              "line": [3]},
         ]},
        {"part": 2, "title": "Two bytes point back to the name",
         "chips": ["`c0 0c`: a pointer to offset 12", "61 bytes, and no name twice", "1.1.1.1 gave a TTL of 30"],
         "show": BASE, "links": NOPOOL, "set": CARD40,
         "code": {"title": "DnsCodec.kt", "lines": cut("codec",
             "require(bytes.size <= 63) ...",
             "length and 0xc0 == 0xc0 -> {",
             "  val target = ((length and 0x3f) shl 8) ...",
             "  require(target < at) ...",
             "  if (end < 0) end = at + 2",
             "  at = target")},
         "beats": [
             {"say": "Each answer record needs a name too. But the answer repeats no name.",
              "mark": ["anna"], "move": [[BA, "back", 0, "back"]]},
             {"say": "Each record starts with two bytes, `c0 0c`. A length byte with its two top bits set is a pointer.",
              "voice": "Each record starts with two bytes: C zero, then zero C. A length byte with its two top bits set is a pointer.",
              "mark": ["anna"], "line": [1], "notes": [["top", "c0 0c: a pointer", "plain"]]},
             {"say": "The other 14 bits give an offset from the start of the message. Here it is 12, where the question name starts.",
              "voice": "The other fourteen bits give an offset from the start of the message. Here it is twelve, where the question name starts.",
              "mark": ["anna"], "line": [2]},
             {"say": "That is name compression. Each record is 16 bytes, so the answer is 12 plus 17 plus 16 plus 16: 61 bytes.",
              "voice": "That is name compression. Each record is sixteen bytes, so the answer is twelve plus seventeen plus sixteen plus sixteen: sixty-one bytes.",
              "mark": ["anna"], "notes": [["top", "61 bytes in all", "plain"]]},
             {"say": "In the lab, your `readName` follows a pointer only backward. A pointer to itself can loop forever.",
              "voice": "In the lab, your read name function follows a pointer only backward. A pointer to itself can loop forever.",
              "mark": ["ben"], "line": [3, 4, 5]},
             {"say": "For the same reason, a label has 63 bytes at most. A longer label sets the top bits of a pointer.",
              "voice": "For the same reason, a label has sixty-three bytes at most. A longer label sets the top bits of a pointer.",
              "mark": ["ben"], "line": [0]},
             {"say": "One more detail: `1.1.1.1` gave a TTL of 30, and the owner gives 300. A resolver keeps its copy for its own time.",
              "voice": "One more detail: the public resolver gave a T T L of thirty, and the owner gives three hundred. A resolver keeps its copy for its own time.",
              "mark": ["card"], "notes": [["top", "TTL 30, not 300", "danger"]]},
             {"say": "A resolver never gives a TTL above what is left of its copy. So what does Anna say when the ledger moves?",
              "voice": "A resolver never gives a T T L above what is left of its copy. So what does Anna say when the ledger moves?",
              "mark": ["card"]},
         ]},
        # ================= part 4: every answer is a copy with an expiry
        {"part": 3, "title": "The ledger moves, and Anna reads her old card",
         "chips": ["`ledger.pay.test`, TTL 30", "The authority says .41 at once", "Anna says .40: 29 s, then 14 s left"],
         "show": BASE, "links": NOPOOL,
         "code": {"title": "Output of the box, one run", "lines": cut("box4",
             "ledger.pay.test. 30 IN A 10.10.4.40",
             "ledger.pay.test. 30 IN A 10.10.4.41",
             "ledger.pay.test. 29 IN A 10.10.4.40",
             "ledger.pay.test. 14 IN A 10.10.4.40",
             "ledger.pay.test. 30 IN A 10.10.4.41")},
         "beats": [
             {"say": "Back to the move. In the lab, `ledger.pay.test` has a TTL of 30 seconds.",
              "voice": "Back to the move. In the lab, ledger dot pay dot test has a T T L of thirty seconds.",
              "mark": ["corp"], "notes": [["right", "TTL 30", "plain"]]},
             {"say": "Two small DNS servers run in Docker. One is the company book, and one is a caching resolver, as Anna.",
              "voice": "Two small D N S servers run in Docker. One is the company book, and one is a caching resolver, as Anna.",
              "mark": ["corp", "anna"]},
             {"say": "Anna answers `10.10.4.40` with a TTL of 30. She writes it on her card.",
              "voice": "Anna answers ten dot ten dot four dot forty with a T T L of thirty. She writes it on her card.",
              "mark": ["card"], "line": [0], "set": CARD40,
              "move": [[BA, "req", 0], [AO, "req", 600], [AO, "back", 1300, "back"], [BA, "back", 2000, "back"]]},
             {"say": "In the code, the card is a cached copy.",
              "mark": ["card"], "set": CARD40, "notes": [["top", "the card: a cached copy", "sand"]]},
             {"say": "Then the owner moves the ledger to `10.10.4.41`. The company book says the new address at once.",
              "voice": "Then the owner moves the ledger to ten dot ten dot four dot forty-one. The company book says the new address at once.",
              "mark": ["corp"], "line": [1], "set": CARD40, "notes": [["right", "the authority: .41", "mint"]]},
             {"say": "Ben asks again. Make a guess: what does Anna say?",
              "mark": ["anna"], "set": CARD40, "move": [[BA, "req", 0]]},
             {"say": "Anna reads her card: the old address, with 29 seconds left. Fifteen seconds later, she says it again, with 14 left.",
              "voice": "Anna reads her card: the old address, with twenty-nine seconds left. Fifteen seconds later, she says it again, with fourteen left.",
              "mark": ["card"], "line": [2, 3], "set": {"card": {"total": ".40", "bad": True}},
              "move": [[BA, "back", 0, "back"]], "notes": [["left", "Ben gets .40", "danger"]]},
             {"say": "After 30 seconds, her card runs out. She asks the company book again, and she says `.41`.",
              "voice": "After thirty seconds, her card runs out. She asks the company book again, and she says the new address.",
              "mark": ["card"], "line": [4], "set": {"card": {"total": ".41", "fresh": True}},
              "move": [[AO, "req", 0], [AO, "back", 800, "back"]]},
         ]},
        {"part": 3, "title": "Nothing travels: each copy runs out alone",
         "chips": ["\"Propagation\": copies run out", "Within one TTL", "The wait of the first fix"],
         "show": BASE, "links": NOPOOL, "set": {"card": {"total": ".41"}},
         "code": {"title": "/tmp/resolver.log", "lines": cut("box4",
             "03:05:42 ledger.pay.test. cache miss, ...",
             "03:05:42 ledger.pay.test. cache hit, 29 s",
             "03:05:57 ledger.pay.test. cache hit, 14 s",
             "03:06:13 ledger.pay.test. cache miss, ...",
             "...asked 10.10.1.2, keeping it 30 s")},
         "beats": [
             {"say": "The resolver log shows the same events: a miss, then two hits from the card.",
              "mark": ["card"], "line": [0, 1, 2]},
             {"say": "At the next miss, Anna asks the company book again, and she keeps the new answer for 30 seconds.",
              "voice": "At the next miss, Anna asks the company book again, and she keeps the new answer for thirty seconds.",
              "mark": ["corp"], "line": [3, 4], "move": [[AO, "req", 0], [AO, "back", 800, "back"]]},
             {"say": "People call this DNS propagation. But nothing travels from the company book to Anna.",
              "voice": "People call this D N S propagation. But nothing travels from the company book to Anna.",
              "mark": ["corp"], "notes": [["top", "nothing travels", "danger"]]},
             {"say": "Each resolver got its copy at a different moment. So each one changes at a different moment, within one TTL.",
              "voice": "Each resolver got its copy at a different moment. So each one changes at a different moment, within one T T L.",
              "mark": ["card"]},
             {"say": "With a TTL of 3,600, the last copy changes within an hour.",
              "voice": "With a T T L of three thousand six hundred, the last copy changes within an hour.",
              "mark": ["card"], "notes": [["top", "TTL 3,600: one hour", "plain"]]},
             {"say": "So the first fix, change the record and wait, can cost a full TTL. For that time, Ben pays the old address.",
              "voice": "So the first fix, change the record and wait, can cost a full T T L. For that time, Ben pays the old address.",
              "mark": ["ben"], "notes": [["left", "first fix: wait", "danger"]]},
         ]},
        {"part": 3, "title": "Lower the TTL one old TTL before a move",
         "chips": ["A day before: TTL 60", "Move, then raise the TTL", "Not both in one step"],
         "show": BASE, "links": NOPOOL, "set": {"card": {"total": ".41"}},
         "beats": [
             {"say": "The turn is a plan. A day before the move, set the TTL to 60 seconds.",
              "voice": "The turn is a plan. A day before the move, set the T T L to sixty seconds.",
              "mark": ["corp"], "notes": [["right", "a day before: TTL 60", "mint"]]},
             {"say": "The copies that the old TTL made run out in that day.",
              "voice": "The copies that the old T T L made run out in that day.",
              "mark": ["card"]},
             {"say": "Then move the ledger: each card lives one minute at most. After the move, raise the TTL again.",
              "voice": "Then move the ledger: each card lives one minute at most. After the move, raise the T T L again.",
              "mark": ["card"], "set": {"card": {"total": ".41", "fresh": True}}},
             {"say": "The usual mistake is to change the address and the TTL in one step.",
              "voice": "The usual mistake is to change the address and the T T L in one step.",
              "mark": ["corp"], "notes": [["top", "the usual mistake", "danger"]]},
             {"say": "Then each copy of the old TTL lives its full old life, for example one hour.",
              "voice": "Then each copy of the old T T L lives its full old life, for example one hour.",
              "mark": ["card"], "set": {"card": {"total": ".40", "bad": True, "fresh": False}}},
         ]},
        {"part": 3, "title": "A no is a copy too",
         "chips": ["NXDOMAIN, with the SOA of the zone", "Keep the no: min(3,600, 60)", "A setup script asks too early"],
         "show": BASE, "links": NOPOOL, "set": {"card": {"total": ".41"}},
         "code": {"title": "The box, and ResolverCache.kt", "lines": cut("box4 cache",
             "c dig @10.10.1.20 refund.pay.test ...",
             "...status: NXDOMAIN",
             "pay.test. 60 IN SOA ns.pay.test. ...",
             "...1 7200 3600 1209600 60",
             "minOf(soa.ttl,",
             "  (soa.data as RData.Soa).minimum)",
             "...keeping it 60 s")},
         "beats": [
             {"say": "Ben asks for `refund.pay.test`, a name that does not exist yet.",
              "voice": "Ben asks for refund dot pay dot test, a name that does not exist yet.",
              "mark": ["ben"], "line": [0], "move": [[BA, "req", 0], [AO, "req", 600], [AO, "back", 1300, "back"]]},
             {"say": "The company book answers NXDOMAIN: no such name. It adds the SOA record of the zone.",
              "voice": "The company book answers N X domain: no such name. It adds the S O A record of the zone.",
              "mark": ["corp"], "line": [1, 2], "notes": [["right", "NXDOMAIN + SOA", "plain"]]},
             {"say": "The SOA record gives facts about a zone. Its TTL is 3,600, and its last number, the minimum, is 60.",
              "voice": "The S O A record gives facts about a zone. Its T T L is three thousand six hundred, and its last number, the minimum, is sixty.",
              "mark": ["corp"], "line": [3]},
             {"say": "The rule of RFC 2308: keep the no for the smaller number. So Anna keeps the no for 60 seconds.",
              "voice": "The rule of R F C two three zero eight: keep the no for the smaller number. So Anna keeps the no for sixty seconds.",
              "mark": ["card"], "line": [6], "set": {"card": {"total": "no", "bad": True}},
              "notes": [["top", "a no, kept 60 s", "danger"]]},
             {"say": "In the lab code, `ResolverCache.put` takes this smaller number.",
              "voice": "In the lab code, the put function of the resolver cache takes this smaller number.",
              "mark": ["card"], "line": [4, 5], "set": {"card": {"total": "no", "bad": True}}},
             {"say": "This no can catch a setup script. The script looks up a new name before the record exists.",
              "mark": ["ben"], "set": {"card": {"total": "no", "bad": True}}},
             {"say": "Then Anna keeps the no for its full time, also after the record exists.",
              "mark": ["card"], "set": {"card": {"total": "no", "bad": True}}},
         ]},
        # ================= part 5: Ben's own copies
        {"part": 4, "title": "Ben keeps a card of his own: the JVM",
         "chips": ["`networkaddress.cache.ttl`: 30 s", "New address 20 or 21 s late", "Cache off: within 1 s"],
         "show": BASE, "links": NOPOOL, "set": {"card": {"total": ".41"}, "bcard": {"total": ".40"}},
         "code": {"title": "Output of JvmCache.java", "lines": cut("box5",
             "networkaddress.cache.ttl = null, ...",
             "03:06:39  /etc/hosts now says 10.10.4.41",
             "t=30 s  ledger.pay.test -> 10.10.4.41",
             "java -Dsun.net.inetaddr.ttl=0 ...",
             "03:07:20  /etc/hosts now says 10.10.4.41",
             "t=10 s  ledger.pay.test -> 10.10.4.41")},
         "beats": [
             {"say": "Ben keeps copies of his own, and neither one reads the TTL. The first is the address cache of the JVM.",
              "voice": "Ben keeps copies of his own, and neither one reads the T T L. The first is the address cache of the J V M.",
              "mark": ["bcard"], "notes": [["left", "Ben's card: the JVM", "sand"]]},
             {"say": "The JVM keeps each good lookup for 30 seconds, whatever the TTL. It keeps a failed lookup for 10 seconds.",
              "voice": "The J V M keeps each good lookup for thirty seconds, whatever the T T L. It keeps a failed lookup for ten seconds.",
              "mark": ["bcard"], "line": [0]},
             {"say": "The property is `networkaddress.cache.ttl`. A flag on the command line sets it, and 0 switches the cache off.",
              "voice": "The property is network address cache T T L. A flag on the command line sets it, and zero switches the cache off.",
              "mark": ["bcard"], "line": [0]},
             {"say": "In the lab, `JvmCache.java` asks for the name once a second. The name is in `/etc/hosts`, and a hosts file has no TTL.",
              "voice": "In the lab, J V M cache dot java asks for the name once a second. The name is in the hosts file, and a hosts file has no T T L.",
              "mark": ["ben"]},
             {"say": "The file changed 10 seconds after the start. Make a guess: when does the JVM print the new address?",
              "voice": "The file changed ten seconds after the start. Make a guess: when does the J V M print the new address?",
              "mark": ["bcard"], "line": [1]},
             {"say": "It printed it 20 seconds after the change. In three runs, the delay was 20, 21 and 21 seconds.",
              "voice": "It printed it twenty seconds after the change. In three runs, the delay was twenty, twenty-one and twenty-one seconds.",
              "mark": ["bcard"], "line": [2], "set": {"bcard": {"total": ".41", "fresh": True}},
              "notes": [["left", "20 or 21 s late", "danger"]]},
             {"say": "With the cache off, the JVM saw the change within one second.",
              "voice": "With the cache off, the J V M saw the change within one second.",
              "mark": ["bcard"], "line": [3, 4, 5], "set": {"bcard": {"total": ".41", "fresh": True}},
              "notes": [["left", "cache off: within 1 s", "mint"]]},
         ]},
        {"part": 4, "title": "The open line keeps the old address longest",
         "chips": ["A pooled connection never asks DNS", "Give each pool a maximum lifetime", "Three clocks"],
         "show": BASE, "set": {"card": {"total": ".41"}, "bcard": {"total": ".41"}},
         "beats": [
             {"say": "The second copy is the larger one: each open connection in a pool.",
              "mark": ["ben"], "links": {BO: "solid"}, "move": [[BO, "req", 0]]},
             {"say": "Your code asks DNS only when it opens a TCP connection. The connection stays on the address of that moment.",
              "voice": "Your code asks D N S only when it opens a T C P connection. The connection stays on the address of that moment.",
              "mark": ["ben"], "links": {BO: "solid"}, "notes": [["right", "the pool: still .40", "danger"]]},
             {"say": "A pool can keep a connection that opened at 09:00. It sends each payment to the old address.",
              "voice": "A pool can keep a connection that opened at nine in the morning. It sends each payment to the old address.",
              "mark": ["corp"], "links": {BO: "solid"}, "move": [[BO, "req", 0]]},
             {"say": "It stops only when the pool closes the connection. So give each pool a maximum connection lifetime.",
              "mark": ["clock"], "links": {BO: "dashed"}, "set": {"clock": {"ringing": True}},
              "notes": [["right", "a maximum lifetime", "mint"]]},
             {"say": "So a payment reaches the new address only after three clocks run out.",
              "mark": ["card", "bcard", "clock"], "links": {BO: "hide"},
              "notes": [["top", "three clocks", "plain"]]},
             {"say": "Anna's card runs on its TTL, and Ben's card adds up to 30 seconds. The pool holds on until it closes the line.",
              "voice": "Anna's card runs on its T T L, and Ben's card adds up to thirty seconds. The pool holds on until it closes the line.",
              "mark": ["card", "bcard", "clock"], "links": {BO: "hide"}},
             {"say": "A short TTL has a cost too: Anna walks the books more often.",
              "voice": "A short T T L has a cost too: Anna walks the books more often.",
              "mark": ["anna"], "links": {BO: "hide"}, "move": [[AO, "req", 0], [AO, "back", 800, "back"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "18 tests fail, then pass", "No test sleeps"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box2 box3 box4",
             "docker compose -f env/labbox.yml run --rm box",
             "dig +trace +nodnssec example.com A",
             "dig +noedns +noadflag @1.1.1.1 example.com A",
             "docker compose -f env/net.yml up -d client peer router",
             "./gradlew :net:test --tests 'sfz.net.l09.*'",
             "18 tests completed, 18 failed",
             "labs/net/src/main/kotlin/sfz/net/l09/DnsCodec.kt",
             "labs/net/src/main/kotlin/sfz/net/l09/ResolverCache.kt",
             "./gradlew :net:test --tests 'sfz.net.l09.*'",
             "All 18 tests in DnsCodecTest and ResolverCacheTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, open the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, open the lab box with Docker.",
              "line": [0]},
             {"say": "In the box, walk the tree with `dig +trace`. Then send one lookup to `1.1.1.1` and capture it.",
              "voice": "In the box, walk the tree with dig plus trace. Then send one lookup to one dot one dot one dot one and capture it.",
              "line": [1, 2]},
             {"say": "Start the two small DNS servers, change the record, and read the card of the resolver.",
              "voice": "Start the two small D N S servers, change the record, and read the card of the resolver.",
              "line": [3]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 18 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all eighteen tests failed at first.",
              "line": [4, 5]},
             {"say": "Write the codec in `DnsCodec.kt` and the cache in `ResolverCache.kt`. The test moves a manual clock, so no test sleeps.",
              "voice": "Write the codec in D N S codec dot K T, and the cache in resolver cache dot K T. The test moves a manual clock, so no test sleeps.",
              "line": [6, 7]},
             {"say": "Run the tests again until all 18 pass.",
              "voice": "Run the tests again until all eighteen pass.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "On the next move, three clocks that you know",
         "chips": ["TTL 60 a day before", "A pool with a maximum lifetime", "Which clock ends each copy?"],
         "show": BASE, "set": {"card": {"total": ".41"}, "bcard": {"total": ".41"}},
         "code": {"title": "On your servers", "lines": cut("text",
             "dig +norecurse @<one NS of the zone> <name>",
             "dig <name>")},
         "beats": [
             {"say": "A week later, the ledger moves again. This time, the owner sets the TTL to 60 seconds a day before.",
              "voice": "A week later, the ledger moves again. This time, the owner sets the T T L to sixty seconds a day before.",
              "mark": ["corp"], "links": {BO: "hide"}, "notes": [["right", "TTL 60, a day before", "mint"]]},
             {"say": "Anna's card runs out within a minute, and Ben's card within 30 seconds. The pool clock ends each old line.",
              "voice": "Anna's card runs out within a minute, and Ben's card within thirty seconds. The pool clock ends each old line.",
              "mark": ["card", "bcard", "clock"], "links": {BO: "hide"},
              "set": {"card": {"total": ".41", "fresh": True}, "bcard": {"total": ".41", "fresh": True}, "clock": {"ringing": True}}},
             {"say": "Each payment reaches the new ledger, and nobody calls the old address.",
              "mark": ["ben"], "links": {BO: "hide"}, "move": [[BA, "req", 0], [BA, "back", 700, "back"]],
              "set": {"card": {"total": ".41", "fresh": True}, "bcard": {"total": ".41", "fresh": True}},
              "notes": [["top", "each payment: the new ledger", "mint"]]},
             {"say": "In your code, count the copies of an address that your service keeps. Which clock ends each one?",
              "mark": ["ben"], "links": {BO: "hide"}, "notes": [["top", "which clock ends each copy?", "sand"]]},
             {"say": "Ask one server of the zone with `dig +norecurse` for the original. Plain `dig` shows the copy that your servers see.",
              "voice": "Ask one server of the zone with dig plus no recurse for the original. Plain dig shows the copy that your servers see.",
              "mark": ["corp", "card"], "line": [0, 1], "links": {BO: "hide"}},
             {"say": "The TTL of the copy says when it runs out. Then check the maximum lifetime of each connection pool.",
              "voice": "The T T L of the copy says when it runs out. Then check the maximum lifetime of each connection pool.",
              "mark": ["clock"], "links": {BO: "hide"}},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "caching"}:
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
    out = ROOT / "content/story/net-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
