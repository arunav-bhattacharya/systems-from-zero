"""Lesson dist-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist01.py

The running example: the café card reader (the shop) asks the card issuer to charge pay-1, 12.50, the data of the lab
(labs/sim/src/main/kotlin/sfz/dist/l01/Payments.kt). Each number and each output in the text comes from a run on the
test Mac (Apple M2 Max) or from a source that the text names. The runs and the sources are listed in
brief/retrofit/dist-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew -q :sim:demo -Pmain={main}" + (f" -Pargs='{args}'" if args else "")


def kt(path, main=None, args=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


def excerpt(path, first, last):
    """The lines of a lab file from the line that contains `first` to the line that contains `last`, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    b = next(i for i, l in enumerate(lines) if i >= a and last in l)
    body = lines[a:b + 1]
    pad = min(len(l) - len(l.lstrip()) for l in body if l.strip())
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
            "src": "\n".join(l[pad:] for l in body) + "\n", "file": path}


def block(path, first):
    """One function of a lab file, from the line that contains `first` to its closing brace, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    ind = len(lines[a]) - len(lines[a].lstrip())
    b = next(i for i in range(a + 1, len(lines)) if lines[i] == " " * ind + "}")
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
            "src": "\n".join(l[ind:] for l in lines[a:b + 1]) + "\n", "file": path}


D = f"{lab}/demo/kotlin/sfz/dist/l01/demo"
SOL = f"{lab}/solution/kotlin/sfz/dist/l01/Payments.kt"
BAILIS = "https://aphyr.com/posts/288-the-network-is-reliable"
ALQ = "https://www.usenix.org/system/files/osdi18-alquraan.pdf"
CF = "https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/"
KERNEL = "https://docs.kernel.org/networking/ip-sysctl.html"

# ------------------------------------------------------------------ part 1 (the video "partial-failure" sits here)
S0 = """When a request gets no reply, the result is unknown: not yes, not no. Keep it as unknown, and settle it later.

A call inside one program returns, throws, or the whole program dies. A call to another machine has a fourth result: silence. The sender, the network and the receiver each fail alone. That is partial failure, and each lesson of this track deals with it.

The example of this lesson is one card payment. The café card reader runs a small program, the shop. It asks the card issuer, the bank of the customer, to charge `pay-1`, 12.50. The shop waits 2,000 ms for the answer, and nothing comes.

Where is the request? It is in one of three places, and in one of two states at each place:

1. On the way to the issuer: lost, or in a queue and still on its way.
2. At the issuer: the program crashed before the charge, or it is paused and charges later.
3. On the way back: the card is charged and the answer is lost, or the answer is slow.

A pause is a stop of the whole program, for example a long garbage collection. The lesson on process pauses measures them.

On the test Mac, `SilenceDemo` plays the six worlds. The shop decides `unknown at 2000 ms` in each world. At the issuer, the card was never charged in two worlds. It was charged at 51 ms in two worlds, and at 5,050 ms in two worlds. That last time is 3 seconds after the shop gave up.

So a timeout gives the shop one fact: how long it waited. Code that shows "payment failed" after a timeout asks the customer to pay again. In four of the six worlds, the card is then charged twice.

Next action: run the box, and compare the second column with the third column."""

def fig0(wide):
    return sequence(
        "Sequence: the shop sends pay-1 through the network, where it can be lost or wait in a queue. At the issuer, the "
        "program can crash or pause. The reply can be lost or slow on the way back. At 2,000 ms the shop only knows: unknown.",
        [("Shop", "sky"), ("Network", "stone"), ("Issuer", "mint")],
        [("call", 0, 1, "pay-1, 12.50"), ("note", 1, "lost, or queued", ""),
         ("call", 1, 2, "pay-1"), ("note", 2, "crashed, or paused", ""),
         ("reply", 2, 1, ("code A00001", "A00001")), ("note", 1, "lost, or slow", ""),
         ("note", 0, ("2,000 ms: unknown", "unknown"), "acc")], wide=wide)


FIG0 = figure(
    "Six faults, and the shop sees one: unknown",
    "The path of one payment, from the top to the bottom. Each plain note names the two states of the request at that place.",
    fig0(True), fig0(False),
    "Run of `SilenceDemo` on the test Mac: the shop decided `unknown at 2000 ms` in all six worlds.")

# ------------------------------------------------------------------ part 2
S1 = """Network faults are routine at any size, and most of them hurt software that passed its tests. Plan for them as normal events.

Bailis and Kingsbury collected public reports of network faults in "The Network Is Reliable" (2014). The title is a joke. Two of its cases:

