"""Lesson cons-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons03.py

The running examples: six booking clients race for seat 12A through a log (LogDemo), and two coordinators decide
`capture` or `void` for payment pay-77 with Paxos (PaxosDemo). Both are the demos of the lab
(labs/sim/src/demo/kotlin/sfz/cons/l03/demo/). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs and the sources are listed in brief/retrofit/cons-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew :sim:demo -Pmain={main} -q" + (f" -Pargs={args}" if args else "")


def run_box(main, args=None, path=None, extra=None):
    """A try box that runs one demo of the lab (extra: a second command line)."""
    src = demo(main, args) + "\n" + (extra + "\n" if extra else "")
    return {"lang": "bash", "title": "in the labs folder", "src": src, "run": demo(main, args), "file": path}


def block(path, start, end_marker):
    """The lines of a lab file from the line that contains `start` to the first line after it that is `end_marker`."""
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if start in l)
    j = next(n for n in range(i, len(lines)) if lines[n] == end_marker)
    return "\n".join(lines[i:j + 1]) + "\n"


LOG_DEMO = f"{lab}/demo/kotlin/sfz/cons/l03/demo/LogDemo.kt"
PAXOS_DEMO = f"{lab}/demo/kotlin/sfz/cons/l03/demo/PaxosDemo.kt"
PAXOS_SOLUTION = f"{lab}/solution/kotlin/sfz/cons/l03/Paxos.kt"
LOGREG_SOLUTION = f"{lab}/solution/kotlin/sfz/cons/l03/LogRegister.kt"
PMS = "https://lamport.azurewebsites.net/pubs/paxos-simple.pdf"
PML = "https://www.cs.utexas.edu/~lorenzo/corsi/cs380d/papers/paper2-1.pdf"
GL = "https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf"
HERL91 = "https://cs.brown.edu/~mph/Herlihy91/p124-herlihy.pdf"
ZK = "https://www.usenix.org/legacy/event/atc10/tech/full_papers/Hunt.pdf"

# ------------------------------------------------------------------ part 1
S0 = """Give each copy the same commands in the same order, and the copies stay the same with no other talk. A log that each copy reads in one order does that.

A booking service runs as code that takes commands one at a time, such as "give seat 12A to `c2` if nobody has it". The code is deterministic: the same state and the same command give the same result. Code like this is a state machine.

Run three copies on three machines. If each copy starts from the same state and applies the same commands in the same order, each copy ends in the same state. That is state machine replication.

So "keep three copies the same" becomes "deliver the same commands in the same order to three places". That delivery is total order broadcast. It promises two things:

1. If one copy delivers a message, each copy that does not crash delivers it.
2. Each copy delivers the messages in the same order.

Seen from one copy, it is a log: a list that only grows at the end, read from the start.

The plain way to build it is a sequencer: one machine numbers each message and forwards it. Messages overtake each other on the way, so a copy holds message 8 back until it delivered 7.

On the log, a compare-and-set is easy. Each copy applies the same commands in the same order with the same code, so each copy computes the same answer. `LogDemo` runs six clients that race for seat 12A through three copies. On the test Mac, with seed 3:

- `c5` sent first, at 1 ms, and `c2` sent at 4 ms. The command of `c2` reached the sequencer first.
- Each copy applied `c2 c5 c1 c3 c4 c6`, and each copy gave the seat to `c2`.
- Reads that skip the log and read one copy returned a stale value in 2 of 200 histories. Reads through the log: 0 of 200.

Where does it break? At the sequencer. If it crashes, nothing gets a number. If a second sequencer starts while the first is only slow, two copies see two different messages number 8. To replace the sequencer safely, the machines must agree which message is number 8. That is consensus.

Next action: run the box, and check that the three copies applied the same order."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: c2 sends its compare-and-set to the sequencer, then c5 sends its own. The sequencer "
        "gives number 1 to c2 and number 2 to c5 and sends both to each replica, which applies them in that order. c2 hears "
        "got the seat, and c5 hears seat taken.",
        [("c2", "sky"), ("c5", "sky"), (("Sequencer", "Seq."), "mint"), (("Each replica", "Replica"), "lilac")],
        [("call", 0, 2, ("cas: 12A to c2", "cas")), ("call", 1, 2, ("cas: 12A to c5", "cas")),
         ("note", 2, ("1: c2, 2: c5", "1: c2, 2: c5"), "acc"), ("call", 2, 3, ("the log in order", "log")),
         ("reply", 3, 0, ("got the seat", "got it")), ("reply", 3, 1, ("seat taken", "taken"))], wide=wide)

