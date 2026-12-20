"""Lesson dist-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist06.py

The running example: the card payment `pay-81723`, approved on node A (auth) and captured on node B (capture), and the
hold on the shop `M-0042` that must block a later payout, the data of the lab and its demos
(labs/sim/src/*/sfz/dist/l06/). Each number and each output in the text comes from a run on the test Mac (Apple M2 Max)
or from a source that the text names. The demos are seeded simulations: each run gives the same output. The runs are
listed in brief/retrofit/dist-06.md. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
HLC_PAPER = "https://cse.buffalo.edu/tech-reports/2014-04.pdf"
LAMPORT = "https://lamport.azurewebsites.net/pubs/time-clocks.pdf"
RFC = "https://www.rfc-editor.org/rfc/rfc9562.html"
SNOW = "https://github.com/twitter-archive/snowflake/tree/snowflake-2010"
TSO = "https://docs.pingcap.com/tidb/stable/tso"
CRDB = "https://www.cockroachlabs.com/docs/stable/operational-faqs"
MONGO = "https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/"
KUUID = "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.uuid/-uuid/-companion/generate-v7.html"


def demo(main, name):
    """A try box that runs one demo of the lab."""
    cmd = f"./gradlew :sim:demo -Pmain=sfz.dist.l06.demo.{main} -q"
    return {"lang": "bash", "title": "from the labs folder", "src": cmd + "\n", "run": cmd,
            "file": f"{lab}/demo/kotlin/sfz/dist/l06/demo/{name}"}


def kt(path):
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}


# ------------------------------------------------------------------ part 1
S0 = """Do not order events from two machines by their wall clocks. When the skew between two clocks is larger than the delay of a message, the effect gets the earlier stamp.

The example of this lesson is one card payment, `pay-81723`. Node A approves it and sends a message to node B, and B captures the payment 5 ms later. A node is one machine of the system.

The clock of A is 40 ms ahead of the clock of B. A stamps the approval at real time plus 40 ms. B stamps the capture at real time plus 5 ms. Sorted by the stamps, the capture comes 35 ms before the approval that caused it. NTP gives no bound on the skew that you can count on, as the lesson on clocks showed.

How often? The box runs `CausalityDemo`. It makes 20 histories of 300 events on 4 nodes, with messages that take 1 to 20 ms. On the test Mac, with clocks that agree, no message arrived before it was sent. With 10 ms of skew, 153 of 1,950 messages did. With 50 ms, 657 of 1,950 did, about one in three.

The order that we need has a name: happens-before. Event a happens before event b, written a → b, in three cases:

1. a and b are on the same node, and a comes first.
2. a sends a message, and b receives it.
3. A chain of such steps leads from a to b.

If neither a → b nor b → a, the two events are concurrent: neither one can know about the other.

So a timestamp T must obey one rule: if a → b, then T(a) < T(b). A cause reaches an effect only along the events of one node or along a message. A stamp that grows along both of those paths can never put an effect first. The last two columns of the box show such stamps: 0 pairs out of order at each skew.

Next action: run the box, and find the first skew where a message goes backwards."""

ROWS0 = [("0 ms", 0, "0", "stone"), ("2 ms", 17, "17", "lilac"), ("5 ms", 56, "56", "lilac"),
         ("10 ms", 153, "153", "lilac"), ("20 ms", 322, "322", "lilac"), ("50 ms", 657, "657", "lilac")]
L0 = ("Bar chart of the messages, out of 1,950, that a wall clock stamps before their send, for each maximum skew: 0 ms "
      "gives 0, 2 ms gives 17, 5 ms gives 56, 10 ms gives 153, 20 ms gives 322, 50 ms gives 657.")
FIG0 = figure(
    "More skew, more messages arrive before sent",
    "Messages stamped earlier than their send, out of 1,950, for each maximum clock skew. Messages take 1 to 20 ms.",
    bars(ROWS0, 700, L0, 5), bars(ROWS0, 700, L0, 5, wide=False),
    "`CausalityDemo` on the test Mac: 20 seeded histories of 300 events on 4 nodes. Lamport and HLC stamps had 0 at each skew.")

# ------------------------------------------------------------------ part 2 (the video "logical-clocks" sits here)
S1 = """Give each node a counter. Add 1 before each event, send the counter with each message, and on a receive jump past the number in the message. Leslie Lamport gave these rules in 1978.

The rules, for a counter that starts at 0:

1. Before a local event or a send, add 1, and stamp the event with the counter.
2. A message carries the stamp of its send.
3. On a receive, set the counter to the larger of the own counter and the stamp of the message, then add 1.

A Lamport stamp is the pair (counter, node id). Compare the counters first, and on a tie put the smaller node id first. Then any two events have one order: the order is total.

