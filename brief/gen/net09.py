"""Lesson net-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net09.py

The running example: the payments program looks up a name, and the name moves. In the lab network the name is
`ledger.pay.test` (zone file labs/env/net/pay.test.zone, served by labs/env/net/dns.py); on the internet it is
`example.com`. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Docker,
the lab box: Ubuntu 24.04, dig 9.18.39, OpenJDK 25.0.5.1) or from a source that the text names. The runs are listed
in brief/retrofit/net-09.md.
"""
import json, pathlib, sys, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/net/src"
read = lambda p: (ROOT / p).read_text()


def kfun(path, name):
    """One function of a Kotlin file of the lab, with its KDoc left out."""
    src = read(path)
    i = src.index(f"    fun {name}(")
    j = src.index("\n    }\n", i) + 6
    body = "\n".join(l[4:] for l in src[i:j].splitlines()) + "\n"
    return {"lang": "kotlin", "title": f"{name}, from {path.rsplit('/', 1)[1]}", "src": body, "file": path}


def bash(title, src, file=None):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


CODEC_SOLUTION = f"{lab}/solution/kotlin/sfz/net/l09/DnsCodec.kt"
JVM_DEMO = f"{lab}/demo/java/sfz/net/l09/demo/JvmCache.java"
RFC = "https://www.rfc-editor.org/rfc/"

# ------------------------------------------------------------------ part 1
S0 = """Read a DNS name from the right. Each dot is a border between owners, and each owner runs the servers for its own piece.

DNS, the Domain Name System, turns a name such as `example.com` into an IP address such as `104.20.23.154`. One big table cannot do it. Owners change their names all the time, and nobody can run one server for all of them. So DNS splits the work at the dots.

`www.example.com.` ends in a dot that you usually do not type: the root. Under the root are the top-level domains, such as `com`. Under `com` is `example`, and under it is each name that its owner adds.

A zone is one piece of this tree with one owner. A parent hands a child zone to other servers with NS records. That hand-over is a delegation. The servers that hold the records of a zone are its authoritative servers. Their answers are the originals, and each other answer is a copy.

On the test Mac, the lab box asked each level in turn:

1. The root zone is served under 13 names, `a.root-servers.net` to `m.root-servers.net`. It knows only who runs `com`.
2. The `com` zone listed 13 servers, `a.gtld-servers.net` to `m.gtld-servers.net`. It knows only who runs `example.com`: `hera.ns.cloudflare.com` and `elliott.ns.cloudflare.com`.
3. Only the `example.com` servers gave the A records, the IPv4 addresses.

A record has a name, a type, a TTL and data. TTL means time to live: the number of seconds that anyone can keep a copy. This lesson uses three types. A is an IPv4 address, and NS names the servers of a zone. SOA gives facts about a zone, among them how long to keep a "no".

The owner of `example.com` changes its records on its own servers, and tells nobody. The root and `com` do not hear about it, because they hold no address of `example.com`. The parts below show what that means for each copy.

Next action: look at the figure, and say which zone holds the address of `www.example.com`."""


def name_wide():
    s = Svg(700, 150, "The name www.example.com. in four labels, read from the right: the root (13 root servers) "
                      "delegates com (13 gtld servers), com delegates example (hera and elliott), and example holds "
                      "the records of www.")
    parts = [("www", "stone", "a name in the zone", "an A record"),
             ("example", "acc", "zone example.com", "hera, elliott"),
             ("com", "lilac", "zone com", "13 gtld servers"),
             (". (root)", "lilac", "root zone", "13 root servers")]
    x = 14
    for i, (t, hue, a, b) in enumerate(parts):
        s.card(x, 30, 140, 44, t, hue, "code" if i < 3 else "lbl")
        s.text(x + 70, 100, a, "lbl")
        s.text(x + 70, 120, b, "cap sm mute")
        if i < 3:
            s.line(x + 140 + 34, 52, x + 146, 52, "ln", True)
        x += 140 + 40
    s.text(350, 18, "each zone delegates the label to its left", "cap mute")
    return s.svg()


def name_phone():
    s = Svg(340, 300, "The name www.example.com. read from the right: the root delegates com, com delegates example, "
                      "and the example.com zone holds the records of www.")
    parts = [(". (root)", "lilac", "root zone", "13 root servers"),
             ("com", "lilac", "zone com", "13 gtld servers"),
             ("example", "acc", "zone example.com", "hera, elliott"),
             ("www", "stone", "name in the zone", "an A record")]
    for i, (t, hue, a, b) in enumerate(parts):
        y = 20 + i * 70
        s.card(34, y, 130, 44, t, hue, "code" if i else "lbl")
        s.text(180, y + 19, a, "lbl", "start")
        s.text(180, y + 36, b, "cap sm mute", "start")
        if i:
            s.line(99, y - 22, 99, y - 5, "ln", True)
    return s.svg()


FIG0 = figure(
    "Each zone knows only who runs the next label to its left",
    "The name `www.example.com.` read from the right. An arrow is a delegation: NS records in the parent zone.",
    name_wide(), name_phone(),
    "The servers are from `dig +trace` in the lab box on the test Mac: 13 root names, 13 `com` names, two Cloudflare names.")

