"""Lesson dist-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist08.py

The running example: the primary-backup protocol of the lab (n1 primary, n2 backup, one client), run in the seeded
simulator of labs/sim/src/*/sfz/dist/l08/, and the election of the lesson on system models. Each number and each output
in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The simulator is
seeded, so each run of a demo gives the same output; only the times of the state-space demo and of the search change.
The runs are listed in brief/retrofit/dist-08.md. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, bars, figure

lab = "labs/sim/src"
AWS = "https://lamport.azurewebsites.net/tla/formal-methods-amazon.pdf"
NEAT = "https://www.usenix.org/system/files/osdi18-alquraan.pdf"
FDB = "https://www.foundationdb.org/files/fdb-paper.pdf"
TB = "https://docs.tigerbeetle.com/concepts/safety/"
JTB = "https://jepsen.io/analyses/tigerbeetle-0.16.11"
CHAOS = "https://principlesofchaos.org/"
TOXI = "https://java.testcontainers.org/modules/toxiproxy/"
P = "https://p-org.github.io/P/"
GALERA = "https://jepsen.io/analyses/mariadb-galera-cluster-12.1.2"


def demo(main, args=None, name="DstDemo.kt", pkg="l08"):
    a = f" -Pargs='{args}'" if args else ""
    cmd = f"./gradlew :sim:demo -Pmain=sfz.dist.{pkg}.demo.{main}{a} --console=plain -q"
    return {"lang": "bash", "title": "from the labs folder", "src": cmd + "\n", "run": cmd,
            "file": f"{lab}/demo/kotlin/sfz/dist/{pkg}/demo/{name}"}


# ------------------------------------------------------------------ part 1
S0 = """Search schedules and faults on purpose. A test that passes 500 times tried 500 schedules near the common case. A bug in a distributed system hides in a rare one.

A schedule is the exact order and timing of each event in one run: each message, each crash, each pause. Most bugs of distributed systems need one schedule: a message that arrives just after a timeout, or a pause that ends just after a takeover.

Not measured here. Source: the papers.

- Amazon (Newcombe and others, 2014) describe a DynamoDB bug whose shortest error trace had 35 high-level steps.
- Alquraan and others (OSDI 2018) studied 136 failures from network partitions in 25 widely used systems. Most were catastrophic: data loss, data corruption, broken locks.
- In that study, 88% of the failures needed only one isolated node, and 62% were deterministic. Their tool NEAT found 32 new failures in seven systems.

The lab has a small example. n1 is the primary. It takes each write from the client, copies it to n2, and acknowledges the write when n2 confirms. If n2 hears nothing from n1 for 100 ms, it takes over. Each message takes 1 to 10 ms, and each run has at most one fault on n1: a pause, a cut link or a crash.

The box searches seeds until a run loses an acknowledged write. On the test Mac, seed 4 failed after 576 events. A cut link made n2 take over, and n2 acknowledged write 20. Then the link healed, and an old copy of value 19 from n1 arrived and overwrote it. The replay of seed 4 gave the same 190 trace lines.

The rest of the lesson takes the layers of testing in turn. Model checkers check the design, simulation checks the code, and Jepsen checks the running system. Fault injection, chaos experiments and property tests check smaller parts.

Next action: run the box, and predict which kind of fault breaks the protocol first."""

def fig0(wide):
    return sequence(
        "Sequence of seed 4 with the client, n1 and n2. At 809 ms the link from n1 to n2 is cut, and n2 takes over. "
        "n1 sends a copy of value 19, which is dropped. The client writes 20 to n2, and n2 acknowledges it. The link heals, "
        "and at 1013 ms a late copy of 19 from n1 reaches n2 and overwrites 20.",
        [("client", "sky"), ("n1", "sky"), ("n2", "sky")],
        [("note", 1, ("809: link to n2 cut", "809: link cut"), "stone"),
         ("call", 0, 2, ("976: write 20", "976: write 20")),
         ("reply", 2, 0, ("984: ack 20", "984: ack 20")),
         ("note", 2, ("984: link healed", "984: healed"), "stone"),
         ("call*", 1, 2, ("1013: late copy of 19 lands", "1013: old 19"))], wide=wide)

FIG0 = figure(
    "A copy from before the cut overwrote write 20",
    "The last events of seed 4, from the top to the bottom, in simulated milliseconds.",
    fig0(True), fig0(False),
    "`DstDemo` on the test Mac: seed 4, fault Cut(at=809, forMs=175). After 1013 ms, n2 holds 19, and write 20 was acknowledged.")

# ------------------------------------------------------------------ part 2
S1 = """Check the design with a model checker before you write the code. It visits each state of a small model and returns the shortest list of steps that breaks a rule.