FIG0 = figure(
    "c2 is number 1 in each log, so wins everywhere",
    "The messages of the race for seat 12A, from the top to the bottom, cut to two of the six clients.",
    fig0(True), fig0(False),
    "Seed 3 of `LogDemo` on the test Mac: each of the three copies applied c2 first and gave it the seat.")

# ------------------------------------------------------------------ part 2
S1 = """Consensus, a linearizable compare-and-set, total order broadcast and atomic commit that survives a crash are one problem. A system that solves one of them can build the others.

Consensus means that several nodes decide one value. Each node can propose a value, and all must decide the same one. Gilbert and Lynch state it with three requirements:

1. Agreement: each node outputs the same value.
2. Validity: the value was the input of some node.
3. Termination: each node outputs a value in the end.

The first two are safety: nothing bad ever occurs. Termination is liveness: something good occurs in the end. Without termination, the problem is easy: let one node decide. Its crash then leaves each other node waiting, as the coordinator of two-phase commit did.

The figure shows how the four problems give each other:

- From compare-and-set to consensus: each proposer calls `compareAndExchange(null, myValue)`. Exactly one call finds the register empty. Each proposer decides the value it found, or its own if it found null. That is exercise 6 of the lab.
- From consensus to a log: run one round of consensus for each position of the log.
- From a log to consensus: each node appends its proposal, and the first entry is the decision.
- From consensus to atomic commit: make the commit decision a consensus value of a group, so any member can finish the job. The rule stays: commit only if each participant voted yes.

Not each atomic operation is this strong. Herlihy showed in 1991 that each shared object has a consensus number: the most processes that it can solve consensus for. Plain read and write registers have 1. Fetch-and-add has 2. Compare-and-swap has no limit.

ZooKeeper gives each update an expected version number, which is a compare-and-set. The lesson "Coordination services: ZooKeeper, etcd and KRaft" uses it.

Next action: do the box on paper: build a log from compare-and-set."""

def fig1_wide():
    s = Svg(700, 206, "A map of four problems. Consensus is at the top. A line goes to compare-and-set with the words first "
                      "CAS wins, a line goes to the total order log with the words one round per slot, and a line goes to "
                      "atomic commit with the words the decision is a value.")
    s.card(260, 12, 180, 40, "Consensus", "acc")
    s.card(20, 150, 200, 40, "Compare-and-set", "lilac")
    s.card(260, 150, 180, 40, "Total order log", "lilac")
    s.card(480, 150, 200, 40, "Atomic commit", "lilac")
    s.line(290, 56, 150, 146, "ln-b")
    s.line(350, 56, 350, 146, "ln-b")
    s.line(410, 56, 550, 146, "ln-b")
    s.text(200, 92, "first CAS wins", "cap", "end")
    s.text(340, 124, "one round per slot", "cap", "end")
    s.text(500, 92, "the decision is a value", "cap", "start")
    return s.svg()


def fig1_phone():
    s = Svg(340, 262, "A map of four problems. Consensus is at the top. Compare-and-set gives it when the first CAS wins, a "
                      "total order log is one round per slot, and atomic commit makes the decision a value.")
    s.card(20, 8, 300, 38, "Consensus", "acc")
    s.line(14, 46, 14, 224, "ln-b")
    for i, (name, words) in enumerate([("Compare-and-set", "first CAS wins"), ("Total order log", "one round per slot"),
                                       ("Atomic commit", "decision is a value")]):
        y = 70 + i * 66
        s.line(14, y + 18, 26, y + 18, "ln-b")
        s.card(30, y, 150, 36, name, "lilac", "lbl sm")
        s.text(190, y + 23, words, "cap sm", "start")
    return s.svg()

FIG1 = figure(
    "Solve consensus once, and three problems follow",
    "Four problems and the step that builds one from consensus, or consensus from one. A dotted line joins two problems.",
    fig1_wide(), fig1_phone(),
    "The lab builds the line on the left: `propose` decides from one compare-and-set through the log.")