# ------------------------------------------------------------------ part 2 (the video "dns-resolution" sits here)
S1 = """Your program asks one question, and a recursive resolver walks the tree for it. The resolver asks the root, then a `com` server, then a server of `example.com`.

Three kinds of DNS software share the work:

1. The stub resolver is inside your program. On Linux it is `getaddrinfo()` in the C library, and `InetAddress.getByName` in Java calls it. It reads `/etc/hosts` first, then asks the one resolver in `/etc/resolv.conf`. Its question has the RD flag (recursion desired): "do the whole job for me".
2. The recursive resolver does the walk and keeps a copy of each answer. In the lab box, `/etc/resolv.conf` names `127.0.0.11`, the resolver of Docker.
3. The authoritative servers answer only for their own zones.

The resolver sends iterative queries: questions with no RD flag. Each server answers with what it knows. That is the answer, or a referral: "I do not know, but these servers do".

The root answers `example.com A?` with a referral. Its answer section is empty. Its authority section names the 13 `com` servers, and its additional section gives their addresses. Those addresses are the glue. With no glue, the resolver must look up `a.gtld-servers.net` before it can ask it anything.

The `com` server refers the resolver to `hera` and `elliott`. One of them answers with the AA flag (authoritative): two A records with a TTL of 300.

On the test Mac, `dig +trace` played the resolver three times. The root step took 44 to 52 ms, the `com` step 19 to 44 ms, and the Cloudflare step 9 to 13 ms. The walk took 74 to 106 ms in all. Your times depend on your network.

Why not walk the tree for each lookup? The referrals of the root and `com` have a TTL of 172,800 seconds, two days. So a busy resolver asks the root about `com` names only every two days, and answers most questions from its copies in one short trip.

Next action: run the box below, and find the line of each server that answered."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the stub asks the resolver with RD set. The resolver asks a root server, which "
        "refers it to the 13 com servers with glue. It asks a com server, which refers it to hera and elliott. It asks "
        "hera, which answers with the AA flag: two A records with a TTL of 300.",
        [(("Resolver", "Resolver"), "sky"), (("Root server", "Root"), "lilac"), (("com server", "com"), "lilac"),
         (("hera server", "hera"), "lilac")],
        [("note", 0, ("stub asks, RD set", "stub asks, RD"), "peach", ("cache empty", "cache empty")),
         ("call", 0, 1, ("example.com A?", "A?")), ("reply", 1, 0, ("referral: 13 com servers", "referral")),
         ("call", 0, 2, ("example.com A?", "A?")), ("reply", 2, 0, ("referral: hera, elliott", "referral")),
         ("call", 0, 3, ("example.com A?", "A?")), ("reply*", 3, 0, ("AA: 2 A records, TTL 300", "AA: 2 A, TTL 300")),
         ("note", 0, ("copy to the stub", "copy to stub"), "butter", ("keeps it 300 s", "keeps it 300 s"))], wide=wide)


FIG1 = figure(
    "Only the third server has the address; the first two refer the resolver on",
    "The messages of one lookup of `example.com` with an empty cache, from the top to the bottom.",
    fig1(True), fig1(False),
    "From `dig +trace` in the lab box on the test Mac. Each referral carries the addresses of the next servers: the glue.")

TRY1 = bash("in the lab box", """
dig +trace +nodnssec example.com A
dig +norecurse @a.gtld-servers.net example.com A
""")

# ------------------------------------------------------------------ part 3
S2 = """A DNS message is a 12-byte header, the question, and then three lists of records. The query and the answer have the same shape. RFC 1035 gives the format.

The box below captures one lookup against `1.1.1.1`, a public resolver. On the test Mac the query was 29 bytes and the answer was 61 bytes. `+noedns` and `+noadflag` switch off two later additions to the format.

The header is six 16-bit numbers:

1. The ID: `0fe0`, 4064. dig picks it, and the answer copies it. UDP has no connection, so the ID is how a client matches an answer to its question.
2. The flags. The query had `0100`: only RD. The answer had `8180`: QR (a response), RD copied back, and RA (recursion available).
3. Four counts: questions, answers, authority records, additional records. The answer said 1, 2, 0 and 0.

The question is a name, a type and a class. The name goes as labels: a length byte, then that many characters. `example.com` is `07 example 03 com 00`. No dot goes on the wire, and the zero byte is the root. RFC 1035 limits a label to 63 bytes.

Each record is a name, a type (2 bytes), a class (2), a TTL (4), a data length (2) and the data. An A record has 4 bytes of data: `68 14 17 9a` is `104.20.23.154`.

The name of each answer record is only 2 bytes: `c0 0c`. A length byte with its two top bits set is a pointer. The other 14 bits are an offset from the start of the message: here 12, where the question name starts. That is name compression. Each record is 16 bytes, so the answer is 12 + 17 + 16 + 16 = 61 bytes.

One more detail of the capture: `1.1.1.1` gave a TTL of 30, and the owner of `example.com` gives 300. A resolver keeps its copy for its own time, and it never gives a TTL above what is left of its copy.

