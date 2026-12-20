"""Lesson cons-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons02.py

The running example: the status of one payment (1 authorized, 2 captured). Capture writes 2 while the ledger, the fraud
check and the email service read it: the history of CheckerDemo (labs/sim/src/demo/kotlin/sfz/cons/l02/demo/). Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names.
The runs and the sources are listed in brief/retrofit/cons-02.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew :sim:demo -Pmain={main} -q" + (f" -Pargs={args}" if args else "")


def run_box(main, args=None, path=None):
    """A try box that runs one demo of the lab."""
    return {"lang": "bash", "title": "in the labs folder", "src": demo(main, args) + "\n", "run": demo(main, args), "file": path}


def block(path, start, end_marker):
    """The lines of a lab file from the line that contains `start` to the first line after it that is `end_marker`."""
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if start in l)
    j = next(n for n in range(i, len(lines)) if lines[n] == end_marker)
    return "\n".join(lines[i:j + 1]) + "\n"


CHECKER_DEMO = f"{lab}/demo/kotlin/sfz/cons/l02/demo/CheckerDemo.kt"
QUORUM_DEMO = f"{lab}/demo/kotlin/sfz/cons/l02/demo/QuorumDemo.kt"
SB_DEMO = f"{lab}/demo/kotlin/sfz/cons/l02/demo/StoreBufferDemo.kt"
CHECKER_SOLUTION = f"{lab}/solution/kotlin/sfz/cons/l02/Checker.kt"
HW = "https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy.pdf"
PORCUPINE = "https://github.com/anishathalye/porcupine"
LOWE = "https://www.cs.ox.ac.uk/people/gavin.lowe/LinearizabiltyTesting/paper.pdf"
GK = "https://epubs.siam.org/doi/10.1137/S0097539794279614"
ABD = "https://groups.csail.mit.edu/tds/papers/Attiya/TM-423.pdf"
ETCD = "https://etcd.io/docs/v3.5/op-guide/performance/"
JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"

# ------------------------------------------------------------------ part 1 (the video "linearizability" sits here)
S0 = """A history is linearizable if each operation seems to take effect at one instant inside its bar. Those instants must give the answers of one plain copy. Herlihy and Wing gave this rule in 1990.

The example of this lesson is the status of one payment: 1 means authorized, 2 means captured. A value that you can read and write is a register. Capture writes `status = 2`, and the write takes 60 ms from request to answer. Three services read the status during the write:

| Service | Bar | Result |
|---|---|---|
| capture | 0 to 60 ms | writes 2 |
| ledger | 5 to 15 ms | the old value |
| fraud check | 20 to 30 ms | 2 |
| email | 40 to 50 ms | the old value |

The instant of an operation is its linearization point. The store never reports it. The checker asks if any choice of points works.

Three rules follow from the definition:

1. A read that overlaps a write can return the old value or the new one. The ledger and the fraud check are both correct.
2. When one read returns the new value, each read that starts later must return it too. The email read starts at 40 ms, after the fraud check saw 2 at 30 ms. It must see 2. So this history is not linearizable.
3. Real time sets the order, also between two machines that never talk. The fraud check can post "captured" to a chat, and the email service reacts and reads the old status.

Herlihy and Wing proved one more property: linearizability is local. A history is linearizable when the operations on each object are linearizable. So a checker can check each key alone. Sequential consistency is not local, the same paper shows.

Inside, a store can hold writes back, copy them or send them again. A client must never see a result that one copy, changing at one instant for each operation, cannot give.

On the test Mac, `CheckerDemo` said `linearizable no` for this history after 7 search steps. With the email read changed to 2, it said `yes` after 6 steps.

