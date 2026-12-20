"""Lesson cons-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons01.py

The running example: one card balance, acct-1001, kept on three copies. Checkout writes 70 (70.00), the ledger reads.
The histories are the histories of the lab demos (labs/sim/src/demo/kotlin/sfz/cons/l01/demo/). Each number and each
output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs and
the sources are listed in brief/retrofit/cons-01.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew :sim:demo -Pmain={main} -q" + (f" -Pargs={args}" if args else "")


def kt(path, main=None, args=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


def fun(path, name):
    """One top-level Kotlin function of a lab file, read from disk."""
    m = re.search(rf"fun {name}\b.*?\n}}\n", read(path), re.S)
    return m.group(0)


MODELS_DEMO = f"{lab}/demo/kotlin/sfz/cons/l01/demo/ModelsDemo.kt"
SNAPSHOT_DEMO = f"{lab}/demo/kotlin/sfz/cons/l01/demo/SnapshotDemo.kt"
CAP_DEMO = f"{lab}/demo/kotlin/sfz/cons/l01/demo/CapDemo.kt"
MODELS_SOLUTION = f"{lab}/solution/kotlin/sfz/cons/l01/Models.kt"
JEPSEN = "https://jepsen.io/consistency/models"
MONGO_RC = "https://www.mongodb.com/docs/manual/reference/read-concern/"
GL = "https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf"
ABADI = "https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf"
KLEPPMANN = "https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html"
BREWER12 = "https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/"
TERRY = "https://www.cs.cornell.edu/courses/cs734/2000FA/cached%20papers/SessionGuaranteesPDIS_1.html"
DDB = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html"
CASS = "https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html"

# ------------------------------------------------------------------ part 1
S0 = """A read from a copy that lags returns the old balance, and no copy is broken. A consistency model is the written promise that says if that read is allowed.

The example of this lesson is one card balance, `acct-1001`. It holds 100.00. You pay 30.00, and checkout writes the new balance: 70. The store keeps three copies of the balance on three machines, as in the lesson "One leader, many followers: sync, async and failover". The leader takes each write first and sends it to the followers.

The follower `f2` is on a busy machine, so the change reaches it late. The ledger, another service, reads the balance from `f2` after checkout heard "ok". It gets 100. Each copy is healthy. The copies are at different places in the same list of changes.

Can `f2` know that it is behind? Not for sure. A copy cannot tell "no new write" from "the news did not arrive yet". The lesson "Partial failure: networks that lose, delay and duplicate" showed why.

To check a promise, look only at what the clients saw. That record is a history. Each operation is a bar on a timeline, from the moment the request leaves the client to the moment the answer comes back. The store did the work at one instant inside the bar, and nobody outside knows that instant.

A history gives two orders:

1. Real-time order: a bar that ends before another bar starts comes first.
2. Program order: the operations of one client come in the order that the client ran them.

Each model asks one question. Can all the operations go in one line that one copy can produce, with each read returning the latest write before it? Only the rule for the line changes. The lab checker searches for that line.

On the test Mac, the checker said `linearizable no` for the stale read, and `sequential yes`, with the order "ledger reads, then checkout writes".

Next action: run the box, and before you read the output, guess the first answer for each history."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: checkout writes balance 70 to the leader, from 0 to 10 ms, and gets ok. Then the ledger "
        "reads from follower f2, from 20 to 30 ms, and gets 100, the old value. Only after that does the change reach f2.",
        [("Checkout", "sky"), ("Leader", "lilac"), (("Follower f2", "f2"), "lilac"), ("Ledger", "sky")],
        [("call", 0, 1, ("write 70, 0 to 10 ms", "write 70")), ("reply", 1, 0, "ok"),
         ("call", 3, 2, ("read, 20 to 30 ms", "read")), ("reply*", 2, 3, ("100, the old value", "100, old")),
         ("call", 1, 2, ("the change arrives", "change"))], wide=wide)

FIG0 = figure(
    "Read starts after the write ends, gets 100",
    "The messages of one write and one read, from the top to the bottom. The times are the bars of the history.",
    fig0(True), fig0(False),
    "The history `stale` of `ModelsDemo`. On the test Mac the checker said `linearizable no` and `sequential yes`.")

TRY0 = kt(MODELS_DEMO, "sfz.cons.l01.demo.ModelsDemoKt")