The explorer of the lesson on system models is a model checker. TLA+ is the language that real teams use, by Leslie Lamport. You describe the design as variables, a start state and actions, and TLC, its model checker, explores each reachable state of a small version.

Here is the election of that lesson in TLA+. It is a sketch of two actions and the rule, not a complete spec:

```text
Vote(v, c) ==                               \\* node v votes for candidate c
    /\\ up[v] /\\ votedFor[v] = Nil
    /\\ votedFor' = [votedFor EXCEPT ![v] = c]
    /\\ votes' = [votes EXCEPT ![c] = @ \\cup {v}]
    /\\ UNCHANGED up

Restart(v) ==                               \\* vote kept in memory only
    /\\ votedFor' = [votedFor EXCEPT ![v] = Nil]
    /\\ UNCHANGED <<up, votes>>
```

`/\\` means "and". A name with a tick, `votedFor'`, is the value after the step. `Restart` wipes the memory of the vote, so `Vote(n2, n1)`, `Restart(n2)`, `Vote(n2, n3)` gives two leaders. TLC was not run for this lesson. The lab explorer does the same search in Kotlin.

Not measured here. Source: the Amazon paper of 2014. Amazon used TLA+ on 10 large systems, with 7 teams. Engineers from entry level to Principal got useful results in 2 to 3 weeks. P, the other language at Amazon, models a system as communicating state machines. Its tool PObserve checks service logs against P specifications.

A model checker has two limits:

1. The state space grows fast. On the test Mac, the fixed election grew from 268 states (3 nodes, 1 crash) to 151,320 (5 nodes, 2 crashes).
2. The model is not the code. The design can be correct while the Kotlin has a bug.

Next action: run the box, and guess the states of 5 nodes with 2 crashes before it prints."""

ROWS1 = [("3 nodes, 0 crashes", 36, "36", "sky"), ("3 nodes, 1 crash", 268, "268", "sky"),
         ("3 nodes, 2 crashes", 940, "940", "sky"), ("5 nodes, 0 crashes", 2916, "2,916", "sky"),
         ("5 nodes, 1 crash", 31060, "31,060", "sky"), ("5 nodes, 2 crashes", 151320, "151,320", "sky")]
L1 = ("Bars of the reachable states of the fixed election: 36, 268 and 940 for 3 nodes with 0, 1 and 2 crashes; "
      "2,916, 31,060 and 151,320 for 5 nodes. The bars for 3 nodes are almost too short to see.")
FIG1 = figure(
    "Two more nodes give 80 to 160 times the states",
    "Reachable states of the fixed election, crash-recovery, explored in full. One bar is one model size.",
    bars(ROWS1, 151320, L1, 5), bars(ROWS1, 151320, L1, 5, wide=False),
    "`ExploreDemo grow` on the test Mac, three runs, same counts. One more crash multiplies the states by 3.5 to 11.")

# ------------------------------------------------------------------ part 3
S2 = """Run the real code in a fake world that a seed controls. Then each failing run is a seed, and the seed replays the failure exactly.

That is deterministic simulation testing. Each choice that can differ between two runs goes through two things:

1. A random number generator started from the seed. It decides each message delay, each fault and each moment of a crash.
2. A virtual clock that only the simulator moves. Nothing sleeps: the clock jumps to the next event.

Check the rule after each event. On the test Mac, the box replayed seed 36 two times, and the two outputs were the same byte for byte. In seed 36, n1 pauses at 340 ms for 172 ms. At 440 ms, n2 promotes itself, and at 515 ms it acknowledges write 10. At 520 ms, n1 wakes, still believes that it is the primary, and its old copy of value 9 overwrites value 10.

Crashes alone never break this protocol: a node that stops for good never comes back to do damage. The fix is the fencing token of the lesson on leases. An epoch is a number that each new primary raises and an old primary cannot match.

The default demo ran 10,000 seeds, 15,000 simulated seconds, in 2,282 to 2,310 ms of real time over three runs. The fixed protocol with epochs had 0 failures on the same seeds.

Not measured here. Source: the FoundationDB paper (SIGMOD 2021). FoundationDB was built for simulation, and its code adds rare delays and errors on purpose, "buggification". CloudKit ran it for more than 0.5M disk years without a single data corruption event. The paper also names the limits: simulation cannot reliably find performance problems or test third-party libraries.

Not measured here. Source: the TigerBeetle docs on safety. Its simulator, the VOPR, runs at 1000x speed on 1024 cores, all day.