Next action: run the box, and read the longest prefix that the checker found."""

def hist(wide):
    W = 700 if wide else 340
    rows = [("capture: w 2", 0, 60, "lilac"), ("ledger: old", 5, 15, "sky"), ("fraud: 2", 20, 30, "sky"), ("email: old", 40, 50, "acc")]
    left, right = (150, 670) if wide else (112, 310)
    k = (right - left) / 60
    s = Svg(W, 184, "A history on a time axis from 0 to 60 ms: capture writes 2 from 0 to 60, ledger reads the old value from 5 "
                    "to 15, fraud reads 2 from 20 to 30, and email reads the old value from 40 to 50, after fraud saw 2. "
                    "The email read breaks the rule.")
    for i, (name, a, b, hue) in enumerate(rows):
        y = 12 + i * 34
        s.text(8, y + 17, name, "lbl", "start")
        s.rect(left + a * k, y + 4, (b - a) * k, 20, "bar " + hue, rx=3)
    s.line(left, 152, right, 152, "axis")
    for t in (0, 20, 40, 60):
        s.text(left + t * k, 172, f"{t} ms" if wide or t in (0, 60) else str(t), "cap sm mute")
    return s.svg()

FIG0 = figure(
    "Fraud saw 2 at 30 ms, so email at 40 must see 2",
    "The bars of the four operations on one time axis, in ms. A lilac bar writes; the other bars read.",
    hist(True), hist(False),
    "The history of `CheckerDemo`. On the test Mac the checker said `linearizable no` after 7 search steps.")

# ------------------------------------------------------------------ part 2
S1 = """A checker searches for a legal order, one operation at a time, and the cost grows fast with the number of clients that overlap. Measure it before you trust a checker on a long history.

The search of Wing and Gong builds the order step by step. At each step it can take an operation that is minimal: not yet placed, and no other unplaced operation ended before it started. Such an operation can go next without breaking real time. The checker asks the model of one copy if the recorded answer is possible from the current value:

1. If yes, it places the operation and goes one level deeper.
2. If the path dead-ends, it takes the operation back and tries the next one.
3. If each path dead-ends, the history is not linearizable.

Gavin Lowe adds a cache. Two paths often reach the same situation: the same placed operations and the same value. A search that remembers each situation explores it one time only. The lab checker is this search with the cache.

The problem stays hard. Gibbons and Korach proved in 1997 that checking linearizability is NP-complete in general. The cost follows the overlap of the bars, because each overlap is a choice of order. The length of the history matters much less.

On the test Mac, `CheckerDemo -Pargs=cost` made histories that one copy cannot give, so the search had to try all paths:

- With the cache, 2 clients took 31 steps and 8 clients took 17,117 steps.
- Without the cache, 3 clients took 25,454 steps, and 4 clients passed the limit of 5,000,000.
- The count was the same in each run: the histories come from fixed seeds.

Real tools build on the same search. Porcupine, written in Go, splits a history by key. Its page claims 1,000 to 10,000 times the speed of Knossos, the checker of Jepsen, on Jepsen's histories. Its page says that etcd uses it in its robustness tests.

Next action: run the box, and guess the step count for 8 clients before you read it."""

FIG1 = figure(
    "Each extra client: a 2 to 4 times longer search",
    "Search steps with the cache for one history that the search must reject, by the number of clients that overlap.",
    bars([("3 clients", 120, "120", "sky"), ("4 clients", 341, "341", "sky"), ("5 clients", 1137, "1,137", "sky"),
          ("6 clients", 2645, "2,645", "sky"), ("7 clients", 6896, "6,896", "sky"), ("8 clients", 17117, "17,117", "sky")],
         17117, "Bar chart of search steps with the cache: 3 clients 120, 4 clients 341, 5 clients 1,137, 6 clients 2,645, "
         "7 clients 6,896, 8 clients 17,117.", 5),
    bars([("3 clients", 120, "120", "sky"), ("4 clients", 341, "341", "sky"), ("5 clients", 1137, "1,137", "sky"),
          ("6 clients", 2645, "2,645", "sky"), ("7 clients", 6896, "6,896", "sky"), ("8 clients", 17117, "17,117", "sky")],
         17117, "Bar chart of search steps with the cache, from 120 for 3 clients to 17,117 for 8 clients.", 5, wide=False),
    "Run of `CheckerDemo -Pargs=cost` on the test Mac. Without the cache, 4 clients passed 5,000,000 steps.")

# ------------------------------------------------------------------ part 3
S2 = """Use linearizable for a decision that must not happen two times, and for a fact that one party saw and another must not miss. Most data does not need it: a screen of today's sales can be a second behind.