# ------------------------------------------------------------------ part 2 (the video "consistency-models" sits here)
S1 = """Six models make a ladder, from strict to loose. Each step down drops one demand, so a history that passes a step passes each step below it.

| Model | What it keeps | A history of the demo that breaks it |
|---|---|---|
| Linearizable | One order, and it agrees with real time | `stale`: the read starts after the write ends and misses it |
| Sequential | One order for all clients, with the order of each client | `opposite orders`: two readers see two writes in opposite orders |
| Causal | For each client, no effect before its cause | `answer before question`: the auditor sees the answer, not the question |
| Read your writes | Your reads see your own earlier writes | `own write missing`: checkout reads the old balance after its write |
| Monotonic reads | A value that you saw does not go back | A lab test: a read of 70, then the old value |
| Eventual | When writes stop, the copies agree | No finite history breaks it |

Linearizable means that the store acts as one copy. Each operation takes effect at one instant inside its bar. The lesson "Linearizability: one copy, one timeline" is about this step alone.

Sequential consistency drops real time. Leslie Lamport defined it in 1979, the Jepsen page on it says. A read can be stale, but no two clients see two writes in opposite orders.

Causal consistency drops the one order. Two writes are concurrent when neither can know about the other, and each client can see them in its own order. Cause has an exact meaning here. An operation comes before each later operation of its client. A write comes before each read that returned its value, and these links chain.

The session guarantees are promises to one client about its own requests. Terry and his colleagues named four in 1994: read your writes, monotonic reads, writes follow reads and monotonic writes.

Eventual consistency says nothing about one read, so no history that ends can break it.

The price of the top steps is paid in a partition. On the Jepsen map, no model at sequential or above can be totally available. Causal and read your writes are sticky available: a client that stays on one server keeps working. Monotonic reads is totally available.

Next action: write a history that is causal and not sequential in `mine()`, and run it."""

TRY1 = {"lang": "bash", "title": "in the labs folder", "src": demo("sfz.cons.l01.demo.ModelsDemoKt", "mine") + "\n",
        "run": demo("sfz.cons.l01.demo.ModelsDemoKt", "mine"), "file": MODELS_DEMO}

# ------------------------------------------------------------------ part 3
S2 = """Serializable is a promise about transactions, and linearizable is a promise about recency. A serializable database can return old data.

Serializable means that the result is as if the transactions ran one at a time, in some order. The lesson "What a transaction promises: ACID and isolation levels" defined it. The order does not have to match the clock. So a database can answer a read-only transaction from an old snapshot, and still be serializable.

Linearizable is about one operation on one value, such as one balance, and real time decides its order. It says nothing about a rule over two rows. Each read and each write can be linearizable, and two transfers can still break "the two accounts hold at least 0 together". That is write skew, from the lesson "Write skew and phantoms: when there is no row to lock".

The two together are strict serializable: one order of the transactions, and the order agrees with real time.

`SnapshotDemo` shows the gap. The leader runs each write transaction alone, so the writes are serializable. Read-only transactions run on a follower that applies each commit 50 ms late:

- `T2`, checkout, writes the balance 70 and the payment `pay-7` from 20 to 30 ms.
- `T3`, a ledger report, runs on the follower from 60 to 70 ms.
- On the test Mac, `T3` read `balance=100, pay-7=-`: the two changes are missing together.

The picture is consistent, so the order T1, T3, T2, T4 explains it, and the checker said `serializable: yes`. It said `strict serializable: no`, because `T2` ended before `T3` started. On the leader, the same transactions were strict serializable.

With the follower 5 ms behind, `T3` saw the payment. A smaller lag makes the window short, and the promise stays the same.

So ask two questions about each rule of your data. Does it cover two rows or more? Then you need serializable transactions. Does a reader learn about a write by another path, and then expect to see it? Then you need linearizable, or strict serializable for many rows.

Next action: run the box with the lag of 50 ms, then with 5 ms."""

def snap_panel(follower):
    rows = [("T1 setup", 0, 5), ("T2 checkout", 20, 30), ("T3 ledger", 60, 70), ("T4 ledger", 100, 110)]
    def draw(s, x, y):
        x0, k = x + 96, 2.0
        s.line(x0, y + 2, x0, y + 108, "axis")
        for i, (name, a, b) in enumerate(rows):
            yy = y + 4 + i * 26
            s.text(x + 4, yy + 15, name, "cap", "start")
            s.rect(x0 + a * k, yy + 4, max(8, (b - a) * k), 16, "bar " + ("lilac" if name.startswith("T2") else "sky"), rx=3)
        s.text(x0 + 110, y + 124, "0 to 110 ms", "cap sm mute")
        if follower:
            s.card(x + 20, y + 136, 280, 30, "T3 reads 100, no pay-7", "acc")
        else:
            s.card(x + 20, y + 136, 280, 30, "T3 reads 70 and pay-7", "mint")
    return draw

L2 = ("Two versions of the same four transactions on one time axis from 0 to 110 ms. T2, checkout, writes from 20 to 30 ms. "
      "T3, a ledger report, runs from 60 to 70 ms. On a follower 50 ms behind, T3 reads 100 and no payment. On the leader, "
      "T3 reads 70 and the payment.")
V2 = [("Reads on a follower, 50 ms behind", snap_panel(True)), ("Reads on the leader", snap_panel(False))]
FIG2 = figure(
    "T3 starts after T2, misses it on the follower",
    "The bars of the four transactions of `SnapshotDemo`, on one time axis. A lilac bar writes; a sky bar reads.",
    compare(L2, 170, *V2), compare(L2, 170, *V2, wide=False),
    "Run on the test Mac. Both versions are serializable. Only the version on the leader is strict serializable.")

TRY2 = {"lang": "bash", "title": "in the labs folder",
        "src": demo("sfz.cons.l01.demo.SnapshotDemoKt") + "\n" + demo("sfz.cons.l01.demo.SnapshotDemoKt", "5") + "\n",
        "run": demo("sfz.cons.l01.demo.SnapshotDemoKt"), "file": SNAPSHOT_DEMO}