# ------------------------------------------------------------------ part 3
S2 = """No consensus method can promise to finish when messages can be late without limit and one node can crash. Fischer, Lynch and Paterson proved it in 1985, and the result is called FLP.

The setting is asynchronous: no limit on the time of a message or the speed of a node. Without timing, a crashed node and a slow node look the same. A method that waits for a node can wait forever. A method that goes on without it can go on while the vote of the slow node decided the outcome.

Gilbert and Lynch sum up the proof. For each method that keeps agreement and validity, there is a run with no failures where it never ends.

FLP does not say that safety must break. It says that finishing cannot be promised in that setting. Real systems step outside it:

- Partial synchrony (Dwork, Lynch and Stockmeyer, 1988): the system can be asynchronous for a time, but if it is stable for long enough, consensus ends. Methods use timeouts and accept that a timeout can be wrong.
- Lamport writes in "Paxos Made Simple" that a reliable way to elect a leader must use randomness or real time, for example timeouts. Safety holds whether the election works or not.

`PaxosDemo -Pargs=timing` shows it from the inside. Two proposers and five acceptors, a one-way delay of 1 to 30 ms, so a round trip can take 60 ms. Each line is 1,000 seeded runs, stopped at 2 s. On the test Mac:

1. With a 20 ms timeout and a retry at once, 1 run of 1,000 decided. The proposers gave up on each round before the answers arrived.
2. With a 20 ms timeout and a random wait before each retry, 97 runs decided.
3. From 60 ms, each run decided, in 4.7 to 10.7 rounds on average.
4. In all 8,000 runs, no run chose two values.

The rule of this part: timing can decide if you finish. It must never decide what you decide. The random election timeouts of the lesson "Consensus with Raft" are the same fix as the random wait.

Next action: run the box, and find the column that never changes."""

FIG2 = figure(
    "With a 20 ms timeout, 1 run of 1,000 decides",
    "Runs that decided, of 1,000 for each setting of the timeout and the retry. A round trip takes up to 60 ms.",
    bars([("20 ms, at once", 1, "1", "peach"), ("20 ms, backoff", 97, "97", "peach"), ("40 ms, at once", 477, "477", "sky"),
          ("40 ms, backoff", 1000, "1,000", "mint"), ("60 ms, at once", 1000, "1,000", "mint"),
          ("120 ms, at once", 1000, "1,000", "mint")], 1000,
         "Bar chart of runs that decided, of 1,000: a 20 ms timeout with a retry at once 1, with backoff 97; 40 ms at once "
         "477, with backoff 1,000; 60 ms and 120 ms at once 1,000 each.", 0),
    bars([("20 ms, at once", 1, "1", "peach"), ("20 ms, backoff", 97, "97", "peach"), ("40 ms, at once", 477, "477", "sky"),
          ("40 ms, backoff", 1000, "1,000", "mint"), ("60 ms, at once", 1000, "1,000", "mint"),
          ("120 ms, at once", 1000, "1,000", "mint")], 1000,
         "Bar chart of runs that decided, of 1,000, from 1 with a 20 ms timeout to 1,000 from 60 ms.", 0, wide=False),
    "Run of `PaxosDemo -Pargs=timing` on the test Mac. In each of the 8,000 runs, the count of two values was 0.")

# ------------------------------------------------------------------ part 4 (the video "paxos" sits here)
S3 = """Paxos decides one value in two phases, and a value that a majority accepted stays chosen through any crash. The reason: any two majorities share at least one acceptor.

Leslie Lamport's Paxos has two roles. Proposers want a value chosen. Acceptors, usually 3 or 5 nodes, vote. In the example, proposer P1 wants payment `pay-77` captured, and P2 wants it voided. Each attempt has a ballot number that no other proposer uses: 2.2 is round 2 of P2, and it beats 1.1. Each acceptor keeps two things on disk: the highest ballot it promised, and the last proposal it accepted.

1. Prepare and promise. A proposer sends `prepare(b)`. An acceptor that promised nothing higher promises `b`: it will not accept a lower ballot again. It answers with the last proposal that it accepted.
2. Accept. With promises from a majority, the proposer sends `accept(b, v)`. The value `v` is the value of the highest-numbered accepted proposal in the answers, or its own value if there is none. An acceptor accepts unless it promised a higher ballot.

A value is chosen when a majority accepted it under one ballot. Why does a later proposer keep it? Its phase 1 hears from a majority, and that majority shares an acceptor with the majority that accepted `v`. The rule of the highest number makes it propose `v`. "Paxos Made Simple" gives this proof.

`PaxosDemo` attacks it: three proposers, five acceptors, 20% of messages lost and 10% sent two times, up to two acceptors down at a time. Each line is 500 seeded runs. On the test Mac:

- Paxos as written: 0 runs chose two values.
- Proposers that ignore the promises and push their own value: 114 runs chose two values.
- Acceptors that forget their promises on restart, as if they answered before the write to disk: 36 runs.

One decision takes two round trips. A real system needs a log, so it runs Multi-Paxos. A stable leader runs phase 1 one time for all later positions, and each command then needs phase 2 only. A new leader fills each gap with a "noop" command, as "Paxos Made Simple" describes. Google's lock service Chubby runs on Multi-Paxos, the paper "Paxos Made Live" reports.

Next action: run the box, and predict the three counts of two values first."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: P1 sends accept 1.1 capture to A1 and to A2, then crashes. P2 sends prepare 2.2 to A2, "
        "and A2 answers with a promise that carries 1.1 capture. P2 then sends accept 2.2 capture.",
        [("P1", "sky"), ("A1", "lilac"), (("A2, in both", "A2"), "lilac"), ("P2", "sky")],
        [("call", 0, 1, ("accept 1.1, capture", "accept 1.1")), ("call", 0, 2, ("accept 1.1, capture", "accept 1.1")),
         ("note", 0, "crash", "stone"), ("call", 3, 2, ("prepare 2.2", "prepare 2.2")),
         ("reply*", 2, 3, ("promise, had 1.1 capture", "had capture")),
         ("call", 3, 2, ("accept 2.2, capture", "accept 2.2"))], wide=wide)

FIG3 = figure(
    "A2 is in both majorities, so P2 keeps capture",
    "The messages after P1 got its promises, from the top to the bottom. A3 is in the majority of P2 and is not drawn.",
    fig3(True), fig3(False),
    "With three acceptors, the majorities A1, A2 and A2, A3 share A2. The proof of \"Paxos Made Simple\" uses this overlap.")

# ------------------------------------------------------------------ part 5
S4 = """Consensus costs a majority that runs, a round trip and a disk write for each step, and a timeout that you must choose. Each extra node adds work to each write.