Next action: run the box two times, and find the event 8 ms before the damage."""

def fig2_(wide):
    return flow(
        "Flow of deterministic simulation in four stages: a seed starts the random number generator, the generator fills "
        "a queue of events in virtual time, the real protocol code runs one event at a time, and the rule is checked "
        "after each event. A failure is reported as its seed.",
        [("seed 36", ("one number", "one number per run"), "sky"),
         ("generator", ("delays, faults", "each delay and fault"), "sky"),
         ("event queue", ("virtual clock", "virtual clock jumps"), "lilac"),
         ("real code", ("check each event", "rule checked after each"), "acc")], wide=wide)

FIG2 = figure(
    "One seed decides each choice of a run",
    "The parts of the lab simulator, from left to right. The code under test is the real protocol.",
    fig2_(True), fig2_(False),
    "`DstDemo seed 36` on the test Mac: two runs printed the same 66 lines, with the violation at 520 ms.")

# ------------------------------------------------------------------ part 4
S3 = """Test the running system from outside, and judge it only by what its clients saw. Jepsen does this with real programs, real machines and a real network.

A Jepsen test has four parts:

1. A generator makes reads and writes for many clients at once.
2. A nemesis causes faults: it splits the network, kills and pauses processes, and changes clocks.
3. A history records each operation two times: when it starts, and when it ends as ok, fail or info.
4. A checker asks if any order of the operations fits the promise of the database.

Info means that the client cannot tell, as after a timeout in the lesson on partial failure. Elle is the checker of Jepsen for transactions. It infers which transaction came before which, and looks for a loop: A before B and B before A.

A history shows only what clients saw. The box runs the naive protocol on 10,000 seeds and checks two ways. On the test Mac, 1,559 runs lost an acknowledged write in the check after each event. The history of the client showed it in only 883 runs. In the rest, a newer write covered the damage before any read. This is why a Jepsen test usually heals the network at the end and reads all data back.

Not measured here. Source: the Jepsen report on TigerBeetle 0.16.11 (June 2025). TigerBeetle has a large simulator, and Jepsen still found two safety issues and seven client and server crashes. One was missing results for queries with multiple predicates, a bug that "went undetected by all four TigerBeetle fuzzers". One crash came from a single flipped bit in padding. The VOPR corrupted whole sectors, so the checksum failed and repair ran, and the padding check was never reached.

The report credits the simulation for much of the robustness of TigerBeetle. It also repeats a rule: tests "prove the presence of bugs, but not their absence."

Next action: run the box, and predict which count is larger."""

ROWS3 = [("lost a write (check after each event)", 1559, "1,559", "sky"),
         ("visible in the client history", 883, "883", "sky")]
L3 = ("Two bars over 10,000 seeds of the naive protocol: 1,559 runs lost an acknowledged write in the check after each "
      "event, and the client history showed the loss in 883 of them.")
FIG3 = figure(
    "The client saw 883 of 1,559 lost writes",
    "Runs of the naive protocol, out of 10,000 seeds. One bar is one way to check.",
    bars(ROWS3, 1559, L3, 1), bars(ROWS3, 1559, L3, 1, wide=False),
    "`DstDemo history` on the test Mac. A newer write covered the damage in the other 676 runs.")

# ------------------------------------------------------------------ part 5
S4 = """Add the small layers that run on each change: fault injection, property tests, and, on the live system, chaos experiments. Each one checks something that the others cannot.

Fault injection puts a bad network between your code and a real dependency. Toxiproxy is a proxy that passes the bytes on, slowly or not at all when told to. Testcontainers has a module for it. Not measured here. Source: the Testcontainers docs show `org.testcontainers:testcontainers-toxiproxy:2.0.5` with the image `ghcr.io/shopify/toxiproxy:2.5.0`. No lab of this course uses it.

A test adds a toxic, such as a delay on each reply, and checks your code. Does the timeout fire? Does the retry send the same idempotency key? You pick one fault at a time, which is its strength and its limit.

Property-based testing makes up the inputs. You state a property, such as "no acknowledged write is ever lost", and the library tries many cases. When one fails, it shrinks it to a smaller case that still fails. In the lab, jqwik 1.10.2 makes up the fault itself. On the test Mac, it shrank a failure to `Pause(at=100, forMs=125)`: just longer than the 100 ms timeout of n2.

Chaos engineering runs experiments on the live system. Not measured here. Source: the Principles of Chaos Engineering.

