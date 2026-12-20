"""Lesson repl-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl08.py

The running example: payment pay-81723 in three regions (eu, us, ap), the list of blocked cards, and the pending payouts of
shop M-0042. The labs are labs/nosql/src/*/kotlin/sfz/repl/l08 (VectorClock.kt, Crdts.kt) and three demos. The one database
run is Cassandra 5.0.9 on one node (labs/env/cassandra.yml). Each number and each output in the text comes from a run on the
test Mac or from a source that the text names. The runs are listed in brief/retrofit/repl-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, bars, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
CQ = "docker compose -f env/cassandra.yml"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
JEPSEN = "https://aphyr.com/posts/285-jepsen-riak"
LAMPORT = "https://lamport.azurewebsites.net/pubs/time-clocks.pdf"
DRIVER = "https://docs.datastax.com/en/developer/java-driver/4.17/manual/core/query_timestamps/index.html"


def demo(name, file):
    cmd = f"./gradlew :nosql:demo -Pmain=sfz.repl.l08.demo.{name}Kt -q"
    return {"lang": "bash", "title": "from the labs folder", "src": cmd + "\n", "run": cmd,
            "file": f"{lab}/demo/kotlin/sfz/repl/l08/demo/{file}"}


def kt_fun(path, name):
    """One member function of a Kotlin file, with its KDoc, read from disk."""
    lines = read(path).splitlines()
    start = next(i for i, l in enumerate(lines) if l.lstrip().startswith(f"fun {name}("))
    while start > 0 and lines[start - 1].strip().startswith(("/**", "*", "*/")):
        start -= 1
    ind = len(lines[start]) - len(lines[start].lstrip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i].rstrip() == " " * ind + "}")
    body = "\n".join(l[ind:] for l in lines[start:end + 1])
    return {"lang": "kotlin", "title": f"{name} (the answer)", "src": body + "\n"}


# The demo outputs are fixed by the code (no clock, no random seed); they were copied from the runs into the
# generator below so that the generator does not need the scratch folder.
HB_OUT = """eu:1 (authorize pay-81723, 10:00:00.000) vs us:1 (capture pay-81723, 10:00:00.002)
    clock gap +2 ms: happens before: us:1 saw it, so us:1 may replace it
us:1 (capture pay-81723, 10:00:00.002) vs ap:1 (void pay-81723, 10:00:00.001)
    clock gap -1 ms: CONCURRENT: neither saw the other; keep one and the other is lost
eu:1 (authorize pay-81723, 10:00:00.000) vs ap:1 (void pay-81723, 10:00:00.001)
    clock gap +1 ms: CONCURRENT: neither saw the other; keep one and the other is lost
laptop:1 (M-0042 payout account, 09:00:00.000) vs eu:2 (M-0042 payout account, 10:00:00.000)
    clock gap +60 min: CONCURRENT: neither saw the other; keep one and the other is lost"""

VC_OUT = """D1 written by Sx            [(Sx, 1)]
D2 written by Sx            [(Sx, 2)]   D1 vs D2: BEFORE: the second one saw it, drop it
D3 written by Sy (read D2)  [(Sx, 2), (Sy, 1)]
D4 written by Sz (read D2)  [(Sx, 2), (Sz, 1)]
D3 vs D4: CONCURRENT: neither saw the other, keep both
a client reads both, merges the carts, sends context [(Sx, 2), (Sy, 1), (Sz, 1)]
D5 written by Sx            [(Sx, 3), (Sy, 1), (Sz, 1)]
D3 vs D5: BEFORE: the second one saw it, drop it
D4 vs D5: BEFORE: the second one saw it, drop it"""

CRDT_OUT = """eu sees pending payouts = 6
us sees pending payouts = 9
ap sees pending payouts = 4
eu sees blocked cards = [card-9921]
us sees blocked cards = [card-4417, card-5310, card-9921]
ap sees blocked cards = [card-4417]
after the partition heals:
  merge eu + us + ap -> pending payouts = 9
  merge eu + ap + us -> pending payouts = 9
  merge us + eu + ap -> pending payouts = 9
  merge us + ap + eu -> pending payouts = 9
  merge ap + eu + us -> pending payouts = 9
  merge ap + us + eu -> pending payouts = 9
  merge eu + us + ap -> blocked cards = [card-4417, card-5310]
  (the other five orders printed the same set)"""

# ------------------------------------------------------------------ part 1
S0 = """Call two writes concurrent when neither writer knew about the other. The clock does not decide it. What each writer had seen decides it.