# ------------------------------------------------------------------ part 4
S3 = """While the network is cut, each copy must choose: answer from what it holds, or refuse. That choice is what the CAP theorem proves, and nothing more.

A partition is a break that splits the machines into groups that cannot send messages to each other, while each group keeps running.

Eric Brewer gave the idea in a talk in 2000. Seth Gilbert and Nancy Lynch proved it in 2002, with exact words. Their later paper "Perspectives on the CAP Theorem" states it this way. In a network with lost messages, no service can be an atomic register and answer each request. Atomic is another name for linearizable.

The proof is short. Cut `eu` off from `us`. Checkout writes 40 at `eu`. A read comes to `us`, which heard nothing. If `us` answers, it gives the old value, and the history is not linearizable. If it stays linearizable, it must refuse or wait.

`CapDemo` runs the same requests two times on three copies, `eu`, `us` and `apac`. From 1,000 to 3,000 ms, `eu` is cut off. On the test Mac:

1. Available mode: `eu` accepted the 40, and `us` still said 70. After the cut healed, each copy kept `apac`'s 55, the write with the latest time. The 40 was lost with no error.
2. Consistent mode: each request first reaches 2 of the 3 copies. `eu` refused the 40 after 500 ms, and `us` and `apac` went on. The checker said `linearizable yes`.

What CAP does not say:

- You cannot drop partition tolerance. Networks lose messages anyway.
- It covers one model, one fault and one extreme kind of availability: each copy that runs must answer.
- It says nothing about the hours with no partition. The next part does.

Martin Kleppmann points out that one leader with followers that lag is neither. Reads from followers are stale, and a client cut off from the leader cannot write. So the labels CP and AP hide more than they tell.

Brewer came back to it in 2012. A system can notice a partition, limit some operations, and repair later. His example is a cash machine that keeps paying out during a cut, up to a limit such as 200 dollars.

Next action: run `CapDemo`, and find the write that is lost in available mode."""

def cap_panel(consistent):
    def draw(s, x, y):
        s.card(x + 6, y + 6, 82, 34, "eu", "lilac")
        s.card(x + 138, y + 6, 82, 34, "us", "lilac")
        s.card(x + 232, y + 6, 82, 34, "apac", "lilac")
        s.line(x + 113, y + 0, x + 113, y + 92, "ln-r")
        s.text(x + 113, y + 106, "cut", "cap sm mute")
        s.text(x + 47, y + 62, "write 40", "cap")
        s.text(x + 179, y + 62, "reads 70", "cap")
        s.text(x + 273, y + 62, "write 55", "cap")
        if consistent:
            s.card(x + 6, y + 118, 308, 30, "eu refuses after 500 ms", "acc")
        else:
            s.card(x + 6, y + 118, 308, 30, "eu says ok, then 40 is lost", "stone")
    return draw

L3 = ("Two versions of the same requests on three copies, eu, us and apac, with eu cut off from the other two. Checkout writes "
      "40 at eu, the ledger reads 70 at us, fraud writes 55 at apac. In available mode, eu says ok and the 40 is lost later. "
      "In consistent mode, eu refuses after 500 ms.")
V3 = [("Available mode", cap_panel(False)), ("Consistent mode", cap_panel(True))]
FIG3 = figure(
    "In the cut, eu answers and loses 40, or refuses",
    "The three copies of `CapDemo` during the cut from 1,000 to 3,000 ms. The dashed line is the cut.",
    compare(L3, 152, *V3), compare(L3, 152, *V3, wide=False),
    "Run on the test Mac. The delays are the delays of the simulation: 40, 60 and 80 ms one way.")

TRY3 = {"lang": "bash", "title": "in the labs folder", "src": demo("sfz.cons.l01.demo.CapDemoKt") + "\n",
        "run": demo("sfz.cons.l01.demo.CapDemoKt"), "file": CAP_DEMO}

# ------------------------------------------------------------------ part 5
S4 = """Each wait for a second copy costs time on each request, also when no cable is cut. Daniel Abadi named that trade PACELC in 2012.

The name reads as a sentence: if there is a Partition, choose Availability or Consistency; Else, choose Latency or Consistency. In `CapDemo` the consistent mode took 81 ms for each request on a healthy network, and the available mode took 1 ms. The simulation sets those delays. In your network, the price is a round trip to the next copy.

Most stores let you choose for each request:

| Store and setting | What it waits for | What the client gets |
|---|---|---|
| Cassandra, `ONE` | one replica | eventual: you can miss your own write |
| Cassandra, `QUORUM` | a majority of the replicas | a read meets each finished `QUORUM` write; last write wins |
| DynamoDB, default read | any copy | can miss a write that just completed |
| DynamoDB, `ConsistentRead` | the latest data | each earlier successful write, at twice the read cost |
| MongoDB 9.0, `readConcern` `linearizable` | the primary checks with a majority | linearizable, for one document |

The Cassandra and DynamoDB rows come from their docs, and the test Mac did not run them. Abadi adds that a quorum store does not reach the consistency of Gilbert and Lynch, even with R + W > N.

The box runs the MongoDB 9.0 row on three containers. On a healthy set, `w: 1` took 1 to 6 ms and `w: "majority"` took 1 to 7 ms in three runs. On one laptop, the round trip is lost in the noise. Then `db.fsyncLock()` stops the two secondaries, as if the primary were cut off:

- `w: 1` was ok in 9 to 12 ms.
- `w: "majority"` failed with `WriteConcernTimeout` after about 2,015 ms.
- The `local` read returned 4400, the write that no majority holds. The docs say that such data can be rolled back.
- The `majority` read returned 9400, older and safe.
- The `linearizable` read failed with `MaxTimeMSExpired` after about 2,010 ms.

Two traps. Defaults sit below linearizable. And a setting buys a model only for the operations that use it: a `QUORUM` write with a `ONE` read gets the promise of `ONE`.

None of these models stops two clients who both read "seat free" from both writing "mine". That needs copies that agree on one decision, which is the subject of the lesson "Total order broadcast and the many faces of consensus".

Next action: start the replica set, and time `w: 1` against `w: "majority"` three times."""