It works because the counter grows along the events of one node, and a receive ends above its send. A chain from a to b has only those two kinds of step, so L(a) < L(b). No clock takes part, so no skew breaks it.

The box prints a history of 10 events on 3 nodes. On the test Mac, row 6, `n1 recv m1`, has a wall clock of 18 ms. Its send, row 2, read 33 ms on the clock of n0. The Lamport stamp of the receive is (4,1), above the (3,0) of the send.

The limits are real:

- A smaller stamp does not mean "happened before". The box found 20 concurrent pairs among its 10 events, and the Lamport stamps order each one. To tell "before" from "concurrent", you need vector clocks: one counter for each node in each stamp.
- A Lamport stamp says nothing about time, so you cannot ask for the events after 10:00.
- Concurrent events can sort against real time. In the box, the stamp (2,2) of row 3 sorts before the (3,0) of row 2, although row 2 happened first.

Next action: run the box, cover the Lamport column, and compute it yourself row by row."""

def fig1(wide):
    return sequence(
        "Sequence with three nodes: auth approves and stamps 1, then sends the message with stamp 2 to capture. Capture "
        "had the counter 1 from its own event. It takes the larger of 1 and 2, adds 1, and stamps the receive 3. Then "
        "it sends stamp 4 to the ledger, which had 0 and stamps the receive 5.",
        [(("auth", "auth"), "sky"), ("capture", "sky"), ("ledger", "lilac")],
        [("note", 0, "approve: 1", "stone"), ("note", 1, "local: 1", "stone"),
         ("call", 0, 1, ("send, stamp 2", "stamp 2")),
         ("note", 1, ("receive: max(1, 2) + 1 = 3", "max(1, 2) + 1 = 3"), "acc"),
         ("call", 1, 2, ("send, stamp 4", "stamp 4")),
         ("note", 2, ("receive: max(0, 4) + 1 = 5", "max(0, 4) + 1 = 5"), "lilac")], wide=wide)

FIG1 = figure(
    "A receive jumps past the stamp of its message",
    "Three nodes of the payment, from the top to the bottom. Each number is the Lamport counter after the event.",
    fig1(True), fig1(False),
    "The rules of Lamport (1978), the same as `LamportClock` in the lab. The lab test `a receive jumps past the sender's counter` checks them.")

# ------------------------------------------------------------------ part 3
S2 = """Use a hybrid logical clock (HLC) when you need the guarantee of Lamport and a stamp near the wall clock. The stamp is a pair (l, c). The value l is the largest wall clock reading that the node saw, and c counts the events with that l.

Kulkarni, Demirbas and others gave the HLC in 2014. Their paper first shows a plain idea fail: one number l = max(l + 1, the l of the message + 1, wall clock). A loop of messages pushes that l ahead of real time with no limit.

The rules of the HLC:

1. Local event or send: l becomes the larger of the old l and the wall clock. If l did not change, c goes up by 1. If l moved, c starts at 0.
2. Receive: l becomes the largest of the old l, the l of the message and the wall clock. Then c continues the count of the l that won, plus 1. If the wall clock won, c is 0.

Compare stamps by l, then by c. Each step makes (l, c) larger, and a receive ends above its message. So happens-before holds as with Lamport. The value l is always the reading of some wall clock, so it stays near real time. When a clock steps back, the value l stays where it was, and c counts until the clock catches up. The paper packs l into 48 bits and c into 16 bits, so a stamp sorts as one number.

The box replays 20 histories of 500 events through the lab's HLC. On the test Mac:

- With 1 to 9 ms of skew, c was 0 for about 90% of the events, and its largest value was 3.
- With 100 ms of skew, c was 0 for 53.5% of the events, and it reached 19.
- The value l never ran ahead of the own wall clock by more than the skew. It was 4 ms at 9 ms of skew, and 88 ms at 100 ms.

The paper saw the same shape on Amazon servers. Across four regions, with 3 ms of NTP offset, c was 0 for about 95% of the events. A message there took longer than the skew.

Next action: run the box, and compare the column `l - wall clock: max` with the skew of each row."""

ROWS2 = [("1 ms", 90.2, "90.2%", "lilac"), ("3 ms", 90.3, "90.3%", "lilac"), ("9 ms", 89.4, "89.4%", "lilac"),
         ("30 ms", 80.6, "80.6%", "lilac"), ("100 ms", 53.5, "53.5%", "lilac")]
L2 = ("Bar chart of the share of events with the HLC counter c equal to 0, for each maximum skew: 1 ms 90.2%, 3 ms 90.3%, "
      "9 ms 89.4%, 30 ms 80.6%, 100 ms 53.5%.")
FIG2 = figure(
    "HLC counter stays 0 while skew is small",
    "The share of events with c = 0, in percent, for each maximum clock skew. Messages take at least 5 ms.",
    bars(ROWS2, 100, L2, 4), bars(ROWS2, 100, L2, 4, wide=False),
    "`HlcDemo` on the test Mac: 20 seeded histories of 500 events. The simulator counts whole milliseconds, so the numbers are not the paper's.")

# ------------------------------------------------------------------ part 4
S3 = """Choose an id by the order that it promises. A random UUID promises no order. A time-based id such as UUIDv7 or Snowflake sorts by the clock of the machine that made it. Only within one generator does it promise more.