Majorities first. To survive f crashed nodes, you need 2f + 1 nodes: three survive one crash, five survive two. A fourth node buys nothing, because a majority of four is three, so four nodes still survive one crash. The side of a partition with no majority decides nothing.

Round trips and disks next. Single-decree Paxos takes two round trips to a majority for each value, and Multi-Paxos takes one for each command once a leader is stable. Each acceptor writes its promise or its accepted proposal to disk before it answers.

`PaxosDemo -Pargs=cost` counts the messages of one decision: one proposer, no loss, a delay of 1 to 10 ms, 1,000 runs for each line. On the test Mac:

- 3 acceptors: 11.9 messages and 22.2 ms for the full round; 6 messages and 11.0 ms for phase 2 alone.
- 5 acceptors: 19.9 messages, 22.0 ms; 7 acceptors: 27.9 messages, 22.0 ms.
- The time does not grow, because the simulation has no disks and no limit on work, and the proposer waits for the fastest majority.

On real servers, each extra node is more work for the leader on each write. The ZooKeeper paper (USENIX ATC 2010) measured a saturated service. The test Mac did not run it.

| Servers | 3 | 5 | 7 | 9 | 13 |
|---|---|---|---|---|---|
| Writes a second | 21,000 | 18,000 | 14,000 | 12,000 | 8,000 |
| Reads a second | 87,000 | 165,000 | 257,000 | 296,000 | 460,000 |

Reads grow, because each ZooKeeper server answers reads from its own copy, with no atomic broadcast. So those reads can be stale. Writes fall. The paper adds a way to more writes: split the data into many ensembles.

The last cost is the timeout. A long one makes a dead leader a long outage. A short one makes slow round trips look like failures, as the timing box showed.

Use a consensus library that many systems run, such as etcd or ZooKeeper. A failover that you write with a heartbeat and a timeout is not consensus.