FIG4 = figure(
    "Both secondaries stopped: strict calls wait 2 s",
    "The time of each call of the box after `db.fsyncLock()` on the two secondaries, in ms (run 1 of 3).",
    bars([("write, w: 1", 12, "12 ms ok", "sky"), ("write, majority", 2016, "2,016 ms timeout", "peach"),
          ("read, local", 3, "3 ms: 4400", "sky"), ("read, majority", 1, "1 ms: 9400", "sky"),
          ("read, linearizable", 2011, "2,011 ms timeout", "peach")], 2100,
         "Bar chart of five calls on MongoDB 9.0 with both secondaries stopped: the w 1 write took 12 ms, the majority write "
         "timed out after 2,016 ms, the local read took 3 ms, the majority read 1 ms, and the linearizable read timed out after "
         "2,011 ms.", 4),
    bars([("w: 1", 12, "12 ms", "sky"), ("w: majority", 2016, "2,016 ms", "peach"),
          ("local read", 3, "3 ms", "sky"), ("majority read", 1, "1 ms", "sky"),
          ("linearizable", 2011, "2,011 ms", "peach")], 2100,
         "Bar chart of five calls on MongoDB 9.0 with both secondaries stopped: two calls wait about 2 seconds, three take "
         "12 ms or less.", 4, wide=False),
    "MongoDB 9.0.9 in three containers on the test Mac. Runs 2 and 3: 9 to 11 ms, 2,015 to 2,024 ms, 3 to 6 ms, 1 ms, 2,006 to 2,008 ms.")

TRY4 = {"lang": "bash", "title": "from the labs folder", "src": """# a healthy set: time each write concern three times
docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz --quiet --eval '
  db.balances.insertOne({_id: "acct-1001", balanceMinor: 10000}, {writeConcern: {w: "majority"}});
  for (const w of [1, "majority", 1, "majority", 1, "majority"]) {
    const t = Date.now();
    db.balances.updateOne({_id: "acct-1001"}, {$inc: {balanceMinor: -100}}, {writeConcern: {w}});
    print("w:" + w, Date.now() - t, "ms");
  }'

# both secondaries stop applying replication: the primary is as good as cut off
for m in mongo2 mongo3; do docker compose -f env/mongo-rs.yml exec $m mongosh --quiet --eval 'db.fsyncLock().ok'; done

# the same write and three reads, each with a 2-second limit
docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz --quiet --eval '
  for (const w of [1, "majority"]) {
    const t = Date.now();
    try { db.balances.updateOne({_id: "acct-1001"}, {$inc: {balanceMinor: -2500}}, {writeConcern: {w, wtimeout: 2000}}); print("w:" + w, "ok", Date.now() - t, "ms") }
    catch (e) { print("w:" + w, e.codeName, Date.now() - t, "ms") }
  }
  for (const level of ["local", "majority", "linearizable"]) {
    const t = Date.now();
    try { const d = db.balances.find({_id: "acct-1001"}).readConcern(level).maxTimeMS(2000).next(); print(level, d.balanceMinor, Date.now() - t, "ms") }
    catch (e) { print(level, e.codeName, Date.now() - t, "ms") }
  }'

for m in mongo2 mongo3; do docker compose -f env/mongo-rs.yml exec $m mongosh --quiet --eval 'db.fsyncUnlock().ok'; done
docker compose -f env/mongo-rs.yml down -v
"""}

