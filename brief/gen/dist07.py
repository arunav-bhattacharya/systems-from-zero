"""Lesson dist-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist07.py

The running example: the election of term 1 on the three nodes n1, n2 and n3 (candidates n1 and n3), one card payment
that three or four nodes approve or decline, and the payment record `pay-7731` of the shop `m-cafe`, the data of the lab
and its demos (labs/sim/src/*/sfz/dist/l07/). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The demos are exhaustive or seeded: each run gives the same output.
The runs are listed in brief/retrofit/dist-07.md. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/sim/src"
RAFT = "https://raft.github.io/raft.pdf"
NATS = "https://jepsen.io/analyses/nats-2.12.1"
CF = "https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/"
FLP = "https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf"
DLS = "https://groups.csail.mit.edu/tds/papers/Lynch/jacm88.pdf"
BYZ = "https://lamport.azurewebsites.net/pubs/byz.pdf"
PBFT = "https://www.usenix.org/legacy/publications/library/proceedings/osdi99/full_papers/castro/castro_html/castro.html"
TB = "https://docs.tigerbeetle.com/concepts/safety/"
CORES = "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s01-hochschild.pdf"


def demo(main, name):
    cmd = f"./gradlew :sim:demo -Pmain=sfz.dist.l07.demo.{main} --console=plain -q"
    return {"lang": "bash", "title": "from the labs folder", "src": cmd + "\n", "run": cmd,
            "file": f"{lab}/demo/kotlin/sfz/dist/l07/demo/{name}"}


# ------------------------------------------------------------------ part 1
S0 = """Write down the faults that a design must survive before you trust its proof. A proof that assumes "a crashed node stays down" says nothing about a node that restarts.

The example of this lesson is a small election. The three nodes n1, n2 and n3 pick a leader for term 1. The candidates n1 and n3 each vote for themselves and ask the others. A node votes for the first candidate that asks, and refuses each later one. A candidate with 2 of the 3 votes wins.

Is it safe? Each node votes one time, so there are 3 votes, and two winners need 4. So at most one node wins, in any order of messages. The argument assumes something that it does not say: a crashed node casts no more votes.

Now let n1 keep its vote in memory only. The box runs the explorer of the lab: it tries each order of messages, with one crash at each possible moment. On the test Mac, it found two winners after 6 steps. n1 got the vote of n2, crashed, restarted with empty memory, and gave its vote to n3. No line of the argument was wrong. The fault was not in its list.

That list is the system model. For nodes, three models are common:

- Crash-stop: a node works until it stops, and it never comes back.
- Crash-recovery: a node can stop and start again. What it wrote to disk survives, and its memory is gone.
- Byzantine: a node can do anything, also send false messages.

Real machines restart, so crash-recovery is the model to use, and it gives the fix: write the vote to disk before the reply. The Raft paper says that `votedFor` is "updated on stable storage before responding to RPCs". In the box, a vote written after the reply also broke after 6 steps. A vote written before the reply kept one leader in all 268 states.

Not measured here. Source: Jepsen tested NATS 2.12.1 in December 2025. JetStream called `fsync` only once every two minutes, and confirmed messages at once. A simulated power failure lost 131,418 of 930,005 confirmed messages.

Next action: run the box, and predict the last column of each row before you read it."""

def fig0(wide):
    return sequence(
        "Sequence with three nodes: n1 asks n2 for its vote, and the vote of n2 reaches n1, so n1 wins. n1 crashes and "
        "restarts with empty memory. n3 asks n1 for its vote, and n1 votes for n3, so n3 also has two votes.",
        [("n1", "sky"), ("n2", "sky"), ("n3", "sky")],
        [("call", 0, 1, ("1. ask for the vote", "1. ask")), ("reply", 1, 0, ("2. vote: n1 wins", "2. vote")),
         ("note", 0, ("3, 4. crash, restart", "crash, restart"), "stone", ("memory empty", "memory empty")),
         ("call", 2, 0, ("5. ask for the vote", "5. ask")), ("reply*", 0, 2, ("6. vote: n3 wins too", "6. n3 wins too"))], wide=wide)

FIG0 = figure(
    "A restart forgot one vote, and two nodes won",
    "The shortest failing run that the explorer found, from the top to the bottom. Each node keeps its vote in memory.",
    fig0(True), fig0(False),
    "`ExploreDemo` on the test Mac, model crash-recovery, vote in memory only. With the vote on disk before the reply, no run had two winners.")

# ------------------------------------------------------------------ part 2
S1 = """Sort each promise of a system into one of two kinds. A safety property says that nothing bad ever happens. A liveness property says that something good happens in the end.