Next action: run the capture, and find the ID in the two frames."""


def msg_wide():
    s = Svg(700, 214, "The 61-byte answer: a 12-byte header, a 17-byte question and two 16-byte records. One record in "
                      "detail: the pointer c0 0c to offset 12, type A, class IN, TTL 30, data length 4, and the address "
                      "104.20.23.154.")
    s.text(350, 18, "the answer from 1.1.1.1: 61 bytes", "cap mute")
    x = 10
    for t, sub, w, hue in [("header", "12 bytes", 120, "stone"), ("question", "17 bytes", 170, "peach"),
                           ("record 1", "16 bytes", 190, "lilac"), ("record 2", "16 bytes", 190, "lilac")]:
        s.card(x, 30, w, 46, t, hue, sub=sub)
        x += w + 0
    s.line(300, 80, 160, 112, "ln-b")
    s.line(490, 80, 560, 112, "ln-b")
    x = 10
    for t, a, w, hue in [("c0 0c", "name: offset 12", 112, "acc"), ("00 01", "type A", 92, "stone"),
                         ("00 01", "class IN", 92, "stone"), ("00 00 00 1e", "TTL 30 s", 130, "stone"),
                         ("00 04", "length 4", 92, "stone"), ("68 14 17 9a", "104.20.23.154", 152, "lilac")]:
        s.card(x, 116, w - 6, 40, t, hue, "code")
        s.text(x + (w - 6) / 2, 176, a, "cap sm")
        x += w
    s.text(350, 202, "the bytes of record 1", "cap mute")
    return s.svg()


def msg_phone():
    s = Svg(340, 400, "The 61-byte answer: a 12-byte header, a 17-byte question and two 16-byte records. One record: "
                      "the pointer c0 0c to offset 12, type A, class IN, TTL 30, length 4, the address 104.20.23.154.")
    s.text(170, 16, "the answer: 61 bytes", "cap mute")
    for i, (t, sub, hue) in enumerate([("header", "12 bytes", "stone"), ("question", "17 bytes", "peach")]):
        s.card(10 + i * 162, 26, 158, 44, t, hue, sub=sub)
    for i, t in enumerate(["record 1", "record 2"]):
        s.card(10 + i * 162, 76, 158, 44, t, "lilac", sub="16 bytes")
    s.text(170, 146, "the bytes of record 1", "cap mute")
    for i, (t, a, hue) in enumerate([("c0 0c", "name: offset 12", "acc"), ("00 01", "type A", "stone"),
                                     ("00 01", "class IN", "stone"), ("00 00 00 1e", "TTL 30 s", "stone"),
                                     ("00 04", "length 4", "stone"), ("68 14 17 9a", "104.20.23.154", "lilac")]):
        y = 156 + i * 40
        s.card(30, y, 140, 32, t, hue, "code")
        s.text(184, y + 21, a, "cap sm", "start")
    return s.svg()


FIG2 = figure(
    "A 2-byte pointer names each record, so the 61-byte answer repeats no name",
    "The answer frame of the capture, from its first byte. The lower row is record 1, byte by byte.",
    msg_wide(), msg_phone(),
    "From `tcpdump -XX` in the lab box on the test Mac. Your ID, port, TTL and the order of the two records can be different.")

TRY2 = bash("in the lab box", """
tcpdump -i eth0 -nn --immediate-mode -w /tmp/dns.pcap 'udp port 53' 2>/dev/null &
sleep 1
dig +noedns +noadflag @1.1.1.1 example.com A
sleep 1; kill %1; wait
tcpdump -r /tmp/dns.pcap -nn -XX
""")

# ------------------------------------------------------------------ part 4
S3 = """A resolver keeps each answer for its TTL, and nobody tells it when the record changes. So a change reaches your program only when the copy runs out.

The box below runs two small servers of `labs/env/net/dns.py` in the lab network. The router is the authoritative server of the zone `pay.test`, at `10.10.1.2`. The host peer is a caching resolver, at `10.10.1.20`. The name `ledger.pay.test` has a TTL of 30 seconds.

On the test Mac, in Linux on this Mac:

1. The resolver answered `10.10.4.40` with a TTL of 30, and kept a copy.
2. The zone moved ledger to `10.10.4.41`. The authoritative server said `.41` at once.
3. The resolver still said `.40`, with 29 seconds left, then 14 seconds left.
4. After 30 seconds its copy ran out. It asked again, and said `.41`.

People call this "DNS propagation", but nothing travels. Each resolver got its copy at a different moment, so each one changes at a different moment, within one TTL. With a TTL of 3,600, the last copy changes within an hour.

So lower the TTL one old TTL before a move. A day before the move, set the TTL to 60 seconds. The copies that the old TTL made run out during that day. Then move, and raise the TTL again. If you change the address and the TTL in one step, each copy of the old TTL lives its full old life.

A "no" is a copy too. For a name that does not exist, the authoritative server answers NXDOMAIN and puts the SOA record of the zone in the authority section. RFC 2308 says to keep that "no" for the smaller of two numbers. One is the TTL of the SOA record, and one is its minimum field, the last number. In `pay.test`, the SOA record has a TTL of 3,600 and a minimum of 60. The server sent the SOA with a TTL of 60, and the resolver kept the "no" for 60 seconds.

This "no" can catch a setup script. The script looks up a new name before the record exists, and the resolver keeps the "no" for its full time after the record exists.

Next action: run the box, and write when you expect the resolver to say `.41`."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: the client asks the resolver, which asks the authoritative server and gets "
        "10.10.4.40 with a TTL of 30. The zone moves ledger to .41. The client asks again, and the resolver answers "
        ".40 from its copy with 29 and then 14 seconds left. After 30 seconds the copy runs out, the resolver asks "
        "again and answers .41.",
        [(("Client", "Client"), "sky"), (("Resolver 10.10.1.20", "Resolver"), "butter"),
         (("Authority 10.10.1.2", "Authority"), "lilac")],
        [("call", 0, 1, ("ledger.pay.test?", "ledger?")), ("call", 1, 2, ("cache miss: ask", "ask")),
         ("reply", 2, 1, (".40, TTL 30", ".40, 30")), ("reply", 1, 0, (".40, TTL 30", ".40, 30")),
         ("note", 2, ("zone now says .41", "now .41"), "stone"),
         ("call", 0, 1, ("ledger? (1 s, 16 s later)", "again")),
         ("reply*", 1, 0, (".40, TTL 29, then 14", ".40: 29, 14")),
         ("note", 1, ("copy runs out at 30 s", "copy runs out"), "stone"),
         ("call", 1, 2, ("cache miss: ask", "ask")), ("reply", 2, 1, (".41, TTL 30", ".41")),
         ("reply", 1, 0, (".41, TTL 30", ".41"))], wide=wide)