# ------------------------------------------------------------------ the record
L = {
 "id": "cons-01",
 "format": 2,
 "title": "Consistency models: what a read may return",
 "minutes": 65,
 "goal": "By the end, you can read a short history of reads and writes and name the strongest consistency model that it keeps. You can also tell serializable from linearizable, and say what CAP and PACELC cost you in a real store.",
 "before": [
  {"id": "repl-03", "idea": "A follower that lags can show a client an old value, and a client can keep a bookmark to read its own writes."},
  {"id": "dist-01", "idea": "A message can be lost or late, and the sender cannot tell the two apart."},
  {"id": "txn-01", "idea": "Serializable means that transactions give the result of some one-at-a-time order."}
 ],
 "warmup": {
  "q": "Checkout writes the balance 70 from 0 to 10 ms. The ledger reads the balance from 20 to 30 ms and gets the old value. What does the lab checker say?",
  "options": ["Linearizable yes, because the read is only 10 ms late",
              "Linearizable no, sequential yes",
              "No model holds, eventual consistency included",
              "Sequential no, causal yes"],
  "answer": 1,
  "why": "On the test Mac, `ModelsDemo` printed `linearizable no  sequential yes` for this history. Real time puts the write first, so a linearizable read must see 70. Sequential consistency keeps only the order of each client, and the line \"ledger reads, then checkout writes\" breaks no client's order."
 },
 "sections": [
  {"h": "A stale read, and the promise behind it", "body": S0, "figure": FIG0,
   "refs": [{"title": "Jepsen: consistency models", "url": JEPSEN, "kind": "read"}],
   "try": {"title": "Run the checker on five histories", "minutes": 4,
    "steps": ["Read `ModelsDemo.kt`. A read that returns `-` saw the old value, from before each write of the history.",
              "For each history, guess: can one copy produce it, in the order of the clock?",
              "Run it from the `labs` folder with the command of the box. Read the first answer of each history, `linearizable`."],
    "code": TRY0,
    "expect": "The first two histories:\n\n```text\none copy: every read sees the latest finished write\n  checkout  w(balance,70)   0-10\n  ledger    r(balance)=70  20-30\n  linearizable yes  sequential yes  causal yes  read-your-writes yes  monotonic-reads yes  eventual yes\n  one order that explains it: checkout w(balance,70), ledger r(balance)=70\n\nstale: ledger starts after the write finished, and misses it\n  checkout  w(balance,70)   0-10\n  ledger    r(balance)=-   20-30\n  linearizable no  sequential yes  causal yes  read-your-writes yes  monotonic-reads yes  eventual yes\n  one order that explains it: ledger r(balance)=-, checkout w(balance,70)\n```\n\nThe other three histories each fail one more model, and `eventual yes` is on each line. The output was the same in each run on the test Mac."}},
  {"h": "The ladder: six models, each one looser", "body": S1,
   "no_figure": "The six models have the same three properties (what each keeps, the history that breaks it, its place on the ladder), so the part gives them as a table. A ladder drawing adds no relation that the order of the rows does not show.",
   "refs": [{"title": "Jepsen: sequential consistency", "url": "https://jepsen.io/consistency/models/sequential", "kind": "read"},
            {"title": "Jepsen: causal consistency", "url": "https://jepsen.io/consistency/models/causal", "kind": "read"},
            {"title": "Terry et al.: Session Guarantees for Weakly Consistent Replicated Data (1994)", "url": TERRY, "kind": "read"}],
   "try": {"title": "Write a history: causal, not sequential", "minutes": 5,
    "steps": ["Open `ModelsDemo.kt` and replace the body of `mine()`. The bars of one process must not overlap, and each write to a key needs a new value.",
              "Aim for `causal yes` and `sequential no`, with no copy of the history `opposite orders`. Two processes are enough if each one also reads.",
              "Run the box. If you get `causal no`, find the cause and effect that you broke."],
    "code": TRY1,
    "expect": "One answer: two processes, `eu` and `us`, each write the status, and then each reads the value of the other one.\n\n```kotlin\nfun mine(): History = history {\n    \"eu\".write(\"status\", 2, 0..10)\n    \"eu\".read(\"status\", 3, 20..30)\n    \"us\".write(\"status\", 3, 0..10)\n    \"us\".read(\"status\", 2, 20..30)\n}\n```\n\n```text\nmine\n  eu        w(status,2)     0-10   r(status)=3    20-30\n  us        w(status,3)     0-10   r(status)=2    20-30\n  linearizable no  sequential no  causal yes  read-your-writes yes  monotonic-reads yes  eventual yes\n```\n\nIn one line for all, one write comes last, and both reads after it must return that write. Each process alone can put the other write last, so causal holds. This output is from a run on the test Mac. As shipped, `mine()` is the history `one copy`, and each model says yes."}},
  {"h": "Serializable is not linearizable", "body": S2, "figure": FIG2,
   "refs": [{"title": "Jepsen: strict serializability", "url": "https://jepsen.io/consistency/models/strict-serializable", "kind": "read"}],
   "try": {"title": "A serializable read of old data", "minutes": 3,
    "steps": ["Read `SnapshotDemo.kt`. Predict what `T3` reads on the follower and on the leader.",
              "Run the first command of the box.",
              "Run the second command, with the follower 5 ms behind. Decide if the promise changed, or only the chance to see the problem."],
    "code": TRY2,
    "expect": "```text\nread-only transactions on a follower (50 ms behind)\n  T1 setup       0-5    writes balance=100\n  T2 checkout   20-30   writes balance=70, pay-7=captured\n  T3 ledger     60-70   reads  balance=100, pay-7=-\n  T4 ledger    100-110  reads  balance=70, pay-7=captured\n  serializable: yes, as T1, T3, T2, T4\n  strict serializable (the order must also respect real time): no\n  key balance on its own: linearizable no, sequential yes\n```\n\nOn the leader, `T3` reads `balance=70, pay-7=captured`, and each line says yes. With `-Pargs=5`, the follower run also says `strict serializable ... yes`. A `T3` that starts 2 ms after `T2` ends still misses it: the lag sets the window, not the promise."}},
  {"h": "CAP: answer or refuse during a cut", "body": S3, "figure": FIG3,
   "refs": [{"title": "Gilbert and Lynch: Perspectives on the CAP Theorem (2012)", "url": GL, "kind": "read"},
            {"title": "Kleppmann: Please stop calling databases CP or AP", "url": KLEPPMANN, "kind": "read"},
            {"title": "Brewer: CAP twelve years later", "url": BREWER12, "kind": "read"}],
   "try": {"title": "Answer or refuse while cut off", "minutes": 3,
    "steps": ["Read the comment at the top of `CapDemo.kt`: three copies, and `eu` is cut off from 1,000 to 3,000 ms.",
              "Predict what the write of 40 at 1,100 ms gets in each mode.",
              "Run the box. Then read the times before the cut, and find the mode that pays on a healthy day."],
    "code": TRY3,
    "expect": "```text\navailable: every replica answers from its own copy\n   1100 ms  eu    checkout  writes balance=40  ok    after 1 ms\n   1200 ms  us    ledger    reads  balance     70    after 1 ms\n   1300 ms  apac  fraud     writes balance=55  ok    after 1 ms\n   3500 ms  eu    checkout  reads  balance     55    after 1 ms\n  the history of answered requests: linearizable no, eventual yes\n\nconsistent: a request must reach a majority (2 of 3 replicas) first\n      0 ms  eu    checkout  writes balance=70  ok    after 81 ms (via us)\n   1100 ms  eu    checkout  writes balance=40  refused after 500 ms: can't reach a majority\n   1200 ms  us    ledger    reads  balance     70    after 121 ms (via apac)\n  the history of answered requests: linearizable yes, eventual yes\n```\n\nThe output is cut to the lines that matter. In available mode, the 40 is gone after the heal, with no error. In consistent mode, each request on the healthy network takes 81 ms, against 1 ms."}},
  {"h": "PACELC: the price on a quiet day", "body": S4, "figure": FIG4,
   "refs": [{"title": "Abadi: Consistency Tradeoffs in Modern Distributed Database System Design (2012)", "url": ABADI, "kind": "read"},
            {"title": "MongoDB 9.0 manual: read concern", "url": MONGO_RC, "kind": "docs"},
            {"title": "DynamoDB: read consistency", "url": DDB, "kind": "docs"},
            {"title": "Cassandra 5.0: Dynamo architecture and tunable consistency", "url": CASS, "kind": "docs"}],
   "try": {"title": "Time PACELC on three MongoDB copies", "minutes": 6,
    "steps": ["From the `labs` folder, start the set: `docker compose -f env/mongo-rs.yml up -d --wait`. On the test Mac it took 27 seconds.",
              "Predict which write fails, and what the `local`, `majority` and `linearizable` reads return.",
              "Run the commands of the box. The last command stops the set and deletes its data."],
    "code": TRY4,
    "expect": "Run 1 on the test Mac:\n\n```text\nw:1 2 ms\nw:majority 3 ms\nw:1 1 ms\nw:majority 7 ms\nw:1 2 ms\nw:majority 3 ms\n1\n1\nw:1 ok 12 ms\nw:majority WriteConcernTimeout 2016 ms\nlocal 4400 3 ms\nmajority 9400 1 ms\nlinearizable MaxTimeMSExpired 2011 ms\n1\n1\n```\n\nThe values were the same in three runs, and the times changed by a few ms. On one laptop, `w: \"majority\"` costs almost nothing. Between two regions, it costs a round trip. Your times can be different."}}
 ],
 "analogy": "Picture the café notebook of the lesson on one leader, copied at two branches. The head clerk writes each sale on a numbered line, and each branch copies her lines in number order, some minutes late. A customer at a slow branch reads an old balance: a stale read. A consistency model is the house rule for what a branch may say. Linearizable means that each branch phones the head clerk before it answers, and read your writes is the bookmark in your pocket. The picture breaks with two head clerks: then two branches can copy two concurrent lines in opposite orders, which one notebook never does.",
 "in_your_world": "You choose a model each time you set `readConcern`, `ConsistentRead` or a Cassandra consistency level, and most code takes the default. Find the reads in your service that decide something: a refund check, a stock check, a \"username taken\" check. For each one, write the model that it needs and the setting that it uses. A read for a screen can be eventual. A read that decides needs more, or a compare-and-set.",
 "mistake": "The usual mistake is to read \"strongly consistent\" on a product page as one promise for each operation. The promise often covers only some reads. DynamoDB strongly consistent reads do not work on global secondary indexes. The MongoDB linearizable read needs the primary and a filter on one document. Write down the model, the operations and the setting, for example \"linearizable reads of one document, `readConcern: linearizable`\", and test it before you build on it.",
 "compare": {
  "title": "The same balance read, two read concerns",
  "a": {"label": "MongoDB, default", "lang": "javascript", "title": "fast, can be rolled back",
        "src": "db.balances.find({_id: \"acct-1001\"})\n  .readConcern(\"local\")\n  .maxTimeMS(2000).next()\n// secondaries stopped: 4400 in 3 ms,\n// a value that no majority holds"},
  "b": {"label": "MongoDB, linearizable", "lang": "javascript", "title": "waits for a majority, one document",
        "src": "db.balances.find({_id: \"acct-1001\"})\n  .readConcern(\"linearizable\")\n  .maxTimeMS(2000).next()\n// secondaries stopped: MaxTimeMSExpired\n// after 2011 ms"},
  "note": "The two reads are the reads of the PACELC box, on the test Mac. The left read answers at once from the newest data of the node. The right read waits until a majority confirms, so it needs a time limit. Without `maxTimeMS`, it can wait with no end while the majority is away."
 },
 "worked": {
  "title": "Classify the history \"answer before question\"",
  "steps": [
   {"say": "Write the history. A support agent asks a question, the merchant reads it and answers, and an auditor reads the answer and then does not find the question.", "lang": "text",
    "code": "agent     w(question,1)   0-10\nmerchant  r(question)=1  20-30   w(answer,2)    40-50\nauditor   r(answer)=2    60-70   r(question)=-  80-90"},
   {"say": "Try linearizable. Real time puts `w(question,1)` at 0 to 10, before the auditor reads at 80 to 90, so that read must return 1. It returned `-`. No.", "lang": "text",
    "code": "w(question,1) ends at 10 < 80: it must come first -> r(question) must be 1, is -  -> linearizable no"},
   {"say": "Try sequential. The auditor must read the answer before the question, so the question write must go after the auditor's second read. But the merchant read the question before writing the answer. No order fits both.", "lang": "text",
    "code": "w(answer,2) before auditor r(answer)\nmerchant r(question)=1 before w(answer,2)  -> w(question,1) before w(answer,2)\nauditor r(question)=- needs w(question,1) after it -> no order  -> sequential no"},
   {"say": "Try causal. The question causes the merchant's read, the read comes before the answer in the merchant's program, and the answer causes the auditor's read. So the question is a cause of what the auditor saw. No.", "lang": "text",
    "code": "w(question) -> merchant r(question) -> w(answer) -> auditor r(answer)  -> causal no"},
   {"say": "The session guarantees still hold: the auditor wrote nothing, and its two reads are of two keys. The checker printed the same answers on the test Mac.", "lang": "text",
    "code": "linearizable no  sequential no  causal no  read-your-writes yes  monotonic-reads yes  eventual yes"}
  ]
 },
 "lab": {
  "title": "A checker for consistency models",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/cons/l01/Models.kt", f"{lab}/main/kotlin/sfz/cons/l01/History.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.cons.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 15 tests failed, because the functions are still `TODO`.",
   "Read `History.kt`: `Op`, the `history { }` builder and `Search.legalOrder`, which finds a legal order that keeps a `mustPrecede` rule.",
   "Write `realTime(a, b)` and `programOrder(a, b)`. Each one is one line.",
   "Write `causalOrder(h)`: program order, plus a link from each write to each read of its value, closed under transitivity.",
   "Write `satisfies(h, model)`. The first two models search all operations. The next three search once for each process."
  ],
  "hints": [
   "Read your writes for process `p`: `a` comes before `b` when both are of `p`, and `a` is an earlier write and `b` a read.",
   "Causal for one process: the search covers all writes and the operations of that process, with the full `causalOrder(h)` as the rule.",
   "If the property test fails, jqwik prints the seed and your message prints the history. Paste it into a plain test and print `classify(h)`."
  ],
  "done_when": "All 15 tests in `ModelsTest` and `LadderPropertyTest` pass."
 },
 "drill": {
  "title": "Each model in one line",
  "minutes": 4,
  "prompt": "Close the lab. Write `satisfies(h, model)` for the six models, with `Search.exists`, `realTime`, `programOrder` and `causalOrder(h)`. For each model that checks one process at a time, say which operations go into each search. Then compare with the answer.",
  "answer": {"lang": "kotlin", "src": fun(MODELS_SOLUTION, "satisfies"), "file": MODELS_SOLUTION}
 },
 "recap": [
  "A consistency model says which values a read may return, and each model looks for one legal order of the history under its own rule.",
  "Linearizable keeps real time and sequential keeps the order of each client. Causal keeps cause before effect, the session guarantees cover one client, and eventual covers only the end.",
  "Serializable orders transactions in some order and allows old reads; strict serializable also keeps real time.",
  "CAP proves that during a cut, a copy stays linearizable or answers each request, not both.",
  "PACELC adds the price on a healthy day: each wait for a second copy. A setting buys its model only for the operations that use it."
 ],
 "quiz": [
  {"q": "Two copies accept two writes to one status at the same time: 2 in `eu`, 3 in `us`. The ledger reads 2 then 3, and the fraud check reads 3 then 2. What is the strongest model that holds?",
   "options": ["Linearizable", "Sequential", "Causal", "None, not even eventual"],
   "answer": 2,
   "why": "Sequential needs one order that both readers agree on, and they saw the writes in opposite orders. The two writes are concurrent, and causal lets each reader order them in its own way. On the test Mac, the history `opposite orders` printed `sequential no  causal yes`."},
  {"q": "A store keeps read your writes and monotonic reads, and nothing stronger. Can an auditor see the merchant's answer and then not find the agent's question?",
   "options": ["No, read your writes stops it", "Yes, only causal consistency stops it",
               "No, monotonic reads stops it", "Only if the auditor wrote the question"],
   "answer": 1,
   "why": "The auditor wrote nothing, so read your writes does not apply. Its two reads are of two keys, so monotonic reads does not apply. Only causal carries the link from the question, through the merchant, to the answer. The checker printed `causal no  read-your-writes yes  monotonic-reads yes` for this history."},
  {"q": "Serializable writes run on the leader. A report runs on a follower 50 ms behind, starts after a payment ended, and does not see it. Which promise breaks?",
   "options": ["Strict serializable", "Serializable", "Eventual consistency", "Snapshot isolation"],
   "answer": 0,
   "why": "The order report, then payment, is a legal one-at-a-time order, and the report read one consistent snapshot. Only the real-time part breaks: the payment ended before the report started. `SnapshotDemo` printed `serializable: yes` and `strict serializable ... no`.",
   "from": "txn-01"},
  {"q": "A Cassandra table has 3 replicas. Writes use `QUORUM` and reads use `ONE`. Is a read sure to see a write that completed before it?",
   "options": ["Yes, because the write reached a majority", "Yes, if the clocks of the nodes agree",
               "No, because 2 + 1 is not more than 3", "No, because QUORUM writes go to one replica"],
   "answer": 2,
   "why": "The Cassandra docs give the overlap rule W + R > RF. With W = 2 and R = 1, the reader can ask the one replica that did not get the write. A setting buys a model only for the operations that use it."},
  {"q": "Both secondaries of a MongoDB set are stopped with `fsyncLock`. You read with `readConcern(\"linearizable\").maxTimeMS(2000)`. What occurs?",
   "options": ["It returns the newest value at once", "It returns the last majority value at once",
               "It fails with MaxTimeMSExpired after about 2 s", "It fails at once with a write concern error"],
   "answer": 2,
   "why": "A linearizable read waits until a majority confirms the primary, and no majority answers. On the test Mac it failed after 2,006 to 2,011 ms in three runs. The `majority` read returned the old 9400 in 1 ms."}
 ],
 "terms": [
  {"term": "Consistency model", "plain": "A promise about which values a read may return, given the writes around it."},
  {"term": "History", "plain": "What the clients saw: the start, the end and the result of each operation."},
  {"term": "Linearizable", "plain": "The store acts as one copy: each operation takes effect at one instant inside its bar, in real-time order."},
  {"term": "Sequential consistency", "plain": "One order that all clients agree on, with the order of each client, and no real time."},
  {"term": "Causal consistency", "plain": "Each client can see concurrent writes in its own order, but never an effect before its cause."},
  {"term": "Session guarantees", "plain": "Promises to one client about its own requests: read your writes, monotonic reads and two more."},
  {"term": "Strict serializable", "plain": "Transactions in one order, and the order agrees with real time."},
  {"term": "Partition", "plain": "A break in the network that splits the machines into groups that cannot reach each other."}
 ],
 "explain_back": {
  "prompt": "The merchant screen shows a refund that the main page does not show yet. The vendor says \"strongly consistent\". Explain it to a product manager in four sentences.",
  "answer": "The database keeps several copies, and each copy gets a change some milliseconds after the others. \"Strongly consistent\" covers only reads with a strict setting. The main page reads with the default, which answers from the copy that it reaches, so for a short time it can be behind the screen. For a screen that is fine; for the decision to give a refund, the code must use the strict setting or a compare-and-set, and each such read waits for a second copy."
 },
 "deeper": {
  "minutes": 10,
  "body": "Jepsen's map puts the models of this lesson and the transaction levels on one picture, joined at strict serializable. It marks how available each one can be in a partition. Its pages give the formal definitions of Viotti and Vukolić. They describe each model with two relations: which writes a read can see, and one order that settles conflicts.\n\nIn the PACELC paper, Abadi labels the default versions of Dynamo, Cassandra and Riak as PA/EL, and VoltDB, Megastore and BigTable as PC/EC. Read the labels as defaults of 2012: each modern store lets you change them per request.\n\nThe lab checker treats each model as a search for an order, which can take very long in the worst case. The lesson \"Linearizability: one copy, one timeline\" builds a faster checker for one register. The lesson \"Testing distributed systems: Jepsen, TLA+ and simulation\" shows the tools that check real databases."
 },
 "sources": [
  {"title": "Jepsen: consistency models", "url": JEPSEN},
  {"title": "Gilbert and Lynch: Perspectives on the CAP Theorem (2012)", "url": GL},
  {"title": "Abadi: Consistency Tradeoffs in Modern Distributed Database System Design (IEEE Computer, 2012)", "url": ABADI},
  {"title": "Kleppmann: Please stop calling databases CP or AP", "url": KLEPPMANN},
  {"title": "MongoDB 9.0 manual: read concern", "url": MONGO_RC}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cons01_stage.py)
from cons01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