Each id scheme answers two questions: who picks the next number, and what does the sort order tell you?

- One counter, such as a PostgreSQL sequence: one place hands out each number, so the order is the strongest. Each id costs a trip to that place.
- Random: UUIDv4 has 122 random bits (RFC 9562). Any node makes one, and the order means nothing. In a B-tree index, each insert lands at a random place.
- Time first: the top bits hold milliseconds, so new rows land at the right end of a B-tree. UUIDv7 (RFC 9562, May 2024) has 48 bits of Unix milliseconds. Snowflake has 41 bits of milliseconds, 10 bits of machine id and a 12 bit sequence.

What promise is in the time? RFC 9562 gives ways for one generator to keep its ids increasing. The Kotlin docs say that `Uuid.generateV7()` is strictly increasing within the life of one application, and gives no promise across processes. On the test Mac, `UuidDemo` made five ids in 2 ms, and the counter after the time went `774f`, `7750`, `7751`, `7752`. Across machines, the order of time-based ids is the order of their clocks. In the box, the capture made on a machine 40 ms behind got a smaller Snowflake id than the approval that caused it.

On one machine, a clock that steps back makes a plain generator repeat ids. The box steps the clock back one second before the fourth id. The naive generator of the lab's stub made 3 distinct ids of 6: the last three are copies of the first three. The fixed generator stays on the last millisecond and counts up the sequence: 6 distinct of 6, increasing. The Snowflake README of 2010 says that its generator refuses to make ids until the clock passes the last time it used.

Next action: run the box, and predict the fourth to sixth ids of the naive generator before you look."""

def snow(wide):
    if wide:
        s = Svg(700, 150, "The 64 bits of a Snowflake id: 1 sign bit that is 0, 41 bits of milliseconds since the epoch, "
                          "10 bits of machine id and 12 bits of sequence.")
        s.text(350, 18, "Snowflake id, 64 bits, the highest bit at the left", "cap mute")
        x = 30
        for t, sub, hue, w in (("0", "sign, 1 bit", "stone", 100), ("ms since epoch", "41 bits", "acc", 290),
                               ("machine", "10 bits", "sky", 125), ("sequence", "12 bits", "lilac", 125)):
            s.card(x, 34, w, 50, t, hue, sub=sub)
            x += w
        s.text(275, 112, "sorts by the clock of the machine", "cap sm mute")
        s.text(607, 112, "4,096 ids in one ms", "cap sm mute")
        s.text(350, 138, "the lab's epoch is 2026-01-01 UTC", "cap sm mute")
        return s.svg()
    s = Svg(340, 260, "The 64 bits of a Snowflake id: 1 sign bit, 41 bits of milliseconds, 10 bits of machine id and "
                      "12 bits of sequence.")
    s.text(170, 16, "Snowflake id, 64 bits, top first", "cap mute")
    for i, (t, sub, hue, note) in enumerate((("0", "sign, 1 bit", "stone", "always 0"),
                                             ("ms since epoch", "41 bits", "acc", "the clock"),
                                             ("machine", "10 bits", "sky", "0 to 1,023"),
                                             ("sequence", "12 bits", "lilac", "4,096 in one ms"))):
        y = 28 + i * 56
        s.card(20, y, 170, 46, t, hue, sub=sub)
        s.text(204, y + 28, note, "cap sm mute", "start")
    return s.svg()

FIG3 = figure(
    "A Snowflake id puts the clock in its top bits",
    "The layout of one Snowflake id. Sort two ids, and the milliseconds decide first.",
    snow(True), snow(False),
    "The layout of the Snowflake README (Twitter, 2010) and of `SnowflakeIds` in the lab.")

# ------------------------------------------------------------------ part 5
S4 = """Lamport stamps and HLCs promise nothing about two events that no message connects. When you need real-time order across such events, carry the stamp across the gap, or take each stamp from one counter.

The fraud team holds payouts to the shop `M-0042`. The hold commits at 1,000 ms on the merchants shard with HLC (1000,0). A shard is one database that holds part of the data. The system sends the shop a webhook. The server of the shop asks for a payout, and the request commits on the payouts shard 30 ms later. The clock of that shard is 80 ms behind, so the payout gets HLC (950,0).