Look at the `stuck` column of the box above. On the test Mac, the crash-stop election never had two leaders in its 144 states. But in 5 of them, nothing more can happen and nobody has won. In one, n2 crashed before it voted, and n1 and n3 each wait for n2 forever.

Safety examples:

- At most one leader for each term.
- One tap never charges a card two times.
- A balance never goes below 0.

When safety breaks, you can point at the moment: the second leader won at step 6. Nothing after that moment undoes it, because the second leader can act at once.

Liveness examples: each payment gets a yes or a no in the end, and a leader is elected in the end. At each moment, a liveness property can be not yet true and still come true later. Eventual consistency is a liveness property: on its own, it says nothing about what a read returns now.

The split tells you how to design:

1. Safety must hold in each run that the model allows: each order of messages, each crash.
2. Liveness can depend on conditions that you name: "once a majority is up and messages arrive within 1 second, a leader is elected".

A cluster that stops electing during a network partition, and continues after it, kept its promises. A cluster that elects two leaders during the partition did not, and the end of the partition does not repair it.

The stuck states also show what the election lacks: a way to try again. Even the fixed election had 2 stuck states of 268. In both, a candidate restarted and lost its tally of votes. Real algorithms add a timeout: a node that waits too long starts a new term with new votes. Each node still votes one time for each term, so safety stays.

A deadline turns progress into safety. "The nightly job finishes by 06:00" breaks at one moment, and a finish at 06:05 does not repair it.

Next action: do the box below, and sort the five promises."""

def nodes_panel(two):
    def draw(s, x, y):
        s.card(x + 10, y, 90, 46, "n1", "acc" if two else "sky", sub="leader" if two else "1 vote")
        s.card(x + 115, y, 90, 46, "n2", "stone", sub="voted n1" if two else "crashed")
        s.card(x + 220, y, 90, 46, "n3", "sky", sub="leader" if two else "1 vote")
        s.card(x + 60, y + 86, 200, 46, "two leaders" if two else "no leader, stuck", "lilac",
               sub="bad, at step 6" if two else "good thing never comes")
        s.line(x + 55, y + 50, x + 110, y + 80, "ln-b")
        s.line(x + 265, y + 50, x + 210, y + 80, "ln-b")
    return draw

L1 = ("Two versions of the election. In crash-stop, n2 crashed before it voted, so n1 and n3 each have one vote and wait "
      "forever: no leader, a liveness failure. In crash-recovery with the vote in memory, n1 and n3 both became leader: "
      "a safety failure at step 6.")
V1 = [("Crash-stop: liveness lost", nodes_panel(False)), ("Crash-recovery: safety lost", nodes_panel(True))]
FIG1 = figure(
    "Stuck fails liveness, two leaders fail safety",
    "The end state of two runs of the election. A card is one node, with its state.",
    compare(L1, 140, *V1), compare(L1, 140, *V1, wide=False),
    "Both states come from `ExploreDemo` on the test Mac: 5 stuck states of 144 in crash-stop, and two winners after 6 steps in crash-recovery.")

# ------------------------------------------------------------------ part 3
S2 = """Use a timeout only in a design that is safe without it. A timeout is a bet about time, and the timing model of the system says if that bet is allowed.

The timing model is the part of the system model about time. It says how long a message can take, how long a process can stop, and how far a clock can drift. There are three:

| Model | The limits | What it allows |
|---|---|---|
| Synchronous | Known limits on delay, pauses and clock drift | A missed reply proves a crash |
| Asynchronous | No limits and no clocks | No timeout at all |
| Partially synchronous | Limits that hold most of the time, broken for unknown periods | Timeouts for progress, never for safety |

The earlier lessons of this track took the synchronous model apart: queues hold messages for any time, and a GC stops a JVM for seconds.

Not measured here. Source: the papers. Fischer, Lynch and Paterson (1985) proved that in the asynchronous model, each protocol for consensus can fail to finish, even with only one faulty process. A node that does not answer can be dead or slow, and nothing tells the two apart.

FLP does not say that agreement is impossible in practice. Dwork, Lynch and Stockmeyer (1988) gave the partially synchronous model. The bound on messages holds from a global stabilization time on, and no node knows that time. An algorithm built for it is safe in each run, and makes progress once timing behaves. Raft picks each election timeout at random from a fixed interval, for example 150 to 300 ms in its paper. A wrong timeout costs an extra election, never two leaders.

