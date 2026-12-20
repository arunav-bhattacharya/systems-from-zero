#!/usr/bin/env python3
"""The story video of found-05, "Growing past one machine: shared-nothing, shared-disk and the cloud": writes
content/story/found-05.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/found05_stage.py):
the same shop, the same two cashiers, the same tally, pen, shops, telephone and notebook, and it plays alone.

The plan:
- The place: the shop of your payments company at closing time. Before morning, the shop must add up 1,000,000 card payments for 5,000 merchants (the settlement batch).
- The people: Anna and Ben, two cashiers who share one paper tally (shared memory) and one pen (a lock).
- The stake: you add cashiers to finish sooner, and after 48 workers the job gets slower. More shops bring lost calls, and a cluster can be slower than one good cashier.
- Steps 1 to 5 (part 1): the shop and the job; a bigger machine and the work that runs alone (20 ms and 5 ms, Amdahl, 2.5% gives about 20 times at 40 workers); the pairs of the shuffle and the USL (alpha the wait for the pen, beta the pairs); the measured curve (best 48 workers at 73.7 ms, 128 slower than 64, peak 45); a free shuffle and a slow shuffle move beta and the peak.
- Steps 6 to 9 (part 2): more shops, each with its own tally, are shared nothing (partitions, the shuffle as phone calls); shared disk and Oracle RAC (Cache Fusion, a busy block is beta); the cost of each pair in Settlement.kt (23.5 ms at 48, 63.5 ms at 128); a sequence diagram of a lost call that leaves a shop in doubt.
- Steps 10 to 13 (part 3): a rented computer loses its own disk, and a database writes each change twice; Aurora sends only the notebook lines (780,000 against 27,378,000 transactions, 35 times); 6 copies in 3 zones, write 4, read 3 (QuorumDemo); why 4 and 3 overlap, and what a write quorum of 3 breaks; where is the durable copy.
- Steps 14 and 15 (part 4): shop C opens only when a call comes (serverless, the cold start, the INIT phase billed since August 2025, under 1%); Prime Video cut its cost by over 90%; three jobs, steady or bursty.
- Step 16 (part 5): one team for each shop (a microservice with one API and one database), the work that moves to operations, and one payment across two shops with no single transaction; twelve teams against three.
- Steps 17 to 19 (part 6): COST and the paper (Spark 1,784 s and GraphX 251 s on 128 cores, one thread 15 s); Anna alone takes 100.0 ms, the cluster needs 16 workers (99.7 ms), its best is 73.7 ms, and with a 2 ms shuffle no size wins; how to do it.
- The first fix that fails: more cashiers in one shop (the pen and the work that runs alone cap them, and the pairs make the job slower after 48), then more shops that phone each other at closing (the calls grow with each pair, and a call can drop).
- The turn: choose what the shops share. Keep the durable copy on storage machines apart from the shop, rent a shop by the call only for work that comes in bursts, split the shops by team and not for speed, and time one good cashier first.
- The real thing: amdahl, usl, the shuffle of Settlement.kt, the output of ScalingDemo and QuorumDemo, and the COST line, in code panels.
- The cost or the limit: alpha and beta cap each cluster; a lost message leaves a node in doubt; a cold start; no transaction covers two services; a framework pays for each record, so the cluster needs 16 workers to beat one thread.
- The return: the next evening, you time Anna first: 100.0 ms on one thread. In your code, measure four or five worker counts before you add more: what does one good thread take?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from found05_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-found-05/run")
LESSON = json.loads((ROOT / "content/lessons/found-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + "\n".join(t.get("steps", [])) + "\n"
            + t.get("expect", ""))


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "scal": (LAB / "solution/kotlin/sfz/found/l05/Scaling.kt").read_text(),
    "settle": (LAB / "main/kotlin/sfz/found/l05/Settlement.kt").read_text(),
    "quorum": (LAB / "demo/kotlin/sfz/found/l05/demo/QuorumDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box6": _try_text(5),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n"
             + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/found-05.md").read_text(),
    # the first command of the lab, as the lesson says it ("from the labs folder")
    "task": "cd labs",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.txt"):
        SRC["run_" + f.stem] = f.read_text()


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


A_T, B_T, P_A, P_B, B_P, P_C, A_N, B_S, C_S, N_S = "at", "bt", "pa", "pb", "bp", "pc", "an", "bs", "cs", "ns"
ALL = [A_T, B_T, P_A, P_B, B_P, P_C, A_N, B_S, C_S, N_S]
SHOP = ["tally", "pen", "anna", "ben"]
TOWN = SHOP + ["shopB", "shopC", "phone"]
FAR = ["shopB", "shopC", "phone"]


def links(*on, dashed=()):
    """Each link hidden, except the links named (solid) and the links in dashed."""
    return {k: ("solid" if k in on else "dashed" if k in dashed else "hide") for k in ALL}


IN_SHOP = links(A_T, B_T, dashed=(P_A, P_B))

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: one store room that the shops share (shared disk), and later the storage machines of the cloud
things["store"] = {"kind": "Cabinet", "at": [11, -11], "phone": None, "name": "Store room", "opts": {"open": 0}}
LINKS = dict(STAGE["links"])
LINKS[B_S] = ["shopB", "store", {"heads": "both"}]
LINKS[C_S] = ["shopC", "store", {"heads": "both"}]
LINKS[N_S] = ["book", "store", {"heads": "end"}]
# the notebook lies in front of Anna here, so that its lines go straight to the store room (along v = -11)
things["book"]["at"] = [-4, -11]
VIEW = {"wide": [-350, -176, 700, 384], "phone": STAGE["view"]["phone"]}   # a little taller: the store room stays clear of the captions

SEQ_LOST = seq(["Shop B", "Shop C"], [
    {"from": "Shop B", "to": "Shop C", "label": "partial totals"},
    {"from": "Shop C", "to": "Shop C", "label": "write the totals"},
    {"from": "Shop C", "to": "Shop B", "label": "ok: lost on the way", "kind": "reply"},
    {"from": "Shop B", "to": "Shop B", "label": "no answer: did C write?"},
    {"from": "Shop B", "to": "Shop C", "label": "partial totals, again"},
    {"from": "Shop C", "to": "Shop C", "label": "count twice?"},
], label="A lost answer: shop B cannot tell if shop C wrote the totals, and a second send can count them twice")

STORY = {
    "slug": "found-05", "lesson": "found-05", "section": 0,
    "title": "One shop, more cashiers, more shops: growing past one machine",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": VIEW,
    "slots": STAGE["slots"],
    "things": things,
    "links": LINKS,
    "steps": [
        # ================= part 1: one bigger machine, Amdahl and the USL
        {"part": 0, "title": "The shop must add up a million payments tonight",
         "chips": ["The nightly settlement batch", "1,000,000 payments, 5,000 merchants", "More cashiers, a slower job"],
         "show": SHOP, "links": IN_SHOP,
         "beats": [
             {"say": "The shop of your payments company closes for the night. Before morning, it must add up one day of card payments.",
              "mark": ["tally"], "notes": [["top", "the nightly payout job", "sand"]]},
             {"say": "That is 1,000,000 payments for 5,000 merchants. In the lab, this job is the settlement batch.",
              "voice": "That is one million payments for five thousand merchants. In the lab, this job is the settlement batch.",
              "mark": ["tally"], "notes": [["top", "1,000,000 payments, 5,000 merchants", "plain"]]},
             {"say": "Anna and Ben are two cashiers. In the code, a cashier is a worker: one thread, or one machine, that does a share of the job.",
              "mark": ["anna", "ben"], "notes": [["left", "a cashier: one worker", "sand"]]},
             {"say": "They share one paper tally of totals and one pen. In the code, the pen is a lock: one cashier writes at a time.",
              "mark": ["pen"], "set": {"pen": {"state": "out"}, "tally": {"marks": 5}}, "move": [[P_A, "mine", 0]],
              "notes": [["right", "the pen: a lock", "sand"]]},
             {"say": "The job is late, so you hire more cashiers. Make a guess: does each new cashier make the job faster?",
              "mark": ["anna", "ben"], "set": {"pen": {"state": "out"}, "tally": {"marks": 5}}},
         ]},
        {"part": 0, "title": "Some work runs on one cashier only",
         "chips": ["`amdahl(workers, serial)`", "2.5% serial: at most 40 times", "Serial work caps the speed-up"],
         "show": SHOP, "links": IN_SHOP, "set": {"tally": {"marks": 5}},
         "code": {"title": "Settlement.kt, Scaling.kt", "lines": cut("settle scal",
             "val startupMs: Double = 20.0,",
             "val commitMs: Double = 5.0,",
             "fun amdahl(workers: Int, serial: Double)",
             "= 1.0 / (serial + (1.0 - serial) / workers)")},
         "beats": [
             {"say": "The first idea is a bigger machine with more cores. Engineers call that scaling up.",
              "mark": ["tally"]},
             {"say": "All cashiers share the memory of the one machine. One AWS machine has 1,920 vCPUs and 32 TB of memory.",
              "voice": "All cashiers share the memory of the one machine. One A W S machine has one thousand nine hundred twenty virtual C P Us and thirty-two terabytes of memory.",
              "mark": ["tally"], "notes": [["top", "scaling up: one bigger machine", "plain"]]},
             {"say": "But some work runs on one worker only. The coordinator starts the job in 20 ms and saves the result in 5 ms.",
              "voice": "But some work runs on one worker only. The coordinator starts the job in twenty milliseconds and saves the result in five milliseconds.",
              "mark": ["anna"], "line": [0, 1], "notes": [["left", "start 20 ms, save 5", "plain"]]},
             {"say": "Nothing else runs in those 25 ms. Amdahl's law gives the limit of the speed-up.",
              "voice": "Nothing else runs in those twenty-five milliseconds. Amdahl's law gives the limit of the speed-up.",
              "mark": ["anna"], "line": [2, 3]},
             {"say": "With a serial share of 2.5%, 40 workers give about 20 times. No number of workers gives more than 40 times.",
              "voice": "With a serial share of two point five percent, forty workers give about twenty times. No number of workers gives more than forty times.",
              "mark": ["anna", "ben"], "line": [3], "notes": [["top", "40 workers: about 20 times", "danger"]]},
         ]},
        {"part": 0, "title": "Each pair of cashiers must swap totals",
         "chips": ["`usl(workers, alpha, beta)`", "4 workers: 12 pairs; 40: 1,560", "Beta turns the curve down"],
         "show": SHOP, "links": IN_SHOP, "set": {"tally": {"marks": 5}},
         "code": {"title": "Scaling.kt", "lines": cut("scal",
             "fun usl(workers: Int, alpha: Double,",
             "  beta: Double): Double {",
             "  val n = workers.toDouble()",
             "  return n / (1.0 + alpha * (n - 1.0)",
             "    + beta * n * (n - 1.0))",
             "fun uslPeak(alpha: Double, beta: Double)",
             "  sqrt((1.0 - alpha) / beta)")},
         "beats": [
             {"say": "Amdahl's law has a second gap. The cashiers must also agree with each other.",
              "mark": ["anna", "ben"]},
             {"say": "In the payout job, each worker sends partial totals to each other worker. That swap is the shuffle.",
              "mark": ["tally"], "move": [[A_T, "msg", 0], [B_T, "msg", 300]], "notes": [["top", "the shuffle: swap the totals", "plain"]]},
             {"say": "Its cost grows with the pairs of workers. Four workers make 12 pairs, and 40 workers make 1,560.",
              "voice": "Its cost grows with the pairs of workers. Four workers make twelve pairs, and forty workers make one thousand five hundred sixty.",
              "mark": ["tally"], "notes": [["top", "40 workers: 1,560 pairs", "danger"]]},
             {"say": "The Universal Scalability Law adds that cost. Alpha is contention: the wait for the pen, which one cashier holds at a time.",
              "mark": ["pen"], "line": [0, 1, 2, 3], "move": [[P_B, "mine", 0]],
              "notes": [["right", "alpha: the pen wait", "plain"]]},
             {"say": "Beta is coherency: the cost of each pair that keeps in step. With beta above zero, the curve peaks and then falls.",
              "mark": ["tally"], "line": [4, 5, 6], "notes": [["left", "beta: the pair cost", "plain"]]},
         ]},
        {"part": 0, "title": "The payout job is fastest at 48 workers",
         "chips": ["`ScalingDemo` on a virtual clock", "Best: 48 workers, 73.7 ms", "128 workers: slower than 64"],
         "show": SHOP, "links": IN_SHOP, "set": {"tally": {"marks": 5}},
         "code": {"title": "Output of ScalingDemo", "lines": cut("box1 run_scaling-1",
             "workers   time (ms)   payments/s   speed-up",
             "      1      1025.0      975,610        1.0",
             "      8       157.9    6,334,125        6.5",
             "     48        73.7   13,563,276       13.9",
             "     64        76.2   13,122,843       13.5",
             "    128        99.4   10,058,440       10.3",
             "USL fit: alpha 0.0294  beta 0.000472",
             "measured best: 48 workers, 73.7 ms")},
         "beats": [
             {"say": "The lab runs the payout job on a simulated cluster. The clock is virtual, so each computer gives the same numbers.",
              "mark": ["tally"], "line": [0]},
             {"say": "One worker takes 1,025.0 ms. Eight workers take 157.9 ms: 6.5 times faster.",
              "voice": "One worker takes one thousand twenty-five milliseconds. Eight workers take one hundred fifty-seven point nine milliseconds: six point five times faster.",
              "mark": ["anna"], "line": [1, 2]},
             {"say": "Make a guess: is 128 workers faster than 64?",
              "voice": "Make a guess: is one hundred twenty-eight workers faster than sixty-four?",
              "mark": ["anna", "ben"]},
             {"say": "No: the best run is 48 workers, at 73.7 ms. 128 workers take 99.4 ms, slower than 64.",
              "voice": "No: the best run is forty-eight workers, at seventy-three point seven milliseconds. One hundred twenty-eight workers take ninety-nine point four milliseconds, slower than sixty-four.",
              "mark": ["tally"], "line": [3, 4, 5], "notes": [["top", "48 workers: the best run", "danger"]]},
             {"say": "The fit gives alpha 0.0294 and beta 0.000472. The curve peaks at 45 workers.",
              "voice": "The fit gives alpha zero point zero two nine four and beta zero point zero zero zero four seven two. The curve peaks at forty-five workers.",
              "mark": ["pen"], "line": [6], "notes": [["left", "the fit: peak at 45", "plain"]]},
         ]},
        {"part": 0, "title": "A free shuffle lets the curve keep rising",
         "chips": ["`-Pargs='0 20'` and `'2 20'`", "Free shuffle: 28.5 at 128", "Slow shuffle: peak at 22"],
         "show": SHOP, "links": IN_SHOP, "set": {"tally": {"marks": 5}},
         "code": {"title": "Output of ScalingDemo", "lines": cut("box1 run_scaling-0 run_scaling-2",
             "... -Pargs='0 20'",
             "    128        35.9   27,840,419       28.5",
             "USL fit: alpha 0.0294  beta -0.000015",
             "... -Pargs='2 20'",
             "USL fit: alpha 0.0294  beta 0.001936",
             "  peak at 22 workers")},
         "beats": [
             {"say": "Now test the cause. Run the demo again with a free shuffle: zero milliseconds for each pair.",
              "mark": ["tally"], "line": [0]},
             {"say": "Beta drops to zero, within the error of the fit. 128 workers now reach a speed-up of 28.5.",
              "voice": "Beta drops to zero, within the error of the fit. One hundred twenty-eight workers now reach a speed-up of twenty-eight point five.",
              "mark": ["tally"], "line": [1, 2], "notes": [["top", "free shuffle: 28.5 times", "mint"]]},
             {"say": "Then make the shuffle four times as slow for each pair. Beta grows to 0.001936, and the peak moves to 22 workers.",
              "voice": "Then make the shuffle four times as slow for each pair. Beta grows to zero point zero zero one nine three six, and the peak moves to twenty-two workers.",
              "mark": ["tally"], "line": [3, 4, 5], "notes": [["top", "slow shuffle: peak at 22", "danger"]]},
             {"say": "So beta is the pairs, and alpha is the pen. More cashiers in one shop help only up to a point.",
              "mark": ["pen"]},
         ]},
        # ================= part 2: shared memory, shared disk, shared nothing
        {"part": 1, "title": "More shops, each with its own tally",
         "chips": ["Partitions, one owner each", "A cluster of nodes", "Each swap is a phone call"],
         "show": TOWN, "links": links(B_P, P_C),
         "code": {"title": "Settlement.kt, runOnCluster", "lines": cut("settle",
             "val partial = Array(workers)",
             "  { HashMap<Int, Long>() }",
             "val owner = merchant % workers",
             "if (owner != w)")},
         "beats": [
             {"say": "When one machine is not enough, you add machines. Engineers call that scaling out.",
              "mark": ["shopB", "shopC"]},
             {"say": "A group of machines that work as one system is a cluster. Each machine is a node: in the story, one shop.",
              "mark": ["shopB", "shopC"], "notes": [["left", "a node: one shop", "sand"], ["right", "a cluster: the shops", "sand"]]},
             {"say": "Each new shop has its own cashiers, its own tally and its own disk. That is shared nothing.",
              "mark": ["shopC"], "notes": [["top", "shared nothing", "sand"]]},
             {"say": "The data splits into partitions, and each partition belongs to one shop. Each shop adds up its own slice of the payments.",
              "mark": ["shopB"], "line": [0, 1]},
             {"say": "At closing, each shop phones the owner of each merchant and sends its partial total. In the code, a phone call is a network message.",
              "mark": ["phone"], "set": {"phone": {"state": "ring"}}, "line": [2, 3],
              "move": [[B_P, "msg", 0], [P_C, "msg", 900], [P_C, "msg", 1800, "back"], [B_P, "msg", 2700, "back"]],
              "notes": [["top", "a call: a network message", "plain"]]},
         ]},
        {"part": 1, "title": "Shared disk gives all shops one store room",
         "chips": ["Oracle RAC: data on shared disks", "Cache Fusion moves busy blocks", "A busy block is beta"],
         "show": SHOP + ["shopB", "shopC", "store"], "links": links(B_S, C_S),
         "beats": [
             {"say": "Shared memory is the one big shop of the first plan: one tally for all cashiers. If that shop breaks, the job stops.",
              "mark": ["tally"]},
             {"say": "A middle way is shared disk. Each shop has its own cashiers and memory, and all shops use one store room.",
              "mark": ["store"], "set": {"store": {"open": 1}}, "move": [[B_S, "msg", 0], [C_S, "msg", 400]],
              "notes": [["top", "shared disk: one store room", "sand"]]},
             {"say": "Oracle RAC is the best-known shared-disk database. All its data files and redo log files must be on shared disks.",
              "voice": "Oracle R A C is the best-known shared-disk database. All its data files and redo log files must be on shared disks.",
              "mark": ["store"], "set": {"store": {"open": 1}}},
             {"say": "Cache Fusion sends a block from the memory of one shop to another over a private network. A busy block that moves is the beta of shared disk.",
              "mark": ["store"], "set": {"store": {"open": 2}}, "move": [[B_S, "msg", 0], [C_S, "msg", 700, "back"]],
              "notes": [["top", "a busy block: beta", "danger"]]},
         ]},
        {"part": 1, "title": "Each worker pays for each other worker",
         "chips": ["`(workers - 1) * perPeerMs`", "23.5 ms at 48, 63.5 ms at 128", "Code must know where data lives"],
         "show": TOWN, "links": links(B_P, P_C), "set": {"phone": {"state": "up"}},
         "code": {"title": "Settlement.kt, the shuffle", "lines": cut("settle box2",
             "val perPeerMs: Double = 0.5,",
             "for (w in 0 until workers) {",
             "  val t = (workers - 1) * costs.perPeerMs",
             "    * 1e6 + (sent[w] + received[w])",
             "    * costs.perEntryNs",
             "47 × 0.5 = 23.5 ms at 48 workers",
             "127 × 0.5 = 63.5 ms at 128 workers")},
         "beats": [
             {"say": "Look at the calls in the code. Each worker pays half a millisecond for each other worker.",
              "mark": ["phone"], "line": [0, 1, 2], "move": [[B_P, "msg", 0], [P_C, "msg", 500]]},
             {"say": "At 48 workers, each one pays for 47 others: 23.5 ms.",
              "voice": "At forty-eight workers, each one pays for forty-seven others: twenty-three point five milliseconds.",
              "mark": ["phone"], "line": [5]},
             {"say": "At 128 workers, it is 63.5 ms. The calls alone grow by 40 ms.",
              "voice": "At one hundred twenty-eight workers, it is sixty-three point five milliseconds. The calls alone grow by forty milliseconds.",
              "mark": ["phone"], "line": [6], "notes": [["top", "calls grow with the pairs", "danger"]]},
             {"say": "In shared nothing, the pairs talk over the network. So this cost is the beta of the fit.",
              "mark": ["shopB", "shopC"], "line": [2, 3]},
             {"say": "Shared nothing has a second price. Some code must know where each piece of data lives.",
              "mark": ["shopB"]},
         ]},
        {"part": 1, "title": "A lost call leaves the shop in doubt",
         "chips": ["A message: lost, late or twice", "No answer is not a no", "The picture breaks here"],
         "flat": {"svg": SEQ_LOST},
         "beats": [
             {"say": "Here is one call, in order. Shop B sends its partial totals to shop C.",
              "n": 1, "hi": ["m0"]},
             {"say": "Shop C writes the totals in its own tally.",
              "n": 2, "hi": ["m1"]},
             {"say": "Shop C answers OK, but the answer is lost on the way.",
              "voice": "Shop C answers okay, but the answer is lost on the way.",
              "n": 3, "hi": ["m2"]},
             {"say": "Shop B hears nothing. It cannot tell if shop C wrote the totals or not.",
              "n": 4, "hi": ["m3"]},
             {"say": "If shop B sends again, shop C can count the totals twice. A network message can be lost, late or sent twice.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Here the picture breaks. A cashier hears a dead line, but a node that loses a message cannot tell if the other side acted.",
              "n": 6, "hi": ["m2", "m3"]},
         ]},
        # ================= part 3: storage apart from compute
        {"part": 2, "title": "A rented computer forgets its own disk",
         "chips": ["Instance store: gone on stop", "A network disk: a call per write", "Each change is written twice"],
         "show": SHOP + ["book"], "links": links(A_T, A_N),
         "beats": [
             {"say": "Now the first shop moves to the cloud, on a rented computer. Why not keep the tally on the disk of that computer?",
              "mark": ["anna"]},
             {"say": "AWS calls that disk an instance store. Its data does not persist when the instance stops, hibernates or terminates.",
              "voice": "A W S calls that disk an instance store. Its data does not persist when the instance stops, hibernates or terminates.",
              "mark": ["tally"], "notes": [["top", "instance store: lost on stop", "danger"]]},
             {"say": "A database also writes each change twice. First, Anna appends a line to her notebook: the write-ahead log.",
              "mark": ["book"], "set": {"book": {"rows": 5}}, "move": [[A_N, "write", 0]],
              "notes": [["left", "the notebook: write-ahead log", "sand"]]},
             {"say": "Later, she writes the changed pages of the tables. Add a mirror in a second zone, and each transaction sends many writes over the network.",
              "mark": ["tally"], "set": {"book": {"rows": 5}}, "move": [[A_T, "write", 0], [A_T, "write", 400]]},
         ]},
        {"part": 2, "title": "Only the notebook lines leave the shop",
         "chips": ["Aurora: the log is the database", "35 times the transactions", "Pages do not cross the network"],
         "show": SHOP + ["book", "store"], "links": links(A_N, N_S),
         "set": {"book": {"rows": 5}, "store": {"open": 0}},
         "code": {"title": "The Aurora paper (SIGMOD 2017)", "lines": cut("text",
             "Mirrored MySQL: 780,000 transactions,",
             "  7.4 I/Os each.",
             "Aurora: 27,378,000 transactions,",
             "  0.95 I/Os each.",
             "That is 35 times the transactions.")},
         "beats": [
             {"say": "The Aurora paper of 2017 measured it. Both systems ran a SysBench write-only test for 30 minutes.",
              "voice": "The Aurora paper of twenty seventeen measured it. Both systems ran a sys bench write-only test for thirty minutes.",
              "mark": ["store"]},
             {"say": "Mirrored MySQL made 780,000 transactions, at 7.4 I/Os each.",
              "voice": "Mirrored My Sequel made seven hundred eighty thousand transactions, at seven point four I O operations each.",
              "mark": ["tally"], "line": [0, 1]},
             {"say": "Aurora made 27,378,000 transactions, at 0.95 I/Os each. That is 35 times the transactions.",
              "voice": "Aurora made twenty-seven million three hundred seventy-eight thousand transactions, at zero point nine five I O operations each. That is thirty-five times the transactions.",
              "mark": ["store"], "line": [2, 3, 4], "notes": [["top", "35 times the transactions", "mint"]]},
             {"say": "The paper says it in one heading: the log is the database. The shop sends only its notebook lines to the store room.",
              "mark": ["book"], "move": [[A_N, "write", 0], [N_S, "write", 600], [N_S, "write", 1200]],
              "notes": [["left", "only the notebook lines", "sand"]]},
             {"say": "In Aurora, the store room is a fleet of storage machines. They build the pages from the notebook lines, so pages do not cross the network.",
              "mark": ["store"], "set": {"store": {"open": 1}}, "notes": [["top", "the log is the database", "mint"]]},
         ]},
        {"part": 2, "title": "Six copies: a write needs four, a read three",
         "chips": ["10 GB segments, 2 copies per zone", "20 ways to lose 3: no write", "A zone down: still writes"],
         "show": SHOP + ["book", "store"], "links": links(A_N, N_S), "set": {"book": {"rows": 5}, "store": {"open": 1}},
         "code": {"title": "QuorumDemo.kt and its output", "lines": cut("quorum box3 run_quorum",
             "const val WRITE_QUORUM = 4",
             "const val READ_QUORUM = 3",
             "lost  cases  writes ok  reads ok",
             "   2     15         15        15",
             "   3     20          0        20",
             "   4     15          0         0",
             "zone a fails, then c2 dies   alive 3",
             "  ... writes no   reads yes")},
         "beats": [
             {"say": "Aurora cuts the data into 10 GB segments. Each segment has 6 copies, 2 in each of 3 availability zones.",
              "voice": "Aurora cuts the data into ten gigabyte segments. Each segment has six copies, two in each of three availability zones.",
              "mark": ["store"], "notes": [["top", "6 copies in 3 zones", "plain"]]},
             {"say": "A write counts when 4 copies have it, and a read needs 3. These numbers are quorums: how many copies must answer.",
              "voice": "A write counts when four copies have it, and a read needs three. These numbers are quorums: how many copies must answer.",
              "mark": ["store"], "line": [0, 1], "notes": [["left", "write 4, read 3", "plain"]]},
             {"say": "Make a guess: of 20 ways to lose three copies, how many still allow a write?",
              "voice": "Make a guess: of twenty ways to lose three copies, how many still allow a write?",
              "mark": ["store"], "line": [2]},
             {"say": "The answer is zero. All 20 ways still allow a read.",
              "voice": "The answer is zero. All twenty ways still allow a read.",
              "mark": ["store"], "line": [4], "notes": [["top", "3 copies lost: no write", "danger"]]},
             {"say": "So Aurora can lose a full zone and still write. It can lose a zone plus one more node and still read.",
              "mark": ["store"], "line": [6, 7], "notes": [["top", "a zone down: still writes", "mint"]]},
         ]},
        {"part": 2, "title": "Four and three overlap, so no write is lost",
         "chips": ["4 + 3 > 6 and 4 + 4 > 6", "`WRITE_QUORUM = 3`: checks false", "The instance memory: a cache"],
         "show": SHOP + ["book", "store"], "links": links(A_N, N_S), "set": {"book": {"rows": 5}, "store": {"open": 1}},
         "callout": ["insight", "Rule", "Ask where the durable copy is, and what is only a cache."],
         "code": {"title": "Output of QuorumDemo", "lines": cut("box3 run_quorum run_quorum-w3",
             "overlaps every write quorum: true",
             "(4 + 3 > 6 is true)",
             "(4 + 4 > 6 is true)",
             "WRITE_QUORUM = 3",
             "   3     20         20        20",
             "(3 + 3 > 6 is false)")},
         "beats": [
             {"say": "Why four and three? Four plus three is more than six, so each read meets the last write on one copy at least.",
              "mark": ["store"], "line": [0, 1, 2]},
             {"say": "Now change the write quorum to three. Two writes can then get three different copies each, and two writes that disagree both succeed.",
              "mark": ["store"], "line": [3, 4, 5], "notes": [["top", "write 3: two writes win", "danger"]]},
             {"say": "So ask this of each system: where is the durable copy? In Aurora, the six copies are durable, and the memory of the instance is a cache.",
              "mark": ["store"], "notes": [["top", "where is the durable copy?", "mint"]]},
         ]},
        # ================= part 4: serverless
        {"part": 3, "title": "Shop C opens only when a call comes",
         "chips": ["A function for one request", "Cold starts: under 1% of calls", "The start costs money now"],
         "show": TOWN, "links": links(B_P, P_C), "set": {"shopC": {"closed": True}, "phone": {"state": "down"}},
         "beats": [
             {"say": "Must each shop stay open all night? Now shop C opens only when a call comes, and you pay for its open minutes.",
              "mark": ["shopC"], "notes": [["right", "rented by the call", "sand"]]},
             {"say": "That is serverless, also called functions as a service. You give the cloud provider a function: code that handles one request.",
              "mark": ["shopC"], "notes": [["top", "serverless: a function per request", "plain"]]},
             {"say": "You never choose a machine. The provider starts copies when requests arrive, and with no requests, the bill is zero.",
              "mark": ["shopC"]},
             {"say": "The first call waits while the shop opens. That wait is a cold start, and AWS Lambda calls the start the INIT phase.",
              "voice": "The first call waits while the shop opens. That wait is a cold start, and A W S Lambda calls the start the init phase.",
              "mark": ["shopC"], "set": {"shopC": {"closed": False}, "phone": {"state": "ring"}}, "move": [[P_C, "msg", 0]],
              "notes": [["right", "the first call waits", "danger"]]},
             {"say": "Since August 2025, AWS bills that phase for each kind of function. Cold starts came in under 1% of invocations.",
              "voice": "Since August twenty twenty-five, A W S bills that phase for each kind of function. Cold starts came in under one percent of invocations.",
              "mark": ["shopC"], "set": {"shopC": {"closed": False}, "phone": {"state": "up"}}},
         ]},
        {"part": 3, "title": "Steady work costs more when rented by the call",
         "chips": ["Three jobs, steady or bursty", "Prime Video: over 90% less", "A cold start on a payment"],
         "show": TOWN, "links": links(B_P, P_C), "set": {"phone": {"state": "up"}},
         "code": {"title": "Three jobs, and the answers", "lines": cut("box4",
             "Job 1: the nightly payout job,",
             "Job 2: a webhook from a card company,",
             "Job 3: a fraud score for each payment,",
             "Job 1 is steady and heavy: a rented machine",
             "Job 2 is light and bursty: serverless fits",
             "Job 3 is steady and on the path")},
         "beats": [
             {"say": "The Prime Video team moved one service off Step Functions and Lambda, into one program.",
              "mark": ["shopC"]},
             {"say": "The team wrote that the move cut the infrastructure cost by over 90%. The reasons were a charge for each state transition and many calls to S3.",
              "voice": "The team wrote that the move cut the infrastructure cost by over ninety percent. The reasons were a charge for each state transition and many calls to S three.",
              "mark": ["shopC"], "notes": [["top", "steady work: over 90% less", "plain"]]},
             {"say": "That is one service, so it does not prove a rule. Now mark three jobs as steady or bursty.",
              "mark": ["phone"], "line": [0, 1, 2]},
             {"say": "The nightly payout job is steady and heavy: keep a rented machine. A webhook 20 times an hour is light and bursty: serverless fits.",
              "voice": "The nightly payout job is steady and heavy: keep a rented machine. A webhook twenty times an hour is light and bursty: serverless fits.",
              "mark": ["shopC"], "line": [3, 4], "move": [[P_C, "msg", 0]],
              "notes": [["top", "bursty: rent; steady: a machine", "mint"]]},
             {"say": "A fraud score on each payment is steady, and a person waits for it. A cold start hurts there, so keep a machine.",
              "mark": ["shopB"], "line": [5]},
         ]},
        # ================= part 5: microservices
        {"part": 4, "title": "Each team owns one shop, and payments cross two",
         "chips": ["One service, one API, one database", "Teams release alone", "No transaction covers two shops"],
         "show": TOWN, "links": links(B_P, P_C), "set": {"phone": {"state": "down"}},
         "code": {"title": "What the split moves to operations", "lines": cut("text",
             "A test of one service needs the services",
             "Each service needs its own releases,",
             "A change of an API can break its callers,",
             "One transaction cannot cover the databases")},
         "beats": [
             {"say": "Now one team runs each shop. In the code, a shop is a microservice: a program with one job, one API and one database.",
              "voice": "Now one team runs each shop. In the code, a shop is a microservice: a program with one job, one A P I and one database.",
              "mark": ["shopB", "shopC"], "notes": [["left", "shop B: one team", "sand"], ["right", "shop C: another team", "sand"]]},
             {"say": "A team can change its shop at any time, if its phone answers stay the same. The API is that list of answers.",
              "voice": "A team can change its shop at any time, if its phone answers stay the same. The A P I is that list of answers.",
              "mark": ["phone"], "notes": [["top", "the API: the phone answers", "plain"]]},
             {"say": "The split moves work from the code to the operations. Tests need the other services, and each service needs a person on call.",
              "mark": ["shopB"], "line": [0, 1, 2]},
             {"say": "And one payment debits a wallet in shop B and credits a cafe in shop C. If the call drops between the steps, no single transaction covers both.",
              "mark": ["shopC"], "set": {"phone": {"state": "down"}}, "links": {P_C: "dashed"}, "line": [3],
              "move": [[B_P, "msg", 0]], "notes": [["top", "two databases: no one transaction", "danger"]]},
             {"say": "For twelve teams, the split lets each team move alone. For three teams, it adds many programs and gives little back.",
              "mark": ["phone"], "notes": [["top", "split for teams, not speed", "mint"]]},
         ]},
        # ================= part 6: COST
        {"part": 5, "title": "One laptop thread beat clusters of 128 cores",
         "chips": ["COST: hardware to beat one thread", "Spark 1,784 s; one thread 15 s", "A framework pays per record"],
         "show": TOWN, "links": links(), "set": {"phone": {"state": "down"}},
         "code": {"title": "The COST paper (HotOS 2015)", "lines": cut("text",
             "Spark took 1,784 s and GraphX took 251 s,",
             "  each on 128 cores.",
             "Union-find on one thread took 15 s.",
             "GraphX took 419 s on 128 cores,",
             "  and one thread took 300 s from an SSD.")},
         "beats": [
             {"say": "A speed-up curve compares a system with itself. It does not say if you need the system at all.",
              "mark": ["shopB", "shopC"]},
             {"say": "In 2015, McSherry, Isard and Murray gave a measure: COST, the configuration that outperforms a single thread.",
              "voice": "In twenty fifteen, McSherry, Isard and Murray gave a measure: cost, the configuration that outperforms a single thread.",
              "mark": ["anna"], "notes": [["top", "COST: beat one thread first", "plain"]]},
             {"say": "They ran graph problems on the Twitter graph. For connected components, Spark took 1,784 seconds on 128 cores.",
              "voice": "They ran graph problems on the Twitter graph. For connected components, Spark took one thousand seven hundred eighty-four seconds on one hundred twenty-eight cores.",
              "mark": ["shopB", "shopC"], "line": [0, 1]},
             {"say": "GraphX took 251 seconds on the same 128 cores.",
              "voice": "Graph X took two hundred fifty-one seconds on the same one hundred twenty-eight cores.",
              "mark": ["shopB", "shopC"], "line": [0, 1]},
             {"say": "Union-find on one thread took 15 seconds. For PageRank, GraphX took 419 seconds, and one thread took 300.",
              "voice": "Union find on one thread took fifteen seconds. For page rank, Graph X took four hundred nineteen seconds, and one thread took three hundred.",
              "mark": ["anna"], "line": [2, 3, 4], "notes": [["top", "one thread: 15 s", "mint"]]},
             {"say": "Why so slow? A framework pays for each record and for each round of coordination.",
              "mark": ["phone"]},
         ]},
        {"part": 5, "title": "The cluster needs 16 workers to beat Anna",
         "chips": ["100 ns a payment, or 1,000 ns", "COST: 16 workers, 99.7 ms", "Slow shuffle: no size wins"],
         "callout": ["next", "Rule", "Time one good program on one thread before you build a cluster."],
         "show": TOWN, "links": links(A_T), "set": {"tally": {"marks": 2}, "phone": {"state": "down"}},
         "code": {"title": "Settlement.kt and ScalingDemo", "lines": cut("settle box1 box6 run_scaling-1 run_scaling-2",
             "val singlePaymentNs: Double = 100.0,",
             "val clusterPaymentNs: Double = 1_000.0,",
             "one thread, plain loop: 100.0 ms",
             "COST: 16 workers to beat one thread",
             "measured best: 48 workers, 73.7 ms",
             "... -Pargs='2 20'",
             "COST: unbounded")},
         "beats": [
             {"say": "Back in the first shop, Anna adds up all the payments alone, with a plain loop.",
              "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"], "move": [[A_T, "write", 0]]},
             {"say": "Make a guess: how long does one thread need for 1,000,000 payments?",
              "voice": "Make a guess: how long does one thread need for one million payments?",
              "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"]},
             {"say": "One thread takes 100.0 ms. The cluster pays 1,000 ns for each payment in place of 100 ns, plus the startup and the shuffle.",
              "voice": "One thread takes one hundred milliseconds. The cluster pays one thousand nanoseconds for each payment in place of one hundred, plus the startup and the shuffle.",
              "mark": ["tally"], "dim": ["shopB", "shopC", "phone", "ben"], "line": [0, 1, 2],
              "notes": [["top", "one thread: 100.0 ms", "mint"]]},
             {"say": "It needs 16 workers to beat the loop, at 99.7 ms. Its best is 73.7 ms, at 48 workers.",
              "voice": "It needs sixteen workers to beat the loop, at ninety-nine point seven milliseconds. Its best is seventy-three point seven milliseconds, at forty-eight workers.",
              "mark": ["shopB", "shopC"], "dim": ["phone", "ben"], "line": [3, 4],
              "notes": [["top", "16 workers beat one thread", "danger"]]},
             {"say": "With a shuffle of 2 ms for each pair, no cluster size wins at all.",
              "voice": "With a shuffle of two milliseconds for each pair, no cluster size wins at all.",
              "mark": ["shopB", "shopC"], "dim": ["phone", "ben"], "line": [5, 6]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle, from the `labs` folder", "7 tests fail, then pass", "The clock is virtual"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note run_l05-stub run_l05-sol box1 box6 run_scaling-200",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.found.l05.*'",
             "7 tests completed, 7 failed",
             "sim/src/main/kotlin/sfz/found/l05/Scaling.kt",
             "./gradlew :sim:test --tests 'sfz.found.l05.*'",
             "... beats one thread() PASSED",
             "BUILD SUCCESSFUL in 14s",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.found.l05.demo.ScalingDemoKt",
             "  -Pargs='0.5 200'",
             "USL fit: alpha 0.1744  beta 0.000402  peak at 45 workers",
             "COST: unbounded, no number of workers beats one thread")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 7 tests failed at first.",
              "voice": "On the test Mac, all seven tests failed at first.",
              "line": [2]},
             {"say": "In `Scaling.kt`, write `amdahl`, `usl`, `uslPeak`, `fitUsl` and `cost`. The KDoc of each function gives its formula.",
              "voice": "In scaling dot K T, write Amdahl, U S L, U S L peak, fit U S L and cost. The K doc of each function gives its formula.",
              "line": [3]},
             {"say": "Run the tests again until all 7 pass.",
              "voice": "Run the tests again until all seven pass.",
              "line": [4, 5, 6]},
             {"say": "Last, run the demo with a startup of 200 ms. Alpha grows to 0.1744, and no number of workers beats one thread.",
              "voice": "Last, run the demo with a startup of two hundred milliseconds. Alpha grows to zero point one seven four four, and no number of workers beats one thread.",
              "line": [7, 8, 9, 10, 11]},
         ]},
        {"part": 5, "title": "The next evening, you time Anna first",
         "chips": ["Measure four or five worker counts", "One good thread first", "Alpha, beta and lost messages"],
         "show": TOWN, "links": links(A_T), "set": {"tally": {"marks": 2}, "phone": {"state": "down"}},
         "code": {"title": "Your machine", "lines": cut("text",
             "sysctl -n hw.ncpu",
             "nproc",
             "the test Mac printed 12")},
         "beats": [
             {"say": "The next evening, you time Anna first. One good thread finishes the payout job in 100.0 ms.",
              "voice": "The next evening, you time Anna first. One good thread finishes the payout job in one hundred milliseconds.",
              "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"], "move": [[A_T, "write", 0]],
              "notes": [["top", "time one thread first", "mint"]]},
             {"say": "There are good reasons to spread out. The data can be too large for one machine, a zone can fail, or users live on many continents.",
              "mark": ["shopB", "shopC"]},
             {"say": "Each reason pays the alpha, the beta and the lost messages of the shops.",
              "mark": ["phone"]},
             {"say": "On a Mac, `sysctl` shows the workers of one machine. The test Mac printed 12.",
              "voice": "On a Mac, sys C T L shows the workers of one machine. The test Mac printed twelve.",
              "mark": ["anna", "ben"], "line": [0, 2]},
             {"say": "In your code, measure four or five worker counts before you add more. What does one good thread take?",
              "mark": ["anna"], "notes": [["top", "what does one thread take?", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"closing", "heading", "evening", "morning", "nothing", "thing", "string", "during", "pending", "setting", "blocking", "scaling"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/found-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