The rule: a hold blocks each payout after it. By the stamps, the payout came first, so it is paid. In real time, the hold came 30 ms first, and the payout reacted to it. The link ran through the server of the shop, outside the system, and no stamp went with it. On the test Mac, Lamport stamps did no better: hold (501,0), payout (301,1).

Three ways out:

1. Carry the stamp across the gap. Put the HLC of the hold in the webhook, and ask for it back with the payout request. The MongoDB docs describe the same move: a session can take the cluster time of another session. It works only if each path carries the stamp.
2. Take each stamp from one counter, a timestamp oracle. TiDB does this: 46 bits of physical milliseconds and an 18 bit logical counter, from its Placement Driver. In the box, the oracle gave the hold 1 and the payout 2, so the payout was blocked. After a failover, the demo's oracle continued at 1001: it skipped numbers and reused none. The price is a round trip to one leader for each transaction.
3. Use a clock with a known error bound, and wait out the bound before each commit, as Spanner does. The lesson on clocks covers it.

Choose by the order that you need. Unique ids only: UUIDv4. Keys that sort by time: UUIDv7 or Snowflake. Causes before effects: Lamport or HLC on each message. Real-time order across unrelated events: one counter, or bounded clocks and a wait.

Next action: run the box, and predict which of the three stamps orders the payout after the hold."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: the merchants shard commits the hold with HLC 1000,0 and sends a webhook to the "
        "server of the shop. The shop asks the payouts shard for a payout 30 ms later. The payouts shard, 80 ms behind, "
        "stamps the payout 950,0, lower than the hold, so it pays.",
        [(("Merchants shard", "Merchants"), "lilac"), (("Shop server", "Shop"), "peach"), (("Payouts shard", "Payouts"), "lilac")],
        [("note", 0, ("hold: (1000,0)", "hold (1000,0)"), "stone"),
         ("call", 0, 1, ("webhook, no stamp", "webhook")),
         ("call", 1, 2, ("payout request, +30 ms", "request")),
         ("note", 2, ("payout: (950,0)", "(950,0)"), "acc", ("80 ms behind: paid", "paid"))], wide=wide)

FIG4 = figure(
    "The payout gets a lower stamp than the hold",
    "The path of the hold and the payout, from the top to the bottom. No HLC rides along with the webhook.",
    fig4(True), fig4(False),
    "`ExternalOrderDemo` on the test Mac. A timestamp oracle gave the hold 1 and the payout 2, and blocked the payout.")

# ------------------------------------------------------------------ the record
LAMPORT_SOL = f"{lab}/solution/kotlin/sfz/dist/l06/Lamport.kt"
HYBRID_SOL = f"{lab}/solution/kotlin/sfz/dist/l06/Hybrid.kt"