Not measured here. Source: the Cloudflare report.

On November 2, 2020, a switch failed in part, and recovered six minutes later. The etcd cluster did not elect a leader that node 1 reached, so the cluster was read-only until the switch recovered. The API and dashboard had an impact of six hours and 33 minutes. The report says that the community calls this an omission fault: lost messages, not lies. etcd stalled, and it never disagreed with itself. Stalling is the price of safety.

Next action: name the timing model that your service assumes, and the one timeout that it uses for progress."""

# ------------------------------------------------------------------ part 4 (the video "byzantine" sits here)
S3 = """To survive f nodes that lie, run at least 3f + 1 nodes. With 3 nodes and one liar, no rule for the decision works.

A Byzantine node lies: it sends different answers to different nodes. The name comes from the paper of Lamport, Shostak and Pease (1982) about generals and messengers.

Three nodes decide one card payment. The leader has a verdict, APPROVE or DECLINE, and sends it to the two followers. Each follower tells the other what the leader said, and decides by majority over the two verdicts that it heard. One node lies.

The figure shows two worlds:

- World A: the leader is honest and says APPROVE. Follower 2 lies, and tells follower 1 that the leader said DECLINE.
- World B: the leader lies. It tells follower 1 APPROVE and follower 2 DECLINE. Follower 2 passes its DECLINE on.

Follower 1 hears the same in both worlds: APPROVE from the leader, DECLINE from follower 2. In world A it must approve, because the verdict of an honest leader must win. In world B it must decide as follower 2 does, and a tie cannot tell the two worlds apart. The box tries each tie rule and each lie. On the test Mac, with 3 nodes, each of the three tie rules broke in 16 rounds or fewer.

With 4 nodes, each follower hears three verdicts, and one liar spoils one at most. All 40 rounds with 4 nodes kept each rule. With 5 nodes, the rule "on a tie, trust the leader" broke again: honest followers split 2 to 2.

The rule: with n nodes, a decision cannot wait for more than n − f replies, because f nodes may never answer. Up to f replies can be lies, so n − 2f > f, and n > 3f. The paper proves that fewer than 3m + 1 generals cannot cope with m traitors. For crashes only, 2f + 1 is sufficient.

PBFT (Castro and Liskov, 1999) runs 3f + 1 replicas, with three phases for each request: pre-prepare, prepare and commit. Their replicated NFS service was only 3% slower than plain NFS. A payments database does not do this: each copy runs the same code, so a bug lies the same way four times.

Next action: run the box, and predict whether any tie rule survives with 3 nodes."""

def world(b):
    def draw(s, x, y):
        s.card(x + 100, y, 120, 46, "leader", "acc" if b else "sky", sub="lies" if b else "says APPROVE")
        s.card(x + 10, y + 96, 120, 46, "follower 1", "sky", sub="hears A and D")
        s.card(x + 190, y + 96, 120, 46, "follower 2", "sky", sub="honest" if b else "lies")
        s.line(x + 130, y + 50, x + 85, y + 90, "ln", True)
        s.line(x + 190, y + 50, x + 235, y + 90, "ln", True)
        s.line(x + 186, y + 119, x + 136, y + 119, "ln", True)
        s.text(x + 60, y + 72, "APPROVE", "cap sm")
        s.text(x + 262, y + 72, "DECLINE" if b else "APPROVE", "cap sm")
        s.text(x + 160, y + 160, "says: leader said DECLINE", "cap sm")
    return draw

L3 = ("Two worlds with three nodes. In world A, the leader is honest and says APPROVE to both followers, and follower 2 "
      "lies to follower 1 that the leader said DECLINE. In world B, the leader lies: APPROVE to follower 1, DECLINE to "
      "follower 2, and follower 2 honestly passes DECLINE on. Follower 1 hears APPROVE and DECLINE in both worlds.")
V3 = [("World A: follower 2 lies", world(False)), ("World B: the leader lies", world(True))]
FIG3 = figure(
    "Follower 1 hears the same in both worlds",
    "Two rounds with three nodes and one liar. An arrow is one verdict that a node sends.",
    compare(L3, 172, *V3), compare(L3, 172, *V3, wide=False),
    "The two worlds of Lamport, Shostak and Pease (1982). `GeneralsDemo` on the test Mac broke each tie rule with 3 nodes.")

# ------------------------------------------------------------------ part 5
S4 = """Store a CRC-32C with each record, check it on each read, and also check that the values make sense. Honest machines tell small lies: disks return wrong bytes, and cores compute wrong sums.

