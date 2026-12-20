#!/usr/bin/env python3
"""The story video of cons-02, "Linearizability: one copy, one timeline": writes content/story/cons-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cons02_stage.py): the same coffee shop
notebook with a copy at two branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your payments app keeps the status of one payment in the coffee shop notebook, copied at an east and a west branch. 1 means authorized, 2 means captured.
- The people: Anna, the head clerk, writes the capture (0 to 60 ms); Leo, your friend, is the fraud check and texts you; you are the email service, and later the payout service.
- The stake: Leo sees 2 at the east branch at 30 ms and texts "it shows paid". At 40 ms you ask the west branch and hear the old value. No copy is broken, and nobody sees an error.
- Steps 1 to 3 (part 1): one register, four bars (CheckerDemo history); Leo sees 2, you read the old value; one instant inside each bar (Herlihy and Wing, 1990), the three rules, the checker says no after 7 steps and yes after 6.
- Steps 4 to 6 (part 2): the checker as a search (locality, minimal operations, Register.step, back at a dead end); the longest prefix and the cache of Lowe; the cost table (31 to 17,117 steps, over 5,000,000 without the cache), NP-complete (1997), Porcupine.
- Steps 7 to 9 (part 3): three jobs (one winner, one owner, one story); a sequence diagram: the message arrives before the change; three fixes (read at Anna, a bookmark, the data in the message), the airline, the rule.
- Steps 10 to 12 (part 4): QuorumDemo (leader 0, follower 424 of 1,000); a sequence diagram of the plain quorum race (seed 5, 9 then 8; 20 of 1,000); the write-back read ABD (1995) in finishRead, 15.3 to 30.7 ms, no compare-and-set.
- Steps 13 to 15 (part 5): etcd reads 0.7 against 0.3 ms, a cut branch must refuse or wait; a sequence diagram of the store buffer test; plain arrays against volatile (725,153 to 1,875,577 against 0), JLS 17.4.4.
- Steps 16 and 17: how to do it on your computer (18 tests, QuorumDemo); the return.
- The first fix that fails: read at a branch, or ask a plain quorum. Branch reads fail 424 of 1,000 histories, a plain quorum 20 of 1,000. A message that starts a branch read finds no payment.
- The turn: the branch phones the head clerk before it answers, the reader writes the value back to a majority first (ABD), or the message carries a bookmark.
- The real thing: the history and the output of CheckerDemo, the search of Checker.kt, the cost table, the QuorumDemo table and its seed 5 lines, finishRead of Stores.kt, StoreBufferDemo and its output, in code panels, two code steps and three sequence diagrams.
- The cost or the limit: each linearizable read waits (etcd 0.7 against 0.3 ms); a cut branch must refuse or wait; ABD doubles the mean read and gives no compare-and-set; volatile pays with waits in the CPU.
- The return: the next day Leo texts again, your branch phones Anna first, and you read 2. In your code, look for reads from replicas that a message or an event starts.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons02_stage import STAGE, east, west          # noqa: E402
from flat import seq                                # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/cons-02"
LESSON = json.loads((ROOT / "content/lessons/cons-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "demo": (LAB / "demo/kotlin/sfz/cons/l02/demo/CheckerDemo.kt").read_text(),
    "checker": (LAB / "solution/kotlin/sfz/cons/l02/Checker.kt").read_text(),
    "stores": (LAB / "solution/kotlin/sfz/cons/l02/Stores.kt").read_text(),
    "sb": (LAB / "demo/kotlin/sfz/cons/l02/demo/StoreBufferDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + _try_text(3),
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (brief/gen/runs/cons-02)
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, with runs of spaces made one, is in one line of one of the sources `where`. A "..." marks a
    cut: the pieces between the cuts come in this order in that same source line."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t).strip()

    def found(pieces, src):
        for row in src.splitlines():
            row, at = sq(row), 0
            for p in pieces:
                at = row.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        return False

    for l in lines:
        pieces = [sq(p) for p in l.split("...") if p.strip()]
        if pieces and not any(found(pieces, SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A_E, A_W, L_E, Y_W, L_Y = "ae", "aw", "le", "yw", "ly"
BASE = ["book", "anna", "east", "west", "le_", "lw_", "leo", "you"]
OLD = {"east": east("1"), "west": west("1"), "book": {"rows": 3, "fresh": False}}
NEW_E = {"east": east("2"), "west": west("1"), "book": {"rows": 4, "fresh": False}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a stopwatch for the price of a linearizable read (part 5), in the place of the checker
things["watch"] = {"kind": "Stopwatch", "at": [4, -4], "phone": None, "name": "Read time", "opts": {"value": 0.1}}

HISTORY = cut("demo",
    "val h = history {",
    "  \"capture\".write(\"status\", 2, 0..60)",
    "  \"ledger\".read(\"status\", null, 5..15)",
    "  \"fraud\".read(\"status\", 2, 20..30)",
    "  \"email\".read(\"status\", null, 40..50)",
    "}")

SEQ_MSG = seq(["Checkout", "Anna", "West branch", "You (payout)"], [
    {"from": "Checkout", "to": "Anna", "label": "save the payment"},
    {"from": "Anna", "to": "Checkout", "label": "ok", "kind": "reply"},
    {"from": "Checkout", "to": "You (payout)", "label": "payment saved (Kafka)", "kind": "async"},
    {"from": "You (payout)", "to": "West branch", "label": "read the payment"},
    {"from": "West branch", "to": "You (payout)", "label": "not found", "kind": "reply"},
    {"from": "Anna", "to": "West branch", "label": "the new line, late", "kind": "async"},
], label="The message arrives before the change: the payout service reads a branch copy that does not have it yet")

SEQ_QUORUM = seq(["Client 1", "Replica A", "Replicas B, C", "Client 2"], [
    {"from": "Client 1", "to": "Replica A", "label": "w(9)", "kind": "async"},
    {"from": "Client 1", "to": "Replicas B, C", "label": "w(9), on its way", "kind": "async"},
    {"from": "Client 2", "to": "Replica A", "label": "read at 211 ms"},
    {"from": "Replica A", "to": "Client 2", "label": "9", "kind": "reply"},
    {"from": "Client 2", "to": "Replicas B, C", "label": "read at 218 ms"},
    {"from": "Replicas B, C", "to": "Client 2", "label": "8", "kind": "reply"},
], label="A plain quorum: a read meets the one replica with the new value, and a later read meets the two others")

SEQ_CPU = seq(["Thread 1", "Memory", "Thread 2"], [
    {"from": "Thread 1", "to": "Memory", "label": "x = 1, parked in a buffer", "kind": "async"},
    {"from": "Thread 2", "to": "Memory", "label": "y = 1, parked in a buffer", "kind": "async"},
    {"from": "Thread 1", "to": "Memory", "label": "read y"},
    {"from": "Memory", "to": "Thread 1", "label": "0", "kind": "reply"},
    {"from": "Thread 2", "to": "Memory", "label": "read x"},
    {"from": "Memory", "to": "Thread 2", "label": "0", "kind": "reply"},
    {"from": "Memory", "to": "Memory", "label": "the two writes land"},
], label="The store buffer test: each core parks its write, both reads run first, and both read 0")

QUORUM_TABLE = cut("run_quorum box4",
    "single leader, reads at the leader",
    "     0 of 1000          21.0",
    "single leader, reads at the follower",
    "   424 of 1000          21.2",
    "quorum n=3 w=2 r=2",
    "    20 of 1000          15.3",
    "quorum n=3 w=2 r=2, sync read repair",
    "     0 of 1000          30.7")

STORY = {
    "slug": "cons-02", "lesson": "cons-02", "section": 0,
    "title": "Linearizable: the branches act as one notebook, and somebody waits",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: one copy, one instant
        {"part": 0, "title": "One payment status, copied at two branches",
         "chips": ["A register: `status` 1, then 2", "Capture writes from 0 to 60 ms", "Four services, four bars"],
         "show": BASE, "set": OLD,
         "code": {"title": "CheckerDemo.kt", "lines": HISTORY},
         "beats": [
             {"say": "Your payments app keeps the status of one payment in the coffee shop notebook. Two branches keep a copy.",
              "mark": ["book"], "notes": [["top", "status: 1 authorized, 2 captured", "sand"]]},
             {"say": "Anna, the head clerk, writes each change first. Then she copies the new line to the east and the west branch.",
              "mark": ["anna"]},
             {"say": "Status 1 means authorized, and 2 means captured. A value that you can read and write is a register.",
              "voice": "Status one means authorized, and two means captured. A value that you can read and write is a register.",
              "mark": ["east", "west"], "notes": [["left", "east: 1", "plain"], ["right", "west: 1", "plain"]]},
             {"say": "In the code, `history` records each operation as a bar: the time of the request and of the answer.",
              "voice": "In the code, history records each operation as a bar: the time of the request and of the answer.",
              "mark": ["book"], "line": [0, 5]},
             {"say": "Capture writes 2 from 0 to 60 ms. The ledger, the fraud check and the email service read the status at that time.",
              "voice": "Capture writes two from zero to sixty milliseconds. The ledger, the fraud check and the email service read the status at that time.",
              "mark": ["anna"], "line": [1, 2, 3, 4]},
         ]},
        {"part": 0, "title": "Leo sees 2, then you read the old value",
         "chips": ["`fraud` reads 2 at 20 to 30 ms", "`email` reads at 40 to 50 ms", "The old value, and no error"],
         "show": BASE, "set": OLD,
         "code": {"title": "CheckerDemo.kt", "lines": HISTORY},
         "beats": [
             {"say": "Anna writes 2 and copies the line to the east branch first. The west branch is busy, so its copy is late.",
              "voice": "Anna writes two and copies the line to the east branch first. The west branch is busy, so its copy is late.",
              "mark": ["anna"], "line": [1], "set": NEW_E, "move": [[A_E, "msg", 0]],
              "notes": [["right", "west: still 1", "danger"]]},
             {"say": "Leo, your friend, runs the fraud check. Between 20 and 30 ms, he reads 2 at the east branch.",
              "voice": "Leo, your friend, runs the fraud check. Between twenty and thirty milliseconds, he reads two at the east branch.",
              "mark": ["leo"], "line": [3], "set": NEW_E, "move": [[L_E, "req", 0], [L_E, "req", 800, "back"]],
              "notes": [["left", "fraud at 30 ms: 2", "plain"]]},
             {"say": "Leo texts you: it shows paid. The text is a second channel, outside the store.",
              "mark": ["leo"], "set": NEW_E, "move": [[L_Y, "mine", 0]]},
             {"say": "You are the email service. Make a guess: at 40 ms, what does the west branch tell you?",
              "voice": "You are the email service. Make a guess: at forty milliseconds, what does the west branch tell you?",
              "mark": ["you"], "set": NEW_E, "line": [4]},
             {"say": "It tells you the old value. No copy is broken, and nobody sees an error.",
              "mark": ["west"], "set": NEW_E, "line": [4], "move": [[Y_W, "req", 0], [Y_W, "req", 800, "back"]],
              "notes": [["right", "email at 40 ms: 1", "danger"]]},
         ]},
        {"part": 0, "title": "Each operation takes effect at one instant",
         "chips": ["Herlihy and Wing, 1990", "One instant inside each bar", "A later read must see 2"],
         "show": BASE, "set": NEW_E,
         "code": {"title": "Output of CheckerDemo", "lines": cut("run_checker box1",
             "as recorded: linearizable no",
             "  (7 search steps)",
             "with email's read returning 2:",
             "  linearizable yes (6 search steps)")},
         "beats": [
             {"say": "Linearizable is the rule of one copy. Each operation seems to take effect at one instant inside its bar.",
              "mark": ["book"], "notes": [["top", "one instant inside each bar", "plain"]]},
             {"say": "Herlihy and Wing gave this rule in 1990. That instant is the linearization point, and the store never reports it.",
              "voice": "Herlihy and Wing gave this rule in nineteen ninety. That instant is the linearization point, and the store never reports it.",
              "mark": ["anna"]},
             {"say": "A read that overlaps the write can return the old value or the new one. So the ledger and Leo are both correct.",
              "mark": ["leo"], "notes": [["left", "overlap: old or new", "mint"]]},
             {"say": "But once one read returns 2, each read that starts later must return it too. Your read started after Leo saw 2.",
              "voice": "But once one read returns two, each read that starts later must return it too. Your read started after Leo saw two.",
              "mark": ["you"], "notes": [["right", "later read must see 2", "danger"]]},
             {"say": "Real time sets the order, also across a text between friends. The lab checker says no after 7 steps, and yes with your read changed to 2.",
              "voice": "Real time sets the order, also across a text between friends. The lab checker says no after seven steps, and yes with your read changed to two.",
              "mark": ["you"], "line": [0, 1, 2, 3], "notes": [["top", "not linearizable", "danger"]]},
         ]},
        # ================= part 2: checking is a search
        {"part": 1, "title": "The checker tries one order at a time",
         "chips": ["The search of Wing and Gong", "Take a minimal operation", "`Register.step`: possible or not"],
         "show": BASE + ["lens"], "set": NEW_E,
         "code": {"title": "Checker.kt", "lines": cut("checker",
             "var minEnd = Long.MAX_VALUE",
             "if (op.start > minEnd) break",
             "val (possible, next) =",
             "  Register.step(state, op)",
             "if (!possible) continue",
             "placed.set(i); path += op",
             "if (go(next)) return true",
             "placed.clear(i)")},
         "beats": [
             {"say": "Linearizability is local: a history passes when each key passes. So the checker checks each key alone, here the status.",
              "mark": ["lens"], "notes": [["top", "the checker: one key alone", "sand"]]},
             {"say": "The checker lays the bars in one order, one operation at a time. This is the search of Wing and Gong.",
              "mark": ["lens"]},
             {"say": "At each step, it takes a minimal operation: no other unplaced operation ended before it started.",
              "mark": ["lens"], "line": [0, 1]},
             {"say": "Then it asks one plain copy: is this answer possible from the current value? `Register.step` gives the answer.",
              "voice": "Then it asks one plain copy: is this answer possible from the current value? Register step gives the answer.",
              "mark": ["lens"], "line": [2, 3, 4]},
             {"say": "If yes, it places the operation and goes one level deeper. At a dead end, it takes the operation back.",
              "mark": ["lens"], "line": [5, 6, 7]},
         ]},
        {"part": 1, "title": "A dead end shows where the history breaks",
         "chips": ["The longest prefix: three operations", "A cache of (placed set, value)", "No path places your read"],
         "show": BASE + ["lens"], "set": NEW_E,
         "code": {"title": "CheckerDemo output, Checker.kt", "lines": cut("run_checker checker",
             "longest prefix:",
             "ledger:r(status)=-@5-15,",
             "capture:w(status,2)@0-60,",
             "fraud:r(status)=2@20-30",
             "val seen = HashSet<Pair<BitSet, Int?>>()",
             "if (!seen.add((placed.clone() as BitSet)",
             "  to state)) return false")},
         "beats": [
             {"say": "For your history, the search places the ledger read first. It returned the old value, and the copy still holds it.",
              "mark": ["lens"], "line": [1]},
             {"say": "Next come the write of 2 and the read of Leo. Both answers are possible.",
              "voice": "Next come the write of two and the read of Leo. Both answers are possible.",
              "mark": ["leo"], "line": [2, 3]},
             {"say": "Now only your read is left, and it says the old value. From 2, one plain copy cannot go back.",
              "voice": "Now only your read is left, and it says the old value. From two, one plain copy cannot go back.",
              "mark": ["you"], "notes": [["right", "your read: no place", "danger"]]},
             {"say": "Each other path dead-ends too. So the history is not linearizable, and the longest prefix shows where it breaks.",
              "mark": ["lens"], "line": [0, 1, 2, 3]},
             {"say": "Gavin Lowe added a cache: the placed operations and the value. The search visits each situation one time only.",
              "mark": ["lens"], "line": [4, 5, 6], "notes": [["top", "the cache of Lowe", "plain"]]},
         ]},
        {"part": 1, "title": "Each overlap of bars multiplies the search",
         "chips": ["Histories that no copy can give", "8 clients: 17,117 steps", "No cache, 4 clients: over 5,000,000"],
         "show": BASE + ["lens"], "set": NEW_E,
         "flat": {"code": {"title": "Output of CheckerDemo -Pargs=cost", "lines": cut("run_cost box2",
             "clients  ops   steps with cache   steps without cache",
             "      2   12                 31                   342",
             "      3   18                120                 25454",
             "      4   24                341           > 5,000,000",
             "      5   30               1137           > 5,000,000",
             "      6   36               2645           > 5,000,000",
             "      7   42               6896           > 5,000,000",
             "      8   48              17117           > 5,000,000")}},
         "beats": [
             {"say": "The cost follows the overlap of the bars, because each overlap is a choice of order. The length matters much less.",
              "line": [0]},
             {"say": "The demo makes histories that one copy cannot give, so the search must try each path. With the cache, 2 clients took 31 steps.",
              "voice": "The demo makes histories that one copy cannot give, so the search must try each path. With the cache, two clients took thirty-one steps.",
              "line": [1]},
             {"say": "Make a guess: how many steps do 8 clients need?",
              "voice": "Make a guess: how many steps do eight clients need?",
              "line": [2, 3, 4, 5, 6]},
             {"say": "17,117 steps. Without the cache, 4 clients passed the limit of 5,000,000 steps.",
              "voice": "Seventeen thousand one hundred seventeen steps. Without the cache, four clients passed the limit of five million steps.",
              "line": [7, 3]},
             {"say": "Gibbons and Korach proved in 1997 that the check is NP-complete. Porcupine, which etcd uses in its tests, splits a history by key.",
              "voice": "Gibbons and Korach proved in nineteen ninety-seven that the check is N P complete. Porcupine, which E T C D uses in its tests, splits a history by key.",
              "line": [0]},
         ]},
        # ================= part 3: jobs that need it
        {"part": 2, "title": "Three jobs need one copy",
         "chips": ["Locks, keys, a second channel", "One winner, one owner, one story", "Two programs both write mine"],
         "show": BASE, "set": NEW_E,
         "beats": [
             {"say": "Most data does not need this promise. A screen of the sales of today can be a second behind.",
              "mark": ["book"]},
             {"say": "One winner: a leader, or the lock for the nightly payout. With stale reads, two programs both read free and both write mine.",
              "mark": ["anna"], "notes": [["top", "one winner: a lock", "plain"]]},
             {"say": "One owner: an idempotency key that only one request can claim. Each needs a linearizable compare-and-set, or one leader that checks.",
              "mark": ["anna"], "notes": [["top", "one owner: compare-and-set", "plain"]]},
             {"say": "One story across channels: checkout saves a payment, then says so on a Kafka topic, as Leo's text did.",
              "mark": ["leo"], "move": [[L_Y, "mine", 0]], "notes": [["top", "one story: two channels", "plain"]]},
             {"say": "The third job fails most quietly. Watch the payout service.",
              "mark": ["you"]},
         ]},
        {"part": 2, "title": "The message arrives before the change",
         "chips": ["A Kafka topic, then a branch read", "The payout finds no payment", "Two channels disagree, no error"],
         "show": BASE, "set": NEW_E,
         "flat": {"svg": SEQ_MSG},
         "beats": [
             {"say": "Checkout saves a payment with Anna, and Anna says ok.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then checkout sends payment saved on the topic. You are now the payout service, and the message reaches you.",
              "n": 3, "hi": ["m2"]},
             {"say": "You read the payment at the west branch. The change is not there yet, so you find no payment.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "You mark the message as failed. No data is lost, and still the two channels disagree.",
              "n": 5, "hi": ["m4"]},
             {"say": "Later, the new line reaches the west branch. The message tells when, and the branch read does not keep that order.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 2, "title": "Three fixes give the read its timing back",
         "chips": ["Read at the leader, or a bookmark", "Or the data in the message", "A follower read for a decision"],
         "callout": ["insight", "Rule", "A read that decides something must see each finished write."],
         "show": BASE, "set": NEW_E,
         "beats": [
             {"say": "The first fix reads at Anna for each read that a message starts.",
              "mark": ["anna"], "set": {"west": west("2")},
              "move": [[Y_W, "req", 0], [A_W, "ping", 700, "back"], [A_W, "ping", 1400], [Y_W, "req", 2100, "back"]],
              "notes": [["right", "1: read at Anna", "mint"]]},
             {"say": "The second fix puts the log position of Anna in the message, as a bookmark. The branch waits until its copy reaches that line.",
              "mark": ["mark"], "add": ["mark"], "notes": [["right", "2: a bookmark", "mint"]]},
             {"say": "The third fix puts the data itself in the message, so you have nothing to read.",
              "mark": ["leo"], "remove": ["mark"], "notes": [["right", "3: the data itself", "mint"]]},
             {"say": "Some rules are loose on purpose. An airline sells more seats than it has, and pays the passengers that it bumps.",
              "mark": ["book"]},
             {"say": "So the rule is this: a read that decides something must see each finished write. Which kinds of replication give that?",
              "mark": ["you"], "notes": [["top", "a deciding read: each write", "sand"]]},
         ]},
        # ================= part 4: which replication gives it
        {"part": 3, "title": "Reads at Anna fail 0, branch reads fail 424",
         "chips": ["`QuorumDemo`: four stores", "1,000 seeded histories each", "Branch reads: 424 fail"],
         "show": BASE, "set": NEW_E,
         "code": {"title": "Output of QuorumDemo", "lines": QUORUM_TABLE},
         "beats": [
             {"say": "`QuorumDemo` records 1,000 histories from four stores on a simulated network. Three clients make 10 operations each on one key.",
              "voice": "The quorum demo records one thousand histories from four stores on a simulated network. Three clients make ten operations each on one key.",
              "mark": ["book"]},
             {"say": "Most messages take 1 to 10 ms, and 1 in 10 takes up to 100 ms. Make a guess: which store fails most?",
              "voice": "Most messages take one to ten milliseconds, and one in ten takes up to one hundred. Make a guess: which store fails most?",
              "mark": ["east", "west"]},
             {"say": "With each read at Anna, 0 of 1,000 histories fail. One leader is one copy, while it stays the leader.",
              "voice": "With each read at Anna, zero of one thousand histories fail. One leader is one copy, while it stays the leader.",
              "mark": ["anna"], "line": [0, 1], "move": [[A_W, "ping", 0, "back"], [A_W, "ping", 700]],
              "notes": [["top", "leader reads: 0 of 1,000", "mint"]]},
             {"say": "With reads at a branch, 424 of 1,000 fail. The branch answers from a copy that lags.",
              "voice": "With reads at a branch, four hundred twenty-four of one thousand fail. The branch answers from a copy that lags.",
              "mark": ["west"], "line": [2, 3], "move": [[Y_W, "req", 0], [Y_W, "req", 800, "back"]],
              "notes": [["right", "branch reads: 424 fail", "danger"]]},
             {"say": "Many leaders fail by design, because two leaders accept writes that conflict. A plain quorum gives the surprise: 20 fail.",
              "voice": "Many leaders fail by design, because two leaders accept writes that conflict. A plain quorum gives the surprise: twenty fail.",
              "mark": ["east", "west"], "line": [4, 5]},
         ]},
        {"part": 3, "title": "A plain quorum misses a write on its way",
         "chips": ["`n = 3, w = 2, r = 2`", "Seed 5: 9, then 8", "20 of 1,000 fail"],
         "show": BASE, "set": NEW_E,
         "flat": {"svg": SEQ_QUORUM},
         "code": {"title": "Output of QuorumDemo, seed 5", "lines": cut("run_quorum box4",
             "seed 5, the operations around",
             "c2's read at 218 ms",
             "   165-230  c1  w(balance,9)",
             "   211-218  c2  r(balance)=9",
             "   218-233  c2  r(balance)=8")},
         "beats": [
             {"say": "A plain quorum has three equal replicas. With `w + r > n`, each read group meets each write group.",
              "voice": "A plain quorum has three equal replicas. With w plus r more than n, each read group meets each write group.",
              "n": 0, "line": [0, 1]},
             {"say": "That promise covers finished writes only. Client 1 writes 9 from 165 to 230 ms, and it reaches one replica first.",
              "voice": "That promise covers finished writes only. Client one writes nine from one hundred sixty-five to two hundred thirty milliseconds, and it reaches one replica first.",
              "n": 2, "hi": ["m0", "m1"], "line": [2]},
             {"say": "Client 2 reads from 211 to 218 ms. It meets that replica, and returns 9.",
              "voice": "Client two reads from two hundred eleven to two hundred eighteen milliseconds. It meets that replica, and returns nine.",
              "n": 4, "hi": ["m2", "m3"], "line": [3]},
             {"say": "At 218 ms, client 2 reads again and meets the two other replicas. It returns 8, the older value.",
              "voice": "At two hundred eighteen milliseconds, client two reads again and meets the two other replicas. It returns eight, the older value.",
              "n": 6, "hi": ["m4", "m5"], "line": [4]},
             {"say": "That race broke 20 of 1,000 histories. That rate passes each test of a week, and it still hurts at scale.",
              "voice": "That race broke twenty of one thousand histories. That rate passes each test of a week, and it still hurts at scale.",
              "n": 6, "hi": ["m1"]},
         ]},
        {"part": 3, "title": "The reader finishes the job of the writer",
         "chips": ["`finishRead` writes back first", "ABD, 1995: 0 of 1,000 fail", "The mean read doubles"],
         "show": BASE, "set": NEW_E,
         "code": {"title": "Stores.kt", "lines": cut("stores",
             "private fun finishRead(key: String,",
             "  highest: Tagged, done: (Int?) -> Unit) {",
             "  if (!syncReadRepair)",
             "    return done(highest.value)",
             "  writeToQuorum(key, highest) {",
             "    done(highest.value) }",
             "}")},
         "beats": [
             {"say": "The fix: before it answers, the reader writes the value back to a write quorum, and waits.",
              "mark": ["west"], "set": {"west": west("2")},
              "move": [[Y_W, "req", 0], [A_W, "write", 700, "back"], [A_E, "write", 1300]],
              "notes": [["right", "a write-back, then the answer", "mint"]]},
             {"say": "Then each later read meets a replica with that value. Attiya, Bar-Noy and Dolev gave this read in 1995: ABD.",
              "voice": "Then each later read meets a replica with that value. Attiya, Bar-Noy and Dolev gave this read in nineteen ninety-five: A B D.",
              "mark": ["west"], "set": {"west": west("2")}},
             {"say": "In the lab, `finishRead` answers at once in the plain case. With `syncReadRepair`, it calls `writeToQuorum` first.",
              "voice": "In the lab, finish read answers at once in the plain case. With sync read repair, it calls write to quorum first.",
              "mark": ["west"], "set": {"west": west("2")}, "line": [2, 3, 4, 5]},
             {"say": "ABD removed each failure: 0 of 1,000. It doubled the mean read, from 15.3 to 30.7 ms.",
              "voice": "A B D removed each failure: zero of one thousand. It doubled the mean read, from fifteen point three to thirty point seven milliseconds.",
              "mark": ["you"], "set": {"west": west("2")}, "notes": [["top", "ABD: 15.3 to 30.7 ms", "plain"]]},
             {"say": "ABD gives reads and writes, not compare-and-set: for that, you need consensus. What does each wait cost?",
              "voice": "A B D gives reads and writes, not compare-and-set: for that, you need consensus. What does each wait cost?",
              "mark": ["anna"], "set": {"west": west("2")}},
         ]},
        # ================= part 5: what it costs
        {"part": 4, "title": "Each linearizable read asks a majority first",
         "chips": ["etcd: linearizable or serializable reads", "1 client: 0.7 ms against 0.3 ms",
                   "Cut off: refuse or wait"],
         "show": BASE + ["watch"], "set": NEW_E,
         "beats": [
             {"say": "The first cost is time. etcd publishes a read benchmark on three machines in Google Cloud.",
              "voice": "The first cost is time. E T C D publishes a read benchmark on three machines in Google Cloud.",
              "mark": ["watch"]},
             {"say": "With 1 client, a linearizable read took 0.7 ms, and a serializable read took 0.3 ms.",
              "voice": "With one client, a linearizable read took zero point seven milliseconds, and a serializable read took zero point three milliseconds.",
              "mark": ["watch"], "set": {"watch": {"value": 0.7}}, "notes": [["top", "1 client: 0.7 or 0.3", "plain"]]},
             {"say": "A linearizable read checks with a majority that Anna is still the leader. A serializable read in etcd reads a local copy.",
              "voice": "A linearizable read checks with a majority that Anna is still the leader. A serializable read in E T C D reads a local copy.",
              "mark": ["anna"], "move": [[A_W, "ping", 0, "back"], [A_E, "ping", 300], [A_W, "ping", 900]]},
             {"say": "With 1,000 clients, the times were 5.5 ms and 2.2 ms. The test Mac did not run this benchmark.",
              "voice": "With one thousand clients, the times were five point five and two point two milliseconds. The test Mac did not run this benchmark.",
              "mark": ["watch"], "set": {"watch": {"value": 0.9}}, "notes": [["top", "1,000 clients: 5.5 or 2.2", "plain"]]},
             {"say": "The second cost is availability. Cut off from Anna, a branch cannot confirm the latest value, so it must refuse or wait.",
              "mark": ["west"], "links": {A_W: "cut"}, "notes": [["right", "cut off: refuse or wait", "danger"]]},
         ]},
        {"part": 4, "title": "Your own CPU breaks the rule of one copy",
         "chips": ["`StoreBufferDemo` on real threads", "Both reads see 0", "Plain arrays, no order"],
         "show": BASE, "set": NEW_E,
         "flat": {"svg": SEQ_CPU},
         "code": {"title": "StoreBufferDemo.kt", "lines": cut("sb",
             "val x = IntArray(slots)",
             "x[i] = 1; r1[i] = y[i]",
             "y[i] = 1; r2[i] = x[i]",
             "val x = AtomicIntegerArray(slots)",
             "x.set(i, 1); r1[i] = y.get(i)",
             "y.set(i, 1); r2[i] = x.get(i)")},
         "beats": [
             {"say": "The third cost is in your laptop. Thread 1 writes `x = 1`, then reads `y`.",
              "voice": "The third cost is in your laptop. Thread one writes x equals one, then reads y.",
              "n": 0, "hi": ["p:Thread 1"], "line": [0, 1]},
             {"say": "Thread 2 writes `y = 1`, then reads `x`. In each single order of the four steps, one read comes after the other write.",
              "voice": "Thread two writes y equals one, then reads x. In each single order of the four steps, one read comes after the other write.",
              "n": 0, "hi": ["p:Thread 2"], "line": [2]},
             {"say": "So both read 0 is impossible for one copy of memory. Make a guess: how often do plain arrays give it?",
              "voice": "So both read zero is impossible for one copy of memory. Make a guess: how often do plain arrays give it?",
              "n": 0, "hi": ["p:Memory"]},
             {"say": "A core parks its write in a store buffer and goes on. Both reads run first, and both see 0.",
              "voice": "A core parks its write in a store buffer and goes on. Both reads run first, and both see zero.",
              "n": 6, "hi": ["m0", "m1", "m3", "m5"], "line": [1, 2]},
             {"say": "The JIT can also move a read before a write. In both cases, the two threads do not agree on one order.",
              "voice": "The J I T can also move a read before a write. In both cases, the two threads do not agree on one order.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 4, "title": "volatile buys one order, and the CPU waits",
         "chips": ["`AtomicIntegerArray`: volatile", "volatile: 0 in each run", "Plain: up to 1,875,577 of 5,000,000"],
         "show": BASE, "set": NEW_E,
         "code": {"title": "Output of StoreBufferDemo", "lines": cut("run_storebuffer box5",
             "memory               trials   both read 0",
             "plain IntArray    5,000,000     1,742,697",
             "volatile (AtomicIntegerArray)",
             "                  5,000,000             0")},
         "beats": [
             {"say": "In three runs, plain arrays gave both read 0 in 725,153 to 1,875,577 of 5,000,000 trials.",
              "voice": "In three runs, plain arrays gave both read zero in about seven hundred thousand to almost two million trials.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "One more run gave 1,742,697 of 5,000,000. The count changes with the CPU, the JIT and the load of the machine.",
              "voice": "One more run gave about one point seven million of five million. The count changes with the C P U, the J I T and the load of the machine.",
              "mark": ["book"], "line": [1], "notes": [["top", "plain: 1,742,697 of 5,000,000", "danger"]]},
             {"say": "With `AtomicIntegerArray`, which has the semantics of `volatile`, the count was 0 in each run.",
              "voice": "With atomic integer array, which has the semantics of volatile, the count was zero in each run.",
              "mark": ["book"], "line": [2, 3], "notes": [["top", "volatile: 0 in each run", "mint"]]},
             {"say": "The Java language specification, section 17.4.4, puts all volatile reads and writes in one total order.",
              "voice": "The Java language specification, section seventeen point four point four, puts all volatile reads and writes in one total order.",
              "mark": ["anna"]},
             {"say": "So volatile gives those fields sequential consistency, and the CPU pays with waits. Somebody always waits for the others.",
              "voice": "So volatile gives those fields sequential consistency, and the C P U pays with waits. Somebody always waits for the others.",
              "mark": ["anna"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "18 tests fail, then pass", "A seeded network"],
         "show": BASE, "set": NEW_E,
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubtest run_solutiontest run_quorum",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.cons.l02.*'",
             "18 tests completed, 18 failed",
             "labs/sim/src/main/kotlin/sfz/cons/l02/Checker.kt",
             "labs/sim/src/main/kotlin/sfz/cons/l02/Stores.kt",
             "sfz.cons.l02.CheckerTest: 10 tests, 0 failures",
             "sfz.cons.l02.OraclePropertyTest: 2 tests, 0 failures",
             "sfz.cons.l02.StoresTest: 6 tests, 0 failures",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.cons.l02.demo.QuorumDemoKt -q",
             "quorum n=3 w=2 r=2              20 of 1000      15.3")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "The network is simulated and seeded, so each run gives the same numbers. At first, all 18 tests fail.",
              "voice": "The network is simulated and seeded, so each run gives the same numbers. At first, all eighteen tests fail.",
              "line": [2]},
             {"say": "Open `Checker.kt` and write `checkKey`: the search, with a hash set as the cache.",
              "voice": "Open checker dot K T and write check key: the search, with a hash set as the cache.",
              "line": [3]},
             {"say": "Then open `Stores.kt` and write `finishRead` with the write-back. The reference answer passes all 18 tests.",
              "voice": "Then open stores dot K T and write finish read with the write-back. The reference answer passes all eighteen tests.",
              "line": [4, 5, 6, 7]},
             {"say": "Last, run `QuorumDemo`, and predict the four counts before you read them.",
              "voice": "Last, run the quorum demo, and predict the four counts before you read them.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The next day, Leo texts, and you read 2",
         "chips": ["A read that a message starts", "Leader, bookmark or data", "A follower read for a decision"],
         "show": BASE, "set": NEW_E,
         "beats": [
             {"say": "The next day, Anna writes another capture, and Leo texts you again: it shows paid.",
              "mark": ["leo"], "set": {"book": {"rows": 5, "fresh": True}},
              "move": [[A_E, "msg", 0], [L_E, "req", 600], [L_E, "req", 1300, "back"], [L_Y, "mine", 2000]],
              "notes": [["top", "the next day", "sand"]]},
             {"say": "This time, your branch phones Anna before it answers. You read 2, and you send the correct email.",
              "voice": "This time, your branch phones Anna before it answers. You read two, and you send the correct email.",
              "mark": ["you"], "set": {"book": {"rows": 5, "fresh": False}, "west": west("2")},
              "move": [[Y_W, "req", 0], [A_W, "ping", 700, "back"], [A_W, "ping", 1400], [Y_W, "req", 2100, "back"]],
              "notes": [["right", "you read 2", "mint"]]},
             {"say": "One copy costs a wait: a call to the leader, a write-back, or a wait in the CPU.",
              "voice": "One copy costs a wait: a call to the leader, a write-back, or a wait in the C P U.",
              "mark": ["anna"], "set": {"book": {"rows": 5, "fresh": False}, "west": west("2")}},
             {"say": "In your code, look for reads from replicas that a message or an event starts.",
              "mark": ["you"], "set": {"book": {"rows": 5, "fresh": False}, "west": west("2")},
              "notes": [["top", "reads that a message starts", "sand"]]},
             {"say": "Send each one to the leader, or put the log position or the data in the message. Make each decision one conditional write.",
              "mark": ["anna"], "set": {"book": {"rows": 5, "fresh": False}, "west": west("2")}},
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
        code = (st.get("code") or {}).get("lines", [])
        if len(code) > 8 or any(len(l) > 44 for l in code):
            bad.append(f"step {s + 1}: code panel over 8 lines or 44 characters")
        fl = ((st.get("flat") or {}).get("code") or {}).get("lines", [])
        if len(fl) > 14 or any(len(l) > 60 for l in fl):
            bad.append(f"step {s + 1}: code step over 14 lines or 60 characters")
        if len(st["beats"]) > 5:
            bad.append(f"step {s + 1}: {len(st['beats'])} beats")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "warning", "wing", "something"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            if bt.get("line") and not (st.get("code") or (st.get("flat") or {}).get("code")):
                bad.append(f"step {s + 1} beat {b + 1}: a line mark with no code")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for s in STORY["steps"] if s.get("code") or (s.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps ({code} with code), {words} spoken words, "
          f"about {words / 150:.1f} min")