L = {
 "id": "dist-06",
 "format": 2,
 "title": "Ordering without a shared clock: logical clocks and IDs",
 "minutes": 60,
 "goal": "By the end, you can stamp events so that a cause always sorts before its effect, with Lamport and hybrid logical clocks. You can also choose an id by the order that it promises, and fix an id generator whose clock steps back.",
 "before": [
  {"id": "dist-03", "idea": "Two wall clocks can be tens of milliseconds apart, and a correction can step a clock back."},
  {"id": "dist-01", "idea": "A message between two nodes takes a delay that the sender does not know."}
 ],
 "warmup": {
  "q": "`CausalityDemo` runs 4 nodes with messages of 1 to 20 ms and clocks up to 10 ms apart. Of 1,950 messages, how many get a wall clock stamp on the receive that is earlier than the send?",
  "options": ["None, because each message takes at least 1 ms", "153, about one in thirteen",
              "975, about half of them", "All of them, on one node at least"],
  "answer": 1,
  "why": "On the test Mac, 153 of 1,950 messages went backwards at 10 ms of skew: the fast ones between two clocks far apart. At 50 ms, 657 did. Lamport and HLC stamps had 0 at each skew."
 },
 "sections": [
  {"h": "Wall clocks put effects first", "body": S0, "figure": FIG0,
   "refs": [{"title": "Time, Clocks, and the Ordering of Events in a Distributed System (Lamport, 1978)", "url": LAMPORT, "kind": "read"}],
   "try": {"title": "Count effects stamped before causes", "minutes": 3,
    "steps": ["Before you run it: at what skew do messages start to go backwards, when they take 1 to 20 ms?",
              "Run the demo from the `labs` folder with the command of the box.",
              "Read the last two columns. They are the clocks of the next two parts."],
    "code": demo("CausalityDemoKt", "CausalityDemo.kt"),
    "expect": "```text\nmax skew   messages backwards   causal pairs backwards   Lamport backwards   HLC backwards\n    0 ms       0 of  1954          0 of   773170                   0               0\n    2 ms      17 of  1950         35 of   772763                   0               0\n    5 ms      56 of  1950        134 of   772763                   0               0\n   10 ms     153 of  1950        533 of   772763                   0               0\n   20 ms     322 of  1950       2369 of   772763                   0               0\n   50 ms     657 of  1950      15890 of   772763                   0               0\n```\n\nFrom 2 ms of skew, some messages arrive before they were sent. A causal pair is a pair a → b, also through a chain of nodes. The histories are seeded, so your output is the same."}},
  {"h": "Lamport timestamps", "body": S1, "figure": FIG1,
   "refs": [{"title": "Time, Clocks, and the Ordering of Events in a Distributed System (Lamport, 1978)", "url": LAMPORT, "kind": "read"}],
   "try": {"title": "Stamp a history by hand", "minutes": 4,
    "steps": ["Run the demo. Cover the Lamport column, and compute each stamp from the three rules, row by row.",
              "Look at row 6, `n1 recv m1`. Compare its wall clock with the wall clock of row 2, its send.",
              "Read the pairs at the end: concurrent events that Lamport sorts against real time."],
    "code": demo("LamportDemoKt", "LamportDemo.kt"),
    "expect": "```text\nclock offsets: n0 +29 ms, n1 +12 ms, n2 +25 ms\n #  node  event       wall ms  Lamport  vector\n 0  n0    send m0         29  (1,0)    [1,0,0]\n 1  n0    local           32  (2,0)    [2,0,0]\n 2  n0    send m1         33  (3,0)    [3,0,0]\n 3  n2    recv m0         30  (2,2)    [1,0,1]\n 4  n2    send m2         30  (3,2)    [1,0,2]\n 5  n2    local           30  (4,2)    [1,0,3]\n 6  n1    recv m1         18  (4,1)    [3,1,0]\n 7  n0    send m3         37  (4,0)    [4,0,0]\n 8  n0    recv m2         38  (5,0)    [5,0,2]\n 9  n1    local           21  (5,1)    [3,2,0]\nconcurrent pairs (vectors incomparable): 20. Lamport orders every one; some against real time:\n  #3 (2,2) sorts before #2 (3,0), but #2 happened first; [3,0,0] and [1,0,1] are incomparable\n  ...\n```\n\nRow 6 reads 18 ms, before the 33 ms of its send, and its Lamport stamp (4,1) is still above (3,0). The output prints three such pairs."}},
  {"h": "Hybrid logical clocks", "body": S2, "figure": FIG2,
   "refs": [{"title": "Logical Physical Clocks and Consistent Snapshots in Globally Distributed Databases (Kulkarni and others, 2014)", "url": HLC_PAPER, "kind": "read"},
            {"title": "CockroachDB operational FAQs: clock offset", "url": CRDB, "kind": "docs"}],
   "try": {"title": "See how big the counter gets", "minutes": 3,
    "steps": ["Predict the share of c = 0 at 3 ms of skew.",
              "Run the demo from the `labs` folder.",
              "Compare the column `l - wall clock: max` with the skew of each row."],
    "code": demo("HlcDemoKt", "HlcDemo.kt"),
    "expect": "```text\nmax skew    c = 0    c = 1   c >= 2   max c   l - wall clock: max   mean\n    1 ms    90.2%     8.9%     0.9%       3                  0 ms    0.0 ms\n    3 ms    90.3%     8.9%     0.9%       3                  0 ms    0.0 ms\n    9 ms    89.4%     9.4%     1.2%       3                  4 ms    0.0 ms\n   30 ms    80.6%    12.7%     6.7%      10                 25 ms    0.7 ms\n  100 ms    53.5%    13.7%    32.7%      19                 88 ms   12.4 ms\n```\n\nAt 1 and 3 ms, each c above 0 comes from two events in the same millisecond on one node. The value l runs ahead of the own clock by less than the skew in each row. Only at 100 ms, more than the message delay, does c grow often."}},
  {"h": "IDs and the order they promise", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 9562: Universally Unique IDentifiers (UUIDs)", "url": RFC, "kind": "docs"},
            {"title": "Snowflake (Twitter, 2010)", "url": SNOW, "kind": "read"},
            {"title": "Uuid.generateV7 (Kotlin standard library)", "url": KUUID, "kind": "docs"}],
   "try": {"title": "Step a Snowflake clock back", "minutes": 3,
    "steps": ["Read the demo. One machine makes an id each 500 ms. Its clock steps back one second before the fourth id.",
              "Predict the fourth to sixth ids of the naive generator.",
              "Run the demo, and read the last line: two machines with clocks 40 ms apart."],
    "code": demo("SnowflakeDemoKt", "SnowflakeDemo.kt"),
    "expect": "```text\nnaive generator:\n  id 109051904000028672  ms +0  seq 0\n  id 109051906097180672  ms +500  seq 0\n  id 109051908194332672  ms +1000  seq 0\n  id 109051904000028672  ms +0  seq 0   <- not larger than the one before\n  id 109051906097180672  ms +500  seq 0\n  id 109051908194332672  ms +1000  seq 0\n  3 distinct of 6, increasing: false\nfixed generator:\n  ...\n  id 109051908194332675  ms +1000  seq 3\n  6 distinct of 6, increasing: true\ntwo machines, 40 ms apart: authorization id 109051904167776256, capture id 109051904020979712, capture sorts first: true\n```\n\nThe naive generator repeats its first three ids. In a table with a unique key, that is three failed inserts. The fixed generator counts up the sequence on the last millisecond."}},
  {"h": "When no message links two events", "body": S4, "figure": FIG4,
   "refs": [{"title": "TimeStamp Oracle (TiDB docs)", "url": TSO, "kind": "docs"},
            {"title": "Causal consistency and read and write concerns (MongoDB docs)", "url": MONGO, "kind": "docs"}],
   "try": {"title": "Pay out a held shop, then block it", "minutes": 3,
    "steps": ["Read the demo. The payouts shard has a clock 80 ms behind, and the payout comes 30 ms after the hold.",
              "Predict which stamp orders the payout after the hold: HLC, Lamport or the oracle.",
              "Run the demo, and read the failover line at the end."],
    "code": demo("ExternalOrderDemoKt", "ExternalOrderDemo.kt"),
    "expect": "```text\n1,000 ms  hold on M-0042 commits on the merchants shard with HLC (1000,0)\n1,030 ms  payout P-9 commits on the payouts shard with HLC (950,0)\n        rule check: is P-9 after the hold? false  ->  PAID, although the hold came first\n        with Lamport stamps: hold (501,0), payout (301,1), payout after hold: false\n        with a timestamp oracle: hold 1, payout 2, payout after hold: true  ->  blocked\n        the oracle fails over; the next timestamp is 1001: numbers skipped, none reused\n```\n\nOnly the oracle orders the two events by when they asked, because one node hands out each number."}}
 ],
 "analogy": "Picture a group chat. Each phone stamps a message with its own clock, so on a phone 40 seconds ahead, a question can show after its answer. Now each person writes a number on each message: one more than the highest number that they read in the chat. An answer always carries a higher number than its question: that is a Lamport stamp.\n\nThe picture breaks in one place. A friend who hears the news in a phone call and then writes in the chat carries no number from the call. The shop server is that friend.",
 "in_your_world": "You meet this problem in each event log or audit trail that sorts by `created_at` from several pods: a capture can sort before its approval. The databases under you also pass stamps: the MongoDB docs describe a cluster time that causally consistent sessions carry with each operation. A `uuidv7` key sorts well in a B-tree, and it still does not order the work of two pods. A Kafka partition gives one counter, the offset, for the events in it.",
 "mistake": "The usual mistake is to sort events from several machines by their timestamps and call it the order of events. Two clocks a few milliseconds apart put an effect before its cause, and nothing reports it. The fix: carry a Lamport or HLC stamp on each message, and sort by that. If two events have no message between them, take their order from one counter.",
 "compare": {
  "title": "Lamport and hybrid clocks: the receive side by side",
  "a": {"label": "Lamport", "lang": "kotlin", "title": "Lamport.kt",
        "src": "fun receive(message: Stamp): Stamp {\n    counter = maxOf(counter, message.counter) + 1\n    return Stamp(counter, node)\n}"},
  "b": {"label": "Hybrid logical clock", "lang": "kotlin", "title": "Hybrid.kt",
        "src": "fun receive(m: Hlc): Hlc {\n    val pt = physical()\n    val l = maxOf(last.l, m.l, pt)\n    val c = when {\n        l == last.l && l == m.l -> maxOf(last.c, m.c) + 1\n        l == last.l -> last.c + 1\n        l == m.l -> m.c + 1\n        else -> 0\n    }\n    return set(l, c)\n}"},
  "note": "Both take the largest of what the node saw and what the message carries, and both end above the message. That is the full guarantee. The hybrid clock adds the wall clock as a third candidate, and keeps the counter apart from the time. So the value l stays a real reading in milliseconds."
 },
 "worked": {
  "title": "Stamp the first rows of the history by hand",
  "steps": [
   {"say": "Start each counter at 0. Row 0 is a send on n0: add 1. Row 1 is a local event on n0: add 1. Row 2 sends m1: add 1.", "lang": "text",
    "code": "row 0  n0 send m0   0 + 1 = 1   -> (1,0)\nrow 1  n0 local     1 + 1 = 2   -> (2,0)\nrow 2  n0 send m1   2 + 1 = 3   -> (3,0)"},
   {"say": "Row 3 is n2 that receives m0, which carries 1. n2 is at 0, so it takes max(0, 1) + 1.", "lang": "text",
    "code": "row 3  n2 recv m0   max(0, 1) + 1 = 2   -> (2,2)\nrow 4  n2 send m2   2 + 1 = 3           -> (3,2)\nrow 5  n2 local     3 + 1 = 4           -> (4,2)"},
   {"say": "Row 6 is n1 that receives m1, which carries 3. Its wall clock reads 18 ms, before the 33 ms of the send, and the stamp does not care.", "lang": "text",
    "code": "row 6  n1 recv m1   max(0, 3) + 1 = 4   -> (4,1)   wall clock 18 ms < 33 ms of the send"},
   {"say": "Compare row 3 and row 2. (2,2) sorts before (3,0), but row 2 happened first in real time. The vectors [1,0,1] and [3,0,0] are incomparable: the two events are concurrent.", "lang": "text",
    "code": "row 2 (3,0)  [3,0,0]\nrow 3 (2,2)  [1,0,1]   neither vector is >= the other: concurrent"}
  ]
 },
 "lab": {
  "title": "Lamport and hybrid clocks, and a Snowflake that survives a clock step",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/sfz/dist/l06/Lamport.kt", f"{lab}/main/kotlin/sfz/dist/l06/Hybrid.kt", f"{lab}/main/kotlin/sfz/dist/l06/Snowflake.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 19 tests failed.",
   "Read `History.kt`. It plays seeded histories on N nodes with skewed clocks, and gives vector stamps as the truth.",
   "In `Lamport.kt`, write `compareTo`, `local` and `receive`. Run `LamportTest`.",
   "In `Hybrid.kt`, write `pack`, `unpack`, `local` and `receive` from the rules of part 3. Run `HybridTest` and `CausalityPropertyTest`.",
   "In `Snowflake.kt`, fix `next()`. Run all 19 tests."
  ],
  "hints": [
   "`compareValuesBy(this, other, Stamp::counter, Stamp::node)`.",
   "`pack` is `(l shl 16) or c.toLong()`, and `unpack` reverses it with `ushr 16` and a mask of 16 bits.",
   "In `next()`, use `maxOf(clock(), lastMs)`. When the sequence passes 4,095, move to `lastMs + 1` and start the sequence at 0."
  ],
  "done_when": "All 19 tests in `sfz.dist.l06` pass."
 },
 "drill": {
  "title": "A hybrid clock from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `local()` and `receive(m)` for a hybrid logical clock with the fields `l` and `c` and a `physical()` wall clock. Then write one line on what happens to l when the wall clock steps back.",
  "answer": {"lang": "kotlin", "src": "fun local(): Hlc {\n    val l = maxOf(last.l, physical())\n    val c = if (l == last.l) last.c + 1 else 0\n    return set(l, c)\n}\n\nfun receive(m: Hlc): Hlc {\n    val l = maxOf(last.l, m.l, physical())\n    val c = when {\n        l == last.l && l == m.l -> maxOf(last.c, m.c) + 1\n        l == last.l -> last.c + 1\n        l == m.l -> m.c + 1\n        else -> 0\n    }\n    return set(l, c)\n}\n// a clock that steps back loses the max: l stays where it was, and c counts up until the clock catches up"}
 },
 "recap": [
  "A wall clock stamp puts an effect before its cause when the skew is larger than the message delay.",
  "Lamport stamps add 1 per event and jump past each received stamp, so a cause always sorts first.",
  "A hybrid logical clock keeps that guarantee with l near the wall clock and a counter c for ties.",
  "UUIDv7 and Snowflake ids sort by the clock of the generator, and a generator must not go back when its clock does.",
  "No stamp orders two events that no message connects: carry the stamp, or take each stamp from one counter."
 ],
 "quiz": [
  {"q": "An audit view sorts payment events from three services by `created_at`. Support sees a capture listed 12 ms before its approval. What is the most likely cause?",
   "options": ["The capture ran before the approval", "The clocks of two services are more than 12 ms apart",
               "The database rounds timestamps to whole seconds", "The audit view uses the wrong time zone"],
   "answer": 1,
   "why": "A wall clock stamp from another machine includes that machine's skew. When the skew is larger than the gap between two events, the effect sorts first. Sort by a Lamport or HLC stamp that the message carried."},
  {"q": "Event x has Lamport stamp (7,2), and event y has (9,1). What do you know?",
   "options": ["x happened before y", "x happened before y, or the two are concurrent",
               "x and y are concurrent", "y happened before x, because node 1 is smaller"],
   "answer": 1,
   "why": "If x → y, then L(x) < L(y), but the reverse does not hold. A smaller Lamport stamp fits both \"before\" and \"concurrent\". Only vector clocks can tell the two apart."},
  {"q": "A node's wall clock steps back 200 ms after an NTP correction. What does its hybrid logical clock do?",
   "options": ["l goes back 200 ms with the clock", "The node stops and waits 200 ms",
               "l stays where it was, and c counts up until the clock catches up", "c resets to 0 and l follows the clock"],
   "answer": 2,
   "why": "The value l is the maximum of the old l and the clock, so a clock that goes back loses the max. The counter c then counts up, so the stamps keep growing. The lab test `a wall clock that steps back doesn't pull the stamps back` checks it."},
  {"q": "A team uses UUIDv7 keys from five pods and wants \"the order in which payments arrived\" across pods. What does the sort order give them?",
   "options": ["The exact order of arrival, because UUIDv7 is time-ordered", "The order of the five pod clocks, close to arrival but not exact",
               "No order at all, because UUIDv7 is random", "The order of arrival within each millisecond only"],
   "answer": 1,
   "why": "The top 48 bits are the milliseconds of the pod that made the id. Across pods, the order is only as good as their clocks. RFC 9562 and the Kotlin docs promise increase within one generator only."},
  {"q": "A B-tree index on a UUIDv4 key grows slowly on inserts, and the same table with a sequence key does not. Why?",
   "options": ["UUIDv4 values are larger than the page size", "Each random key lands on a random leaf page, so many pages change and split",
               "PostgreSQL cannot index the uuid type", "A sequence key skips the index"],
   "answer": 1,
   "why": "A random key goes to a random place in the sorted tree, so inserts touch pages all over the index. A key that grows lands at the right end, on the same few pages. Time-first ids such as UUIDv7 keep that property.",
   "from": "store-04"}
 ],
 "terms": [
  {"term": "Happens-before (a → b)", "plain": "a is earlier on the same node, or a sends the message that b receives, or a chain of these leads from a to b."},
  {"term": "Concurrent events", "plain": "Two events where neither happens before the other, so neither one can know about the other."},
  {"term": "Lamport timestamp", "plain": "A counter per node that adds 1 per event and jumps past each received stamp, with the node id as tie-break."},
  {"term": "Vector clock", "plain": "One counter for each node in each stamp, so two stamps show if their events are ordered or concurrent."},
  {"term": "Hybrid logical clock (HLC)", "plain": "A stamp (l, c): l is the largest wall clock reading seen, c counts events with that l."},
  {"term": "UUIDv7", "plain": "A 128-bit id with 48 bits of Unix milliseconds first, from RFC 9562."},
  {"term": "Timestamp oracle", "plain": "One service that hands out each timestamp, so all timestamps follow real time."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to replay the events of a payment in order, sorted by the `created_at` of each service. Explain what can go wrong, and what to stamp instead.",
  "answer": "Each service stamps `created_at` with its own clock, and two clocks can be tens of milliseconds apart. A capture 5 ms after its approval can then sort first. I suggest that each service keeps a hybrid logical clock, sends its stamp with each message, and jumps past the stamp of each message it receives. Then a cause always sorts before its effect, and l still tells roughly when an event happened."
 },
 "deeper": {
  "minutes": 10,
  "body": "Vector clocks keep one counter for each node, which is fine for a few replicas and too large for each client of a big system. Stores in the style of Dynamo keep one entry for each replica that coordinated a write. The lesson \"Concurrent writes: last write wins, version vectors and CRDTs\" builds them.\n\nRFC 9562 gives three ways for one UUIDv7 generator to keep its ids increasing within a millisecond. They are a counter after the time, a counter that starts at a random value, or more bits of time below the millisecond. The PostgreSQL 18 docs say that `uuidv7()` adds a sub-millisecond part to the timestamp.\n\nThe Snowflake README of 2010 calls its ids k-sorted. It promised 1 second and aimed for tens of milliseconds, and it relied on NTP to keep machines close.\n\nHLCs run inside databases. Not measured here. Source: the CockroachDB docs. Its default maximum clock offset is 500 ms. A node shuts down when it is out of step with at least half of the others by 80% of that.\n\nThe HLC paper proves that c stays bounded when the clocks stay within their bound. A node that gets a message with a clock far ahead ignores the message and raises an alarm."
 },
 "sources": [
  {"title": "Time, Clocks, and the Ordering of Events in a Distributed System (Lamport, 1978)", "url": LAMPORT},
  {"title": "Logical Physical Clocks and Consistent Snapshots in Globally Distributed Databases (Kulkarni, Demirbas, Madeppa, Avva, Leone, 2014)", "url": HLC_PAPER},
  {"title": "RFC 9562: Universally Unique IDentifiers (UUIDs)", "url": RFC},
  {"title": "Snowflake (Twitter, 2010 release)", "url": SNOW},
  {"title": "TimeStamp Oracle (TiDB docs)", "url": TSO}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/dist06_stage.py)
from dist06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