Take three events for one card payment, `pay-81723`, kept in three regions: `eu`, `us` and `ap`. A shop first authorizes a payment: the bank sets the money aside. Later it captures the payment, and the money moves. A void cancels a payment before the capture.

1. At 10:00:00.000, eu authorizes the payment.
2. At 10:00:00.002, us captures it. The authorization reached us first.
3. At 10:00:00.001, ap voids it. ap had heard of neither.

By the clock, all three are within 2 ms. By what each writer knew, they differ. The capture builds on the authorization, so to replace the authorization with the capture loses nothing. The void and the capture each hold something that the other does not have.

Leslie Lamport named this relation in his 1978 paper: "happened before". Write A happens before write B when the writer of B knew about A. The same program did A first, or a message carried A to the writer of B, or a chain of such steps. The paper calls two events concurrent when neither happened before the other.

So two laptops that edit a shop record offline, an hour apart, made concurrent writes. Two writes 2 ms apart are ordered when a message got through between them.

The relation tells a store when it can drop a version. If A happens before B, B can replace A. If A and B are concurrent, any rule that keeps only one of them loses a write. Those are the conflicts of the lesson on many leaders.

The demo gives each write the set of writes that its writer had seen, and compares four pairs. The clock gap predicts none of the four results.

Next action: guess the result of each of the four pairs, and then run the demo."""

def fig0(wide):
    return sequence(
        "Sequence with three parties: eu, us and ap. eu authorizes pay-81723 at 10:00:00.000 and sends it to us. us captures "
        "at 10:00:00.002, after it got the authorization. ap voids at 10:00:00.001 and has seen neither write.",
        [("eu", "lilac"), ("us", "lilac"), ("ap", "lilac")],
        [("note", 0, ("authorize, .000", "authorize"), "sky"),
         ("call", 0, 1, ("authorization", "auth")),
         ("note", 1, ("capture, .002", "capture"), "sky", ("saw the authorization", "saw auth")),
         ("note", 2, ("void, .001", "void"), "acc", ("saw nothing", "saw nothing"))], wide=wide)

FIG0 = figure(
    "Only the capture saw an earlier write",
    "Three writes to `pay-81723`, with the times on each clock and the one message between regions.",
    fig0(True), fig0(False),
    "Demo `HappensBeforeDemo` on the test Mac: the capture happens after the authorization, and the void is concurrent with both.")

# ------------------------------------------------------------------ part 2
S1 = """Last write wins (LWW) keeps the value with the highest timestamp on each replica. The copies end up equal, and a concurrent write is lost with no error.

The rule is common. Cassandra settles each column this way, as the box shows. The lesson on many leaders showed it in DynamoDB global tables in MREC mode. For two concurrent writes, "last" means only that one clock read higher.

How much does it lose? In 2013, Kyle Kingsbury tested Riak, a store built on the Dynamo design, for his Jepsen series. Each client read a set under one key, added a number, and wrote the set back. At the end, the test counted the confirmed additions that were still there.

| Riak setting | Confirmed | Lost |
|---|---|---|
| LWW, healthy cluster | 2,000 | 1,434 (71.7%) |
| LWW, network partition | 1,985 | 1,815 (91.4%) |
| LWW, strict quorums | 1,971 | 1,807 (91.7%) |
| siblings, merged as a set | 1,948 | 0 |

The clocks were fine in the first run. Concurrent read, change and write cycles on one key were enough. R + W > N did not help.

A skewed clock makes it worse. Then LWW can drop a write that is not concurrent at all. The Java driver for Cassandra, version 4.17, makes the timestamp on the client by default, so a server with a fast clock wins each clash.