Three kinds of job need it, and a payments system has all three.

1. One winner: a leader, or a lock for the nightly payout. If the store returns stale reads, two programs can both read "free" and both write "mine". The fencing token of the lesson "Leases, locks and fencing tokens" is a counter that must never go back, so it needs linearizable too.
2. One owner: an idempotency key that only one request can claim, a seat that is sold one time, a balance that never goes below 0. Each needs a linearizable compare-and-set, or one leader that does the check.
3. One story across channels: checkout saves a payment, and then sends "payment saved" on a second channel, such as a Kafka topic.

The third job fails most quietly. The payout service gets the message and reads the payment from a follower. The message arrived before the change reached the follower, so the service finds no payment. It marks the message as failed. No data is lost, and still the two channels disagree.

The message carries timing: "this happened". The follower read does not keep that timing. There are three fixes:

- Read from the leader for each read that a message starts.
- Put the position of the leader's log in the message, as the bookmark of the lesson "When followers lag: read-your-writes, monotonic reads and consistent prefix". The follower waits until it reached that position.
- Put the data itself in the message, so there is nothing to read.

Some rules can be loose on purpose. An airline sells more seats than it has and pays the passengers it bumps. That is a business choice, made with open eyes.

The rule of this part: a read that decides something must see each finished write.

Next action: list the reads in your service that a message starts, and mark each one that reads a follower."""

def fig2(wide):
    return sequence(
        "Sequence with four parties: checkout saves a payment on the leader and gets ok, then sends the message payment saved "
        "to the payout service. The payout service reads the payment from a follower and gets not found. Only after that does "
        "the change reach the follower.",
        [("Checkout", "sky"), ("Leader", "lilac"), ("Follower", "lilac"), (("Payout service", "Payout"), "sky")],
        [("call", 0, 1, ("save payment", "save")), ("reply", 1, 0, "ok"),
         ("call", 0, 3, ("message: payment saved", "message: saved")),
         ("call", 3, 2, ("read payment", "read")), ("reply*", 2, 3, "not found"),
         ("call", 1, 2, ("the change arrives", "change"))], wide=wide)

FIG2 = figure(
    "The message beats the change to the follower",
    "The messages of one payment, from the top to the bottom. The payment is saved, and the follower does not have it yet.",
    fig2(True), fig2(False),
    "An example with no measured times. A read on the leader, or a log position in the message, gives the payout service the payment.")

# ------------------------------------------------------------------ part 4
S3 = """One leader that serves each read can be linearizable. Follower reads and plain quorums are not, and the box measures how often they fail.

`QuorumDemo` records 1,000 histories from each of four stores, on a simulated network. Each history has 3 clients with 10 operations each on one key. Most messages take 1 to 10 ms, and 1 message in 10 takes up to 100 ms. The lab checker checks each history. On the test Mac:

| Store | Histories that fail | Mean read |
|---|---|---|
| One leader, reads at the leader | 0 of 1,000 | 21.0 ms |
| One leader, reads at the follower | 424 of 1,000 | 21.2 ms |
| Quorum n = 3, w = 2, r = 2 | 20 of 1,000 | 15.3 ms |
| Quorum with a write-back on each read | 0 of 1,000 | 30.7 ms |

One leader is linearizable only when each read goes to it, and only while it is the leader. A leader that is cut off can still answer reads while a new leader takes writes. Consensus (the lesson "Consensus with Raft") makes that safe.

Many leaders are not linearizable: two leaders accept conflicting writes by design.

Plain quorums surprise people. The lesson "Leaderless replication: quorums, hinted handoff and read repair" showed that with w + r > n, each read group meets each write group. That promise is about finished writes. A write that is still on its way can be on one replica. Reader A meets that replica and returns the new value. Reader B starts after A ends, meets the two other replicas, and returns the old value.

The fix: the reader finishes the job of the writer. Before it answers, it writes the value back to a write quorum and waits. Then each later read meets a replica with that value. Attiya, Bar-Noy and Dolev gave this read in 1995: ABD.

