#!/usr/bin/env python3
"""The story video of dist-03, "Clocks you can't trust: wall clocks, monotonic clocks and NTP": writes
content/story/dist-03.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist03_stage.py):
the same clothes shop, the same two tills, the same shoebox of latest receipts, time server, stopwatch and hourglass,
and it plays alone.

The plan:
- The place: your clothes shop with two tills. Each till prints the time on each receipt, and each evening you keep only the receipt with the latest time for each item (the shoebox: the store, last write wins).
- The people: Nina at till A and Omar at till B (in the code, two copies of the payments program, pod-a and pod-b).
- The stake: a customer returns a jacket at till B, and the books say that it was never returned: the store drops the refund and still says OK.
- Steps 1 to 3 (part 1): the shop and the stake; a wall clock that steps back one second makes an 18 ms trip read -982 ms, and Random.nextLong throws (WallClockDemo); Cloudflare 2017; the stopwatch nanoTime for a duration, the wall clock only for a time that another machine reads.
- Steps 4 to 7 (part 2): crystals drift (ppm; DriftDemo: 23,328 ms apart in a day); NTP pulls the clocks back (970, 16, 7 ms) and a one-way queue fools it; an honest clock gives earliest and latest (Spanner epsilon 1 to 7 ms, the sawtooth, bounds() in the lab); containers share one wall clock, so the lab hands each pod its own java.time.Clock.
- Steps 8 to 10 (part 3): the jacket trace (captured 10:00:00.002, refunded 09:59:59.993, dropped with an OK) and last write wins with client stamps; a sequence diagram of the four writes, four OKs, two lost; the skew must beat the 6 ms gap (5 ms loses nothing, 7 ms loses 50 of 100 in the lab test).
- Steps 11 and 12 (part 4): LwwDemo, 1,000 writes: 4.2% at 10 ms, 13.8% at 20 ms, 50% from 100 ms; Jepsen and Cassandra, 285 writes; better clocks fail as a fix; the real fixes compare no stamps from two machines.
- Steps 13 and 14 (part 5): commit wait: stamp at TT.now().latest, hide the commit until earliest passes it (writeWithCommitWait); a sequence diagram of the trace by hand: bound 4 ms, wait about 8 ms, twice the bound; the property test of 200 runs.
- Steps 15 to 18 (part 6): the price (CommitWaitDemo: 9.0, 41.0, 501.0 ms, pod-a 3.0 ms); a bound that lies loses 71 of 1,000; CockroachDB crashes past 500 ms; leap seconds; how to do it on your computer; the return.
- The first fix that fails: better clocks. A sync each 30 s still leaves the tills 7 ms apart, more than the 6 ms gap, and 20 ms of skew lost 13.8% of confirmed writes.
- The turn: each till prints the latest time that it can be, and holds the receipt until that time is past on each honest clock (commit wait).
- The real thing: WallClockDemo, DriftDemo, LwwDemo and CommitWaitDemo output, the container box, LwwRegister.apply, writeWithCommitWait and the lab test, in code panels, two sequence diagrams and one terminal block.
- The cost or the limit: the wait is about twice the bound (41.0 ms for 20 ms), and it is safe only while the bound is honest (a bound that claims 5 ms for 20 ms of skew lost 71 writes).
- The return: that evening, the books show the return. In your code, look for currentTimeMillis() or Instant.now() next to a subtraction, and for one cell that two services write with client clocks.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist03_stage import STAGE         # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-03"
LESSON = json.loads((ROOT / "content/lessons/dist-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "wall": (LAB / "demo/kotlin/sfz/dist/l03/demo/WallClockDemo.kt").read_text(),
    "clk": (LAB / "solution/kotlin/sfz/dist/l03/Clocks.kt").read_text(),
    "reg": (LAB / "solution/kotlin/sfz/dist/l03/Registers.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/dist/l03/LastWriteWinsTest.kt").read_text(),
    "cwkt": (LAB / "demo/kotlin/sfz/dist/l03/demo/CommitWaitDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab: lab["run"], from the labs folder
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):      # the measured output of the test Mac (wall, drift, ns, lww, lww5, cw, stubtest, solutiontest)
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


A_S, B_S, T_A, T_B = "as", "bs", "ta", "tb"
BASE = ["books", "tilla", "tillb"]
HIDE_T = {T_A: "hide", T_B: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
slots = json.loads(json.dumps(STAGE["slots"]))
slots["left"] = {"wide": [-250, -40], "phone": [0, 150]}
slots["right"] = {"wide": [250, -40], "phone": [0, 180]}

P_A, P_S, P_B = "Nina: pod-a", "Shoebox: store", "Omar: pod-b"
SEQ_TRACE = seq([P_A, P_S, P_B], [
    {"from": P_A, "to": P_S, "label": "captured @ .002"},
    {"from": P_S, "to": P_A, "label": "OK", "kind": "reply"},
    {"from": P_B, "to": P_S, "label": "refunded @ 09:59:59.993"},
    {"from": P_S, "to": P_B, "label": "OK (dropped)", "kind": "reply"},
    {"from": P_A, "to": P_S, "label": "settled @ .014"},
    {"from": P_S, "to": P_A, "label": "OK", "kind": "reply"},
    {"from": P_B, "to": P_S, "label": "chargeback @ .005"},
    {"from": P_S, "to": P_B, "label": "OK (dropped)", "kind": "reply"},
], label="Last write wins with pod-b 15 ms behind: four writes, four OKs, two writes dropped")

C_B, C_C, C_S = "Omar: pod-b", "Till clock", "Shoebox: store"
SEQ_WAIT = seq([C_B, C_C, C_S], [
    {"from": C_B, "to": C_C, "label": "bounds()"},
    {"from": C_C, "to": C_B, "label": ".096 to .104", "kind": "reply"},
    {"from": C_B, "to": C_S, "label": "write, stamp .104"},
    {"from": C_S, "to": C_B, "label": "OK", "kind": "reply"},
    {"from": C_B, "to": C_C, "label": "earliest > .104? no"},
    {"from": C_B, "to": C_C, "label": "at .108: yes, done"},
], label="Commit wait by hand: a bound of 4 ms, the stamp at the latest end, a wait of about 8 ms")

DRIFT = cut("text",
            "one clock 150 ppm fast and one 120 ppm slow",
            "never synced: 23,328 ms apart after one day",
            "synced each hour: 970 ms",
            "each 64 s: 16 ms",
            "each 30 s: 7 ms")

STORY = {
    "slug": "dist-03", "lesson": "dist-03", "section": 0,
    "title": "Two tills, two clocks: why a slow clock drops a refund, and how commit wait stops it",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: two clocks for two jobs
        {"part": 0, "title": "Two tills stamp receipts, and the latest wins",
         "chips": ["Two copies of one program", "Each write carries a clock stamp", "A refund can vanish"],
         "show": BASE, "links": HIDE_T,
         "beats": [
             {"say": "This is your clothes shop. It has two tills, and each till prints the time on each receipt.",
              "mark": ["tilla", "tillb"], "move": [[A_S, "write", 0], [B_S, "write", 400]],
              "notes": [["top", "two tills, two clocks", "sand"]]},
             {"say": "Nina works at till A, and Omar works at till B.",
              "mark": ["tilla", "tillb"]},
             {"say": "Each evening, you keep only the receipt with the latest time for each item. The shoebox holds those receipts.",
              "mark": ["books"], "notes": [["top", "keep the latest receipt", "sand"]]},
             {"say": "In the code, each till is one copy of the payments program, pod-a and pod-b. The shoebox is the store.",
              "voice": "In the code, each till is one copy of the payments program, pod A and pod B. The shoebox is the store.",
              "mark": ["books"], "notes": [["top", "tills: pods; shoebox: store", "sand"]]},
             {"say": "One evening, the books say that a returned jacket was never returned. Nobody saw an error.",
              "mark": ["books"], "notes": [["top", "the refund is gone", "danger"]]},
             {"say": "To find the cause, look at the clocks. First: what does a till clock measure?",
              "mark": ["tilla"]},
         ]},
        {"part": 0, "title": "A wall clock can step back one second",
         "chips": ["`currentTimeMillis()` for a duration", "A step back of 1 s", "18 ms reads -982 ms"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "WallClockDemo.kt", "lines": cut("wall",
             "val wall = SteppedClock(Clock.systemUTC(),",
             "  stepAfterReads = 1, stepMs = -1_000)",
             "val start = wall.millis()",
             "val t0 = System.nanoTime()",
             "Thread.sleep(12)",
             "val rttWall = wall.millis() - start",
             "val rttMono = (System.nanoTime() - t0)...",
             "val jitter = Random(1).nextLong(rtt)")},
         "beats": [
             {"say": "Nina also times each card payment. She reads the till clock at the start and at the end.",
              "mark": ["tilla"], "line": [2, 5]},
             {"say": "The till clock is a wall clock. It tries to match real time, so a time server corrects it.",
              "mark": ["tilla"], "notes": [["top", "a wall clock gets corrected", "plain"]]},
             {"say": "A correction can be a step. Here, the clock steps back one second in the middle of the payment.",
              "mark": ["tilla"], "line": [0, 1], "notes": [["top", "a 1 s step back", "danger"]]},
             {"say": "The demo waits about twelve milliseconds for the answer. Make a guess: what duration does the wall clock give?",
              "mark": ["tilla"], "line": [4]},
             {"say": "It gives -982 ms. Then `Random.nextLong` gets a negative bound and throws an exception.",
              "voice": "It gives minus nine hundred eighty-two milliseconds. Then random next long gets a negative bound and throws an exception.",
              "mark": ["tilla"], "line": [5, 7], "set": {"tilla": {"bad": True}},
              "notes": [["top", "-982 ms: IllegalArgumentException", "danger"]]},
         ]},
        {"part": 0, "title": "Time a wait with the stopwatch, nanoTime",
         "chips": ["`nanoTime()` counts elapsed time", "The same trip: 18 ms", "Its origin means nothing"],
         "show": BASE + ["watch"], "links": HIDE_T,
         "code": {"title": "Output of WallClockDemo", "lines": cut("run_wall box1",
             "currentTimeMillis: smallest step 1 ms",
             "nanoTime:          smallest step 41 ns",
             "round trip from the wall clock: -982 ms",
             "round trip from nanoTime:       18 ms",
             "Random.nextLong(-982) with the wall clock",
             "  ...IllegalArgumentException")},
         "beats": [
             {"say": "This bug is real. On 1 January 2017, a leap second stepped clocks back at Cloudflare.",
              "voice": "This bug is real. On the first of January, twenty seventeen, a leap second stepped clocks back at Cloudflare.",
              "mark": ["tilla"], "line": [2, 4, 5]},
             {"say": "A round trip in its Go code came out negative, and a random call panicked. The bug hit about 0.2% of DNS queries at the peak.",
              "voice": "A round trip in its Go code came out negative, and a random call panicked. The bug hit about zero point two percent of D N S queries at the peak.",
              "mark": ["tilla"], "notes": [["top", "Cloudflare DNS, 2017", "plain"]]},
             {"say": "So Nina times each wait with a stopwatch. In Java, the stopwatch is `System.nanoTime()`, a monotonic clock that never steps back.",
              "voice": "So Nina times each wait with a stopwatch. In Java, the stopwatch is system nano time, a monotonic clock that never steps back.",
              "mark": ["watch"], "set": {"watch": {"value": 0.6}, "tilla": {"bad": False}},
              "notes": [["top", "the stopwatch: nanoTime", "sand"]]},
             {"say": "The same trip on `nanoTime` reads 18 ms. Its count starts from an arbitrary point, so only a difference of two readings means something.",
              "voice": "The same trip on nano time reads eighteen milliseconds. Its count starts from an arbitrary point, so only a difference of two readings means something.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": 0.6}},
              "notes": [["top", "nanoTime: 18 ms", "mint"]]},
             {"say": "The rule: use `nanoTime` for a timeout, a deadline or a latency. Use the wall clock only for a time that another machine reads.",
              "voice": "The rule: use nano time for a timeout, a deadline or a latency. Use the wall clock only for a time that another machine reads.",
              "mark": ["watch"], "line": [0, 1], "set": {"watch": {"value": 0.6}},
              "notes": [["top", "durations: nanoTime", "mint"]]},
             {"say": "The receipts need the wall clock, because the shoebox compares them. So how wrong is a till clock?",
              "mark": ["tillb"], "set": {"watch": {"value": 0.6}}},
         ]},
        # ================= part 2: clocks drift, and NTP pulls them back
        {"part": 1, "title": "Each till clock drifts a little each second",
         "chips": ["A quartz crystal and a counter", "150 ppm fast, 120 ppm slow", "Never synced: 23,328 ms apart"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "DriftDemo, on the test Mac", "lines": DRIFT},
         "beats": [
             {"say": "Each till clock is a quartz crystal and a counter. A crystal runs a little fast or a little slow.",
              "mark": ["tillb"]},
             {"say": "The rate is in parts per million. One part per million is one microsecond each second, about eighty-six milliseconds a day.",
              "mark": ["tillb"], "notes": [["top", "1 ppm: 86 ms daily", "plain"]]},
             {"say": "The drift demo runs Nina's clock 150 parts per million fast, and Omar's clock 120 slow.",
              "voice": "The drift demo runs Nina's clock one hundred fifty parts per million fast, and Omar's clock one hundred twenty slow.",
              "mark": ["tilla", "tillb"], "line": [0],
              "notes": [["left", "150 ppm fast", "plain"], ["right", "120 ppm slow", "plain"]]},
             {"say": "Make a guess: how far apart are the two clocks after one day, with no sync?",
              "mark": ["tilla", "tillb"]},
             {"say": "They are 23,328 ms apart: more than twenty-three seconds. The difference between two clocks is the clock skew.",
              "voice": "They are twenty-three thousand three hundred twenty-eight milliseconds apart: more than twenty-three seconds. The difference between two clocks is the clock skew.",
              "mark": ["tilla", "tillb"], "line": [1], "notes": [["top", "1 day: 23,328 ms apart", "danger"]]},
             {"say": "So who pulls the clocks back?", "mark": ["tilla", "tillb"]},
         ]},
        {"part": 1, "title": "A time server pulls the clocks back",
         "chips": ["NTP: ask a time server", "Each 30 s: 7 ms apart", "A one-way queue fools it"],
         "show": BASE + ["ntp"],
         "code": {"title": "DriftDemo, on the test Mac", "lines": DRIFT},
         "beats": [
             {"say": "Each till asks a time server for the time, and sets its clock. In the code, that is NTP, the network time protocol.",
              "voice": "Each till asks a time server for the time, and sets its clock. In the code, that is N T P, the network time protocol.",
              "mark": ["ntp"], "move": [[T_A, "ping", 0], [T_B, "ping", 300]], "notes": [["top", "time server: NTP", "sand"]]},
             {"say": "Synced each hour, the two clocks were 970 ms apart. Synced each 64 seconds, they were 16 ms apart.",
              "voice": "Synced each hour, the two clocks were nine hundred seventy milliseconds apart. Synced each sixty-four seconds, they were sixteen milliseconds apart.",
              "mark": ["ntp"], "line": [2, 3], "move": [[T_A, "ping", 0], [T_B, "ping", 300]]},
             {"say": "Synced each 30 seconds, they were 7 ms apart.",
              "voice": "Synced each thirty seconds, they were seven milliseconds apart.",
              "mark": ["tilla", "tillb"], "line": [4], "notes": [["top", "30 s sync: 7 ms", "mint"]]},
             {"say": "NTP assumes that the trip to the server takes as long as the trip back.",
              "voice": "N T P assumes that the trip to the server takes as long as the trip back.",
              "mark": ["ntp"], "move": [[T_B, "ping", 0]]},
             {"say": "A queue in one direction breaks that rule, and NTP cannot see it. So no till knows its exact error.",
              "voice": "A queue in one direction breaks that rule, and N T P cannot see it. So no till knows its exact error.",
              "mark": ["tillb"], "notes": [["top", "a one-way queue hides error", "danger"]]},
         ]},
        {"part": 1, "title": "An honest clock gives an interval, not a point",
         "chips": ["Earliest and latest", "Spanner: about 1 to 7 ms", "The bound grows until the sync"],
         "show": BASE + ["ntp"],
         "code": {"title": "DriftDemo and Clocks.kt", "lines": cut("run_drift clk",
             "The error bound with a 30 s poll:",
             "  0 s: 1 ms     5 s: 2 ms    10 s: 3 ms",
             "15 s: 4 ms    20 s: 5 ms    25 s: 6 ms",
             " 30 s: 1 ms    35 s: 2 ms    40 s: 3 ms",
             "119.999 s: 7 ms",
             "fun bounds(): TimeInterval {",
             "  return TimeInterval(now - e, now + e)")},
         "beats": [
             {"say": "So an honest clock gives two times, the earliest and the latest. The true time is between them.",
              "mark": ["tillb"], "notes": [["top", "earliest and latest", "plain"]]},
             {"say": "Half of that width is the error bound. The Spanner paper of Google calls it epsilon.",
              "mark": ["ntp"], "notes": [["top", "the error bound: epsilon", "plain"]]},
             {"say": "The Spanner daemon polls each 30 seconds. Its epsilon is a sawtooth from about 1 to 7 ms, and 4 ms most of the time.",
              "voice": "The Spanner daemon polls each thirty seconds. Its epsilon is a sawtooth from about one to seven milliseconds, and four most of the time.",
              "mark": ["ntp"], "move": [[T_A, "ping", 0], [T_B, "ping", 300]]},
             {"say": "The drift demo prints the same sawtooth: 1 ms at each sync, plus 200 ppm of assumed drift.",
              "voice": "The demo prints the same sawtooth: one millisecond at each sync, plus two hundred parts per million of drift.",
              "mark": ["tillb"], "line": [0, 1, 2, 3, 4], "notes": [["top", "sawtooth: 1 to 7 ms", "plain"]]},
             {"say": "In the lab, `bounds()` gives the clock time minus and plus the error bound. AWS ClockBound reports the same pair.",
              "voice": "In the lab, bounds gives the clock time minus and plus the error bound. A W S Clock Bound reports the same pair.",
              "mark": ["tillb"], "line": [5, 6]},
         ]},
        {"part": 1, "title": "Containers on one machine share one wall clock",
         "chips": ["One kernel, one wall clock", "`date -s` is refused", "No container gets its own wall clock"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "The container box, on the test Mac", "lines": cut("run_ns box2",
             "4b8fbafa-240d-4d60-842b-a60ac9b39e7b",
             "4b8fbafa-240d-4d60-842b-a60ac9b39e7b",
             "date: cannot set date: Operation...",
             "3673.11",
             "14:53:54",
             "90073.11",
             "14:53:54")},
         "beats": [
             {"say": "Can you test a slow till with two containers on your laptop? The two containers print the same boot id.",
              "mark": ["tilla", "tillb"], "line": [0, 1]},
             {"say": "They run on one kernel, so they share one wall clock. A container cannot set the date.",
              "mark": ["tilla", "tillb"], "line": [2], "notes": [["top", "one kernel, one wall clock", "danger"]]},
             {"say": "A Linux time namespace moves the monotonic clock by one day. The wall clock shows the same second.",
              "mark": ["tillb"], "line": [3, 4, 5, 6]},
             {"say": "So give the code a different `java.time.Clock`. In the lab, each till gets its own `DriftingClock`.",
              "voice": "So give the code a different Java clock. In the lab, each till gets a clock of its own, with its own drift.",
              "mark": ["tilla", "tillb"], "notes": [["left", "pod-a: on time", "plain"], ["right", "pod-b: 15 ms behind", "plain"]]},
             {"say": "Now the tills are a few milliseconds apart. What does that do to the shoebox?",
              "mark": ["books"]},
         ]},
        # ================= part 3: last write wins drops the refund
        {"part": 2, "title": "Till B's refund loses to a slow stamp",
         "chips": ["Last write wins", "pod-b is 15 ms behind", "The store says OK"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "Registers.kt", "lines": cut("reg",
             "fun apply(write: Write): Boolean {",
             "  val newer = c == null ||",
             "    write.timestampMs > c.timestampMs ||",
             "  if (newer) current = write",
             "  return newer",
             "if (!register.apply(w)) dropped++",
             "sim.after(networkMs) { ack() }")},
         "beats": [
             {"say": "At till A, a customer pays for a jacket. Nina's receipt says `captured`, 10:00:00.002.",
              "voice": "At till A, a customer pays for a jacket. Nina's receipt says captured, two milliseconds past ten.",
              "mark": ["tilla"], "move": [[A_S, "write", 0], [A_S, "back", 900, "back"]],
              "notes": [["top", "captured, 10:00:00.002", "plain"]]},
             {"say": "6 ms later, the customer returns it at till B. Omar's clock is 15 ms slow, so his receipt says 09:59:59.993.",
              "voice": "Six milliseconds later, the customer returns it at till B. Omar's clock is fifteen milliseconds slow, so his receipt says seven milliseconds before ten.",
              "mark": ["tillb"], "move": [[B_S, "write", 0]], "notes": [["top", "refunded, 09:59:59.993", "plain"]]},
             {"say": "The shoebox keeps the receipt with the latest time. So it keeps `captured`, and it drops the refund.",
              "voice": "The shoebox keeps the receipt with the latest time. So it keeps captured, and it drops the refund.",
              "mark": ["books"]},
             {"say": "Then the shoebox tells Omar OK. Nobody sees an error.",
              "mark": ["books"], "move": [[B_S, "back", 0, "back"]], "notes": [["top", "refund dropped, store says OK", "danger"]]},
             {"say": "In the code, this rule is last write wins: the highest stamp wins. The store drops the other write and still sends OK.",
              "mark": ["books"], "line": [0, 1, 2, 5, 6], "notes": [["top", "last write wins (LWW)", "sand"]]},
             {"say": "Who makes the stamp? The Cassandra Java driver docs say that, by default, the driver makes it on the client.",
              "mark": ["tillb"], "notes": [["right", "the stamp: client clock", "plain"]]},
         ]},
        {"part": 2, "title": "Four writes, four OKs, two writes lost",
         "chips": ["The trace of `LwwDemo`", "Stamps from two clocks", "No log line reports it"],
         "flat": {"svg": SEQ_TRACE},
         "beats": [
             {"say": "Here is the full trace of the demo. Nina writes `captured` at 10:00:00.002, and the store says OK.",
              "voice": "Here is the full trace of the demo. Nina writes captured at two milliseconds past ten, and the store says OK.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Omar reads `captured` and writes `refunded`. His stamp is 09:59:59.993, so the store drops it and says OK.",
              "voice": "Omar reads captured and writes refunded. His stamp is seven milliseconds before ten, so the store drops it and says OK.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Nina writes `settled` at 10:00:00.014. The store keeps it.",
              "voice": "Nina writes settled at fourteen milliseconds past ten. The store keeps it.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Omar writes `chargeback`, stamped 10:00:00.005. The store drops it, and it says OK again.",
              "voice": "Omar writes chargeback, stamped five milliseconds past ten. The store drops it, and it says OK again.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "Four writes, four OKs, and two writes are gone. No log line reports it.",
              "n": 8, "hi": ["m3", "m7"]},
             {"say": "Omar loses each write until his clock passes the highest stamp of Nina.",
              "n": 8, "hi": ["p:" + P_B, "m2", "m6"]},
         ]},
        {"part": 2, "title": "The skew must beat the gap between writes",
         "chips": ["The gap here: 6 ms", "5 ms of skew: nothing lost", "7 ms: half the writes lost"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "LastWriteWinsTest.kt", "lines": cut("test",
             "// pod-b writes 6 ms after pod-a's write",
             "assertThat(chain(offsetB = -5).first.lost)",
             "  .isEmpty()",
             "assertThat(chain(offsetB = -7).first.lost)",
             "  .hasSize(50)")},
         "beats": [
             {"say": "Why did the refund lose? Omar wrote 6 ms after Nina, and he read her write first.",
              "voice": "Why did the refund lose? Omar wrote six milliseconds after Nina, and he read her write first.",
              "mark": ["tillb"], "line": [0], "notes": [["top", "the gap: 6 ms", "plain"]]},
             {"say": "A skew loses a write when it is larger than that gap. The second writer saw the first write.",
              "mark": ["books"], "notes": [["top", "skew larger than gap: loss", "danger"]]},
             {"say": "Make a guess: with Omar 5 ms slow, what does the demo lose? It loses nothing, because 5 is less than 6.",
              "voice": "Make a guess: with Omar five milliseconds slow, what does the demo lose? It loses nothing, because five is less than six.",
              "mark": ["tillb"], "line": [1, 2], "notes": [["top", "5 ms skew: 0 lost", "mint"]]},
             {"say": "The lab test says the same. At 7 ms of skew, the chain loses 50 of 100 writes.",
              "voice": "The lab test says the same. At seven milliseconds of skew, the chain loses fifty of one hundred writes.",
              "mark": ["books"], "line": [3, 4], "notes": [["top", "7 ms: 50 lost", "danger"]]},
             {"say": "Synced each 30 seconds, the tills were still 7 ms apart. So how much skew is too much?",
              "voice": "Synced each thirty seconds, the tills were still seven milliseconds apart. So how much skew is too much?",
              "mark": ["tilla", "tillb"]},
         ]},
        # ================= part 4: a small skew loses many writes
        {"part": 3, "title": "A few milliseconds of skew lose many writes",
         "chips": ["`LwwDemo`: 1,000 writes", "20 ms of skew: 13.8% lost", "The store said OK to each"],
         "show": BASE, "links": HIDE_T,
         "code": {"title": "Output of LwwDemo", "lines": cut("run_lww box3",
             "pod-b behind   acknowledged     lost",
             "0 ms                   1000     0.0%",
             "5 ms                   1000     0.0%",
             "10 ms                  1000     4.2%",
             "20 ms                  1000    13.8%",
             "50 ms                  1000    42.8%",
             "100 ms                 1000    50.0%",
             "1000 ms                1000    50.0%")},
         "beats": [
             {"say": "The demo now sends 1,000 writes in turns from both tills. Between two writes, it waits 0 to 50 ms.",
              "voice": "The demo now sends one thousand writes in turns from both tills. Between two writes, it waits zero to fifty milliseconds.",
              "mark": ["tilla", "tillb"], "move": [[A_S, "write", 0], [B_S, "write", 500], [A_S, "write", 1000]]},
             {"say": "Make a guess: what share of confirmed writes does 20 ms of skew lose?",
              "voice": "Make a guess: what share of confirmed writes does twenty milliseconds of skew lose?",
              "mark": ["books"], "line": [0]},
             {"say": "With 5 ms, the demo lost nothing. With 10 ms, it lost 4.2%.",
              "voice": "With five milliseconds, the demo lost nothing. With ten, it lost four point two percent.",
              "mark": ["books"], "line": [2, 3]},
             {"say": "With 20 ms, it lost 13.8%. The store said OK to each of the 1,000 writes.",
              "voice": "With twenty milliseconds, it lost thirteen point eight percent. The store said OK to each of the one thousand writes.",
              "mark": ["books"], "line": [4], "notes": [["top", "20 ms: 13.8% lost", "danger"]]},
             {"say": "At 100 ms or more, the loss stops at 50.0%. Then the store drops each write of Omar that follows a write of Nina.",
              "voice": "At one hundred milliseconds or more, the loss stops at fifty percent. Then the store drops each write of Omar that follows a write of Nina.",
              "mark": ["tillb"], "line": [6, 7], "notes": [["top", "100 ms and up: 50%", "danger"]]},
         ]},
        {"part": 3, "title": "Better clocks only make the window smaller",
         "chips": ["Jepsen: Cassandra lost 285 writes", "First fix: better clocks", "Better clocks still lose writes"],
         "show": BASE + ["ntp"],
         "code": {"title": "The fixes, from the lesson", "lines": cut("text",
             "Cassandra lost 285 acknowledged writes",
             "Better clocks make the window smaller",
             "1. Write rows that never change",
             "2. Use a conditional write",
             "3. Make the order explicit",
             "   with version vectors",
             "   or with a logical clock")},
         "beats": [
             {"say": "This happens in real databases. In 2013, Kingsbury tested Cassandra with Jepsen, and only one writer wrote at a time.",
              "voice": "This happens in real databases. In twenty thirteen, Kingsbury tested Cassandra with Jepsen, and only one writer wrote at a time.",
              "mark": ["books"]},
             {"say": "Cassandra lost 285 acknowledged writes, about 28%. The post does not name the cause.",
              "voice": "Cassandra lost two hundred eighty-five acknowledged writes, about twenty-eight percent. The post does not name the cause.",
              "mark": ["books"], "line": [0], "notes": [["top", "Jepsen: 285 writes lost", "danger"]]},
             {"say": "So the first fix is better clocks. But a sync each 30 seconds still left 7 ms, and the gap was 6 ms.",
              "voice": "So the first fix is better clocks. But a sync each thirty seconds still left seven milliseconds, and the gap was six.",
              "mark": ["ntp"], "move": [[T_A, "ping", 0], [T_B, "ping", 300]], "notes": [["top", "first fix fails: better clocks", "danger"]]},
             {"say": "Better clocks make the window smaller, and they do not close it. So the real fixes compare no stamps from two machines.",
              "mark": ["ntp"], "line": [1]},
             {"say": "Write rows that never change, one row for each status change. Or use a conditional write, a version vector or a logical clock.",
              "mark": ["books"], "line": [2, 3, 4, 5, 6], "notes": [["top", "compare no clock stamps", "mint"]]},
             {"say": "But some systems must order writes by real time. Can a till wait out its own error?",
              "mark": ["tillb"]},
         ]},
        # ================= part 5: commit wait
        {"part": 4, "title": "Print the latest time, then hold the receipt",
         "chips": ["Stamp at `bounds().latest`", "Wait until `earliest` passes it", "Each commit waits before it shows"],
         "callout": ["insight", "Rule", "Stamp with the latest possible time, and wait until the earliest time passes it."],
         "show": BASE + ["glass"], "links": HIDE_T,
         "code": {"title": "Registers.kt", "lines": cut("reg",
             "val stamp = clock.bounds().latest",
             "store.write(Write(value, stamp, name)) {",
             "  val ackedAt = sim.now",
             "  fun check() {",
             "    if (clock.bounds().earliest > stamp)",
             "      done(sim.now - ackedAt)",
             "    else sim.after(1) { check() }",
             "  check()")},
         "beats": [
             {"say": "Omar prints the latest time that his clock can be. Then he holds the receipt until that time is past.",
              "mark": ["glass"], "move": [[B_S, "write", 0]], "notes": [["top", "print latest, then hold", "sand"]]},
             {"say": "In the code, this is commit wait. Spanner, the database of Google, does it with TrueTime.",
              "voice": "In the code, this is commit wait. Spanner, the database of Google, does it with True Time.",
              "mark": ["glass"], "notes": [["top", "commit wait", "sand"]]},
             {"say": "`TT.now()` returns an interval. The leader stamps the commit no lower than `TT.now().latest`.",
              "voice": "T T now returns an interval. The leader stamps the commit no lower than its latest end.",
              "mark": ["tillb"], "line": [0], "notes": [["right", "stamp: TT.now().latest", "plain"]]},
             {"say": "Clients cannot see the commit until the earliest end passes the stamp.",
              "mark": ["glass"], "line": [4, 5, 6]},
             {"say": "After the wait, the stamp is in the past on each honest clock. So a later write on any till gets a larger stamp.",
              "mark": ["books"], "move": [[A_S, "write", 0], [A_S, "back", 900, "back"]]},
             {"say": "In the lab, the writer reads the latest bound one time, before it sends. After the OK, it checks the earliest bound each millisecond.",
              "mark": ["tillb"], "line": [0, 1, 2, 3, 6, 7]},
         ]},
        {"part": 4, "title": "A 4 ms bound gives an 8 ms wait",
         "chips": ["Bound 4 ms, true time .100", "Stamp .104, done at .108", "Wait: twice the bound"],
         "flat": {"svg": SEQ_WAIT},
         "beats": [
             {"say": "Trace it by hand. Take a bound of 4 ms, and a true time of 10:00:00.100.",
              "voice": "Trace it by hand. Take a bound of four milliseconds, and a true time one hundred milliseconds past ten.",
              "n": 0, "hi": ["p:" + C_B]},
             {"say": "Omar's clock gives the interval from .096 to .104.",
              "voice": "Omar's clock gives the interval from ninety-six to one hundred four milliseconds past ten.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "He stamps the write at .104, the latest end. The store says OK at once.",
              "voice": "He stamps the write at one hundred four, the latest end. The store says OK at once.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "He checks the earliest end each millisecond. It passes .104 when the true time passes .108.",
              "voice": "He checks the earliest end each millisecond. It passes one hundred four when the true time passes one hundred eight.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "So the wait is about 8 ms: twice the bound. The Spanner paper says that the expected wait is at least two epsilon.",
              "voice": "So the wait is about eight milliseconds: twice the bound. The Spanner paper says that the expected wait is at least two epsilon.",
              "n": 6, "hi": ["m5"]},
             {"say": "With honest bounds, the property test of the lab tried 200 random clocks and lost no write. What does the wait cost?",
              "voice": "With honest bounds, the property test of the lab tried two hundred random clocks and lost no write. What does the wait cost?",
              "n": 6},
         ]},
        # ================= part 6: a clock bound is a promise
        {"part": 5, "title": "The wait grows with the bound",
         "chips": ["`CommitWaitDemo`, a sync each second", "20 ms bound: a 41.0 ms wait", "The wait is about twice the bound"],
         "show": BASE + ["glass"], "links": HIDE_T,
         "code": {"title": "CommitWaitDemo, on the test Mac", "lines": cut("text",
             "4 ms behind, with a bound of 4 ms: 0 lost,",
             "  and pod-b waited 9.0 ms on average.",
             "20 ms behind, bound 20 ms: 0 lost, 41.0 ms.",
             "250 ms behind, bound 250 ms: 0 lost,",
             "  501.0 ms.",
             "pod-a waited 3.0 ms in each row.")},
         "beats": [
             {"say": "The commit wait demo runs the same 1,000 writes with commit wait. Both tills sync each second.",
              "voice": "The commit wait demo runs the same one thousand writes with commit wait. Both tills sync each second.",
              "mark": ["glass"], "move": [[A_S, "write", 0], [B_S, "write", 500]]},
             {"say": "Omar's clock is 4 ms behind, with an honest bound of 4 ms. He loses nothing, and he waits 9.0 ms on average.",
              "voice": "Omar's clock is four milliseconds behind, with an honest bound of four. He loses nothing, and he waits nine milliseconds on average.",
              "mark": ["tillb"], "line": [0, 1]},
             {"say": "Make a guess: with Omar 20 ms behind and an honest bound of 20 ms, how long does he wait?",
              "voice": "Make a guess: with Omar twenty milliseconds behind and an honest bound of twenty, how long does he wait?",
              "mark": ["glass"]},
             {"say": "He waits 41.0 ms, and he loses nothing. With 250 ms, he waits 501.0 ms.",
              "voice": "He waits forty-one milliseconds, and he loses nothing. With two hundred fifty, he waits five hundred one milliseconds.",
              "mark": ["glass"], "line": [2, 3, 4], "notes": [["top", "20 ms bound: 41.0 ms", "plain"]]},
             {"say": "Nina's clock is exact, but she cannot know that. So she waits 3.0 ms: her own bound of 1 ms, plus the drift since her sync.",
              "voice": "Nina's clock is exact, but she cannot know that. So she waits three milliseconds: her own bound of one, plus the drift since her sync.",
              "mark": ["tilla"], "line": [5], "notes": [["left", "Nina waits 3.0 ms", "plain"]]},
         ]},
        {"part": 5, "title": "A bound that lies loses 71 writes quietly",
         "chips": ["Bound claims 5 ms, skew 20 ms", "71 of 1,000 lost", "CockroachDB crashes past its offset"],
         "callout": ["warn", "Rule", "Check the clock bound, and stop a machine that breaks it."],
         "show": BASE + ["ntp"],
         "code": {"title": "From the lesson and its demo", "lines": cut("text",
             "20 ms behind, with a bound that claims 5 ms:",
             "71 of 1,000 confirmed writes lost,",
             "with a wait of 11.0 ms.",
             "500 ms by default",
             "if observed offsets exceed it, servers crash",
             "stop leap seconds by 2035 at the latest")},
         "beats": [
             {"say": "Now Omar's clock is 20 ms behind, but his bound claims 5 ms.",
              "voice": "Now Omar's clock is twenty milliseconds behind, but his bound claims five.",
              "mark": ["tillb"], "line": [0], "set": {"tillb": {"bad": True}}, "notes": [["right", "bound claims 5 ms", "danger"]]},
             {"say": "He waits only 11.0 ms, and he loses 71 of 1,000 confirmed writes.",
              "voice": "He waits only eleven milliseconds, and he loses seventy-one of one thousand confirmed writes.",
              "mark": ["books"], "line": [1, 2], "set": {"tillb": {"bad": True}}, "notes": [["top", "claims 5 ms: 71 lost", "danger"]]},
             {"say": "So the bound is a promise. Commit wait is safe only while the promise is true.",
              "mark": ["tillb"], "set": {"tillb": {"bad": True}}, "notes": [["top", "the bound is a promise", "sand"]]},
             {"say": "CockroachDB states a promise too: a maximum offset, 500 ms by default. If observed offsets exceed it, its servers crash.",
              "voice": "Cockroach D B states a promise too: a maximum offset, five hundred milliseconds by default. If observed offsets exceed it, its servers crash.",
              "mark": ["ntp"], "line": [3, 4], "move": [[T_A, "ping", 0], [T_B, "ping", 300]]},
             {"say": "Leap seconds also break clocks. AWS spreads a leap second over time, and its PTP clock does not.",
              "voice": "Leap seconds also break clocks. A W S spreads a leap second over time, and its P T P clock does not.",
              "mark": ["ntp"]},
             {"say": "So do not mix the two sources. The CGPM decided to stop leap seconds by 2035 at the latest.",
              "voice": "So do not mix the two sources. The C G P M decided to stop leap seconds by twenty thirty-five at the latest.",
              "mark": ["ntp"], "line": [5]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "16 tests fail, then pass", "The container box needs Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_wall run_stubtest run_solutiontest run_cw cwkt wall",
             "cd labs",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.dist.l03.demo.WallClockDemoKt",
             "round trip from the wall clock: -982 ms",
             "./gradlew :sim:test --tests 'sfz.dist.l03.*'",
             "16 tests completed, 16 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l03/Clocks.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l03/Registers.kt",
             "./gradlew :sim:test --tests 'sfz.dist.l03.*'",
             "... commit wait keeps every causally later write() PASSED",
             "BUILD SUCCESSFUL in 3s",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.dist.l03.demo.CommitWaitDemoKt",
             "20 ms behind, bound claims 5 ms          71")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the wall clock demo, and find the negative trip.",
              "voice": "Now do it on your own computer. From the labs folder, run the wall clock demo, and find the negative trip.",
              "line": [0, 1, 2, 3]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 16 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all sixteen tests failed at first.",
              "line": [4, 5]},
             {"say": "Write the clock in `Clocks.kt`. Write last write wins and commit wait in `Registers.kt`.",
              "voice": "Write the clock in clocks dot K T. Write last write wins and commit wait in registers dot K T.",
              "line": [6, 7]},
             {"say": "Run the tests again. With the reference answer, all 16 tests passed in 3 seconds.",
              "voice": "Run the tests again. With the reference answer, all sixteen tests passed in three seconds.",
              "line": [8, 9, 10]},
             {"say": "Last, run the commit wait demo, and find the row with the bound that lies.",
              "line": [11, 12, 13]},
         ]},
        {"part": 5, "title": "That evening, the books show the return",
         "chips": ["`currentTimeMillis()` in a subtraction", "One cell, two services", "Client clocks pick the winner"],
         "show": BASE + ["ntp"],
         "code": {"title": "In your code", "lines": cut("text",
             "Search your code for currentTimeMillis()",
             "and Instant.now() next to a subtraction",
             "So a timeout, a deadline and a latency use",
             "nanoTime() or Kotlin's TimeSource.Monotonic",
             "and alert on its offset")},
         "beats": [
             {"say": "That evening, the tills use honest bounds and commit wait. The books show the returned jacket.",
              "mark": ["books"], "move": [[A_S, "write", 0], [B_S, "write", 900], [B_S, "back", 1800, "back"]],
              "notes": [["top", "the return is kept", "mint"]]},
             {"say": "In your code, search for `currentTimeMillis()` and `Instant.now()` next to a subtraction. Each one is a duration on the wall clock.",
              "voice": "In your code, search for current time millis and instant now next to a subtraction. Each one is a duration on the wall clock.",
              "mark": ["tilla"], "line": [0, 1]},
             {"say": "Use `nanoTime` or the monotonic time source of Kotlin for a timeout, a deadline and a latency.",
              "voice": "Use nano time or the monotonic time source of Kotlin for a timeout, a deadline and a latency.",
              "mark": ["tilla"], "line": [2, 3]},
             {"say": "In Cassandra or ScyllaDB, two services that update one cell use last write wins.",
              "voice": "In Cassandra or Scylla D B, two services that update one cell use last write wins.",
              "mark": ["books"], "notes": [["top", "one cell, two services: LWW", "danger"]]},
             {"say": "Check that your machines run chrony or the time service of your cloud, and alert on its offset. Whose clock decides the writes in your code?",
              "mark": ["ntp"], "line": [4], "move": [[T_A, "ping", 0], [T_B, "ping", 300]],
              "notes": [["top", "whose clock decides your writes?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter outside ASCII in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"evening", "nothing", "thing", "string", "something"}:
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
    out = ROOT / "content/story/dist-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