The box plays two servers with `USING TIMESTAMP`. Server 2 runs 5 seconds fast and captures `pay-81723` at real time 10:00:00. Server 1 voids it 2 seconds later. On the test Mac, Cassandra 5.0.9 kept `CAPTURED` with the timestamp of server 2. Both statements returned no error. A third write with no timestamp got the current time and won.

LWW is safe for a key that you write one time and never change, such as a new record under a fresh random id.

Next action: guess the status after both updates, and then run the box."""

FIG1 = figure(
    "Riak with LWW lost 72% of confirmed writes",
    "Share of confirmed additions to one set that were missing at the end of the Jepsen test.",
    bars([("LWW, healthy", 71.7, "71.7%", "peach"), ("LWW, partition", 91.4, "91.4%", "peach"),
          ("LWW, strict quorums", 91.7, "91.7%", "peach"), ("siblings as a set", 0, "0%", "mint")], 100,
         "Bar chart of lost confirmed writes in the Jepsen Riak test: last write wins with a healthy cluster 71.7%, "
         "with a partition 91.4%, with strict quorums 91.7%; siblings merged as a set 0%.", 0),
    bars([("LWW, healthy", 71.7, "71.7%", "peach"), ("LWW, partition", 91.4, "91.4%", "peach"),
          ("LWW, quorums", 91.7, "91.7%", "peach"), ("siblings, set", 0, "0%", "mint")], 100,
         "Bar chart of lost confirmed writes in the Jepsen Riak test: last write wins with a healthy cluster 71.7%, "
         "with a partition 91.4%, with strict quorums 91.7%; siblings merged as a set 0%.", 0, wide=False),
    "Source: Kingsbury, Jepsen: Riak (2013), read now. Not run on the test Mac.")

TRY1 = {"lang": "bash", "title": "from the labs folder", "src": "\n".join([
    f"{CQ} up -d --wait",
    f"{CQ} exec cassandra cqlsh -f /sfz/nosql-02-payments.cql",
    f'{CQ} exec cassandra cqlsh -e "CREATE TABLE IF NOT EXISTS payments.payment_status (payment_id text PRIMARY KEY, status text);"',
    "",
    "# server 2, clock 5 s fast, captures at real time 10:00:00 and stamps 10:00:05",
    f"{CQ} exec cassandra cqlsh -e \"UPDATE payments.payment_status USING TIMESTAMP 1794045605000000 SET status = 'CAPTURED' WHERE payment_id = 'pay-81723';\"",
    "# server 1, correct clock, voids at real time 10:00:02",
    f"{CQ} exec cassandra cqlsh -e \"UPDATE payments.payment_status USING TIMESTAMP 1794045602000000 SET status = 'VOIDED' WHERE payment_id = 'pay-81723';\"",
    f"{CQ} exec cassandra cqlsh -e \"SELECT payment_id, status, WRITETIME(status) FROM payments.payment_status WHERE payment_id = 'pay-81723';\"",
    "",
    "# a write with no timestamp",
    f"{CQ} exec cassandra cqlsh -e \"UPDATE payments.payment_status SET status = 'REFUNDED' WHERE payment_id = 'pay-81723';\"",
    f"{CQ} exec cassandra cqlsh -e \"SELECT payment_id, status, WRITETIME(status) FROM payments.payment_status WHERE payment_id = 'pay-81723';\"",
    f"{CQ} down -v"]) + "\n"}

# ------------------------------------------------------------------ part 3 (the video "version-vectors" sits here)
S2 = """Give each version one counter per replica, and compare the counters one by one. That is a version vector, and it tells "replaces" from "clashes".

Each replica numbers the writes that it takes, 1, 2, 3. A writer that saw the 7th write of eu also saw the six before it. So a version needs only the highest number that it saw from each replica: `[(eu, 7), (us, 3)]`. The Dynamo paper calls this a vector clock, and the lab file keeps that name.

The rules are short:

1. A node that takes a write starts from the vector of the version that the client read, and adds 1 to its own entry.
2. Compare two vectors entry by entry; a missing node is 0.
3. Each entry of A at most that of B: B saw A, and A can go.
4. Each vector bigger somewhere: the versions are concurrent.