- In the datacenters of Microsoft, a 2011 study counted about 5.2 failed devices and 40.8 failed links each day. The median failure lost about 59,000 packets. Spare links raised the median traffic during a failure by only 43%.
- At Google, the lock service Chubby had 61 outages in 700 days. Of the 9 outages over 30 seconds, 4 came from network maintenance.

When some machines cannot reach some others, that is a network partition. It has no relation to the partitions of a table in the track on partitioning.

Alquraan and colleagues studied 136 failures from network partitions in 25 widely used systems (OSDI 2018). The figure gives their main numbers:

- 80% were catastrophic: data loss, deleted data that came back, broken locks, crashes.
- 90% were silent: the client got no error and no warning.
- 21% left damage that stayed after the network healed.
- Leader election was in 40% of the failures, the most of any mechanism.

Two numbers change how you test. In 88% of the failures, a cut of one node was enough. And 62% occurred each time, with no luck in the timing. So a small, cheap test finds most of them: cut one node off, and run reads and writes.

Not measured: these numbers come from the two sources, read for this lesson. The test Mac cannot run a datacenter.

Next action: name one service of yours, and write which node a one-node cut hits first."""

ALQ_ROWS = [("Silent: no error", "Silent", 90, "90%"), ("One node cut is enough", "One node cut", 88, "88%"),
            ("Catastrophic", "Catastrophic", 80, "80%"), ("Occurs each time", "Each time", 62, "62%"),
            ("Partial partition", "Partial cut", 29, "29%"), ("Damage stays after", "Damage stays", 21, "21%")]
L1 = ("Bars: of 136 partition failures, 90% were silent, 88% needed only one node cut off, 80% were catastrophic, 62% "
      "occurred each time, 29% needed a partial partition, and 21% left damage after the network healed.")
FIG1 = figure(
    "88% of partition failures need one node cut",
    "The share of 136 partition failures in 25 systems with each property, in percent.",
    bars([(a, v, t, "lilac") for a, _, v, t in ALQ_ROWS], 100, L1, 1),
    bars([(b, v, t, "lilac") for _, b, v, t in ALQ_ROWS], 100, L1, 1, wide=False),
    "Not measured. Source: Alquraan and colleagues, OSDI 2018, the introduction and findings 1, 2 and 4.")

# ------------------------------------------------------------------ part 3
S2 = """A fault can cut one direction, or some paths and not others. Test those cuts too, because a clean split of the cluster in two never makes them.

A partial partition is a cut where A reaches B, B reaches C, and A does not reach C. The nodes then disagree about which node is up. In the study of Alquraan, 29% of the failures needed a partial partition.

Two real cases:

- Bailis and Kingsbury report a network card, the Broadcom BCM5709, that dropped each packet that came in, and still sent. The main node of a service kept its heartbeats going out, so the standby never took over. The service was down for five hours.
- On 2 November 2020, a switch at Cloudflare went into a partly working state and dropped some packets. One node of its etcd cluster kept calling elections, and the cluster had no leader and accepted no writes. The API and the dashboard suffered for six hours and 33 minutes.

A one-way cut also changes what an unknown payment means. `AuditDemo oneway` sends 1,000 payments, one each 10 ms, with a 1,000 ms timeout. It compares what the shop believes with the list of charges at the issuer. On the test Mac:

- Requests lost at a rate of 0.3: 277 unknown, and 0 of them charged.
- Replies lost at 0.3: 303 unknown, and all 303 charged.
- Each direction lost at 0.15: 251 unknown, and 122 charged.

The shop sees the same thing in each row: about 300 silent payments. The truth is 0, all of them, or half. Nothing that the shop measures tells it which.

Next action: run the box, then run it again with a loss rate of 0.05."""

OW = [("Requests lost (0.3)", "Requests lost", 0, "0 of 277"), ("Replies lost (0.3)", "Replies lost", 303, "303 of 303"),
      ("Both ways (0.15 each)", "Both ways", 122, "122 of 251")]
L2 = ("Bars: of the unknown payments, 0 of 277 were charged when requests were lost, 303 of 303 when replies were lost, "
      "and 122 of 251 when each direction lost packets.")
FIG2 = figure(
    "Same silence: 0 or all 303 unknowns were charged",
    "The unknown payments that the issuer charged, of 1,000 payments, for three kinds of loss.",
    bars([(a, v, t, "peach") for a, _, v, t in OW], 303, L2, 1),
    bars([(b, v, t, "peach") for _, b, v, t in OW], 303, L2, 1, wide=False),
    "Run of `AuditDemo` with `oneway` on the test Mac. The simulation has a fixed seed, so each run prints the same numbers.")

# ------------------------------------------------------------------ part 4
S3 = """TCP gets bytes to the kernel of the other machine in order, one time. It does not tell you if the program there read them or acted on them.