Not measured here. Source: the TigerBeetle docs on safety cite studies where 0.031% of SSDs and 1.4% of enterprise hard disks returned corrupt data each year. A paper of Hochschild and others (HotOS 2021) reports a few mercurial cores per several thousand machines. Such cores compute wrong results and do not crash. In the Jepsen test of NATS, corrupt files on one or two of five nodes lost 679,153 of 1,367,069 confirmed writes in one run.

A checksum is a short number computed from the bytes of a record. Store it with the record, compute it again on each read, and compare. Carry it from the code that makes the data to the code that uses it, so it covers each step between.

Does TCP not do this? The Internet checksum of TCP and UDP is a sum of 16-bit words. A sum does not change when two words swap places. It also covers one hop, and not memory or disk.

The box damages the record `pay-7731|m-cafe|EUR|00004000|CAPTURED`, where `00004000` is 40.00. On the test Mac:

1. One flipped bit made 50.00. The Internet checksum and CRC-32C both caught it.
2. Two swapped words made 4,000.00. The Internet checksum stayed `3694` and missed it. CRC-32C caught it.
3. An amount that was wrong before anyone computed a checksum passed both checksums. A rule on meaning caught it: m-cafe never takes more than 5,000.00 in one payment.

Java has CRC-32C in `java.util.zip.CRC32C`, and the demo uses it. If somebody can change the data on purpose, use a cryptographic hash, which nobody can forge.

A checksum proves only that the bytes did not change after it was computed. A core that computes a wrong amount gives a perfect checksum of the wrong data. So check meaning too: an amount over the limit of the shop, a currency that you do not know, a status outside the allowed few.