FIG3 = figure(
    "The resolver answers the old address until its 30-second copy runs out",
    "The messages of the box below, from the top to the bottom. The zone changes after the first answer.",
    fig3(True), fig3(False),
    "From the resolver log of `dns.py`, in Linux on the test Mac. The log says: miss, hit with 29 s left, hit with 14 s left, miss.")

TRY3 = bash("in labs/", """
docker compose -f env/net.yml up -d client peer router
docker compose -f env/net.yml exec -d router python3 /labs/env/net/dns.py auth 10.10.1.2 /labs/env/net/pay.test.zone
docker compose -f env/net.yml exec -d peer python3 /labs/env/net/dns.py resolver 10.10.1.20 10.10.1.2
c() { docker compose -f env/net.yml exec client "$@"; }

c dig @10.10.1.20 ledger.pay.test +noall +answer
docker compose -f env/net.yml exec router sed -i 's/10.10.4.40/10.10.4.41/' /tmp/pay.test.zone
c dig @10.10.1.2 ledger.pay.test +norecurse +noall +answer
c dig @10.10.1.20 ledger.pay.test +noall +answer
sleep 15; c dig @10.10.1.20 ledger.pay.test +noall +answer
sleep 15; c dig @10.10.1.20 ledger.pay.test +noall +answer
c dig @10.10.1.20 refund.pay.test | grep -E 'status|SOA'
docker compose -f env/net.yml exec peer cat /tmp/resolver.log
""")

# ------------------------------------------------------------------ part 5
S4 = """Your program keeps two more copies, and neither one reads the TTL: the address cache of the JVM, and each open connection in a pool.

The JVM keeps each successful lookup of `InetAddress` for 30 seconds, whatever the TTL of the record. It keeps a failed lookup for 10 seconds. The file `conf/security/java.security` of JDK 25 gives the two defaults. The properties are `networkaddress.cache.ttl` and `networkaddress.cache.negative.ttl`. `-Dsun.net.inetaddr.ttl` sets the first one from the command line, and 0 switches the cache off.

The box below shows it in the lab box, in Linux on the test Mac. `JvmCache.java` looks up `ledger.pay.test` once a second, and the name is in `/etc/hosts`. A hosts file has no TTL, so only the rule of the JVM decides.

1. The file changed 10 seconds after the start.
2. With the defaults, the JVM gave the new address 20 or 21 seconds after the change, in three runs. Its 30-second entry had to run out.
3. With `-Dsun.net.inetaddr.ttl=0`, it gave the new address within 1 second, in three runs.

The open connection is the larger copy. Your code asks DNS only when it opens a TCP connection, and the connection stays on the address of that moment. A pool can keep a connection to `api.bank.example` that opened at 09:00. It sends each payment to the 09:00 address until the pool closes the connection. That is the reason to give a pool a maximum connection lifetime.

So, in the guess of this lesson, a payment goes to the new address only after three clocks run out. The resolver copy has its TTL. The JVM cache adds up to 30 seconds. A pooled connection holds on until the pool closes it.

Next action: run the box, and write the second of the change that you expect from the JVM."""


def fig4(wide):
    return flow("Flow of one answer through four places: the authoritative server holds the original and changes at "
                "once; the resolver keeps a copy for the TTL; the JVM keeps a copy for 30 seconds; a pooled "
                "connection keeps the address until the pool closes it.",
                [(("Authority", "Authoritative server"), ("original, now", "the original, changes at once"), "lilac"),
                 (("Resolver", "Resolver"), ("copy for the TTL", "a copy for the TTL of the record"), "butter"),
                 (("JVM cache", "JVM cache"), ("30 s, any TTL", "a copy for 30 s, whatever the TTL"), "sky"),
                 (("Pooled conn.", "Pooled connection"), ("until closed", "the old address until the pool closes it"), "acc")],
                wide=wide)


FIG4 = figure(
    "A pooled connection keeps the old address after each DNS copy runs out",
    "The places that keep the address of one name, from the owner to your payment, from left to right.",
    fig4(True), fig4(False),
    "The JVM defaults are from `java.security` of JDK 25 and the runs of `JvmCache.java` on the test Mac. The pool keeps the address because DNS answers only when a connection opens.")

TRY4 = bash("in the lab box", """
echo '10.10.4.40 ledger.pay.test' >> /etc/hosts
move() { sed "s/$1/$2/" /etc/hosts > /tmp/h; cat /tmp/h > /etc/hosts; echo "$(date +%T)  /etc/hosts now says $2"; }
(sleep 10; move 10.10.4.40 10.10.4.41) &
java /labs/net/src/demo/java/sfz/net/l09/demo/JvmCache.java ledger.pay.test 40

move 10.10.4.41 10.10.4.40
(sleep 10; move 10.10.4.40 10.10.4.41) &
java -Dsun.net.inetaddr.ttl=0 /labs/net/src/demo/java/sfz/net/l09/demo/JvmCache.java ledger.pay.test 15
""", JVM_DEMO)

BOX = "docker compose -f env/labbox.yml run --rm box"