On the test Mac it removed each failure and doubled the mean read, from 15.3 to 30.7 ms. ABD gives reads and writes, not compare-and-set. For that you need consensus.

20 of 1,000 is rare enough to pass each test of a week, and frequent enough to hurt at scale.

Next action: run `QuorumDemo`, and find the read that the checker did not place."""

FIG3 = figure(
    "Follower reads fail 424 histories of 1,000",
    "Histories that are not linearizable, of 1,000 for each store, on the simulated network of `QuorumDemo`.",
    bars([("Leader reads", 0, "0", "mint"), ("Follower reads", 424, "424", "peach"), ("Plain quorum", 20, "20", "peach"),
          ("Quorum, write-back", 0, "0", "mint")], 1000,
         "Bar chart of failing histories of 1,000: reads at the leader 0, reads at the follower 424, plain quorum 20, quorum "
         "with a write-back on each read 0.", 1),
    bars([("Leader reads", 0, "0", "mint"), ("Follower reads", 424, "424", "peach"), ("Plain quorum", 20, "20", "peach"),
          ("Quorum, write-back", 0, "0", "mint")], 1000,
         "Bar chart of failing histories of 1,000: follower reads 424, plain quorum 20, the two others 0.", 1, wide=False),
    "Run of `QuorumDemo` on the test Mac. The write-back doubled the mean read, from 15.3 ms to 30.7 ms.")

# ------------------------------------------------------------------ part 5
S4 = """Linearizable costs a wait on each request, also with no fault. Your own CPU gives it up for speed, and so does each store that answers from the copy at hand.

The first cost is time. etcd publishes a read benchmark: three machines on Google Cloud with etcd 3.2.0. The test Mac did not run it.

| Clients | Linearizable reads | Serializable reads |
|---|---|---|
| 1 | 1,353 a second, 0.7 ms | 2,909 a second, 0.3 ms |
| 1,000 | 141,578 a second, 5.5 ms | 185,758 a second, 2.2 ms |

A linearizable read of etcd checks with a majority that the leader is still the leader. A serializable read in etcd is a read from the local copy of any member: another meaning of the word.

The second cost is availability. A copy on the small side of a partition cannot confirm that it has the latest value. So it must refuse or wait, as the lesson "Consistency models: what a read may return" showed.

The third cost is in your laptop. A CPU core can park its writes in a store buffer and go on. The JIT can also move a read before a write. `StoreBufferDemo` runs the classic test on real threads:

1. Thread 1 writes `x = 1`, then reads `y`.
2. Thread 2 writes `y = 1`, then reads `x`.

In each single order of the four steps, one read comes after the other write. So "both read 0" is impossible for one copy of memory. On the test Mac with JDK 25, plain `IntArray`s gave "both read 0" in 725,153 to 1,875,577 of 5,000,000 trials, in three runs. `AtomicIntegerArray`, with the semantics of `volatile`, gave 0 in each run.

The Java language specification (section 17.4.4) puts all volatile reads and writes in one total order that agrees with the order of each thread. A program with no data races appears sequentially consistent (section 17.4.5). That is the promise of `volatile`: sequential consistency for those fields, paid for with waits in the CPU.

So "one copy, one timeline" has one price everywhere: somebody waits until the others caught up.

Next action: run `StoreBufferDemo` two times, and compare the plain counts."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: core 1 puts x equals 1 in its store buffer and reads y from memory, which gives 0. Core 2 "
        "puts y equals 1 in its store buffer and reads x from memory, which gives 0. Both reads return 0, which no single order "
        "of the four steps allows.",
        [("Core 1", "sky"), (("Shared memory", "Memory"), "lilac"), ("Core 2", "sky")],
        [("note", 0, ("x = 1 in its buffer", "x = 1 waits"), "butter"), ("call", 0, 1, "read y"), ("reply", 1, 0, "0"),
         ("note", 2, ("y = 1 in its buffer", "y = 1 waits"), "butter"), ("call", 2, 1, "read x"), ("reply*", 1, 2, "0"),
         ("call", 0, 1, ("x = 1 lands", "x lands")), ("call", 2, 1, ("y = 1 lands", "y lands"))], wide=wide)