Next action: run the box, and predict which checks catch each of the three damages."""

def fig4(wide):
    return flow(
        "Flow of one payment record in four stages: a core computes the amount, the code computes the CRC-32C, the "
        "record is stored on disk, and a reader checks the CRC and the meaning. A wrong amount from the core passes the "
        "CRC check, and only the meaning check catches it.",
        [("core computes", ("wrong sum here", "wrong sum: CRC cannot see"), "acc"),
         ("CRC computed", ("of the bytes", "of the bytes as they are"), "sky"),
         ("on disk", ("bit flips here", "a bit can flip here"), "lilac"),
         ("read: check", ("CRC and meaning", "CRC, then the meaning"), "mint")], wide=wide)

FIG4 = figure(
    "A checksum guards the bytes, not the sum",
    "The path of one payment record, from left to right. The CRC catches each change after the second stage.",
    fig4(True), fig4(False),
    "`ChecksumDemo` on the test Mac: the amount that was wrong at the source passed CRC-32C, and the limit rule caught it.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-07",
 "format": 2,
 "title": "System models: crashes, lies, safety and liveness",
 "minutes": 60,
 "goal": "By the end, you can say which faults a proof assumes, and tell a safety property from a liveness property. You can also explain why consensus needs timeouts, and why one liar takes four nodes.",
 "before": [
  {"id": "dist-04", "idea": "A process can stop for seconds at any line, and a timeout cannot tell a slow node from a dead one."},
  {"id": "os-09", "idea": "A `write` lands in the page cache, and only `fsync` waits until the data is on the disk."}
 ],
 "warmup": {
  "q": "Three nodes elect a leader. Each votes one time, and a winner needs 2 of 3 votes. Each node keeps its vote in memory, and a node can crash and restart. How many steps does the explorer of the lab need to find two winners?",
  "options": ["None: two winners need 4 votes, so it never finds them", "6 steps",
              "About 1,000 steps, after a long search", "It finds them only with two crashes"],
  "answer": 1,
  "why": "On the test Mac, the explorer found two winners after 6 steps with one crash. n1 wins, crashes, restarts with empty memory, and votes for n3. The vote count argument assumes that a crashed node never comes back."
 },
 "sections": [
  {"h": "A proof holds only for its faults", "body": S0, "figure": FIG0,
   "refs": [{"title": "Ongaro and Ousterhout, In Search of an Understandable Consensus Algorithm (Raft), figure 2", "url": RAFT, "kind": "read"},
            {"title": "Jepsen: NATS 2.12.1", "url": NATS, "kind": "read"}],
   "try": {"title": "Explore each run of the election", "minutes": 4,
    "steps": ["Predict the last column for each row: no crashes, crash-stop, and crash-recovery with three ways to store the vote.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Read the shortest failing run. Find the step where a vote on disk saves the election."],
    "code": demo("ExploreDemoKt", "ExploreDemo.kt"),
    "expect": "```text\n3 nodes, candidates n1 and n3, at most 1 crash(es). Rule: at most one node ever wins the term.\n\nmodel           vote stored           states   stuck  one leader?\nno crashes      memory only               36       0  yes\ncrash-stop      memory only              144       5  yes\ncrash-recovery  memory only                -       -  NO: broken after 6 steps\ncrash-recovery  disk, after reply          -       -  NO: broken after 6 steps\ncrash-recovery  disk, before reply        268       2  yes\n\nThe shortest way to break it (crash-recovery, memory only):\n   1. n1 asks n2 for its vote\n   2. n2's vote reaches n1\n   3. n1 crashes\n   4. n1 restarts\n   5. n3 asks n1 for its vote\n   6. n1's vote reaches n3\n  winners of the term: n1 and n3\n```\n\nA vote on disk before step 2 saves it: after the restart, n1 reads its vote and refuses n3. The explorer tries each order, so your output is the same."}},
  {"h": "Safety and liveness", "body": S1, "figure": FIG1,
   "try": {"title": "Sort payment promises", "minutes": 3,
    "steps": ["Read the five promises in the box.",
              "For each promise, write safety or liveness.",
              "Write the bad thing that it rules out, or the good thing that it waits for."],
    "code": {"lang": "text", "title": "five promises", "src": "1  A payment number is never used for two payments.\n2  Each refund shows in the balance of the shop in the end.\n3  A worker never marks a payment handled before it handles it.\n4  The nightly payout job finishes by 06:00.\n5  A late write from a holder of an expired lock is refused.\n"},
    "expect": "Promises 1, 3 and 5 are safety. Each names a bad event at one moment that nothing undoes. Promise 2 is liveness: the refund can show later, and it needs the refund worker up. Promise 4 is safety too. The deadline breaks at one moment, and a finish at 06:05 does not repair it."}},
  {"h": "Timing models, FLP and timeouts", "body": S2,
   "no_figure": "The three timing models are items with the same properties, so the part gives them as a table. The Cloudflare report and FLP are facts with no order or parts to draw.",
   "refs": [{"title": "Fischer, Lynch and Paterson, Impossibility of Distributed Consensus with One Faulty Process (JACM, 1985)", "url": FLP, "kind": "read"},
            {"title": "Dwork, Lynch and Stockmeyer, Consensus in the Presence of Partial Synchrony (JACM, 1988)", "url": DLS, "kind": "read"},
            {"title": "Cloudflare: A Byzantine failure in the real world", "url": CF, "kind": "read"}]},
  {"h": "Byzantine faults: one liar takes four", "body": S3, "figure": FIG3,
   "refs": [{"title": "Lamport, Shostak and Pease, The Byzantine Generals Problem (1982)", "url": BYZ, "kind": "read"},
            {"title": "Castro and Liskov, Practical Byzantine Fault Tolerance (OSDI 1999)", "url": PBFT, "kind": "read"}],
   "try": {"title": "Let one node lie in each way", "minutes": 3,
    "steps": ["Read the three tie rules: on a tie, approve, decline, or trust the leader.",
              "Predict: with 3 nodes, does a tie rule survive? With 4?",
              "Run the demo, and read the last row. Find why trusting the leader fails with 5 nodes."],
    "code": demo("GeneralsDemoKt", "GeneralsDemo.kt"),
    "expect": "```text\nnodes  on a tie  rounds  first round that breaks a rule\n    3  approve       16  follower 1 lies (honest verdict DECLINE): validity, honest followers decide {2=APPROVE}\n    3  decline       16  follower 1 lies (honest verdict APPROVE): validity, honest followers decide {2=DECLINE}\n    3  leader        16  the leader lies (honest verdict APPROVE): agreement, honest followers decide {1=APPROVE, 2=DECLINE}\n    4  approve       40  none\n    4  decline       40  none\n    4  leader        40  none\n    5  approve       96  none\n    5  decline       96  none\n    5  leader        96  the leader lies (honest verdict APPROVE): agreement, honest followers decide {1=APPROVE, 2=APPROVE, 3=DECLINE, 4=DECLINE}\n```\n\nValidity: the verdict of an honest leader wins. Agreement: honest followers decide the same. With 5 nodes, a lying leader sends APPROVE to two followers and DECLINE to two. Each follower sees a tie, and trusts the message that it got."}},
  {"h": "Small lies, and checks that catch them", "body": S4, "figure": FIG4,
   "refs": [{"title": "TigerBeetle: Safety", "url": TB, "kind": "docs"},
            {"title": "Hochschild and others, Cores that don't count (HotOS 2021)", "url": CORES, "kind": "read"}],
   "try": {"title": "Damage a payment record three ways", "minutes": 3,
    "steps": ["Read the record and the three checks: the Internet checksum, CRC-32C and the limit of m-cafe.",
              "Predict which checks catch a flipped bit, two swapped words, and an amount wrong at the source.",
              "Run the demo, and read `internetChecksum` in its file."],
    "code": demo("ChecksumDemoKt", "ChecksumDemo.kt"),
    "expect": "```text\nstored:   pay-7731|m-cafe|EUR|00004000|CAPTURED   inet=3694  crc32c=7d47b10e\n\none bit flipped:    pay-7731|m-cafe|EUR|00005000|CAPTURED   inet=3594  crc32c=4d95896b\n                    inet caught, crc32c caught, validation: ok\n\ntwo words swapped:  pay-7731|m-cafe|EUR|00400000|CAPTURED   inet=3694  crc32c=25d8d26f\n                    inet MISSED, crc32c caught, validation: ok\n\nwrong at source:    pay-7731|m-cafe|EUR|04000000|CAPTURED\n                    inet passes, crc32c passes, validation: amount 40000.00 is over m-cafe's limit\n```\n\nThe sum is the same after the swap, because addition does not care about order."}}
 ],
 "analogy": "Picture a club that elects its chair with paper ballots. Each member votes one time, so two winners are impossible, if each member remembers voting. A member who forgets and votes again is a node that restarts with its vote in memory. The fix is a tick on the register before the ballot goes in. A count that never ends because one member went home is a liveness failure.\n\nA member who tells two people two different results is a liar, and the club needs more members to cross-check. The picture breaks at time: in a club, everybody sees the clock on the wall.",
 "in_your_world": "You meet system models in the settings of the tools that you run. A Kafka topic with `acks=all` and replicas on one power supply, or a database with `fsync` turned off for a benchmark, leaves the crash-recovery model. Your alerts mix the two kinds: \"p99 under 2 seconds\" is safety, and \"each job finishes\" is liveness. And each record that you move between services can carry a CRC-32C.",
 "mistake": "The usual mistake is to keep state that a node promised in memory, or to reply before the write reaches the disk. The design is correct under crash-stop, and a restart breaks it with no error. The fix is to write and `fsync` before the reply, and to read the state back on start.",
 "compare": {
  "title": "Reply, then write, against write, then reply",
  "a": {"label": "Reply, then write (unsafe)", "lang": "kotlin", "title": "a crash between the two lines forgets a counted vote",
        "src": "fun onRequestVote(req: RequestVote) {\n    if (votedFor != null) return reply(req.from, granted = false)\n    votedFor = req.from                       // in memory only, for now\n    reply(req.from, granted = true)           // the candidate can count this vote...\n    disk.writeAndSync(\"votedFor\", req.from)   // ...before this line runs\n}\n"},
  "b": {"label": "Write, then reply (safe)", "lang": "kotlin", "title": "what Raft requires",
        "src": "fun onRequestVote(req: RequestVote) {\n    if (votedFor != null) return reply(req.from, granted = false)\n    votedFor = req.from\n    disk.writeAndSync(\"votedFor\", req.from)   // survives a crash once this returns\n    reply(req.from, granted = true)           // only now can anyone count it\n}\n\n// on restart: votedFor = disk.read(\"votedFor\")\n"},
  "note": "The two functions differ only in the order of two lines. Under crash-stop, both are correct. Under crash-recovery, the left one has a gap between the reply and the write. A crash in that gap forgets a vote that the candidate counted. The explorer broke it after 6 steps. The price of the right one is one wait for the disk for each vote."
 },
 "worked": {
  "title": "Why one liar takes four nodes",
  "steps": [
   {"say": "Fix the fault budget: at most f of the n nodes are faulty. A faulty node may never answer, so a decision waits for n − f replies at most.", "lang": "kotlin",
    "code": "val replies = n - f      // the f that you do not hear from can be crashed or silent on purpose"},
   {"say": "Up to f of those replies can come from liars. So at least n − 2f of the replies are honest.", "lang": "kotlin",
    "code": "val honest = replies - f // n - 2f, in the worst case"},
   {"say": "The honest replies must outvote the lies. Solve for n.", "lang": "text",
    "code": "n - 2f > f\nn > 3f\nn >= 3f + 1"},
   {"say": "For crashes, each reply is honest. Two groups of n − f replies must share a node, so two decisions cannot both collect enough.", "lang": "text",
    "code": "(n - f) + (n - f) > n\nn > 2f\nn >= 2f + 1"},
   {"say": "Put numbers on it.", "lang": "kotlin",
    "code": "fun nodesFor(f: Int, byzantine: Boolean) = if (byzantine) 3 * f + 1 else 2 * f + 1\n\n// f = 1: 3 nodes for crashes, 4 for liars\n// f = 2: 5 nodes for crashes, 7 for liars"}
  ]
 },
 "lab": {
  "title": "Model-check an election, then out-vote a liar",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l07/Explorer.kt", f"{lab}/main/kotlin/sfz/dist/l07/Election.kt", f"{lab}/main/kotlin/sfz/dist/l07/Generals.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 20 tests failed: 6 in `ExplorerTest`, 9 in `ElectionTest`, 5 in `GeneralsTest`.",
   "In `Explorer.kt`, write `explore`: a breadth-first search with a `parent` map. Run `ExplorerTest`.",
   "In `Election.kt`, write `recover`, which says what a restart keeps. Then fix `castVote` so that it obeys `persist`.",
   "Run `ElectionTest`. Under crash-recovery with the vote in memory, the explorer finds two leaders in 6 steps.",
   "In `Generals.kt`, write `decide`, the majority of a follower. Run all 20 tests."
  ],
  "hints": [
   "Check the rule when you take a state off the queue. Then the first broken state is one of the closest to the start, and `traceTo(s, parent)` gives its steps.",
   "`recover` is one `copy`: `up = true`, `memVote = node.diskVote`, `unflushed = false`, `votes = emptySet()`.",
   "In `decide`, count the approvals in `relayed`, plus one if `fromLeader` is APPROVE. The declines are the rest of the `relayed.size + 1` votes."
  ],
  "done_when": "All 20 tests in `sfz.dist.l07` pass."
 },
 "drill": {
  "title": "Write the explorer from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `explore(initial, next, invariant)`: a breadth-first search that returns the shortest list of step labels to a state that breaks the invariant, or null. Then write why its trace is a shortest one, and why it ends on a loop of states.",
  "answer": {"lang": "kotlin", "src": "fun <S> explore(initial: S, next: (S) -> List<Pair<String, S>>, invariant: (S) -> Boolean): List<String>? {\n    val parent = HashMap<S, Pair<S, String>?>()      // how each state was first reached; also \"seen\"\n    val queue = ArrayDeque(listOf(initial))\n    parent[initial] = null\n    while (queue.isNotEmpty()) {\n        val s = queue.removeFirst()\n        if (!invariant(s)) {                            // walk the parents back to the start\n            val trace = ArrayDeque<String>()\n            var at = s\n            while (true) {\n                val (from, step) = parent.getValue(at) ?: break\n                trace.addFirst(step)\n                at = from\n            }\n            return trace.toList()\n        }\n        for ((step, t) in next(s)) {\n            if (t !in parent) {\n                parent[t] = s to step\n                queue.addLast(t)\n            }\n        }\n    }\n    return null\n}\n\n// Shortest: a FIFO queue gives each state 1 step away before any state 2 steps away.\n// Ends on loops: a state that is already in parent is never queued again."}
 },
 "recap": [
  "A proof holds only for the faults of its system model, and crash-recovery needs the vote on disk before the reply.",
  "Safety means nothing bad ever happens and must hold in each run; liveness means something good happens in the end.",
  "In the asynchronous model, consensus cannot be sure to finish, so real systems assume partial synchrony and use timeouts only for progress.",
  "Surviving f liars takes 3f + 1 nodes, and surviving f crashes takes 2f + 1.",
  "CRC-32C catches changed bytes that a sum misses, and only a check of meaning catches a value that was wrong at the source."
 ],
 "quiz": [
  {"q": "A team stores the `votedFor` of its Raft nodes on a tmpfs volume (memory) to make elections faster. What can happen after a node restarts?",
   "options": ["Nothing, because Raft checks terms", "The node can vote two times in one term, and two leaders can win",
               "The node refuses to join the cluster", "Elections get slower, because the node votes later"],
   "answer": 1,
   "why": "A restart wipes tmpfs, so the node forgets its vote and can give it again in the same term. That is the crash-recovery fault of the explorer: two winners after 6 steps. Raft requires `votedFor` on stable storage before the reply."},
  {"q": "Which promise is a liveness property?",
   "options": ["A card is never charged two times for one tap", "Each refund appears in the balance of the shop in the end",
               "The nightly payout job finishes by 06:00", "A balance never goes below 0"],
   "answer": 1,
   "why": "\"In the end\" names a good thing that can still come later, so it is liveness. The others name a bad event at one moment, also the deadline: at 06:00 you can point at the break."},
  {"q": "During a network fault, a three-node etcd cluster stays read-only for six minutes, and it never has two leaders. How do you describe it?",
   "options": ["Safety broke, because writes failed", "Liveness was lost for six minutes, and safety held",
               "A Byzantine fault, because nodes disagreed", "Both safety and liveness broke"],
   "answer": 1,
   "why": "No bad state happened: no two leaders and no lost write. Progress stopped and came back when the switch recovered. The Cloudflare report says that the community calls this an omission fault, not a Byzantine one."},
  {"q": "A team wants to survive one node that sends false messages. How many nodes do they need at least?",
   "options": ["2", "3", "4", "5"],
   "answer": 2,
   "why": "Surviving f liars takes 3f + 1 nodes, so one liar takes 4. With 3 nodes, the lab breaks each tie rule. A follower that hears one verdict each way cannot tell a lying leader from a lying follower."},
  {"q": "A service writes each payment record with a CRC-32C. A rare CPU fault computes a wrong amount before the record is written. What catches it?",
   "options": ["The CRC-32C on read", "The TCP checksum on the way to the database",
               "A check of meaning, such as the limit of the shop", "The fsync of the database"],
   "answer": 2,
   "why": "The CRC is computed from the wrong bytes, so it matches them. TCP checks one hop of the same wrong bytes. Only a rule about meaning, such as an amount over the limit, can see that the value is wrong.",
   "from": "dist-01"}
 ],
 "terms": [
  {"term": "System model", "plain": "The written list of faults and timing that an algorithm must survive."},
  {"term": "Crash-recovery", "plain": "A node can stop and start again; its disk survives and its memory is gone."},
  {"term": "Byzantine fault", "plain": "A node that does anything, also send false or different messages to different nodes."},
  {"term": "Safety property", "plain": "Nothing bad ever happens; a break has one moment that nothing undoes."},
  {"term": "Liveness property", "plain": "Something good happens in the end; at a given moment it can still come later."},
  {"term": "Partial synchrony", "plain": "Timing limits that hold most of the time and break for periods that nobody knows."},
  {"term": "FLP result", "plain": "In the asynchronous model, a consensus protocol can fail to finish with one faulty process."},
  {"term": "CRC-32C", "plain": "A 32-bit checksum that catches swapped words and other small changes that a sum misses."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our leader election is proved correct, so restarts cannot hurt it.\" Explain what you ask first, and what can break.",
  "answer": "I ask which system model the proof uses. If it assumes crash-stop, a node that restarts is outside the proof. A node that keeps its vote in memory, or writes it after the reply, can forget a vote and give it again, and two nodes win the same term. The explorer of the lab finds that in 6 steps. The fix is to write the vote to disk and fsync it before the reply."
 },
 "deeper": {
  "minutes": 8,
  "body": "Alpern and Schneider (1985) showed that each property of the runs of a system is a safety property and a liveness property joined together. \"Each request gets the correct answer\" is safety (never a wrong answer) plus liveness (an answer, in the end).\n\nChandra and Toueg (1996) described a timeout as an unreliable failure detector: a part that suspects nodes and can be wrong. Agreement is possible with one that in the end stops suspecting at least one healthy node.\n\nBen-Or (1983) escaped FLP with coin flips: the algorithm never decides wrong, and the chance that it has not decided shrinks towards zero. Raft's random election timeouts use chance for the same reason: to break ties that a fixed schedule can repeat forever.\n\nThe Byzantine generals paper also shows that signed messages change the problem. If a liar cannot forge what the leader said, the generals can agree with any number of traitors."
 },
 "sources": [
  {"title": "Fischer, Lynch and Paterson, Impossibility of Distributed Consensus with One Faulty Process (JACM, 1985)", "url": FLP},
  {"title": "Lamport, Shostak and Pease, The Byzantine Generals Problem (1982)", "url": BYZ},
  {"title": "Castro and Liskov, Practical Byzantine Fault Tolerance (OSDI 1999)", "url": PBFT},
  {"title": "Jepsen: NATS 2.12.1", "url": NATS},
  {"title": "Cloudflare: A Byzantine failure in the real world", "url": CF}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/dist07_stage.py)
from dist07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