TCP numbers each byte. The receiver sends an acknowledgment (ACK) for the bytes that it holds, and the sender sends again what has no ACK. The lesson on TCP connections opened this up. Its promise has three limits:

1. The ACK comes from the kernel. The program can crash before it reads the request, or after the charge and before the answer.
2. TCP gives up late, and it does not say what the program did. Linux tries again 15 times by default (`net.ipv4.tcp_retries2`). The kernel docs give at least 924.6 seconds before the error.
3. TCP drops copies only inside one connection. A retry on a new connection is a new request, for TCP and for the issuer.

The box shows limit 1 in the lab box, a Linux container. A server accepts a connection and never reads. A client sends 600 bytes and waits for an answer. On the test Mac, `ss` showed 600 bytes in the receive queue of the server. The client had 0 bytes that waited: each byte had its ACK.

Then the server program ended, and the client got `Connection reset by peer`. The kernel said yes to bytes that no program read.

The lab box reported `net.ipv4.tcp_retries2 = 15` with kernel 6.12.76.

So the shop needs the same three parts as TCP, one level up. It needs an id for each payment, an answer that only the issuer program sends, and an issuer that remembers the ids that it handled. The next part builds that.

Next action: run the box, and find the line with 600 in the column `Recv-Q`."""

def fig3(wide):
    return sequence(
        "Sequence: the shop sends 600 bytes. The issuer kernel holds them and sends an ACK. The issuer program never reads "
        "them and ends, so the kernel sends a reset, and the shop gets connection reset by peer.",
        [("Shop", "sky"), (("Issuer kernel", "Kernel"), "stone"), (("Issuer program", "Program"), "mint")],
        [("call", 0, 1, "600 bytes"), ("reply*", 1, 0, "ACK"), ("note", 1, ("Recv-Q 600", "Recv-Q 600"), ""),
         ("note", 2, ("never reads, ends", "never reads"), ""), ("reply", 1, 0, ("reset by peer", "reset"))], wide=wide)


FIG3 = figure(
    "The kernel ACKs bytes that no program read",
    "The messages of the box, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run of the box in the lab box (Ubuntu 24.04, kernel 6.12.76) on the test Mac. `ss` showed `Recv-Q 600` before the reset.")

ACK_SH = r"""
# the issuer: accepts one connection and never reads it
python3 -c 'import socket,time; s=socket.create_server(("127.0.0.1",9000)); c,_=s.accept(); time.sleep(3)' &
sleep 0.5
# the shop: sends a 600-byte request and waits for an answer
python3 -c '
import socket
c = socket.create_connection(("127.0.0.1", 9000))
c.sendall(b"x" * 600)
try:
    print("reply:", c.recv(100))
except OSError as e:
    print("error:", e)
' &
sleep 1
ss -tn state established '( sport = :9000 or dport = :9000 )'
wait
"""

# ------------------------------------------------------------------ part 5
S4 = """Make the key once for each payment, before the first attempt, and send the same key with each retry. The issuer stores the key with the charge, so a repeat gets the first answer.

That key is an idempotency key. Idempotent means that two runs have the effect of one run. With it, a retry is safe in each of the six worlds:

- If the first request never reached the issuer, the retry charges the card one time.
- If the card is charged already, the retry gets the stored code back.
- If the first charge still runs, the issuer ignores the copy, and the first answer comes.

`AuditDemo retries` loses 20% of the packets in each direction. On the test Mac, one attempt left 344 payments unknown. Three attempts with no key check left 45 unknown, and they charged 175 cards twice, with 195 extra charges. The same three attempts with the key check charged no card twice.

Retries are not the only source of copies. A load balancer can retry for you, and a queue can deliver a message again. With 20% of the packets delivered twice and nothing lost, the demo charged 190 cards twice with no key check, and 0 with it.

Two rules make the key work:

1. A new key for each attempt is no key. Store the key with the order, before the first send.
2. The issuer writes the key in the same transaction as the charge. If it charges, crashes, and loses the key, the next retry charges again.

A key makes a retry safe. It does not say when to retry, and the 37 payments that lost each answer stay unknown. A later job settles them with the same key.