1. Define a steady state, a number that shows normal behavior, such as payments each minute.
2. Predict that it holds in a control group and in an experimental group.
3. Cause one real-world event in the experimental group, keep the blast radius small, and compare.

It is the only layer that tests the alarms and the people who respond.

| Method | Checks | Misses |
|---|---|---|
| TLA+, P | The design, in each schedule of a small model | Bugs in the code; bugs that need a bigger model |
| Deterministic simulation | The real code, in replayable runs | Faults that nobody put in the simulator |
| Jepsen and Elle | The real system, under real faults | Damage that no client saw |
| Property tests | One part, on made-up inputs | Problems between parts |
| Fault injection, chaos | Your code and your people, under one fault | Rare combinations of faults |

Next action: run the property test of the box before you fix the lab, and read the shrunk fault."""

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-08",
 "format": 2,
 "title": "Testing distributed systems: Jepsen, TLA+ and simulation",
 "minutes": 60,
 "goal": "By the end, you can say which bugs each kind of test for a distributed system finds and misses. You also build a seeded simulator that finds a lost write, replays it, and checks the fix over thousands of runs.",
 "before": [
  {"id": "dist-07", "idea": "A proof or a test holds only for the faults of its system model, and the explorer finds the shortest failing run."},
  {"id": "dist-05", "idea": "A fencing token is a number that grows with each new holder, and the store refuses a lower one."}
 ],
 "warmup": {
  "q": "A primary-backup protocol passes 500 runs of its test on the build server. Each run uses real threads and real time. What does that show?",
  "options": ["The protocol is correct under the faults of the test", "500 schedules near the common case passed, and none of them can be replayed",
              "Nothing at all, because tests cannot show anything", "The protocol is correct, but slow"],
  "answer": 1,
  "why": "Real threads and real time give whichever schedule happens. A bug that needs one exact timing can hide from all 500 runs. On the test Mac, the seeded search needed only 5 seeds to find a lost write, and each failing seed replays."
 },
 "sections": [
  {"h": "500 passing runs prove little", "body": S0, "figure": FIG0,
   "refs": [{"title": "Newcombe and others, Use of Formal Methods at Amazon Web Services (2014)", "url": AWS, "kind": "read"},
            {"title": "Alquraan and others, An Analysis of Network-Partitioning Failures in Cloud Systems (OSDI 2018)", "url": NEAT, "kind": "read"}],
   "try": {"title": "Search seeds for the lost write", "minutes": 4,
    "steps": ["Predict: is the first failure a crash, a pause or a cut link?",
              "Run the demo from the `labs` folder with the command of the box.",
              "Read the last events. Find the message that did the damage, and when n1 sent it."],
    "code": demo("DstDemoKt"),
    "expect": "```text\nSearching seeds 0 to 9,999 for a run where the naive protocol loses an acknowledged write...\nseed 4 fails after 576 events. Fault: Cut(at=809, forMs=175)\n  at 1013 ms n2 is the primary and holds 19, but write 20 was acknowledged\n\nThe last events before it (heartbeats left out):\n    949  n1 -> n2 Replicate(op=37, value=19, epoch=1)  DROPPED (link cut)\n    976  client -> n2 Write(op=39, value=20)\n    984  link n1-n2 healed\n    984  n2 -> client Ack(op=39)\n   1013  n1 -> n2 Replicate(op=37, value=19, epoch=1)\n   1013  VIOLATION: at 1013 ms n2 is the primary and holds 19, but write 20 was acknowledged\n\nReplaying seed 4: 190 trace lines, identical to the first run: true\n\nThe fixed protocol (epochs) on the same 10,000 seeds: 0 failures.\nThat was 15,000 simulated seconds in 2,290 ms of real time.\n```\n\nThe output is trimmed. A cut link was first, not a crash. n1 sent the copy of 19 before 949 ms, and it kept retrying it until the link healed. Only the last line of real time changes from run to run."}},
  {"h": "Model checking the design with TLA+", "body": S1, "figure": FIG1,
   "refs": [{"title": "Newcombe and others, Use of Formal Methods at Amazon Web Services (2014)", "url": AWS, "kind": "read"},
            {"title": "The P language", "url": P, "kind": "docs"}],
   "try": {"title": "Watch the state space grow", "minutes": 3,
    "steps": ["Guess the states of 5 nodes with 2 crashes. 3 nodes with 1 crash have 268.",
              "Run the demo. It explores the fixed election in full.",
              "Find which grows the states faster: one more crash, or two more nodes."],
    "code": demo("ExploreDemoKt", "grow", "ExploreDemo.kt", "l07"),
    "expect": "```text\nThe fixed election (votes on disk before replying), crash-recovery, explored in full:\n\nnodes  crashes     states      time\n    3        0         36     22 ms\n    3        1        268      7 ms\n    3        2        940      9 ms\n    5        0      2,916     20 ms\n    5        1     31,060    114 ms\n    5        2    151,320    508 ms\n```\n\nTwo more nodes multiply the states by 80 to 160, and one more crash by 3.5 to 11. Over three runs on the test Mac, the counts stayed the same, and the last row took 493 to 521 ms. The first row pays for the JVM warm-up."}},
  {"h": "Deterministic simulation of real code", "body": S2, "figure": FIG2,
   "refs": [{"title": "Zhou and others, FoundationDB (SIGMOD 2021)", "url": FDB, "kind": "read"},
            {"title": "TigerBeetle: Safety", "url": TB, "kind": "docs"}],
   "try": {"title": "Replay seed 36", "minutes": 3,
    "steps": ["Run the demo two times, and compare the two outputs.",
              "Find the event where the damage happens.",
              "Find the message that caused it, sent 8 ms earlier."],
    "code": demo("DstDemoKt", "seed 36"),
    "expect": "Both runs print the same 66 lines. The part from the pause on:\n\n```text\n  340  n1 PAUSED until 512\n  440  n2: heard nothing from n1 for 100 ms: promoting myself\n  440  n2: registry: clients now go to n2\n  472  client -> n2 Write(op=17, value=9)\n  481  n2 -> client Ack(op=17)\n  493  client -> n2 Read(op=18)\n  495  n2 -> client ReadOk(op=18, value=9)\n  506  client -> n2 Write(op=19, value=10)\n  512  n2 -> n1 ReplicateOk(op=17, epoch=1)\n  512  client -> n1 Write(op=17, value=9)\n  512  client -> n1 Write(op=17, value=9)\n  514  n1 -> client Ack(op=17)\n  515  n2 -> client Ack(op=19)\n  520  n1 -> n2 Replicate(op=17, value=9, epoch=1)\n  520  VIOLATION: at 520 ms n2 is the primary and holds 9, but write 10 was acknowledged\n```\n\nThe damage is at 520 ms. It comes from the retry of write 17 that reached the paused n1, and n1 ran it when it woke at 512 ms."}},
  {"h": "Jepsen and Elle test from outside", "body": S3, "figure": FIG3,
   "refs": [{"title": "Jepsen: TigerBeetle 0.16.11", "url": JTB, "kind": "read"}],
   "try": {"title": "Check the client history", "minutes": 3,
    "steps": ["Predict which count is larger: the check after each event, or the client history.",
              "Run the demo.",
              "In the history, find the read that shows the lost write."],
    "code": demo("DstDemoKt", "history"),
    "expect": "```text\nNaive protocol, 10,000 seeds:\n  runs that lost an acknowledged write (god's-eye check after every event): 1,559\n  of those, runs where the client's own history shows it (a stale read):    883\n\nSeed 10 (Cut(at=244, forMs=216)), the client's history around the first stale read:\n   op  kind  value  invoked  completed  attempts\n   13  write     7   421 ms     432 ms         1\n   14  read      7   437 ms     450 ms         1\n   15  write     8   455 ms     463 ms         1\n   16  read      6   468 ms     478 ms         1\n   17  write     9   483 ms     491 ms         1\n  checker: read 16 returned 6 after write 8 was acknowledged\n```\n\nThe output is trimmed. Read 16 returned 6 after writes 7 and 8 were acknowledged, so both were lost."}},
  {"h": "Fault injection, chaos, property tests", "body": S4,
   "no_figure": "The part compares five methods on the same two properties, what each checks and what it misses, so a table answers it. The faults in the part have no order or place to draw.",
   "refs": [{"title": "Principles of Chaos Engineering", "url": CHAOS, "kind": "read"},
            {"title": "Testcontainers: Toxiproxy module", "url": TOXI, "kind": "docs"}],
   "try": {"title": "Let jqwik shrink the bug", "minutes": 3,
    "steps": ["Before you fix `PrimaryBackup`, run the property test of the box.",
              "Read the shrunk fault in the failure.",
              "Compare the pause with the 100 ms that n2 waits before it takes over."],
    "code": {"lang": "bash", "title": "from the labs folder", "src": "./gradlew :sim:test --tests 'sfz.dist.l08.NoLostWritePropertyTest' --console=plain\n",
             "run": "./gradlew :sim:test --tests 'sfz.dist.l08.NoLostWritePropertyTest' --console=plain"},
    "expect": "One run on the test Mac (jqwik picks its own cases, so your seeds and numbers differ):\n\n```text\nNoLostWritePropertyTest > with your protocol no acknowledged write is ever lost FAILED\n    org.opentest4j.AssertionFailedError: [seed 1, Pause(at=100, forMs=125)]\n    expected: null\n     but was: \"at 234 ms n2 is the primary and holds 3, but write 4 was acknowledged\"\n\nNoLostWritePropertyTest > with your protocol no client ever reads a value older than one it saw acknowledged FAILED\n    java.lang.AssertionError: [seed -1, Cut(at=100, forMs=123)]\n    Expecting empty but was: [\"read 10 returned 4 after write 5 was acknowledged\"]\n\n2 tests completed, 2 failed\n```\n\nThe pause of 125 ms is just longer than the 100 ms timeout. A shorter pause does not make n2 take over, so the bug does not happen. Earlier runs on the test Mac shrank to pauses of 120 and 127 ms."}}
 ],
 "analogy": "Picture how a car gets tested. The engineer checks the drawing on paper for each case: that is the model checker. The crash lab hits the real car from many angles and films each crash. It can replay any crash frame by frame: that is simulation. A safety agency buys a car in a showroom and crashes it its own way: that is Jepsen.\n\nA bench test of one seat belt is a property test, and a supervised drive in traffic is a chaos experiment. The picture breaks in one place: the crash lab stages only the crashes that somebody imagined, and real networks find new ones.",
 "in_your_world": "Look for code that decides something over time: a retry, a lock renewal, a takeover. Give it a `java.time.Clock` and a seeded `Random` instead of the system clock and `Random.Default`. Then one test can run it for thousands of seeds. In a test with Testcontainers, a Toxiproxy delay on one dependency shows if your timeout and your idempotency key do their work.",
 "mistake": "The usual mistake is to trust a green test that uses real threads and real time. It tried a few schedules near the common case, and a failure in it cannot be replayed. The fix is to make each random choice and each clock read come from one seed, and to search seeds.",
 "compare": {
  "title": "What a client history shows, against what the simulator knows",
  "a": {"label": "Jepsen view: the client history", "lang": "text", "title": "seed 10, from the client side only",
        "src": "op  kind  value  invoked  completed  attempts\n13  write     7   421 ms     432 ms         1\n14  read      7   437 ms     450 ms         1\n15  write     8   455 ms     463 ms         1\n16  read      6   468 ms     478 ms         1\nchecker: read 16 returned 6 after write 8 was acknowledged\n"},
  "b": {"label": "Simulator view: each event", "lang": "text", "title": "seed 36, both servers and the network",
        "src": "  512  client -> n1 Write(op=17, value=9)\n  514  n1 -> client Ack(op=17)\n  515  n2 -> client Ack(op=19)\n  520  n1 -> n2 Replicate(op=17, value=9, epoch=1)\n  520  VIOLATION: at 520 ms n2 is the primary and holds 9,\n       but write 10 was acknowledged\n"},
  "note": "The history on the left is all that Jepsen has: what each client asked, what came back, and when. A checker can prove from it that something went wrong, but not why. It also misses damage that no read saw. The trace on the right sees each message and both servers, so it catches the lost write at its cause. That view exists only for code inside the simulator, under the faults that somebody wrote into it."
 },
 "worked": {
  "title": "A deterministic simulator in five moves",
  "steps": [
   {"say": "Send each random choice through one generator made from the seed. Draw the fault first, also when the test gives one, so the later delays stay the same.", "lang": "kotlin",
    "code": "private val rng = Random(seed)\nprivate val drawn = Fault.random(rng)       // always drawn: keeps the stream of numbers stable\nval fault: Fault = fault ?: drawn"},
   {"say": "Replace time with a queue of events, sorted by virtual time, then by the order of scheduling. Two events at the same millisecond then always run in the same order.", "lang": "kotlin",
    "code": "private class Event(val at: Long, val seq: Long, val node: String?, val action: () -> Unit)\nprivate val queue = PriorityQueue(compareBy<Event>({ it.at }, { it.seq }))"},
   {"say": "Make faults decisions of the event loop. The events of a crashed node are dropped. The events of a paused node wait until it wakes, in their order.", "lang": "kotlin",
    "code": "val e = queue.poll()\nnow = e.at\nif (e.node != null && e.node in down) continue          // crashed: does nothing\nval wake = e.node?.let { pausedUntil[it] }\nif (wake != null && now < wake) { schedule(wake, e.node, e.action); continue }\ne.action()"},
   {"say": "Check the rule after each event, with a view of both servers that a real test never has.", "lang": "kotlin",
    "code": "if (primary.value < highestAcked) {\n    violation = \"at $now ms ${primary.name} is the primary and holds ${primary.value}, \" +\n        \"but write $highestAcked was acknowledged\"\n}"},
   {"say": "Search seeds and keep the first failure. To replay it, run the same seed again.", "lang": "kotlin",
    "code": "fun search(seeds: LongRange, protocol: Protocol, faultFor: ((Long) -> Fault)? = null): Run? {\n    for (seed in seeds) {\n        val run = Simulation(seed, protocol, faultFor?.invoke(seed)).run()\n        if (run.violation != null) return run          // the seed is the whole bug report\n    }\n    return null\n}"}
  ]
 },
 "lab": {
  "title": "A seeded simulator that catches a zombie primary",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l08/Dst.kt", f"{lab}/main/kotlin/sfz/dist/l08/Simulation.kt", f"{lab}/main/kotlin/sfz/dist/l08/PrimaryBackup.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed: 6 in `SimulationTest`, 2 in `NoLostWritePropertyTest`.",
   "Read `Simulation.kt` and `NaivePrimaryBackup`. Find the line marked as the bug.",
   "In `Dst.kt`, write `search`. Run `SimulationTest`: the replay tests still fail.",
   "In `Simulation.kt`, find the one random number that does not come from the seed. Fix it.",
   "Give `PrimaryBackup` epochs, as its comment describes. Run all 8 tests."
  ],
  "hints": [
   "`search` is a `for` loop over `seeds` that returns the first `Simulation(seed, protocol, faultFor?.invoke(seed)).run()` with a violation.",
   "Look at how `send` picks a delay. `Random.nextLong` uses `Random.Default`, which starts from a new seed in each JVM. The generator of the simulation is `rng`.",
   "Write one helper, `admit(theirs: Int): Boolean`, for each message from the other server. Refuse a lower epoch, adopt a higher one and step down, then set `lastHeard`.",
   "Promotion is `epoch += 1` next to `isPrimary = true`. If `a deposed primary steps down` fails, check that the step-down calls `env.log` with the words `steps down`."
  ],
  "done_when": "All 8 tests in `sfz.dist.l08` pass. The fixed protocol survives 2,000 seeds and the faults that jqwik makes up."
 },
 "drill": {
  "title": "Write the event loop from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the main loop of a simulator that jumps from event to event. Skip the events of crashed nodes, move the events of a paused node to its wake time, then run the event and check the rule. Then name two things that make two runs of one seed differ.",
  "answer": {"lang": "kotlin", "src": "while (queue.isNotEmpty() && violation == null) {\n    val e = queue.poll()                         // smallest (at, seq) first\n    if (e.at > endAt) break\n    now = e.at                                   // virtual time jumps; nothing sleeps\n    if (e.node != null && e.node in down) continue\n    val wake = e.node?.let { pausedUntil[it] }\n    if (wake != null && now < wake) {            // paused: same event, later, order kept by seq\n        schedule(wake, e.node, e.action)\n        continue\n    }\n    e.action()                                   // can send messages and set timers\n    check()                                      // the rule, after each event\n}\n\n// Two runs of one seed differ if something bypasses the seed: Random.Default or\n// System.nanoTime() in the code under test, the order of a HashSet of objects with\n// identity hash codes, or a real thread that races the event loop.\n"}
 },
 "recap": [
  "Bugs of distributed systems hide in rare schedules, so search schedules and faults on purpose.",
  "TLA+ and P check the design in each schedule of a small model, and miss bugs in the code and in bigger models.",
  "Deterministic simulation runs the real code with each choice from one seed and a virtual clock, so a failing seed replays exactly.",
  "Jepsen judges the running system by its client history, and it misses damage that no client saw.",
  "Fault injection, property tests and chaos experiments each check one more thing, so test in layers."
 ],
 "quiz": [
  {"q": "A TLA+ model of a takeover design passes TLC with 3 nodes and at most 2 crashes. What does that show?",
   "options": ["The Kotlin code of the takeover is correct", "The design is correct for any number of nodes",
               "The design keeps its rules in each schedule of that small model", "Only that the spec has no syntax errors"],
   "answer": 2,
   "why": "TLC visits each reachable state of the model that you gave it. It says nothing about the code, and a bug that needs 5 nodes or a third crash is outside the model."},
  {"q": "Your simulation test fails for seed 48213 on the build server, but the same seed passes on your laptop. What is the most likely cause?",
   "options": ["Something takes randomness or time from outside the seed", "The seed is too large for the generator",
               "The JIT compiler gives other results on the server", "The laptop has less memory"],
   "answer": 0,
   "why": "A run of a deterministic simulator depends only on its seed. A real clock read, `Random.Default`, the order of a `HashSet`, or a real thread lets something else in. The lab has one such line to fix."},
  {"q": "In the lab, the naive protocol lost a write in 1,559 of 10,000 runs, but the client history showed it in only 883. Why?",
   "options": ["The client history has a bug", "In the other runs, a newer write covered the damage before any read",
               "The simulator counted some runs two times", "Jepsen checks only every second run"],
   "answer": 1,
   "why": "A history shows only what clients saw. When a newer write overwrites the bad value before anyone reads it, no client sees the loss. That is why Jepsen tests heal the network at the end and read all data back."},
  {"q": "Which statement about chaos engineering matches the Principles of Chaos Engineering?",
   "options": ["It switches off random servers with no plan", "It runs only on test copies of a system",
               "It predicts a steady state, causes one real-world event, and keeps the blast radius small", "It replays a recorded seed"],
   "answer": 2,
   "why": "The principles describe an experiment: a steady state, a control group and an experimental group, real-world events, and a small blast radius. They also say to run experiments in production."},
  {"q": "The lab simulator allows at most one fault for each run, always on n1. The fixed protocol passes 10,000 seeds. What can you claim?",
   "options": ["It is correct under any faults", "Nothing, because a simulation shows nothing",
               "It kept each acknowledged write in those runs, inside that fault model only", "It is correct if the network never splits"],
   "answer": 2,
   "from": "dist-07",
   "why": "The list of faults of a simulator is its system model. A passing search, like a proof, says nothing outside it: two faults, or a fault on n2, were never tried."}
 ],
 "terms": [
  {"term": "Schedule", "plain": "The exact order and timing of each message, crash and pause in one run."},
  {"term": "Model checking", "plain": "Visiting each reachable state of a small model of a design, and checking rules in each."},
  {"term": "TLA+", "plain": "The language of Leslie Lamport for describing designs as states and steps; TLC is its model checker."},
  {"term": "Deterministic simulation testing", "plain": "Running real code with all randomness and time from a seed, so a failing run replays exactly."},
  {"term": "Seed", "plain": "The number that starts a random number generator; one seed always gives the same numbers."},
  {"term": "Nemesis", "plain": "The part of a Jepsen test that causes faults: network splits, killed and paused processes, clock changes."},
  {"term": "Property-based testing", "plain": "Stating a rule and letting a library make up inputs, then shrinking a failure to a small case."},
  {"term": "Chaos engineering", "plain": "Experiments on a live system that test a prediction about its steady state under one real event."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our new failover passed 500 CI runs and a Jepsen-style test, so it is correct.\" Explain what each test showed, and what you add.",
  "answer": "The 500 runs tried schedules near the common case, and a failure in them cannot be replayed. The Jepsen-style test shows only what clients saw, and it can prove bugs, not their absence. I add a seeded simulation of the real failover code that searches thousands of seeds and replays each failure, and a small model of the design in TLA+ or the explorer."
 },
 "deeper": {
  "minutes": 8,
  "body": "FoundationDB and TigerBeetle get determinism from how the program is written. They use one event loop, and each outside effect sits behind a layer that the test replaces. Other tools get it from the runtime, which decides the order of tasks. The higher the level, the less of the real world the simulation sees.\n\n`kotlinx-coroutines-test` runs coroutines on a virtual clock that skips `delay`. It does not explore orders of work, but it removes real sleeps, which is the first step.\n\nA simulator that is not deterministic fails with no error: a failing seed stops failing. Run one seed two times on each build and compare the whole trace, as the first test of the lab does.\n\nNot measured here. Source: the Jepsen report on MariaDB Galera Cluster 12.1.2 (March 2026) found lost updates even in healthy clusters, without faults."
 },
 "sources": [
  {"title": "Newcombe and others, Use of Formal Methods at Amazon Web Services (2014)", "url": AWS},
  {"title": "Alquraan and others, An Analysis of Network-Partitioning Failures in Cloud Systems (OSDI 2018)", "url": NEAT},
  {"title": "Zhou and others, FoundationDB (SIGMOD 2021)", "url": FDB},
  {"title": "Jepsen: TigerBeetle 0.16.11", "url": JTB},
  {"title": "Jepsen: MariaDB Galera Cluster 12.1.2", "url": GALERA}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/dist08_stage.py)
from dist08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