The paper walks through a shopping cart. Sx writes D1 and D2, so D2 is `[(Sx, 2)]`. A write of D2 through Sy gives D3, `[(Sx, 2), (Sy, 1)]`. Another client reads D2 and writes through Sz: D4, `[(Sx, 2), (Sz, 1)]`. Neither D3 nor D4 is an ancestor of the other. Dynamo keeps both as siblings, and returns both on the next read.

The client merges the carts and writes D5 through Sx. It sends the context, the merged vector of what it read. So D5 gets `[(Sx, 3), (Sy, 1), (Sz, 1)]`, which is at least as big as both siblings, and replaces them.

Vectors find a clash, but your code must settle it. The paper warns about the easy merge: "deleted items can resurface". A union of two lists of blocked cards brings back a card that one region removed.

Vectors also grow with each node that takes writes. The paper cuts a vector at a threshold, "say 10" pairs, and says that the loss of accuracy "has not surfaced in production".

Next action: write the vectors of D3, D4 and D5 on paper, and then run the demo."""

def fig2(wide):
    W = 700 if wide else 340
    s = Svg(W, 240 if wide else 346,
            "Version history of Dynamo's cart example. D1 [(Sx,1)] leads to D2 [(Sx,2)]. D2 leads to two siblings: D3 "
            "[(Sx,2),(Sy,1)] and D4 [(Sx,2),(Sz,1)], which are concurrent. Both lead to D5 [(Sx,3),(Sy,1),(Sz,1)], which "
            "replaces them.")
    if wide:
        cw, ch = 132, 50
        pos = {"D1": (10, 95), "D2": (162, 95), "D3": (330, 25), "D4": (330, 165), "D5": (520, 95)}
        sub = {"D1": "(Sx,1)", "D2": "(Sx,2)", "D3": "(Sx,2) (Sy,1)", "D4": "(Sx,2) (Sz,1)", "D5": "(Sx,3) (Sy,1) (Sz,1)"}
        cws = {"D5": 174, "D3": 150, "D4": 150}
    else:
        cw, ch = 150, 48
        pos = {"D1": (95, 8), "D2": (95, 76), "D3": (8, 152), "D4": (182, 152), "D5": (85, 266)}
        sub = {"D1": "(Sx,1)", "D2": "(Sx,2)", "D3": "(Sx,2) (Sy,1)", "D4": "(Sx,2) (Sz,1)", "D5": "(Sx,3) (Sy,1) (Sz,1)"}
        cws = {"D5": 174, "D3": 150, "D4": 150}
    hue = {"D1": "stone", "D2": "stone", "D3": "lilac", "D4": "lilac", "D5": "acc"}
    box = {k: (x, y, cws.get(k, cw), ch) for k, (x, y) in pos.items()}
    def mid(k, side):
        x, y, w, h = box[k]
        return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "b": (x + w / 2, y + h), "t": (x + w / 2, y)}[side]
    edges = [("D1", "D2"), ("D2", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D5")]
    for a, b in edges:
        (x1, y1), (x2, y2) = (mid(a, "r"), mid(b, "l")) if wide else (mid(a, "b"), mid(b, "t"))
        s.line(x1, y1, x2, y2, "ln", head=True)
    for k, (x, y, w, h) in box.items():
        s.card(x, y, w, h, k, hue[k], sub=sub[k])
    if wide:
        s.text(405, 128, "concurrent: siblings", "cap mute")
    else:
        s.text(170, 334, "D3 and D4: concurrent siblings", "cap mute")
    return s.svg()

FIG2 = figure(
    "D3 and D4 clash, and D5 replaces both",
    "The versions of one cart in the Dynamo paper, each with its vector. An arrow points from a version to a version that saw it.",
    fig2(True), fig2(False),
    "Demo `VectorClockDemo` on the test Mac printed the same five vectors as section 4.4 of the Dynamo paper.")

# ------------------------------------------------------------------ part 4
S3 = """Use a data type whose merge gives the same result in any order, with no write lost. That is a CRDT, a conflict-free replicated data type.

Take the pending payouts of shop M-0042, counted in three regions while the links are down. First try: each region keeps one total, and a merge adds the totals. That counts twice. After eu merges the total of us, the next sync adds the payouts of us again.