Next action: run the box, and find the 175 in the column `double-charged`."""

RT = [("1 attempt, no key check", "1 try, no key", 0, "0"), ("3 attempts, no key check", "3 tries, no key", 175, "175"),
      ("3 attempts, key checked", "3 tries, key", 0, "0"), ("Copies 0.2, no key check", "Copies, no key", 190, "190"),
      ("Copies 0.2, key checked", "Copies, key", 0, "0")]
L4 = ("Bars: cards charged twice of 1,000 payments. One attempt: 0. Three attempts with no key check: 175. Three attempts "
      "with the key checked: 0. Packets delivered twice with no key check: 190. With the key checked: 0.")
FIG4 = figure(
    "Three tries with no key charged 175 cards twice",
    "Cards charged two or more times, of 1,000 payments, with 20% loss in each direction or 20% of packets delivered twice.",
    bars([(a, v, t, "mint") for a, _, v, t in RT], 190, L4, 1),
    bars([(b, v, t, "mint") for _, b, v, t in RT], 190, L4, 1, wide=False),
    "Run of `AuditDemo` with `retries` on the test Mac. Three bars are 0: the key check stopped each double charge.")

# ------------------------------------------------------------------ part 6
S5 = """No timeout tells a slow issuer from a dead one, because a packet can wait in a queue for any time. Pick a timeout, and treat each payment that it catches as unknown.

Suppose that each message crosses the network within d ms, and the issuer answers within r ms. Then a timeout of 2d + r is exact. Real networks give no d. A packet waits in queues on its way:

- In a switch, when several machines send to one port at the same time. A full queue drops the next packet.
- In the receiving machine, when each core or each thread of the program is busy.
- In the hypervisor of a cloud machine, which can give your processor to another customer.
- In TCP, which holds data back when it thinks that the path is full. Linux sends a lost packet again after 200 ms at least (`tcp_rto_min`, from the kernel docs). So TCP turns a loss into a delay.

Bailis and Kingsbury also report a switch failure at GitHub in 2012 that blocked traffic for 90 seconds.

Why build networks with queues? Data comes in bursts. Packet switching lets each sender share each link, and the queues absorb the bursts. The price is a delay with no fixed upper limit.

`DelayDemo` loses nothing, and 2% of the packets wait up to 3,000 ms. On the test Mac, the round trip had a p50 of 56 ms, a p99 of 2,329 ms and a maximum of 3,053 ms. A 100 ms timeout left 35 of 1,000 payments unknown, and each of the 35 was charged. Only the 5,000 ms timeout left none, longer than the 3,000 ms cap of the model. A real network has no cap.