FIG4 = figure(
    "Both writes wait in buffers, so both reads see 0",
    "The steps of one trial of `StoreBufferDemo` with plain arrays, from the top to the bottom.",
    fig4(True), fig4(False),
    "A model of one cause. On the test Mac, plain arrays gave this result in 725,153 to 1,875,577 of 5,000,000 trials.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cons-02",
 "format": 2,
 "title": "Linearizability: one copy, one timeline",
 "minutes": 55,
 "goal": "By the end, you can check a short history for linearizability by hand and with a checker. You can name the jobs that need it, explain why plain quorums do not give it, and say what it costs.",
 "before": [
  {"id": "cons-01", "idea": "Linearizable is the top step of the ladder: one order of all operations that agrees with real time."},
  {"id": "repl-07", "idea": "With w + r > n, each read quorum meets each write quorum."},
  {"id": "dist-05", "idea": "A lock holder can pause and wake up late, so a fencing token must only grow."}
 ],
 "warmup": {
  "q": "A quorum store has 3 replicas, w = 2 and r = 2. `QuorumDemo` records 1,000 short histories of 3 clients on one key. How many are not linearizable?",
  "options": ["0, because each read quorum meets each write quorum", "About 20", "About 500", "All 1,000"],
  "answer": 1,
  "why": "On the test Mac, 20 of 1,000 failed. The overlap rule covers finished writes. A write that is still on its way can be on one replica. Two reads in a row can see it and then miss it. A write-back on each read brought the count to 0."
 },
 "sections": [
  {"h": "One copy, one instant", "body": S0, "figure": FIG0,
   "refs": [{"title": "Herlihy and Wing: Linearizability, a correctness condition for concurrent objects (TOPLAS 1990)", "url": HW, "kind": "read"}],
   "try": {"title": "Check the history of the four services", "minutes": 3,
    "steps": ["Read `CheckerDemo.kt`. It checks the history of the table, then the same history with the email read changed to 2.",
              "Predict: does the bad history need more search steps than the good one, or fewer?",
              "Run the box from the `labs` folder."],
    "code": run_box("sfz.cons.l02.demo.CheckerDemoKt", path=CHECKER_DEMO),
    "expect": "```text\nas recorded: linearizable no (7 search steps)\n  longest prefix: ledger:r(status)=-@5-15, capture:w(status,2)@0-60, fraud:r(status)=2@20-30\nwith email's read returning 2: linearizable yes (6 search steps)\n  linearization: ledger:r(status)=-@5-15, capture:w(status,2)@0-60, fraud:r(status)=2@20-30, email:r(status)=2@40-50\n```\n\nThe longest prefix is ledger, then the write, then fraud. The email read cannot come after it. Start there when a real checker rejects a history."}},
  {"h": "Checking: a search for the order", "body": S1, "figure": FIG1,
   "refs": [{"title": "Lowe: Testing for linearizability", "url": LOWE, "kind": "read"},
            {"title": "Gibbons and Korach: Testing Shared Memories (SIAM J. Computing, 1997)", "url": GK, "kind": "read"},
            {"title": "Porcupine: a fast linearizability checker", "url": PORCUPINE, "kind": "read"}],
   "try": {"title": "Watch the search cost grow", "minutes": 3,
    "steps": ["Read `cost()` in `CheckerDemo.kt`: 2 to 8 clients, and a last read of a value that nobody wrote.",
              "Guess the step count for 8 clients with the cache.",
              "Run the box."],
    "code": run_box("sfz.cons.l02.demo.CheckerDemoKt", "cost", CHECKER_DEMO),
    "expect": "```text\nclients  ops   steps with cache   steps without cache\n      2   12                 31                   342\n      3   18                120                 25454\n      4   24                341           > 5,000,000\n      5   30               1137           > 5,000,000\n      6   36               2645           > 5,000,000\n      7   42               6896           > 5,000,000\n      8   48              17117           > 5,000,000\n```\n\nWith the cache, each extra client multiplies the steps by 2.3 to 3.9. Without it, 4 clients pass the limit."}},
  {"h": "Jobs that need it", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kleppmann: Designing Data-Intensive Applications, 2nd edition", "url": "https://dataintensive.net/", "kind": "read"}]},
  {"h": "Which replication gives it", "body": S3, "figure": FIG3,
   "refs": [{"title": "Attiya, Bar-Noy and Dolev: Sharing memory robustly in message-passing systems (MIT TM-423)", "url": ABD, "kind": "read"}],
   "try": {"title": "Count the histories that fail", "minutes": 4,
    "steps": ["Read the top of `QuorumDemo.kt`: four stores, 1,000 seeds each.",
              "Predict the four counts, then run the box.",
              "Read the bottom of the output: the first bad quorum history, around the read that the checker did not place."],
    "code": run_box("sfz.cons.l02.demo.QuorumDemoKt", path=QUORUM_DEMO),
    "expect": "```text\nstore                                     bad histories   mean read ms\nsingle leader, reads at the leader              0 of 1000           21.0\nsingle leader, reads at the follower          424 of 1000           21.2\nquorum n=3 w=2 r=2                             20 of 1000           15.3\nquorum n=3 w=2 r=2, sync read repair            0 of 1000           30.7\n\nseed 5, the operations around c2's read at 218 ms (the checker's first unplaceable op):\n   165-230  c1  w(balance,9)\n   211-218  c2  r(balance)=9\n   218-233  c2  r(balance)=8\n```\n\nThe last part is cut to three lines. `c2` read 9 while the write of 9 was on its way, and its next read, which starts at 218 ms, returned 8. The output was the same in each run: the network is seeded."}},
  {"h": "What it costs", "body": S4, "figure": FIG4,
   "refs": [{"title": "etcd: performance (read benchmark, etcd 3.2.0)", "url": ETCD, "kind": "docs"},
            {"title": "Java Language Specification SE 25, chapter 17: threads and locks", "url": JLS, "kind": "docs"}],
   "try": {"title": "Catch your CPU reordering", "minutes": 3,
    "steps": ["Read `StoreBufferDemo.kt`: 5,000,000 trials on plain `IntArray`s, then on `AtomicIntegerArray`.",
              "Predict the plain count, then run the box.",
              "Run it again, and compare the plain counts of the two runs."],
    "code": run_box("sfz.cons.l02.demo.StoreBufferDemoKt", path=SB_DEMO),
    "expect": "One run on the test Mac (Apple M2 Max, JDK 25):\n\n```text\nmemory                             trials    both read 0\nplain IntArray                  5,000,000        725,153\nvolatile (AtomicIntegerArray)    5,000,000              0\n```\n\nThree runs gave 725,153, 1,029,110 and 1,875,577 for the plain arrays. The count depends on the CPU, the JIT and the load of the machine, so your count is different. The volatile count was 0 in each run."}}
 ],
 "analogy": "Picture the café notebook copied at branches. Linearizable means that the branches act as one notebook: after one customer hears the new balance, no later customer hears the old one. Your friend texts \"it shows paid\", and you walk into another branch where it says unpaid. That breaks the rule, and the text is the second channel. The picture breaks on cost. A branch that phones the head clerk before each answer is slow, and with the line down it cannot answer.",
 "in_your_world": "You need linearizable where code decides once: a lock or a leader, an idempotency key, a compare-and-set on a balance. You also need it where a message tells a service to read data that was just written. Search your code for reads from replicas that a message or an event starts. Send each one to the leader, or put the log position or the data in the message.",
 "mistake": "The usual mistake is a follower read for a decision. A refund service reads the payment from a follower to take load off the leader, sees `captured`, and refunds, while the leader already says `refunded`. In tests the follower is never behind, so nobody sees it. Send each read that decides to the leader. Or make the decision one conditional write on the leader: \"refund only if the status is still captured\".",
 "worked": {
  "title": "Check a history by hand, as the search does",
  "steps": [
   {"say": "Write the bars, sorted by start. The register holds 8 before the write.", "lang": "text",
    "code": "w(9)     0-50\nr = 9   10-20\nr = 8   30-40      <- 8 is the value before the write\nr = 9   45-55"},
   {"say": "Find the minimal operations. The earliest end of the unplaced operations is 20 ms, so the write (start 0) and the first read (start 10) are minimal.", "lang": "text",
    "code": "unplaced ends: 50, 20, 40, 55  ->  min end 20\nminimal: w(9) [starts 0], r=9 [starts 10]"},
   {"say": "Try each one from the value 8. A read of 9 is not possible. The write is possible: place it, and the value is 9.", "lang": "text",
    "code": "state 8: r=9? no      w(9)? yes -> state 9, placed {w}"},
   {"say": "Go deeper. The read of 9 fits. Then the only minimal operation is the read of 8, and from 9 it is not possible. No other choice gets further, so the history is not linearizable.", "lang": "text",
    "code": "state 9: r=9 yes -> placed {w, r9}\nstate 9: minimal {r=8}: impossible -> dead end\nback to the start: r=9 first is impossible -> no linearization"},
   {"say": "Name the cause: the read of 9 ended at 20 ms, and the read of 8 started at 30 ms. This is rule 2 of part 1.", "lang": "text",
    "code": "r=9 ended at 20 < 30, when r=8 started  ->  r=8 must see 9"}
  ]
 },
 "lab": {
  "title": "A linearizability checker, run against two kinds of store",
  "minutes": 12,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/cons/l02/Checker.kt", f"{lab}/main/kotlin/sfz/cons/l02/Stores.kt", f"{lab}/main/kotlin/sfz/cons/l02/History.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.cons.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 18 tests failed.",
   "Read `History.kt`: `Op` and `Register.step(state, op)`, which says if a recorded answer is possible from a state.",
   "Write `Linearizability.checkKey`: the search over minimal operations, with a `HashSet` of (placed set, state) as the cache. Return the order or the longest prefix, and the step count.",
   "Write `QuorumStore.finishRead`: when `syncReadRepair` is true, put the value on a write quorum with `writeToQuorum`, and answer only after that."
  ],
  "hints": [
   "Sort the operations by start. Then an operation that starts after the earliest unplaced end, and each one after it, is not minimal: stop the loop there.",
   "Clone the placed set before you put it in the cache, or later changes change the key.",
   "In `finishRead`, leave the false case as it is: `StoresTest` checks that the plain quorum store still fails."
  ],
  "done_when": "All 18 tests in `CheckerTest`, `OraclePropertyTest` and `StoresTest` pass."
 },
 "drill": {
  "title": "The search, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `checkKey` for one register: the search over minimal operations with the cache, the longest prefix and the step count. Then compare with the answer.",
  "answer": {"lang": "kotlin", "src": block(CHECKER_SOLUTION, "fun checkKey", "    }"), "file": CHECKER_SOLUTION}
 },
 "recap": [
  "Linearizable means that each operation takes effect at one instant inside its bar, and the instants give the answers of one copy.",
  "A checker searches minimal operations with a cache, and its cost grows with the overlap: 17,117 steps for 8 clients.",
  "A lock, a unique claim and a fact sent on a second channel need linearizable reads.",
  "One leader that serves each read gives it, and follower reads and plain quorums do not. A write-back on each read fixes quorums at twice the read time.",
  "Each linearizable read waits for other copies, and even a CPU gives it up unless the code asks for `volatile`."
 ],
 "quiz": [
  {"q": "A write of `status = 2` runs from 0 to 100 ms. Read A, from 10 to 20 ms, returns 2. Read B, from 30 to 40 ms, returns the old value. Is the history linearizable?",
   "options": ["Yes, each read overlaps the write", "No, B started after A returned 2",
               "Yes, if two copies answered A and B", "No, a read cannot overlap a write"],
   "answer": 1,
   "why": "A read that overlaps a write can return either value only until a read returned the new one. A ended before B started, so B must see 2. Which copy answered is not part of the rule."},
  {"q": "Why does Porcupine split a history by key before the search?",
   "options": ["Linearizability is local, so each key can be checked alone",
               "Keys on two machines cannot affect each other",
               "Sequential consistency is local",
               "The search works on one key only"],
   "answer": 0,
   "why": "Herlihy and Wing proved that a history is linearizable when each object's part of it is. A search per key adds the choices of the keys in place of multiplying them. Sequential consistency is not local, so the trick gives wrong answers there."},
  {"q": "With w = 2, r = 2 and n = 3, a read meets each write quorum. Why can a later read still return an older value?",
   "options": ["The clocks of the replicas drift", "The read quorum is too small",
               "A write still on its way can be on one replica only", "Read repair runs too often"],
   "answer": 2,
   "why": "The overlap covers finished writes. Reader A met the one replica that had the new value, and reader B met the two that did not. On the test Mac, 20 of 1,000 histories failed this way, and a write-back on each read brought the count to 0.",
   "from": "repl-07"},
  {"q": "Checkout saves a payment and then publishes \"payment saved\". The payout service reads a follower and finds nothing. Which fix keeps follower reads?",
   "options": ["Retry the read after one second", "Put the leader's log position in the message, and wait for it",
               "Raise the replication factor", "Use a longer Kafka retention"],
   "answer": 1,
   "why": "The follower waits until it applied the log up to the position in the message, so the read sees the payment. A retry after a fixed time works only while the lag is short. The other two choices do not change the order of the two channels."},
  {"q": "`StoreBufferDemo` gives \"both read 0\" with plain arrays and never with `AtomicIntegerArray`. What does `volatile` give these fields?",
   "options": ["Linearizable reads across machines", "Sequential consistency for those fields",
               "Faster writes", "No order at all, only atomic writes"],
   "answer": 1,
   "why": "The Java language specification puts volatile reads and writes in one total order that agrees with each thread's order. That is sequential consistency for those fields. On the test Mac, plain arrays gave 725,153 to 1,875,577 bad results of 5,000,000, and the atomic array gave 0."}
 ],
 "terms": [
  {"term": "Register", "plain": "A value that clients can read and write, such as the status of one payment."},
  {"term": "Linearizable", "plain": "Each operation takes effect at one instant inside its bar, and the instants give the answers of one copy."},
  {"term": "Linearization point", "plain": "The instant at which an operation seems to take effect. The store never reports it."},
  {"term": "Local property", "plain": "A history has it when the part of each object has it, so a checker can check each key alone."},
  {"term": "Minimal operation", "plain": "An unplaced operation that no other unplaced operation ended before."},
  {"term": "ABD read", "plain": "A quorum read that writes its value back to a write quorum before it answers."},
  {"term": "Store buffer", "plain": "A short queue in a CPU core where writes wait before they reach shared memory."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our quorum store has w + r > n, so it is linearizable.\" Explain in four sentences why not, and what fixes it.",
  "answer": "The overlap rule covers writes that finished. A write that is still on its way can sit on one replica, so one read sees it and a later read misses it. That breaks linearizable: the later read started after the first one saw the new value. The fix is a write-back on each read, which in the lab removed each failure and doubled the mean read time."
 },
 "deeper": {
  "minutes": 10,
  "body": "A timed-out operation is the hard case for a checker. A client that sent a write and never heard back does not know if the write took effect. A checker can give such an operation an open end and let the search place it later or leave it out. Porcupine's page explains its speed-ups and shows the picture it draws for a failed check.\n\nThe Java memory model is chapter 17 of the Java language specification. Section 17.4.5 gives the rule that you use each day: a program with no data races appears sequentially consistent. The lesson \"Testing distributed systems: Jepsen, TLA+ and simulation\" shows how Jepsen records histories from real databases and checks them."
 },
 "sources": [
  {"title": "Herlihy and Wing: Linearizability, a correctness condition for concurrent objects (TOPLAS 1990)", "url": HW},
  {"title": "Lowe: Testing for linearizability", "url": LOWE},
  {"title": "Porcupine: a fast linearizability checker", "url": PORCUPINE},
  {"title": "etcd: performance", "url": ETCD},
  {"title": "Java Language Specification SE 25, chapter 17", "url": JLS}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cons02_stage.py)
from cons02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