Next action: run the box, and compare the messages for 3, 5 and 7 acceptors."""

FIG4 = figure(
    "Each acceptor adds about 4 messages a decision",
    "Messages for one full Paxos decision, by the number of acceptors (mean of 1,000 runs).",
    bars([("3 acceptors", 11.9, "11.9", "sky"), ("5 acceptors", 19.9, "19.9", "sky"), ("7 acceptors", 27.9, "27.9", "sky")],
         30, "Bar chart of messages per decision: 3 acceptors 11.9, 5 acceptors 19.9, 7 acceptors 27.9.", 2),
    bars([("3 acceptors", 11.9, "11.9", "sky"), ("5 acceptors", 19.9, "19.9", "sky"), ("7 acceptors", 27.9, "27.9", "sky")],
         30, "Bar chart of messages per decision: 11.9, 19.9 and 27.9 for 3, 5 and 7 acceptors.", 2, wide=False),
    "Run of `PaxosDemo -Pargs=cost` on the test Mac. The time stayed at 22.0 to 22.2 ms: the simulation has no disks.")

TRY1 = """You have as many linearizable registers as you like, `slot[1]`, `slot[2]` and onward. Each one has `compareAndExchange(expected, new)`, which returns the value before."""

# ------------------------------------------------------------------ the record
L = {
 "id": "cons-03",
 "format": 2,
 "title": "Total order broadcast and the many faces of consensus",
 "minutes": 65,
 "goal": "By the end, you can explain how one log keeps copies the same, and why consensus, compare-and-set and that log are one problem. You can also say what FLP rules out, why Paxos stays safe through a crash, and what consensus costs.",
 "before": [
  {"id": "cons-02", "idea": "Quorums with a write-back give linearizable reads and writes, but no compare-and-set."},
  {"id": "txn-07", "idea": "Two-phase commit blocks when its one coordinator dies after the yes votes."},
  {"id": "dist-07", "idea": "A safety property says that nothing bad occurs; a liveness property says that something good occurs in the end."}
 ],
 "warmup": {
  "q": "Two Paxos proposers and five acceptors run with a timeout of 20 ms, while a round trip can take 60 ms. In 1,000 runs, how many choose two different values?",
  "options": ["About half, because the proposers overtake each other", "0, though almost no run decides at all",
              "All 1,000, because the timeout is too short", "About 20, as with plain quorums"],
  "answer": 1,
  "why": "On the test Mac, `PaxosDemo -Pargs=timing` gave 1 decided run of 1,000 with a retry at once, and 0 runs with two values. Short timeouts stop progress. They never break safety, because the rules of the acceptors do not depend on time."
 },
 "sections": [
  {"h": "Same commands, same order", "body": S0, "figure": FIG0,
   "refs": [{"title": "Gilbert and Lynch: Perspectives on the CAP Theorem (2012), on replicated state machines", "url": GL, "kind": "read"}],
   "try": {"title": "Race six clients for one seat", "minutes": 4,
    "steps": ["Read the top of `LogDemo.kt`: six clients, three copies, delays of 1 to 20 ms.",
              "Predict: can two clients both hear \"got the seat\"? Run the first command of the box.",
              "Run the second command, with seed 7, and read the last two lines of each run."],
    "code": run_box("sfz.cons.l03.demo.LogDemoKt", path=LOG_DEMO, extra=demo("sfz.cons.l03.demo.LogDemoKt", "7")),
    "expect": "```text\nseed 3: six clients race for seat 12A\n   21 ms  c5 sent at 1 ms: seat taken\n   33 ms  c3 sent at 9 ms: seat taken\n   35 ms  c2 sent at 4 ms: got the seat\n   40 ms  c1 sent at 5 ms: seat taken\n   42 ms  c6 sent at 5 ms: seat taken\n   57 ms  c4 sent at 9 ms: seat taken\n  r1 applied c2 c5 c1 c3 c4 c6  ->  seat 12A belongs to c2\n  r2 applied c2 c5 c1 c3 c4 c6  ->  seat 12A belongs to c2\n  r3 applied c2 c5 c1 c3 c4 c6  ->  seat 12A belongs to c2\n\nreads through the log: 0 of 200 histories not linearizable\nreads from the home replica, skipping the log: 2 of 200 histories not linearizable\n```\n\n`c5` heard \"seat taken\" before `c2` heard \"got the seat\": the answers travel apart, and the order is in the log. Seed 7 gave the seat to `c3`, and the same 0 and 2 of 200."}},
  {"h": "Consensus in many disguises", "body": S1, "figure": FIG1,
   "refs": [{"title": "Herlihy: Wait-free synchronization (TOPLAS 1991)", "url": HERL91, "kind": "read"}],
   "try": {"title": "Build a log from compare-and-set", "minutes": 3,
    "steps": [TRY1,
              "On paper, write `append(msg)` in Kotlin. It puts `msg` in the first free slot, also while other clients append.",
              "Say how a copy delivers the log in order, and why two copies never see two messages in slot 5."],
    "expect": "```kotlin\nfun append(msg: String): Int {\n    var i = 1\n    while (true) {\n        val before = slot[i].compareAndExchange(null, msg)\n        if (before == null) return i     // the slot was free: msg is entry i\n        i++                              // another client won slot i: try the next one\n    }\n}\n```\n\nA copy reads `slot[1]`, `slot[2]` and onward, and waits while the next slot is empty. Each slot holds the value of the one compare-and-set that won it, and a linearizable register shows that one value to each reader. So slot 5 holds one message for all copies. A client that crashes after it won a slot still has its message in the log. So a retry must first check if the message is there. This answer is reasoning on paper; the lab does not run it."}},
  {"h": "FLP: no promise to finish", "body": S2, "figure": FIG2,
   "refs": [{"title": "Gilbert and Lynch: Perspectives on the CAP Theorem (2012), section 3", "url": GL, "kind": "read"},
            {"title": "Lamport: Paxos Made Simple (2001), section 2.4", "url": PMS, "kind": "read"}],
   "try": {"title": "Make Paxos stall without breaking it", "minutes": 4,
    "steps": ["Read the comment of `timing` in `PaxosDemo.kt`: two proposers, five acceptors, delays of 1 to 30 ms.",
              "Predict the decided runs for a 20 ms timeout, and the count of two values in each setting.",
              "Run the box."],
    "code": run_box("sfz.cons.l03.demo.PaxosDemoKt", "timing", PAXOS_DEMO),
    "expect": "```text\n2 proposers, 5 acceptors, no loss, one-way delay 1 to 30 ms (a round trip up to 60 ms), give up at 2 s\ntimeout    retry                runs that decided    mean rounds    two values\n20 ms      at once                        1 of 1,000          204.5             0\n20 ms      random backoff                97 of 1,000          169.0             0\n40 ms      at once                      477 of 1,000           93.3             0\n40 ms      random backoff              1000 of 1,000           15.0             0\n60 ms      at once                     1000 of 1,000           10.7             0\n60 ms      random backoff              1000 of 1,000            6.2             0\n120 ms     at once                     1000 of 1,000            5.9             0\n120 ms     random backoff              1000 of 1,000            4.7             0\n```\n\nThe last column is 0 in each line. The output was the same in each run on the test Mac: the runs are seeded."}},
  {"h": "Paxos: two phases, one overlap", "body": S3, "figure": FIG3,
   "refs": [{"title": "Lamport: Paxos Made Simple (2001)", "url": PMS, "kind": "read"},
            {"title": "Chandra, Griesemer and Redstone: Paxos Made Live (2007)", "url": PML, "kind": "read"}],
   "try": {"title": "Break the rule, break the disk", "minutes": 4,
    "steps": ["Read the top of `PaxosDemo.kt`: three proposers, five acceptors, lost and repeated messages, crashes.",
              "The second setup drops the rule of the highest number. The third makes acceptors forget on restart. Predict the three counts of two values.",
              "Run the box."],
    "code": run_box("sfz.cons.l03.demo.PaxosDemoKt", path=PAXOS_DEMO),
    "expect": "```text\n3 proposers (capture, void, refund), 5 acceptors, 20% of messages lost, 10% duplicated,\nup to 2 acceptors down at a time, all but one proposer crash early\n\nPaxos as written\n  runs where someone learned a decision: 500 of 500\n  runs where two different values were chosen: 0\n  rounds per run: mean 7.8, max 43\n\nproposers ignore the promises and push their own value\n  runs where someone learned a decision: 500 of 500\n  runs where two different values were chosen: 114\n  rounds per run: mean 7.8, max 43\n\nacceptors forget their promises when they restart\n  runs where someone learned a decision: 500 of 500\n  runs where two different values were chosen: 36\n  rounds per run: mean 7.7, max 43\n```\n\nAn acceptor that promised 2.2 and lost the promise can accept an older ballot again, so two majorities stop sharing what they know."}},
  {"h": "What consensus costs", "body": S4, "figure": FIG4,
   "refs": [{"title": "Hunt et al.: ZooKeeper, wait-free coordination for Internet-scale systems (USENIX ATC 2010)", "url": ZK, "kind": "read"}],
   "try": {"title": "Count the messages a decision", "minutes": 3,
    "steps": ["Read the comment of `cost` in `PaxosDemo.kt`: one proposer, 3, 5 and 7 acceptors.",
              "Predict: do more acceptors make one decision slower?",
              "Run the box."],
    "code": run_box("sfz.cons.l03.demo.PaxosDemoKt", "cost", PAXOS_DEMO),
    "expect": "```text\none proposer, no loss, one-way delay 1 to 10 ms, 1,000 runs per line\nacceptors         messages    phase 2 only      ms, whole round     ms, phase 2 only\n3                     11.9               6                 22.2                 11.0\n5                     19.9              10                 22.0                 11.0\n7                     27.9              14                 22.0                 10.9\n```\n\nThe messages grow by about 4 for each acceptor, a little less because the run stops when the decision is learned. Phase 2 alone takes half the messages and half the time."}}
 ],
 "analogy": "Picture the café notebook copied at three branches. The head clerk numbers each line, and each branch copies the lines in number order: that is the log. When the head clerk is gone, the branch clerks must agree which line is number 8. Each clerk keeps two notes in a notebook: the highest request number promised, and the last line written. Two groups of two clerks out of three always share one clerk, so a new manager always hears about a line that a majority wrote. The picture breaks on timing: a real clerk can see that a colleague is ill, and a node sees only messages that can be late.",
 "in_your_world": "You use consensus each time a service takes a lock or a lease from etcd or ZooKeeper. A distributed log that elects a controller does it too. Search your code for a failover or a leader election that uses only a heartbeat and a timeout. Replace it with a lease from a consensus system, and stamp each write with its fencing token.",
 "mistake": "The usual mistake is a leader election on a heartbeat and a timeout: \"no heartbeat for 10 seconds, so I am the leader now\". It works in each test, because in tests the old leader is dead. In production the old leader was only paused, and it comes back, so two nodes act as leader. Take the leadership from a consensus system. Stamp each write with the number that it gives you, as in the lesson \"Leases, locks and fencing tokens\".",
 "worked": {
  "title": "Decide capture or void for pay-77, safely",
  "steps": [
   {"say": "Write the safety property first, and what threatens it.", "lang": "text",
    "code": "property: each service that learns the outcome of pay-77 learns the same outcome\nthreats:  a coordinator crash, a second coordinator, lost messages"},
   {"say": "The tempting design: whoever finds no decision writes one. Two coordinators can both find none and write two outcomes. That is check-then-act.", "lang": "text",
    "code": "coordinator A: get decision -> none      coordinator B: get decision -> none\ncoordinator A: put capture               coordinator B: put void      -> two outcomes"},
   {"say": "Replace it with consensus in its compare-and-set form: one compare-and-set on a linearizable register, and use the value it reports. This is `propose` from the lab solution.", "lang": "kotlin",
    "code": block(LOGREG_SOLUTION, "fun propose(", "    register.compareAndExchange(client, null, value) { before -> done(before ?: value) }   // first CAS in the log wins")},
   {"say": "Check it with the test. `LogRegisterTest` has the test `consensus from compare-and-set - every proposer gets the same decision`, and it passed with the reference answer on the test Mac.", "lang": "text",
    "code": "LogRegisterTest: 6 tests, 0 failures"},
   {"say": "In production, take the register from a system that already runs consensus, and write down what you rely on.", "lang": "text",
    "code": "decision of pay-77: one compare-and-set on a consensus-backed store\nretry: read the decision, never write a second one"}
  ]
 },
 "lab": {
  "title": "Paxos on a hostile network, and a register on a log",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/cons/l03/Paxos.kt", f"{lab}/main/kotlin/sfz/cons/l03/LogRegister.kt", f"{lab}/main/kotlin/sfz/cons/l03/Sim.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.cons.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 17 tests failed.",
   "Write `Acceptor.onPrepare` and `onAccept` (exercise 1): promise or accept, unless you promised a higher ballot.",
   "Write `chooseValue` and `Proposer.onPromise` (exercise 2), then `Proposer.onAccepted` (exercise 3). `PaxosTest` and `PaxosPropertyTest` check them.",
   "Write `Replica.apply` and `LogRegister.submit` (exercises 4 and 5): the state machine, and the callback before the broadcast.",
   "Write `propose` (exercise 6): one `compareAndExchange`, then decide from the value before it."
  ],
  "hints": [
   "An equal ballot is not a reject: a message can arrive two times, and the duplicate must get the same answer.",
   "In `onPromise`, ignore other ballots and count each acceptor one time. Return the Accept only at the first majority.",
   "`Replica.apply` always returns the value before the command, also when the compare-and-set does not swap."
  ],
  "done_when": "All 17 tests in `PaxosTest`, `PaxosPropertyTest` and `LogRegisterTest` pass."
 },
 "drill": {
  "title": "The Paxos rules, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the two handlers of the acceptor and the value rule of the proposer. For each line, say what breaks if you drop it. Then compare with the answer.",
  "answer": {"lang": "kotlin", "src": block(PAXOS_SOLUTION, "class Acceptor(val id: Int)", "}") + "\n" + block(PAXOS_SOLUTION, "fun chooseValue(", "    promises.filter { it.accepted != null }.maxByOrNull { it.accepted!! }?.value ?: own"), "file": PAXOS_SOLUTION}
 },
 "recap": [
  "State machine replication keeps copies the same with one log in one order, and a single sequencer is the weak point.",
  "Consensus, a linearizable compare-and-set, total order broadcast and atomic commit build each other.",
  "FLP: with no timing limit and one crash, no method can promise to finish; timeouts give progress and never safety.",
  "Paxos keeps a chosen value because two majorities share an acceptor and the proposer adopts the highest-numbered value.",
  "Consensus costs 2f + 1 nodes, a round trip and a disk write for each step, and a timeout; more nodes mean fewer writes."
 ],
 "quiz": [
  {"q": "Three copies of a booking service apply one log. Two clients send a compare-and-set for seat 12A at almost the same moment. What decides the winner?",
   "options": ["The client that sent first", "The position of the commands in the log",
               "The copy that answers first", "The clock of each copy"],
   "answer": 1,
   "why": "Each copy applies the same commands in the same order, so the first command in the log wins on each copy. In `LogDemo` seed 3, `c5` sent first and `c2` won, because the command of `c2` reached the sequencer first."},
  {"q": "A proposer has promises from a majority. One promise reports an accepted proposal 1.1 `capture`, and the others report nothing. The proposer wants `void`. What must it propose?",
   "options": ["void, because it holds the higher ballot", "capture, the value of the highest-numbered accepted proposal",
               "Nothing, it must start a new round", "void, unless a majority reported capture"],
   "answer": 1,
   "why": "The rule takes the value of the highest-numbered accepted proposal in the answers. `capture` can already be chosen by a majority that this majority overlaps. Without the rule, 114 of 500 runs of `PaxosDemo` chose two values."},
  {"q": "What does FLP prove about etcd, which agrees with Raft on three nodes?",
   "options": ["etcd can choose two values in rare cases", "etcd can stall while the network is slow, and never decides two values",
               "etcd needs synchronized clocks to be safe", "etcd works only by luck"],
   "answer": 1,
   "why": "FLP is about finishing, not about being correct. Methods such as Paxos and Raft keep safety in any timing and use timeouts only for progress. In `PaxosDemo -Pargs=timing`, short timeouts stopped progress, and no run of 8,000 chose two values."},
  {"q": "Why does two-phase commit block when its coordinator dies, and how does consensus help?",
   "options": ["The participants lose their locks; consensus adds locks",
               "One node holds the decision; with consensus, a group holds it and any member can finish",
               "The votes are lost; consensus sends them again",
               "It does not block; consensus only makes it faster"],
   "answer": 1,
   "why": "In two-phase commit the decision lives only in the log of the coordinator, so the participants in doubt wait for it. Make the decision a consensus value of a group, and a majority of that group can still read and finish it.",
   "from": "txn-07"},
  {"q": "A team runs ZooKeeper on 3 servers and adds 4 more to get more writes a second. What occurs?",
   "options": ["Writes double", "Writes stay the same", "Writes fall, and reads rise", "Reads fall, and writes rise"],
   "answer": 2,
   "why": "Each write goes through the leader and needs a majority, so more servers mean more work for each write. The ZooKeeper paper measured 21,000 writes a second on 3 servers and 14,000 on 7. Reads rose from 87,000 to 257,000, because each server answers reads from its own copy."}
 ],
 "terms": [
  {"term": "State machine replication", "plain": "Copies that start from the same state and apply the same commands in the same order end in the same state."},
  {"term": "Total order broadcast", "plain": "Each copy that does not crash delivers each message, and all copies deliver them in the same order: a log."},
  {"term": "Consensus", "plain": "Several nodes decide one value: all decide the same, the value was proposed, and each node decides in the end."},
  {"term": "Consensus number", "plain": "The most processes for which a shared object can solve consensus."},
  {"term": "FLP", "plain": "With no limit on timing and one crash, no consensus method can promise to finish."},
  {"term": "Ballot", "plain": "The number of one Paxos attempt, unique to its proposer; a higher ballot wins."},
  {"term": "Multi-Paxos", "plain": "A stable leader runs phase 1 one time, then each command of the log needs phase 2 only."},
  {"term": "Chosen", "plain": "A value that a majority of acceptors accepted under one ballot. It never changes after that."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to build failover with a heartbeat: \"if the leader is silent for 10 seconds, the standby takes over.\" Explain in four sentences what can go wrong and what to use.",
  "answer": "A silent leader can be paused, not dead, and when it comes back two nodes act as leader. A cut in the network can also leave one leader on each side. Consensus prevents this, because a new leader needs a majority, and two majorities share a node that knows about the old one. Take the leadership as a lease from etcd or ZooKeeper, and stamp each write with its fencing token."
 },
 "deeper": {
  "minutes": 10,
  "body": "Lamport first told Paxos as the story of a parliament in \"The Part-Time Parliament\" (ACM TOCS, 1998). \"Paxos Made Simple\" restates it in a few pages, with Multi-Paxos and the noop commands that fill gaps. \"Paxos Made Live\" is Google's account of the work to turn the algorithm into the log behind Chubby. It covers disk corruption, leases for the leader, snapshots and changes of the members.\n\nHerlihy's paper on wait-free synchronization ranks shared objects by consensus number. An object with consensus number n can build any shared object for n processes. The lesson \"Consensus with Raft\" builds the skeleton of this lesson into a log that you can run."
 },
 "sources": [
  {"title": "Lamport: Paxos Made Simple (2001)", "url": PMS},
  {"title": "Gilbert and Lynch: Perspectives on the CAP Theorem (2012)", "url": GL},
  {"title": "Chandra, Griesemer and Redstone: Paxos Made Live (2007)", "url": PML},
  {"title": "Herlihy: Wait-free synchronization (TOPLAS 1991)", "url": HERL91},
  {"title": "Hunt et al.: ZooKeeper (USENIX ATC 2010)", "url": ZK}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cons03_stage.py)
from cons03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