Next action: run the box, and predict the p99 before it prints."""

DL = [("100 ms", 35, "35"), ("200 ms", 34, "34"), ("500 ms", 27, "27"), ("1,000 ms", 23, "23"), ("2,000 ms", 13, "13"),
      ("5,000 ms", 0, "0")]
L5 = ("Bars: unknown payments of 1,000 for each timeout. 100 ms: 35. 200 ms: 34. 500 ms: 27. 1,000 ms: 23. 2,000 ms: 13. "
      "5,000 ms: 0. Each unknown payment was charged.")
FIG5 = figure(
    "At 100 ms, 35 charged payments stay unknown",
    "Unknown payments of 1,000 for six timeouts, with no loss and 2% of packets queued for up to 3,000 ms.",
    bars([(a, v, t, "butter") for a, v, t in DL], 35, L5, 0),
    bars([(a, v, t, "butter") for a, v, t in DL], 35, L5, 0, wide=False),
    "Run of `DelayDemo` on the test Mac. Each unknown payment got a late reply, because the model loses nothing.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-01",
 "format": 2,
 "title": "Partial failure: networks that lose, delay and duplicate",
 "minutes": 65,
 "goal": "By the end, you can say why a request with no reply has an unknown result, and where the promise of TCP stops. You can also make retries safe with one idempotency key for each payment, and say why no timeout tells slow from dead.",
 "before": [
  {"id": "net-07", "idea": "TCP numbers each byte, and the receiver sends an ACK for the bytes that it holds."},
  {"id": "found-03", "idea": "A client that gives up and sends again can keep an outage going: a retry storm."}
 ],
 "warmup": {
  "q": "The card reader sends `pay-1`, 12.50, to the issuer and waits 2,000 ms. No answer comes. In a simulation of six possible causes, in how many was the card charged?",
  "options": ["In none, because no answer means no charge",
              "In four: charged before the timeout or after it",
              "In one, the world where the reply is lost",
              "In six, because the issuer charges each request"],
  "answer": 1,
  "why": "On the test Mac, `SilenceDemo` charged the card in four worlds. It charged at 51 ms when the reply was lost or slow. It charged at 5,050 ms when the request waited in a queue or the issuer was paused. Only a lost request and a crashed issuer charged nothing. The shop decided `unknown at 2000 ms` in each world."
 },
 "sections": [
  {"h": "No reply has six causes", "body": S0, "figure": FIG0,
   "refs": [{"title": "Designing Data-Intensive Applications, 2nd edition, chapter 9", "url": "https://dataintensive.net/", "kind": "read"}],
   "try": {"title": "Six worlds, one view", "minutes": 4,
    "steps": ["Before you run it, write for each world if the card ends up charged.",
              "From the `labs` folder, run the demo. It plays one payment through each world, with no retry.",
              "Run it again with `-Pargs='3'`: three attempts with the same key. Find the worlds that end approved."],
    "code": kt(f"{D}/SilenceDemo.kt", "sfz.dist.l01.demo.SilenceDemoKt"),
    "expect": "```text\nworld                              the client decides         the issuer charged     reply after the decision\nthe request is lost                unknown at 2000 ms         never                  no\nthe request waits 5 s in a queue   unknown at 2000 ms         once at 5050 ms        yes (1)\nthe issuer has crashed             unknown at 2000 ms         never                  no\nthe issuer is paused for 5 s       unknown at 2000 ms         once at 5050 ms        yes (1)\nthe reply is lost                  unknown at 2000 ms         once at 51 ms          no\nthe reply waits 5 s in a queue     unknown at 2000 ms         once at 51 ms          yes (1)\n```\n\nThe second column is the same in each row. With three attempts, the queued request, the paused issuer and the slow reply end `approved at 5051 ms`. The other three stay `unknown at 6000 ms`. The paused issuer got all three attempts and charged the card one time, because it checks the key. The demo runs in virtual time, so each run prints the same lines."}},
  {"h": "Network faults are routine", "body": S1, "figure": FIG1,
   "refs": [{"title": "Bailis and Kingsbury: The Network Is Reliable", "url": BAILIS, "kind": "read"},
            {"title": "Alquraan and colleagues: An Analysis of Network-Partitioning Failures in Cloud Systems (OSDI 2018)", "url": ALQ, "kind": "read"}],
   "try": {"title": "Plan a one-node cut", "minutes": 3,
    "steps": ["Pick a service of yours with three or more nodes, for example a database with two replicas.",
              "Write what each client sees if the leader loses its network for 60 seconds.",
              "Write what the leader does with a write that arrives in those 60 seconds."],
    "expect": "No output: this box is on paper. A good answer names where a write can go in the 60 seconds, and what happens to it after the cut heals. The study found leader election in 40% of the failures, and 88% of the failures needed a cut of only one node."}},
  {"h": "One-way and partial cuts", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cloudflare: A Byzantine failure in the real world", "url": CF, "kind": "read"}],
   "try": {"title": "Cut one direction", "minutes": 4,
    "steps": ["Predict: with 30% of the replies lost, how many of the unknown payments were charged?",
              "From the `labs` folder, run the demo with `oneway`.",
              "Run it again with `-Pargs='oneway 0.05'`, and compare the column `unknown, charged`."],
    "code": kt(f"{D}/AuditDemo.kt", "sfz.dist.l01.demo.AuditDemoKt", "oneway"),
    "expect": "```text\nscenario                                 approved  unknown   unknown, charged  double-charged  extra charges\nrequests lost (0.3), replies fine             723      277                  0               0              0\nrequests fine, replies lost (0.3)             697      303                303               0              0\nboth directions lost (0.15 each)              749      251                122               0              0\n```\n\nWith `oneway 0.05`, the three rows give 49 unknown and 0 charged, 53 unknown and 53 charged, and 44 unknown and 26 charged."}},
  {"h": "What TCP promises, and its limits", "body": S3, "figure": FIG3,
   "refs": [{"title": "Linux kernel documentation: IP sysctl", "url": KERNEL, "kind": "docs"}],
   "try": {"title": "An ACK with no reader", "minutes": 4,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Paste the script of the box into the shell of the lab box.",
              "Find the socket on port 9000 in the `ss` output, and read its `Recv-Q`.",
              "Run `sysctl net.ipv4.tcp_retries2`, then type `exit`."],
    "code": {"lang": "bash", "title": "in the lab box", "src": ACK_SH.strip() + "\n"},
    "expect": "```text\nRecv-Q Send-Q Local Address:Port  Peer Address:Port Process\n600    0          127.0.0.1:9000     127.0.0.1:55326\n0      0          127.0.0.1:55326    127.0.0.1:9000\nerror: [Errno 104] Connection reset by peer\n```\n\nThe server socket holds 600 bytes that no program read, and the client has 0 bytes without an ACK. Then the server program ends, and the kernel resets the connection. `sysctl` prints `net.ipv4.tcp_retries2 = 15`. Your port numbers and the order of the two lines can be different."}},
  {"h": "One key makes retries safe", "body": S4, "figure": FIG4,
   "try": {"title": "Retries with and without the key", "minutes": 4,
    "steps": ["Predict how many cards three attempts with no key check charge twice.",
              "From the `labs` folder, run the demo with `retries`.",
              "Compare rows 2 and 3. They are the same run except for the key check."],
    "code": kt(f"{D}/AuditDemo.kt", "sfz.dist.l01.demo.AuditDemoKt", "retries"),
    "expect": "```text\nscenario                                 approved  unknown   unknown, charged  double-charged  extra charges\nloss 0.2, 1 attempt, no key check             656      344                162               0              0\nloss 0.2, 3 attempts, no key check            955       45                 37             175            195\nloss 0.2, 3 attempts, key checked             956       44                 37               0              0\nduplicates 0.2, no key check                 1000        0                  0             190            190\nduplicates 0.2, key checked                  1000        0                  0               0              0\n```\n\nSome cards were charged three times, so the extra charges (195) are more than the cards charged twice (175)."}},
  {"h": "No timeout is long enough", "body": S5, "figure": FIG5,
   "refs": [{"title": "Bailis and Kingsbury: The Network Is Reliable (the GitHub case)", "url": BAILIS, "kind": "read"}],
   "try": {"title": "Delay with a long tail", "minutes": 4,
    "steps": ["Predict the p99 of the round trip, the time that 99 of 100 round trips beat.",
              "From the `labs` folder, run the demo.",
              "Run it again with `-Pargs='0.05 10000'`: 5% of packets wait up to 10 seconds."],
    "code": kt(f"{D}/DelayDemo.kt", "sfz.dist.l01.demo.DelayDemoKt"),
    "expect": "```text\n10,000 payments, nothing lost, 2% of packets queued for up to 3000 ms\nround trip including 50 ms of work: p50 56 ms, p90 59 ms, p99 2329 ms, p99.9 2944 ms, max 3053 ms\n\ntimeout     approved   unknown   unknown, charged  late replies\n100 ms           965        35                 35            35\n200 ms           966        34                 34            34\n500 ms           973        27                 27            27\n1000 ms          977        23                 23            23\n2000 ms          987        13                 13            13\n5000 ms         1000         0                  0             0\n```\n\nWith `0.05 10000`, the p99 is 9,211 ms, the maximum is 17,764 ms, and the 5,000 ms timeout still leaves 57 of 1,000 payments unknown."}}
 ],
 "analogy": "Picture the coffee counter with slips on a rail. You order a latte, the barista turns away, and nothing comes. Maybe the slip fell off the rail, maybe it waits behind ten others, or maybe the latte sits at the far end of the counter. If you order again with no slip number, you can pay for two lattes. If you say \"slip 17\" again, the barista finds slip 17 and gives you the first latte: the slip number is the idempotency key. The picture breaks at the window: at the counter you can look, and the shop has no window into the issuer.",
 "in_your_world": "Each call from your service to another service has the third result. Look at the code that catches a timeout of an HTTP client. If it returns \"failed\" for a call that changes money or stock, that is the bug of part 1. Payment APIs, such as the card APIs that take an `Idempotency-Key` header, are built for this. A job queue that delivers a message again needs the same key in the consumer.",
 "mistake": "The usual mistake is a new key for each attempt, for example a UUID made inside the retry loop. The issuer then sees each attempt as a new payment, and the key protects nothing. Make the key when the order is made, store it with the order, and send it with each attempt. On the issuer, write the key in the same transaction as the charge.",
 "compare": {
  "title": "A timeout as failed, and a timeout as unknown",
  "a": {"label": "Timeout means failed", "lang": "kotlin", "title": "PaymentService.kt (a sketch)",
        "src": "fun pay(order: Order): Status =\n    try {\n        val code = issuer.authorize(order.amount)          // a new request each time\n        Status.Approved(code)\n    } catch (e: HttpTimeoutException) {\n        Status.Failed                                      // the customer pays again\n    }"},
  "b": {"label": "Timeout means unknown", "lang": "kotlin", "title": "PaymentService.kt (a sketch)",
        "src": "fun pay(order: Order): Status {\n    val key = order.paymentKey                             // made with the order\n    repeat(3) {\n        try {\n            return Status.Approved(issuer.authorize(key, order.amount))\n        } catch (e: HttpTimeoutException) {\n            // unknown: the same key makes the next attempt safe\n        }\n    }\n    return Status.Pending                                  // a job settles it with the same key\n}"},
  "note": "The left version is wrong in the worlds where the card was charged: it tells the customer to pay again. The right version never reports a failure after a timeout. It retries with the key of the order, and after three timeouts it marks the payment pending for a later job. It works only if the issuer stores the key with the charge."
 },
 "worked": {
  "title": "Audit four payments by hand",
  "steps": [
   {"say": "Write what the shop believes, and what the issuer charged. These are the data of the lab test `audit counts beliefs against charges`.", "lang": "text",
    "code": "shop outcomes                 issuer charges\npay-1  approved A00001        pay-1  A00001\npay-2  unknown                pay-2  A00002\npay-3  unknown                pay-4  A00003\npay-4  approved A00003        pay-4  A00004\n                              pay-4  A00005"},
   {"say": "Count the charges for each key. A key with more than one charge is a double charge. Each charge after the first is an extra charge.", "lang": "text",
    "code": "pay-1  1\npay-2  1\npay-3  0\npay-4  3   -> 1 card charged twice or more, 2 extra charges"},
   {"say": "Join the two sides. `pay-2` is unknown and charged: its reply was lost. `pay-3` is unknown and not charged: its request was lost.", "lang": "text",
    "code": "payments 4, approved 2, unknown 2, unknown but charged 1, double charged 1, extra charges 2"}
  ]
 },
 "lab": {
  "title": "A network that loses, delays and copies, and a shop that copes",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l01/Payments.kt", f"{lab}/main/kotlin/sfz/dist/l01/Network.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 13 tests ran and 13 failed. `Network.kt` and `Sim.kt` are given.",
   "Write `audit` in `Payments.kt` (exercise 3). Run the tests: the 2 tests of `AuditTest` pass.",
   "Write `PaymentServer.onRequest` (exercise 1): with `dedupe`, one charge for each key. No new test passes yet, because each scenario also needs a shop.",
   "Write `PaymentClient.authorize` and `onReply` (exercise 2): a timer for each attempt, a retry with the same key, or `Outcome.Unknown`.",
   "Run the tests until all 13 pass, with the jqwik properties that try hundreds of seeds."
  ],
  "hints": [
   "`audit`: `charges.groupingBy { it.key }.eachCount()` counts the charges for each key.",
   "In `onRequest`, add the key to `working` before you call `charge`. Move it to `codes` inside the callback of `charge`.",
   "Only the timer decides to retry. In the timer, `if (key in outcomes) return@after` handles a reply that came in time."
  ],
  "done_when": "All 13 tests in `sfz.dist.l01` pass."
 },
 "drill": {
  "title": "The issuer that charges once",
  "minutes": 5,
  "prompt": "Close the lab. Write `PaymentServer.onRequest` with the key check. A known key gets its stored code, and a key whose charge still runs gets nothing. A new key is charged one time. Then compare your code with the answer.",
  "answer": block(SOL, "fun onRequest(")
 },
 "recap": [
  "A request with no reply has six causes that look the same to the sender, so its result is unknown, not no.",
  "Network faults are routine, and in one study 90% of partition failures were silent and 88% needed one node cut off.",
  "One-way and partial cuts make the same silence mean 0 charges or all charges, and a clean split in a test never shows them.",
  "TCP sends an ACK from the kernel, inside one connection, so it tells the shop nothing about the issuer program.",
  "One idempotency key for each payment, sent with each attempt and stored with the charge, makes retries and copies safe.",
  "Packets wait in queues with no upper limit, so no timeout tells slow from dead, and the payments it catches stay unknown."
 ],
 "quiz": [
  {"q": "The shop opens a connection to the issuer and at once gets `connection refused`. Is it safe to send the charge again with no idempotency key?",
   "options": ["Yes, because no byte of the request reached the issuer program", "No, because the issuer can charge before it refuses",
               "No, because the request waits in a queue and arrives later", "Only after TCP stops its retries, 924.6 seconds later"],
   "answer": 0,
   "why": "A refused connection means that the kernel of the issuer answered the first TCP message with a reset: no program listens on that port. The request was never sent, so a retry is safe. A timeout after the request went out is different: that is the unknown case.",
   "from": "net-12"},
  {"q": "The shop sends 600 bytes, and each byte has its ACK. Then the connection breaks before an answer comes. What does the shop know?",
   "options": ["The issuer charged the card and the answer was lost", "The issuer refused the charge, because the connection broke",
               "The kernel of the issuer holds the bytes, and the program is unknown", "Nothing, because an ACK can come from the network"],
   "answer": 2,
   "why": "An ACK comes from the kernel of the receiver. In the box of part 4, the kernel held 600 bytes that no program read, and the client still got a reset. The program can read and charge, or crash first. The result stays unknown."},
  {"q": "After three timeouts, your payment code must show something to the customer. Which status is correct?",
   "options": ["Failed, so the customer can pay with another card", "Approved, because most payments succeed",
               "Declined, because the issuer did not answer", "Pending, settled later with the same key"],
   "answer": 3,
   "why": "After a timeout, the card can be charged already. Failed or declined asks the customer to pay again, and that charges some cards twice. Pending is honest, and a later job retries or asks the issuer about the same key."},
  {"q": "A retry loop makes a new UUID as the idempotency key for each attempt. The reply of attempt 1 is lost, and attempt 2 arrives. What does the issuer do?",
   "options": ["It sends back the code of attempt 1", "It charges the card a second time",
               "It ignores attempt 2 until attempt 1 ends", "It rejects attempt 2 as a duplicate"],
   "answer": 1,
   "why": "The issuer finds the key of attempt 2 in no row, so attempt 2 is a new payment. The key must be made one time for each payment, before the first attempt, and sent with each retry."},
  {"q": "The p99 of your calls to the issuer is 2.3 seconds, and the p50 is 56 ms. A colleague wants a timeout that never leaves a payment unknown. What do you say?",
   "options": ["Set it to 2.5 seconds, just above the p99", "No timeout does that, so keep unknown as a status",
               "Set it to the p50, because most calls end by then", "Use TCP retries, which settle the payment"],
   "answer": 1,
   "why": "A queue can hold a packet for longer than any timeout. In `DelayDemo`, only a timeout above the cap of the model left nothing unknown, and a real network has no cap. Pick a timeout for the user, and treat each payment that it catches as unknown."}
 ],
 "terms": [
  {"term": "Partial failure", "plain": "Some parts of a system fail while the other parts run, and no part knows what happened to the others."},
  {"term": "Timeout", "plain": "The moment when a sender stops waiting. It starts the unknown result; it does not mean failed."},
  {"term": "Network partition", "plain": "Some machines cannot reach some other machines for a time. Not related to the partitions of a table."},
  {"term": "Partial partition", "plain": "A cut where some paths work and others do not, so the nodes disagree about which node is up."},
  {"term": "Idempotency key", "plain": "One id for one operation, sent with each attempt and stored with the result, so a repeat gets the stored result."},
  {"term": "Packet switching", "plain": "Each sender shares each link, and bursts wait in queues, so the delay has no fixed upper limit."},
  {"term": "Queueing delay", "plain": "The time that a packet waits behind others: in a switch, a machine, a hypervisor or TCP."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"The shop talks to the bank over TCP, and TCP is reliable, so a request cannot be lost or sent twice. Why an idempotency key?\" Explain what TCP promises, where that promise stops, and what can happen to a payment.",
  "answer": "TCP promises that the bytes of one connection reach the kernel of the other machine in order, one time, or that the connection fails. It stops at the kernel: an ACK does not say that the bank program read the request or charged the card. It also stops at the connection: a retry on a new connection is a new request. So the bank can charge the card while the shop hears nothing, and a plain retry charges it again. One key for each payment, sent with each attempt and stored with the charge, gives the first answer back to each repeat."
 },
 "deeper": {
  "minutes": 10,
  "body": "Alquraan and colleagues also built NEAT, a tool that cuts networks on purpose, and found 32 new failures in 7 systems with it. For your own services, block one direction between two containers with `iptables`, while a third container still reaches both.\n\nThe lesson on retry storms in \"Faults, failures and the people who run systems\" shows what retries cost a service that is already slow. The lesson on failure detection picks the timeout from measurements and asks other nodes before it calls a node dead."
 },
 "sources": [
  {"title": "Bailis and Kingsbury: The Network Is Reliable (ACM Queue, 2014; blog version)", "url": BAILIS},
  {"title": "Alquraan and colleagues: An Analysis of Network-Partitioning Failures in Cloud Systems (OSDI 2018)", "url": ALQ},
  {"title": "Cloudflare: A Byzantine failure in the real world (November 2020)", "url": CF},
  {"title": "Linux kernel documentation: IP sysctl", "url": KERNEL}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/dist01_stage.py), added by another agent
from dist01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