# ------------------------------------------------------------------ the record
L = {
 "id": "net-09",
 "format": 2,
 "title": "DNS: how a name becomes an address",
 "minutes": 60,
 "goal": "By the end, you can follow one lookup from your program through a resolver to the root, the top-level and the authoritative servers. You can read a DNS message byte by byte, and say how long an old address stays in each copy, the JVM cache included.",
 "before": [
  {"id": "net-06", "idea": "UDP sends one datagram with no connection, so the program itself must match each reply to its question."},
  {"id": "net-07", "idea": "A TCP connection goes to one IP address, and it stays on that address until one side closes it."}
 ],
 "warmup": {
  "q": "A resolver keeps `ledger.pay.test` with a TTL of 30 seconds. One second after it got the answer, the owner moves the name to a new address. What does the resolver answer 16 seconds after the move?",
  "options": ["The new address, because the authoritative server sends the change to the resolver",
              "The old address, with 14 seconds left",
              "No answer, because the old record is now invalid",
              "The new address, because the resolver checks the owner at each question"],
  "answer": 1,
  "why": "On the test Mac, the resolver of the lab answered `10.10.4.40` with 14 seconds left, after the zone already said `10.10.4.41`. Nothing tells a resolver about a change. It asked again only when its 30-second copy ran out."
 },
 "sections": [
  {"h": "Reading a name from the right: a tree with many owners", "body": S0, "figure": FIG0,
   "no_try": "The first part has no box: the box of the next part walks this tree.",
   "refs": [{"title": "RFC 1034: Domain Names, Concepts and Facilities", "url": RFC + "rfc1034.html", "kind": "docs"}]},
  {"h": "Who does the asking: your program, a resolver and three servers", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 1034: Domain Names, Concepts and Facilities", "url": RFC + "rfc1034.html", "kind": "docs"}],
   "try": {"title": "Walk the tree yourself", "minutes": 4,
    "steps": [f"From the `labs` folder, open the lab box: `{BOX}`.",
              "Run the box. `dig +trace` plays the resolver, and `+nodnssec` hides the signature records.",
              "Before the second command, guess: does the `com` server give an ANSWER section?"],
    "code": TRY1,
    "expect": "From one run, with the lists of 13 servers cut to two lines:\n\n```text\n;; Received 228 bytes from 127.0.0.11#53(127.0.0.11) in 24 ms\n\ncom.\t\t\t172800\tIN\tNS\tb.gtld-servers.net.\ncom.\t\t\t172800\tIN\tNS\tc.gtld-servers.net.\n;; Received 864 bytes from 192.112.36.4#53(g.root-servers.net) in 44 ms\n\nexample.com.\t\t172800\tIN\tNS\thera.ns.cloudflare.com.\nexample.com.\t\t172800\tIN\tNS\telliott.ns.cloudflare.com.\n;; Received 359 bytes from 192.35.51.30#53(f.gtld-servers.net) in 20 ms\n\nexample.com.\t\t300\tIN\tA\t172.66.147.243\nexample.com.\t\t300\tIN\tA\t104.20.23.154\n;; Received 72 bytes from 173.245.58.162#53(hera.ns.cloudflare.com) in 13 ms\n\n;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 18082\n;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 2, ADDITIONAL: 13\n```\n\nEach `Received` line names the server that answered. Only the last one gives A records.\n\nAsked directly, the `com` server has no ANSWER section: AUTHORITY holds the referral, and ADDITIONAL holds the glue. Its flags are only `qr`. It has no `aa`, because it does not own `example.com`. It has no `ra`, because it does not recurse. Your server letters and times can be different."}},
  {"h": "Inside a DNS message: a 12-byte header, the question and the answers", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 1035: Domain Names, Implementation and Specification", "url": RFC + "rfc1035.html", "kind": "docs"}],
   "try": {"title": "Capture a lookup and find the fields", "minutes": 4,
    "steps": ["In the lab box, run the box. tcpdump records one lookup against `1.1.1.1`.",
              "Find the DNS message in each frame. It starts at byte 42 (`0x2a`), after the Ethernet, IP and UDP headers.",
              "Find the ID in the two frames. Then find the flags, the counts and the two `c00c` pointers."],
    "code": TRY2,
    "expect": "From one run, with the output of dig cut to the header and the answers:\n\n```text\n;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 4064\n;; flags: qr rd ra; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 0\nexample.com.\t\t30\tIN\tA\t104.20.23.154\nexample.com.\t\t30\tIN\tA\t172.66.147.243\n03:04:42.321629 IP 172.24.0.2.48512 > 1.1.1.1.53: 4064+ A? example.com. (29)\n\t0x0000:  d23a 3d48 28e9 eade c603 4a8d 0800 4500  .:=H(.....J...E.\n\t0x0010:  0039 70d0 0000 4011 5bc8 ac18 0002 0101  .9p...@.[.......\n\t0x0020:  0101 bd80 0035 0025 ae52 0fe0 0100 0001  .....5.%.R......\n\t0x0030:  0000 0000 0000 0765 7861 6d70 6c65 0363  .......example.c\n\t0x0040:  6f6d 0000 0100 01                        om.....\n03:04:42.332254 IP 1.1.1.1.53 > 172.24.0.2.48512: 4064 2/0/0 A 104.20.23.154, A 172.66.147.243 (61)\n\t0x0000:  eade c603 4a8d d23a 3d48 28e9 0800 4500  ....J..:=H(...E.\n\t0x0010:  0059 c12c 0000 3611 154c 0101 0101 ac18  .Y.,..6..L......\n\t0x0020:  0002 0035 bd80 0045 ed81 0fe0 8180 0001  ...5...E........\n\t0x0030:  0002 0000 0000 0765 7861 6d70 6c65 0363  .......example.c\n\t0x0040:  6f6d 0000 0100 01c0 0c00 0100 0100 0000  om..............\n\t0x0050:  1e00 0468 1417 9ac0 0c00 0100 0100 0000  ...h............\n\t0x0060:  1e00 04ac 4293 f3                        ....B..\n```\n\nThe ID `0fe0` (4064) is at `0x2a` in the two frames. In tcpdump, `4064+` means ID 4064 with RD set. Each record starts with `c00c` and has the TTL `0000 001e`, 30 seconds. Your ID, port and TTL can be different."}},
  {"h": "Every answer is a copy with an expiry date", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 2308: Negative Caching of DNS Queries", "url": RFC + "rfc2308.html", "kind": "docs"}],
   "try": {"title": "Change a record and watch the cache keep the old one", "minutes": 4,
    "steps": ["From the `labs` folder, run the first four lines. They start three hosts and the two DNS servers.",
              "Run the rest of the box. Before the two `sleep` lines, guess the TTL of each answer.",
              "Read the resolver log. Then stop the hosts: `docker compose -f env/net.yml down`."],
    "code": TRY3,
    "expect": "From one run:\n\n```text\nledger.pay.test.\t30\tIN\tA\t10.10.4.40\nledger.pay.test.\t30\tIN\tA\t10.10.4.41\nledger.pay.test.\t29\tIN\tA\t10.10.4.40\nledger.pay.test.\t14\tIN\tA\t10.10.4.40\nledger.pay.test.\t30\tIN\tA\t10.10.4.41\n;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 59415\npay.test.\t\t60\tIN\tSOA\tns.pay.test. hostmaster.pay.test. 1 7200 3600 1209600 60\n03:05:42 ledger.pay.test. cache miss, asked 10.10.1.2, keeping it 30 s\n03:05:42 ledger.pay.test. cache hit, 29 s left\n03:05:57 ledger.pay.test. cache hit, 14 s left\n03:06:13 ledger.pay.test. cache miss, asked 10.10.1.2, keeping it 30 s\n03:06:13 refund.pay.test. cache miss, asked 10.10.1.2, keeping it 60 s\n```\n\nThe authority said `.41` at once. The resolver said `.40` with 29 and then 14 seconds left, and said `.41` only after its copy ran out. The missing name got NXDOMAIN with the SOA, and the resolver keeps that \"no\" for 60 seconds. This ran in Linux on the test Mac."}},
  {"h": "Two more copies: Java's cache and the open connection", "body": S4, "figure": FIG4,
   "refs": [{"title": "JDK 25: Networking properties (networkaddress.cache.ttl)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/doc-files/net-properties.html", "kind": "docs"}],
   "try": {"title": "Watch the JVM keep an old address", "minutes": 3,
    "steps": ["In the lab box, run the first four lines. A move to `.41` starts 10 seconds after the start.",
              "Guess the second at which the JVM prints `.41`. Then read its output.",
              "Run the rest of the box: the same test with the cache of the JVM off."],
    "code": TRY4,
    "expect": "From one run:\n\n```text\nnetworkaddress.cache.ttl = null, sun.net.inetaddr.ttl = null\n03:06:29  t= 0 s  ledger.pay.test -> 10.10.4.40\n03:06:39  /etc/hosts now says 10.10.4.41\n03:06:59  t=30 s  ledger.pay.test -> 10.10.4.41\ndone after 40 s\n03:07:10  /etc/hosts now says 10.10.4.40\nnetworkaddress.cache.ttl = null, sun.net.inetaddr.ttl = 0\n03:07:11  t= 0 s  ledger.pay.test -> 10.10.4.40\n03:07:20  /etc/hosts now says 10.10.4.41\n03:07:21  t=10 s  ledger.pay.test -> 10.10.4.41\ndone after 15 s\n```\n\nWith the defaults, the JVM said `.40` until its 30-second entry ran out, 20 seconds after the change. With the cache off, it saw the change within 1 second. `null` means that the property is not set, so the default of 30 seconds applies. In three runs on the test Mac, the delay was 20, 21 and 21 seconds."}}
 ],
 "analogy": "You need the number of a company, and you call directory enquiries. The operator reads three phone books. The first book says which book covers `com`, and that book says which book the company keeps. Only the company book has the number. The operator writes the number on a card with an expiry time, and reads the card for the next caller.\n\nThat operator is the recursive resolver, and the card is a cached copy. The picture breaks in one place: a printed book is old on the day of print, but an authoritative server always gives the current record. Only the cards go old.",
 "in_your_world": "You meet this on the day a partner moves an API and your payments still go to the old address. Run `dig +norecurse @<one NS of the zone> <name>` for the original and `dig <name>` for the copy that your servers see: the TTL of the copy says when it runs out. In a Java service, check the maximum lifetime of each connection pool. That lifetime, and not DNS, is often the longest copy.",
 "mistake": "The usual mistake is to change an address and lower the TTL in the same step. Each copy made under the old TTL then lives its full old life, for example one hour. The fix: lower the TTL one old TTL before the move, move, then raise the TTL again. Also give each connection pool a maximum lifetime, because a pooled connection never asks DNS again.",
 "compare": {
  "title": "The same name from the authority and from a resolver",
  "a": {"label": "The authoritative server", "lang": "text", "title": "dig @10.10.1.2 ledger.pay.test A +norecurse",
        "src": ";; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 0\nledger.pay.test.\t30\tIN\tA\t10.10.4.41\n\nthe TTL is always the full 30: the original"},
  "b": {"label": "The caching resolver", "lang": "text", "title": "dig @10.10.1.20 issuer.pay.test A, two times",
        "src": ";; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 0\nissuer.pay.test.\t300\tIN\tA\t10.10.2.20     first: a new copy\nissuer.pay.test.\t294\tIN\tA\t10.10.2.20     6 s later: 294 s left"},
  "note": "Both outputs are from the lab network on the test Mac. The flags tell you the kind of answer. `aa` means that the owner of the zone answered. `ra` with no `aa` means that a resolver gave a copy, and its TTL is the time left on that copy. To check a change, ask an authoritative server for the truth, and ask the resolver for what your programs see."
 },
 "worked": {
  "title": "Read a DNS answer by hand",
  "steps": [
   {"say": "Take the answer frame of the capture. The DNS message starts at byte 42 (`0x2a`), after 14 bytes of Ethernet, 20 of IP and 8 of UDP. Its first 12 bytes are the header.", "lang": "text",
    "code": "0x0020:  0002 0035 bd80 0045 ed81 0fe0 8180 0001\n0x0030:  0002 0000 0000 ...\n\n0f e0   ID 4064, the same as in the query\n81 80   1000 0001 1000 0000: QR=1 (response), RD=1, RA=1, rcode 0 (NOERROR)\n00 01   1 question     00 02   2 answers\n00 00   0 authority    00 00   0 additional"},
   {"say": "The question starts at offset 12 of the message: the name as labels, then the type and the class. It ends at offset 29.", "lang": "text",
    "code": "07 65 78 61 6d 70 6c 65   length 7: \"example\"\n03 63 6f 6d               length 3: \"com\"\n00                        the root: the end of the name\n00 01   type A    00 01   class IN"},
   {"say": "The first record starts at offset 29. Its name is a pointer: `c0` has the two top bits set, and the other 14 bits, `00 0c`, give offset 12.", "lang": "text",
    "code": "c0 0c         pointer to offset 12: \"example.com\"\n00 01         type A\n00 01         class IN\n00 00 00 1e   TTL 30 seconds\n00 04         4 bytes of data\n68 14 17 9a   104.20.23.154"},
   {"say": "Add the parts: 12 bytes of header, 17 of question and 16 for each record. With no compression, each record has the 13-byte name in place of the 2-byte pointer.", "lang": "text",
    "code": "c0 0c 0001 0001 0000001e 0004 ac 42 93 f3   ->   172.66.147.243\n\n12 + 17 + 16 + 16 = 61 bytes, tcpdump's \"(61)\"\nwith no compression: 12 + 17 + 27 + 27 = 83 bytes"}
  ]
 },
 "lab": {
  "title": "A DNS message codec and a resolver cache",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l09/DnsCodec.kt", f"{lab}/main/kotlin/sfz/net/l09/ResolverCache.kt",
            f"{lab}/main/kotlin/sfz/net/l09/DnsMessage.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 18 failed. `DnsMessage.kt` is complete: read its data classes.",
   "In `DnsCodec.kt`, write `encodeName` and `encodeQuery`. A test compares your query with a saved query of dig, byte for byte.",
   "Write `readName`: labels until the zero byte, and pointers that go back only. Then write `decode`.",
   "In `ResolverCache.kt`, write `put` and `get`. The test moves a `ManualClock`, so no test sleeps.",
   "Run the tests until all 18 pass."
  ],
  "hints": [
   "In `readName`, keep the end of the name at the place where you started: 2 bytes after the first pointer.",
   "A pointer is `((len and 0x3f) shl 8) or nextByte`. Check `target < at` before you jump: that check stops each loop.",
   "In the cache, keep the smallest TTL of the answers, or `min(SOA TTL, SOA minimum)` for a \"no\". Key on `name.lowercase()` and the type."
  ],
  "done_when": "All 18 tests in `DnsCodecTest` and `ResolverCacheTest` pass."
 },
 "drill": {
  "title": "Write readName from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `readName(msg: ByteArray, offset: Int): Pair<String, Int>`. It reads a name that can end in a pointer. It returns the name, and the offset after the name at the place where you started. Refuse a pointer that does not go back. Then compare your code with the answer.",
  "answer": kfun(CODEC_SOLUTION, "readName")
 },
 "recap": [
  "A name is a tree of zones, read from the right, and each zone delegates its children to their own servers with NS records.",
  "The stub in your program asks one recursive resolver, which walks the root, a top-level server and an authoritative server, and keeps each answer.",
  "A DNS message is a 12-byte header, the question and three lists of records, and the pointer `c0 0c` replaces a repeated name.",
  "Each copy lives for its TTL and hears of no change, and a \"no\" lives for the smaller SOA number.",
  "The JVM keeps each lookup for 30 seconds whatever the TTL, and a pooled connection keeps its address until the pool closes it."
 ],
 "quiz": [
  {"q": "A resolver with an empty cache gets a question for `api.bank.example`. Which servers must it ask, at the least?",
   "options": ["Only the authoritative server, which it finds by a broadcast",
               "A root server, a server of the top-level domain, then an authoritative server",
               "Only a root server, which knows each name",
               "The top-level server and the authoritative server"],
   "answer": 1,
   "why": "With nothing in its cache, the resolver starts at a root server. The root refers it to the servers of `example`, those refer it to the servers of `bank.example`, and those answer. The root knows no address of a single name. With a warm cache, the resolver skips each step whose referral it still has."},
  {"q": "A setup script looks up `new-api.pay.example` 10 seconds before the record exists. The SOA record has a TTL of 3600 and a minimum of 300. How long can the resolver answer NXDOMAIN after that lookup?",
   "options": ["10 seconds, until the record exists", "3600 seconds, the TTL of the SOA record",
               "Up to 300 seconds, the smaller of the two numbers", "Until the resolver restarts"],
   "answer": 2,
   "why": "RFC 2308 keeps a \"no\" for the smaller of the SOA TTL and the SOA minimum, here 300 seconds. The new record changes nothing for a copy in a cache, because nobody tells the resolver. In the lab, the SOA had 3600 and 60, and the resolver kept the \"no\" for 60 seconds."},
  {"q": "A Java service uses the JDK defaults. The record of a bank API has a TTL of 5 seconds, and it moves from address A to address B. The resolver obeys TTLs. When does a new connection go to B, at the latest?",
   "options": ["About 35 seconds after the move: 5 s in the resolver and 30 s in the JVM",
               "5 seconds after the move", "At once, because a TTL of 5 switches the JVM cache off",
               "Never, until the service restarts"],
   "answer": 0,
   "why": "The JVM keeps each lookup for 30 seconds, whatever the TTL. Its next lookup can still get the last seconds of the old copy in the resolver. A connection that is already open in a pool is a different case: it stays on A until the pool closes it."},
  {"q": "In a captured DNS answer, the two bytes `c0 0c` are where the name of a record goes. What do they mean?",
   "options": ["A label of 192 characters comes next", "Class IN and type 12", "The end of the name",
               "A pointer to offset 12, the name of the question"],
   "answer": 3,
   "why": "A length byte with its two top bits set is a pointer. The other 14 bits give an offset from the start of the message. A label is 63 bytes at most, so those two bits are free for this use. The end of a name is one zero byte."},
  {"q": "dig sends a DNS question over UDP to `1.1.1.1`. How does dig know that a datagram that comes back is the answer to its question?",
   "options": ["The UDP checksum names the question", "The answer copies the 16-bit ID of the query",
               "The TTL of each record matches the query", "UDP gives each datagram a sequence number"],
   "answer": 1,
   "why": "UDP has no connection and no sequence numbers, so DNS puts its own ID in the header. In the capture, the query and the answer both had `0fe0`. The checksum finds damage only, and the TTL says how long to keep a record.",
   "from": "net-06"}
 ],
 "terms": [
  {"term": "Zone", "plain": "A piece of the name tree with one owner, served by its authoritative servers."},
  {"term": "Delegation", "plain": "NS records in a parent zone that give a child zone to other servers."},
  {"term": "Authoritative server", "plain": "A server that holds the original records of a zone, and sets the AA flag."},
  {"term": "Recursive resolver", "plain": "The server that walks the tree for a program and keeps a copy of each answer."},
  {"term": "Stub resolver", "plain": "The small resolver in your program that asks one recursive resolver and waits."},
  {"term": "Glue", "plain": "The addresses of the servers of a child zone, sent with a referral."},
  {"term": "TTL", "plain": "Time to live: the number of seconds that a copy of a record can stay."},
  {"term": "Negative caching", "plain": "Keeping a \"no such name\" answer, for the smaller of the SOA TTL and the SOA minimum."}
 ],
 "explain_back": {
  "prompt": "The bank team says: \"We moved api.bank.example an hour ago, and DNS propagated, so why do you still call the old address?\" Explain what occurs between their authoritative server and your payments service, and what you check.",
  "answer": "Nothing in DNS travels outward. Your authoritative server gave the new address at the moment of the change. Each resolver that copied the old record keeps it until its TTL runs out, so with a TTL of one day our resolver can give the old address for one day. On our side, the JVM keeps each lookup for 30 seconds, and each pooled connection stays on the old address until the pool closes it. I check what our resolver gives and its TTL, I compare it with `dig +norecurse` against your servers, and I check the maximum lifetime of our pool. For the next move, lower the TTL one day before."
 },
 "deeper": {
  "minutes": 10,
  "body": "DNSSEC. Run `dig +trace` without `+nodnssec`, and each step shows DS and RRSIG records. Each zone signs its records, and the parent vouches for the key of the child. That proves the origin of an answer. It does not encrypt anything. Source: RFC 4033.\n\nEncrypted DNS. DNS over TLS (RFC 7858) and DNS over HTTPS (RFC 8484) encrypt the trip between a client and its resolver. A Java program still uses the plain UDP stub of the system.\n\nBigger answers. RFC 1035 limits a UDP answer to 512 bytes. EDNS, the addition that `+noedns` switched off, lets a client offer a larger buffer. A larger answer comes with the TC flag set, and the client asks again over TCP. Source: RFC 1035 and RFC 6891.\n\nThe lesson \"TLS 1.3, certificates and mTLS\" starts from here: DNS gives an address, but it does not prove who answers at that address."
 },
 "sources": [
  {"title": "RFC 1034: Domain Names, Concepts and Facilities", "url": RFC + "rfc1034.html"},
  {"title": "RFC 1035: Domain Names, Implementation and Specification", "url": RFC + "rfc1035.html"},
  {"title": "RFC 2308: Negative Caching of DNS Queries", "url": RFC + "rfc2308.html"},
  {"title": "JDK 25: Networking properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/doc-files/net-properties.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/net09_stage.py)
from net09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