The G-Counter, a grow-only counter, fixes it. Each region owns one slot and adds only to its own slot. The value is the sum of the slots. A merge takes the bigger number in each slot. A slot only grows, so the bigger number is the newer one. To count down too, keep two G-Counters, one for additions and one for subtractions: a PN-Counter.

The maximum works because the merge has three properties. The order does not matter, the grouping does not matter, and a merge done twice changes nothing. With all three, replicas can swap copies by any path, as often as they like, and end up equal.

Sets need more, because a union brings removed items back. The OR-Set (observed-remove set) tags each add, for example `us:1`. A remove records the tags of that element that it saw, and only those. An element is in the set while it has a tag that nobody removed.

The demo cuts three regions apart. On the test Mac, all six merge orders gave 9 pending payouts: 5 + 3 - 2 + 4 - 1. All six gave the blocked cards `[card-4417, card-5310]`. The add of `card-4417` by us has the tag `us:1`, which the remove of eu never saw, so the card stays blocked.

CRDTs have limits for money. The extra data grows: a slot for each replica, a tag for each add. And they fit only operations whose order does not matter. "A balance never goes below zero" is not one: two regions can each approve 600 from a balance of 1,000. That rule needs replicas that agree before they write.

Next action: guess the merged count and set, and then run the demo."""

def counter_panel(add):
    def draw(s, x, y):
        rows = [("eu", "5", "0", "0"), ("us", "5", "3", "0"), ("ap", "0", "0", "4")]
        for i, h in enumerate(("eu slot", "us slot", "ap slot")):
            s.text(x + 120 + i * 70, y + 10, h, "cap mute")
        for j, (name, a, b, c) in enumerate(rows):
            yy = y + 20 + j * 34
            s.text(x + 30, yy + 18, name, "lbl")
            for i, v in enumerate((a, b, c)):
                s.card(x + 92 + i * 70, yy, 56, 28, v, "stone")
        yy = y + 20 + 3 * 34 + 8
        if add:
            s.text(x + 30, yy + 18, "sum", "lbl")
            s.card(x + 92, yy, 196, 28, "5 + 8 + 4 = 17", "peach")
            s.text(x + 190, yy + 50, "eu counted twice", "cap mute")
        else:
            s.text(x + 30, yy + 18, "max", "lbl")
            for i, v in enumerate(("5", "3", "4")):
                s.card(x + 92 + i * 70, yy, 56, 28, v, "acc" if i == 1 else "mint")
            s.text(x + 190, yy + 50, "5 + 3 + 4 = 12", "cap mute")
    return draw

L3 = ("Two ways to merge the same three copies of a counter with one slot for each region. eu has 5 in its slot. us "
      "already merged eu, so it has 5 and 3. ap has 4. Adding the totals gives 5 + 8 + 4 = 17 and counts the 5 of eu twice. "
      "Taking the maximum of each slot gives 5, 3 and 4, a total of 12.")
FIG3 = figure(
    "The maximum per slot counts each payout once",
    "Three copies of a G-Counter of pending payouts. The us copy already holds the 5 of eu from an earlier sync.",
    compare(L3, 210, ("Add the totals", counter_panel(True)), ("Maximum per slot", counter_panel(False))),
    compare(L3, 210, ("Add the totals", counter_panel(True)), ("Maximum per slot", counter_panel(False)), wide=False),
    "Example numbers for the figure. The lab test of the G-Counter checks that a merge done twice changes nothing.")

SOL = f"{lab}/solution/kotlin/sfz/repl/l08/VectorClock.kt"

L = {
 "id": "repl-08",
 "format": 2,
 "title": "Concurrent writes: last write wins, version vectors and CRDTs",
 "minutes": 60,
 "goal": "By the end, you can tell two concurrent writes from two ordered ones with version vectors. You can say what last write wins loses, and merge counters and sets with CRDTs.",
 "before": [
  {"id": "repl-05", "idea": "With many leaders, two regions can change one row at the same time, and last write wins drops one change."},
  {"id": "repl-07", "idea": "R + W > N makes a read meet a write, but two concurrent writes still keep only the higher timestamp."}
 ],
 "warmup": {
  "q": "Server 2 has a clock 5 seconds fast and captures a payment. Two seconds later, server 1 voids it. Cassandra keeps the highest timestamp. What status does a read return?",
  "options": ["`VOIDED`, because the void came later", "An error, because the two writes clash",
              "`CAPTURED`, because its timestamp is higher", "Both values, side by side"],
  "answer": 2,
  "why": "On the test Mac, Cassandra 5.0.9 returned `CAPTURED` with the timestamp of server 2. The void returned no error, and it was gone."
 },
 "sections": [
  {"h": "Concurrent: neither knew the other", "body": S0, "figure": FIG0,
   "refs": [{"title": "Lamport: Time, Clocks, and the Ordering of Events in a Distributed System (1978)", "url": LAMPORT, "kind": "read"}],
   "try": {"title": "Order four pairs without a clock", "minutes": 3,
    "steps": ["Read `HappensBeforeDemo.kt`. It has five writes, each with its clock time and the set of writes that its writer saw.",
              "For each of the four pairs, guess: happens before, or concurrent. Then run the demo. It needs no Docker.",
              "Add `\"laptop:1\"` to the `seen` set of the eu office write, and run it again."],
    "code": demo("HappensBeforeDemo", "HappensBeforeDemo.kt"),
    "expect": "```text\n" + HB_OUT + "\n```\n\nThe pair 2 ms apart is ordered, and the pair an hour apart is concurrent. With `laptop:1` in the `seen` set, the last pair becomes `happens before`, with the same hour on the clock."}},
  {"h": "Last write wins drops confirmed writes", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kingsbury: Jepsen: Riak (2013)", "url": JEPSEN, "kind": "read"},
            {"title": "DataStax Java driver 4.17: Query timestamps", "url": DRIVER, "kind": "docs"}],
   "try": {"title": "Lose a void to a fast clock", "minutes": 4,
    "steps": ["From the `labs` folder, start Cassandra on one node. Its compose file says that it is healthy after about one minute.",
              "Load the keyspace, make the table, and run the two updates with `USING TIMESTAMP`. Guess the status first.",
              "Run the update with no timestamp and read again, then stop Cassandra with `down -v`."],
    "code": TRY1,
    "expect": "```text\n payment_id | status   | writetime(status)\n------------+----------+-------------------\n  pay-81723 | CAPTURED |  1794045605000000\n\n payment_id | status   | writetime(status)\n------------+----------+-------------------\n  pay-81723 | REFUNDED |  1797779256145871\n```\n\nThe void lost to the skewed timestamp, with no error. The last write got the current time in microseconds, so your number is different."}},
  {"h": "Version vectors notice the clash", "body": S2, "figure": FIG2,
   "refs": [{"title": "DeCandia et al.: Dynamo (SOSP 2007), section 4.4", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Replay D1 to D5 of Dynamo", "minutes": 3,
    "steps": ["Write the vectors of D3, D4 and D5 on paper.",
              "Run the demo from the `labs` folder and compare.",
              "Compare `[(Sx, 2), (Sy, 1)]` with `[(Sx, 3)]` in your head, and check it against the drill."],
    "code": demo("VectorClockDemo", "VectorClockDemo.kt"),
    "expect": "```text\n" + VC_OUT + "\n```\n\nThe answer to the last step: concurrent. Sx is bigger in the second vector, and Sy is bigger in the first."}},
  {"h": "CRDTs merge in any order", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kingsbury: Jepsen: Riak (2013), the CRDT run", "url": JEPSEN, "kind": "read"}],
   "try": {"title": "Merge three regions in each order", "minutes": 4,
    "steps": ["Read `CrdtDemo.kt`. Three regions edit a PN-Counter of pending payouts and an OR-Set of blocked cards while cut off.",
              "Guess the merged count and the merged set. Then run the demo. It needs no Docker."],
    "code": demo("CrdtDemo", "CrdtDemo.kt"),
    "expect": "Output trimmed:\n\n```text\n" + CRDT_OUT + "\n```\n\n`card-9921` is gone, because the remove of ap saw its only tag. `card-4417` stays, because the add of us has a tag that eu never saw."}}
 ],
 "analogy": "Picture the two tills of the lesson on clocks, each with its own copy of the list of blocked cards. Each till numbers its own changes. Each copy of the list carries one bookmark for each till: how far into its changes the copy has read. A list that is at least as far along on each bookmark saw the other list, and can replace it. Two lists that are each ahead on one bookmark clash. The picture breaks for a merge: a cashier who joins two lists cannot tell a removed card from one that was never added.",
 "in_your_world": "You meet LWW in Cassandra columns and in DynamoDB global tables, and siblings in Riak. Look for read, change and write cycles on one key in your services: each one can lose a write under LWW. Keep counters and flags in CRDTs or in one-writer rows. Give a balance rule to a store that agrees before it writes.",
 "mistake": "The usual mistake is to trust LWW because the clocks run NTP. In the Jepsen test, LWW lost 71.7% of confirmed writes on a healthy cluster. Concurrent writes were enough, with no clock fault at all.",
 "worked": {
  "title": "Compare three pairs of version vectors",
  "steps": [
   {"say": "Write each pair with a 0 for each missing node.", "lang": "text",
    "code": "A [eu 3, us 0]   B [eu 2, us 1]\nC [eu 2, us 0]   D [eu 3, us 0]\nE [eu 4, us 1]   F [eu 2, us 1]"},
   {"say": "Compare entry by entry, and note where each one is bigger.", "lang": "text",
    "code": "A vs B   eu: A bigger   us: B bigger\nC vs D   eu: D bigger   us: equal\nE vs F   eu: E bigger   us: equal"},
   {"say": "Bigger on both sides means concurrent. Bigger on one side only means that side saw the other.", "lang": "text",
    "code": "A vs B   CONCURRENT: keep both as siblings\nC vs D   C BEFORE D: D replaces C\nE vs F   F BEFORE E: E replaces F"}
  ]
 },
 "lab": {
  "title": "Build version vectors, an LWW register and CRDTs",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l08/VectorClock.kt", f"{lab}/main/kotlin/sfz/repl/l08/Crdts.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.repl.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker. On the test Mac, all 10 tests failed.",
   "In `VectorClock.kt`, write `compare`, `merge` and `DynamoKey.put`. The 4 tests of `VectorClockTest` pass.",
   "In `Crdts.kt`, write `LwwRegister.merge`: the higher timestamp wins, and on a tie the higher node name.",
   "Write `GCounter.merge`, then `remove`, `elements` and `merge` of the OR-Set.",
   "Run the tests: all 10 pass. The last test merges random edits on three replicas in all six orders."
  ],
  "hints": [
   "In `compare`, loop over `counters.keys + other.counters.keys` and set two flags: smaller and bigger.",
   "`put` is three lines: make the version with `context.increment(node)`, prune, and return it.",
   "OR-Set `remove` adds `adds[element].orEmpty()` to `removed`; `merge` unions the tags and the removed tags."
  ],
  "done_when": "All 10 tests in `VectorClockTest` and `CrdtTest` pass."
 },
 "drill": {
  "title": "Write the vector compare",
  "minutes": 5,
  "prompt": "Close the lab. Write `compare(other)` from memory: it returns `BEFORE`, `AFTER`, `EQUAL` or `CONCURRENT`. Then compare it with the answer, and use it on `[(Sx, 2), (Sy, 1)]` and `[(Sx, 3)]`.",
  "answer": kt_fun(SOL, "compare")
 },
 "recap": [
  "Two writes are concurrent when neither writer knew about the other; the clock does not decide it.",
  "Last write wins keeps one of two concurrent writes, and Jepsen counted 71.7% lost on a healthy Riak cluster.",
  "A version vector keeps one counter per replica, and tells a version that replaces from one that clashes.",
  "A CRDT merges in any order with no lost write, but it cannot keep a rule such as a balance above zero."
 ],
 "quiz": [
  {"q": "eu authorizes `pay-81723` at .000. us gets the authorization and captures the payment at .002. ap voids it at .001 and has heard of neither. Which pairs are concurrent?",
   "options": ["None, because all three are within 2 ms", "Only the authorization and the capture",
               "The void with each of the other two", "All three pairs"],
   "answer": 2,
   "why": "The writer of the capture saw the authorization, so the authorization happens before the capture. The writer of the void saw neither, so the void is concurrent with both."},
  {"q": "Which vector pair is concurrent?",
   "options": ["`[(eu, 2)]` and `[(eu, 3)]`", "`[(eu, 3), (us, 1)]` and `[(eu, 3), (us, 1)]`",
               "`[(eu, 2), (us, 1)]` and `[(eu, 3)]`", "`[(eu, 2)]` and `[(eu, 2), (us, 1)]`"],
   "answer": 2,
   "why": "In the third pair, the first vector is bigger on us and the second is bigger on eu. In each other pair, one vector is at most the other in each entry."},
  {"q": "Three regions keep a G-Counter. A merge adds the slots instead of taking the maximum. What goes wrong?",
   "options": ["Nothing, if the network is reliable", "A copy that arrives two times is counted two times",
               "The counter can go below zero", "The merge needs a clock"],
   "answer": 1,
   "why": "Taking the maximum is idempotent: a merge done twice changes nothing. Adding is not, so each repeated sync adds the same payouts again."},
  {"q": "A team stores each balance in a PN-Counter CRDT, and two regions each approve 600 from a balance of 1,000 while cut off. What is the merged balance?",
   "options": ["400, because the second approval fails", "1,000, because the clash cancels both",
               "-200, because both decrements merge", "Two siblings for the program"],
   "answer": 2,
   "why": "A PN-Counter keeps each decrement, so both merge: 1,000 - 600 - 600 = -200. A rule such as \"never below zero\" needs replicas that agree before they write."},
  {"q": "Two clients write one balance at almost the same time at `QUORUM` on three Cassandra replicas. Both get OK. What does R + W > N promise here?",
   "options": ["That Cassandra keeps both versions", "That the second write fails",
               "Only that a later read meets the write with the highest timestamp", "That the two amounts are added"],
   "answer": 2,
   "why": "Overlap makes the read meet the confirmed writes, and last write wins then keeps the higher timestamp. The other write is gone with no error.",
   "from": "repl-07"}
 ],
 "terms": [
  {"term": "Happens before", "plain": "Write A happens before write B when the writer of B knew about A."},
  {"term": "Concurrent writes", "plain": "Two writes where neither writer knew about the other."},
  {"term": "Last write wins (LWW)", "plain": "Keep the value with the highest timestamp and drop the other."},
  {"term": "Version vector", "plain": "One counter for each replica: how many writes of that replica a version saw."},
  {"term": "Sibling", "plain": "One of two or more concurrent versions that a store keeps side by side."},
  {"term": "CRDT", "plain": "A data type whose merge gives one result in any order, with no write lost."},
  {"term": "OR-Set", "plain": "A set that tags each add; a remove deletes only the tags that it saw."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our clocks run NTP, so last write wins is safe for the list of blocked cards.\" Explain what can go wrong, and what to use.",
  "answer": "Two regions that change the list while cut off make concurrent writes, and LWW keeps one list and drops the other, with no error and no clock fault. A clock that runs fast makes it worse. Version vectors can detect the clash, but a union of the siblings brings removed cards back. An OR-Set keeps each add and each remove that was seen, so the merge is the same in any order."
 },
 "deeper": {
  "minutes": 15,
  "body": "Read the Jepsen post on Riak: it shows each run, and why strict quorums did not help.\n\nThen read section 4.4 of the Dynamo paper on vector clocks, and the truncation rule. The lesson on local-first software and sync engines shows a CRDT for text."
 },
 "sources": [
  {"title": "Kingsbury: Jepsen: Riak (2013)", "url": JEPSEN},
  {"title": "DeCandia et al.: Dynamo: Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO},
  {"title": "Lamport: Time, Clocks, and the Ordering of Events in a Distributed System (1978)", "url": LAMPORT},
  {"title": "DataStax Java driver 4.17: Query timestamps", "url": DRIVER}
 ]
}
# the stage: the lesson in four steps, at the top of the page (brief/gen/repl08_stage.py)
from repl08_stage import STAGE
L["stage"] = STAGE

out_path = ROOT / "content/lessons/repl-08.json"
out_path.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out_path)
