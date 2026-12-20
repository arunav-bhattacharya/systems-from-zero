#!/usr/bin/env python3
"""The story video of repl-05, "Many leaders: geo-distribution and write conflicts": writes content/story/repl-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl05_stage.py): the same branches of one
coffee shop, the same people, the same notebooks and the same phone line, and it plays alone.

The plan:
- The place: your card app keeps the open card holds of the shop M-0042. A card reader in Frankfurt adds a hold, and the one leader is in Virginia. Each branch of the coffee shop keeps its own copy of the notebook (the log), and the phone line carries the new lines.
- The people: Anna keeps the Frankfurt copy (leader eu), Ben keeps the Virginia copy (leader us). Mia opens a third branch (ap) in part 2.
- The stake: Anna adds h-eu at 0 ms, Ben adds h-us at 10 ms. After the calls, Frankfurt reads only h-us and Virginia only h-eu. Both clients got an OK, no error came, and no copy has both holds.
- Steps 1 (part 1): one leader costs 70 ms for each write and 280 ms for four statements; a leader in each region confirms in 1 ms and calls later (multi-leader, asynchronous); a sequence diagram of the conflict; two real PostgreSQL 18 servers swap the holds (update_origin_differs).
- Steps 2 (part 2): three shapes of links, the origin tag and origin = none; the capture of pay-81723 overtakes its insert at ap (a sequence diagram); PostgreSQL skips it (update_missing) and ap stays AUTHORIZED; timestamps with a clock 60 ms behind fail (stamp -15); a change that carries what it saw works.
- Steps 3 (part 3): a home region for each row; a home move needs the old leader to stop; the unique key M-0077 stops both links (insert_exists, a retry each 5 seconds); ids from one sequence; two approvals of 600 against 1,000 have no merge.
- Steps 4 (part 4): last write wins in the lab code; the guess and the loss table of ContentionDemo (75 of 600 at 300 ms, 330 at 10 ms); the seen set, order() and siblings, 0 lost; the price of more than 590 ids, and deletes.
- Steps 5 (part 5): two questions for a product: Aurora, CockroachDB, DynamoDB MREC and MRSC, MySQL Group Replication; the retried checkout of IdempotencyDemo (MREC 2 charges, MRSC 1); how to do it; the return.
- The first fix that fails: a timestamp on each line. The clock of Ben runs 60 ms behind, the capture gets the stamp -15, and each region keeps the insert. Last write wins also drops confirmed holds with no error.
- The turn: each line says which lines it saw; each shop gets one home branch that writes its lines; where two writers stay, keep both lines as siblings and merge them.
- The real thing: the PostgreSQL boxes (subscriptions with origin = none, the conflict lines of the log, pg_stat_subscription_stats), Conflicts.kt of the lab (lastWriteWins, order, applyDetecting), and the output of FirstConflictDemo, OvertakeDemo, ContentionDemo and IdempotencyDemo, in code panels.
- The cost or the limit: a home region costs a round trip for a far client and breaks while the home moves; a unique key and a balance rule need one place that orders the writes; siblings cost the seen sets (more than 590 ids) and cannot remove an item.
- The return: the next morning each hold of M-0042 goes to Anna in Frankfurt, and the copies agree. In your code, look for the place that writes each row of money, and watch the confl_ columns of pg_stat_subscription_stats.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl05_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/repl-05"
LESSON = json.loads((ROOT / "content/lessons/repl-05.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/repl/l05/Conflicts.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/repl/l05/ConflictsTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the demo commands of the lab, as the note of the lesson and the second box give them
    "note": (ROOT / "brief/retrofit/repl-05.md").read_text(),
    # the lab runs from the labs folder (the lab steps say "from the `labs` folder")
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):   # the measured output of the test Mac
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


E_T, U_T, E_A, U_A = "et", "ut", "ea", "ua"     # Anna to the phone, Ben to the phone, Anna to Mia, Ben to Mia
BASE = ["tel", "eu", "us", "beu", "bus"]
ALL = BASE + ["ap", "bap"]
TWO = {E_A: "hide", U_A: "hide"}
# a call from Anna to Ben, and from Ben to Anna, over the phone line
A2B = [[E_T, "msg", 0], [U_T, "msg", 700, "back"]]
B2A = [[U_T, "msg", 0], [E_T, "msg", 700, "back"]]
B2A_HOLD = [[U_T, "req", 0], [E_T, "req", 700, "back"]]

things = json.loads(json.dumps(STAGE["things"]))

SEQ_CONFLICT = seq(["Reader EU", "Anna, eu", "Ben, us", "Reader US"], [
    {"from": "Reader EU", "to": "Anna, eu", "label": "add h-eu, t=0"},
    {"from": "Anna, eu", "to": "Reader EU", "label": "OK, 1 ms", "kind": "reply"},
    {"from": "Reader US", "to": "Ben, us", "label": "add h-us, t=10"},
    {"from": "Ben, us", "to": "Reader US", "label": "OK, 1 ms", "kind": "reply"},
    {"from": "Anna, eu", "to": "Ben, us", "label": "log [h-eu], t=35", "kind": "async"},
    {"from": "Ben, us", "to": "Anna, eu", "label": "log [h-us], t=45", "kind": "async"},
], label="Two leaders confirm two holds, and each copy arrives after the other leader wrote")

SEQ_OVERTAKE = seq(["Anna, eu", "Ben, us", "Mia, ap"], [
    {"from": "Anna, eu", "to": "Anna, eu", "label": "INSERT AUTHORIZED, t=0"},
    {"from": "Anna, eu", "to": "Ben, us", "label": "INSERT, 40 ms", "kind": "async"},
    {"from": "Ben, us", "to": "Ben, us", "label": "UPDATE CAPTURED, t=45"},
    {"from": "Ben, us", "to": "Mia, ap", "label": "UPDATE, 30 ms: t=75", "kind": "async"},
    {"from": "Mia, ap", "to": "Mia, ap", "label": "skip"},
    {"from": "Anna, eu", "to": "Mia, ap", "label": "INSERT, 150 ms: t=150", "kind": "async"},
], label="The capture overtakes the insert on the way to ap, and ap skips it")

STORY = {
    "slug": "repl-05", "lesson": "repl-05", "section": 0,
    "title": "Two branches, two notebooks: write conflicts between many leaders",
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
        # ================= part 1: a leader in each region
        {"part": 0, "title": "Frankfurt waits 70 ms for each hold",
         "chips": ["One leader, in Virginia", "70 ms for each write", "280 ms for four statements"],
         "show": BASE, "links": TWO,
         "code": {"title": "Output of FirstConflictDemo", "lines": cut("run_FirstConflictDemo",
             "-- one leader, in us --",
             "t=0    eu  client sends: add hold h-eu",
             "t=35   us  leader commits [h-eu]",
             "t=70   eu  client gets OK after 70 ms;",
             "  ...transaction would wait 280 ms")},
         "beats": [
             {"say": "Your card app keeps the open card holds of one shop, M-0042. A hold sets money aside on a card until the payment goes through.",
              "voice": "Your card app keeps the open card holds of one shop, M zero zero four two. A hold sets money aside on a card until the payment goes through.",
              "mark": ["beu"], "notes": [["top", "the holds of M-0042", "sand"]]},
             {"say": "A card reader in Frankfurt adds a hold. But the one leader of the database is in Virginia.",
              "mark": ["us"], "notes": [["right", "the one leader", "plain"]]},
             {"say": "In the lab model, a message takes 35 ms each way. So the reader gets its OK after 70 ms.",
              "voice": "In the lab model, a message takes thirty-five milliseconds each way. So the reader gets its OK after seventy milliseconds.",
              "mark": ["eu"], "line": [1, 2, 3], "move": A2B + [[U_T, "back", 1500], [E_T, "back", 2200, "back"]],
              "notes": [["left", "OK after 70 ms", "danger"]]},
             {"say": "A transaction of four statements waits 280 ms. These are numbers of the model, not of a measured network.",
              "voice": "A transaction of four statements waits two hundred eighty milliseconds. These are numbers of the model, not of a measured network.",
              "mark": ["eu"], "line": [3, 4], "notes": [["left", "4 statements: 280 ms", "danger"]]},
             {"say": "How can Frankfurt get its OK at once?",
              "mark": ["tel"]},
         ]},
        {"part": 0, "title": "Each branch writes at once and calls later",
         "chips": ["A leader in each region", "OK in 1 ms, copy after it", "Two regions can change one row"],
         "show": BASE, "links": TWO,
         "code": {"title": "Output of FirstConflictDemo", "lines": cut("run_FirstConflictDemo",
             "-- a leader in each region --",
             "t=0    eu  leader commits [h-eu] at ts 0,",
             "  client gets OK after 1 ms",
             "t=10   us  leader commits [h-us] at ts 10,",
             "  client gets OK after 1 ms")},
         "beats": [
             {"say": "Think of two branches of one coffee shop. Each branch keeps its own copy of the shop notebook.",
              "mark": ["beu", "bus"], "notes": [["top", "one notebook, two copies", "sand"]]},
             {"say": "Anna keeps the copy in Frankfurt, and Ben keeps the copy in Virginia. Each of them writes a new line at once.",
              "mark": ["eu", "us"], "notes": [["left", "Anna: Frankfurt, eu", "sand"], ["right", "Ben: Virginia, us", "sand"]]},
             {"say": "Later, each branch phones its new lines to the other branch. The other branch copies them into its notebook.",
              "mark": ["tel"], "move": A2B, "notes": [["top", "the call carries the log", "sand"]]},
             {"say": "In the code, each branch is a leader, and the notebook is its log. This design is multi-leader replication.",
              "mark": ["eu", "us"], "line": [0], "notes": [["top", "multi-leader replication", "sand"]]},
             {"say": "Each leader confirms the writes of its own clients in 1 ms. The copy goes after the OK, so it is asynchronous.",
              "voice": "Each leader confirms the writes of its own clients in one millisecond. The copy goes after the OK, so it is asynchronous.",
              "mark": ["eu"], "line": [1, 2, 3, 4], "notes": [["left", "OK in 1 ms", "mint"]]},
             {"say": "A leader that waits for the other region pays the 70 ms again. And a broken line then stops the writes in both regions.",
              "voice": "A leader that waits for the other region pays the seventy milliseconds again. And a broken line then stops the writes in both regions.",
              "mark": ["tel"], "links": {E_T: "dashed", U_T: "dashed"}, "notes": [["top", "wait: 70 ms again", "danger"]]},
         ]},
        {"part": 0, "title": "Two holds, and neither branch saw the other",
         "chips": ["`h-eu` at 0 ms, `h-us` at 10 ms", "Each copy arrives late", "A write conflict, with two OKs"],
         "flat": {"svg": SEQ_CONFLICT},
         "code": {"title": "Output of FirstConflictDemo", "lines": cut("run_FirstConflictDemo",
             "t=35   us  receives [h-eu] from eu;",
             "  its own [h-us] never saw it: a conflict",
             "t=45   eu  receives [h-us] from us;",
             "  its own [h-eu] never saw it: a conflict")},
         "beats": [
             {"say": "Two card readers add a hold to M-0042 at almost the same time. Make a guess: what does each notebook show?",
              "voice": "Two card readers add a hold to M zero zero four two at almost the same time. Make a guess: what does each notebook show?",
              "n": 0},
             {"say": "At 0 ms, Anna adds the hold `h-eu` and confirms it in 1 ms.",
              "voice": "At zero milliseconds, Anna adds the hold H E U and confirms it in one millisecond.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "At 10 ms, Ben adds `h-us` to his own copy and confirms it. He does not know about `h-eu` yet.",
              "voice": "At ten milliseconds, Ben adds H U S to his own copy and confirms it. He does not know about H E U yet.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The call from Anna reaches Ben at 35 ms. His own line never saw it.",
              "voice": "The call from Anna reaches Ben at thirty-five milliseconds. His own line never saw it.",
              "n": 5, "hi": ["m4"], "line": [0, 1]},
             {"say": "The call from Ben reaches Anna at 45 ms. That is a write conflict: one row, and a write in each log that the other leader did not see.",
              "voice": "The call from Ben reaches Anna at forty-five milliseconds. That is a write conflict: one row, and a write in each log that the other leader did not see.",
              "n": 6, "hi": ["m5"], "line": [2, 3]},
         ]},
        {"part": 0, "title": "Two real PostgreSQL servers swap the holds",
         "chips": ["Logical replication, both ways", "`eu|{h-us}`, `us|{h-eu}`", "No copy has both holds"],
         "show": BASE, "links": TWO, "set": {"beu": {"rows": 5}, "bus": {"rows": 5}},
         "code": {"title": "two leaders in Docker", "lines": cut("box1 run_box0",
             "ALTER SUBSCRIPTION eu_from_us DISABLE;",
             "SET holds = array_append(holds, 'h-eu')",
             "SET holds = array_append(holds, 'h-us')",
             "ALTER SUBSCRIPTION eu_from_us ENABLE;",
             "eu|{h-us}",
             "us|{h-eu}",
             "conflict=update_origin_differs")},
         "beats": [
             {"say": "The lab makes the same conflict with two real PostgreSQL 18 servers. Each server sends its row changes to the other.",
              "voice": "The lab makes the same conflict with two real Postgres eighteen servers. Each server sends its row changes to the other.",
              "mark": ["eu", "us"], "move": A2B},
             {"say": "First, it cuts the line. Then each server adds one hold to the row of M-0042.",
              "voice": "First, it cuts the line. Then each server adds one hold to the row of M zero zero four two.",
              "mark": ["tel"], "line": [0, 1, 2], "links": {E_T: "dashed", U_T: "dashed"},
              "set": {"beu": {"rows": 5, "fresh": True}, "bus": {"rows": 5, "fresh": True}}},
             {"say": "Make a guess: after the line comes back, what does each server read?",
              "mark": ["tel"], "line": [3], "move": A2B + B2A},
             {"say": "On the test Mac, Frankfurt read only `h-us`, and Virginia read only `h-eu`. Each server put the row of the other over its own.",
              "voice": "On the test Mac, Frankfurt read only H U S, and Virginia read only H E U. Each server put the row of the other over its own.",
              "mark": ["beu", "bus"], "line": [4, 5], "notes": [["left", "eu reads {h-us}", "danger"], ["right", "us reads {h-eu}", "danger"]]},
             {"say": "The log of Frankfurt names the conflict: the row came from another origin. Each client got an OK, and no copy has both holds.",
              "mark": ["eu"], "line": [6], "notes": [["top", "two OKs, one hold each", "danger"]]},
         ]},
        # ================= part 2: how logs travel, and the overtake
        {"part": 1, "title": "Three branches, and each line names its origin",
         "chips": ["Circle, star, or all to all", "`origin = none`", "Two links have two speeds"],
         "show": ALL,
         "code": {"title": "a third leader, ap", "lines": cut("box2",
             "# all to all: each leader subscribes...",
             "CREATE SUBSCRIPTION pay_${a}_from_$b...",
             "PUBLICATION pay_pub...",
             "WITH (origin = none, copy_data = false);")},
         "beats": [
             {"say": "Mia opens a third branch, `ap`, with a third copy of the notebook. Now the branches need a plan for their calls.",
              "voice": "Mia opens a third branch, A P, with a third copy of the notebook. Now the branches need a plan for their calls.",
              "mark": ["ap"], "notes": [["right", "Mia: a third leader", "sand"]]},
             {"say": "The plan of the links is the topology: a circle, a star, or all to all. In a circle, each leader forwards to the next one, and in a star, one hub forwards to all.",
              "mark": ["tel"], "notes": [["top", "circle, star, all to all", "plain"]]},
             {"say": "A circle and a star stop when one node stops. So the usual choice is all to all: each leader calls each other leader.",
              "mark": ["ap"], "move": [[E_A, "msg", 0], [U_A, "msg", 300], [E_T, "msg", 600]], "line": [0, 1]},
             {"say": "But a forwarded line comes back to its first branch, and goes round with no end. So each line carries its origin, the branch that wrote it first.",
              "mark": ["eu"], "notes": [["left", "each line names its origin", "mint"]]},
             {"say": "In PostgreSQL, a subscription with `origin = none` asks only for the local writes of the other server.",
              "voice": "In Postgres, a subscription with origin equals none asks only for the local writes of the other server.",
              "mark": ["us"], "line": [2, 3]},
             {"say": "With all to all, the weak point is speed: two links have two speeds. What happens when a fast call passes a slow one?",
              "mark": ["ap"]},
         ]},
        {"part": 1, "title": "The capture overtakes the insert on its way",
         "chips": ["`pay-81723`: AUTHORIZED, then CAPTURED", "Ben to Mia 30 ms, Anna to Mia 150 ms", "The update comes first"],
         "flat": {"svg": SEQ_OVERTAKE},
         "beats": [
             {"say": "The example is the payment pay-81723. It is AUTHORIZED when the bank sets the money aside, and CAPTURED when the money moves.",
              "voice": "The example is the payment pay eight one seven two three. It is authorized when the bank sets the money aside, and captured when the money moves.",
              "n": 1, "hi": ["m0"]},
             {"say": "Anna inserts the payment at 0 ms. Ben gets the insert at 40 ms, and he captures the payment at 45 ms.",
              "voice": "Anna inserts the payment at zero milliseconds. Ben gets the insert at forty, and he captures the payment at forty-five.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The call from Ben to Mia takes 30 ms. So Mia gets the capture at 75 ms, for a row that she does not have.",
              "voice": "The call from Ben to Mia takes thirty milliseconds. So Mia gets the capture at seventy-five milliseconds, for a row that she does not have.",
              "n": 4, "hi": ["m3"]},
             {"say": "Make a guess: what does Mia do with an update for a row that she does not have?",
              "n": 4, "hi": ["m3", "p:Mia, ap"]},
             {"say": "In the model, she skips it. The insert from Anna takes 150 ms, and it comes last.",
              "voice": "In the model, she skips it. The insert from Anna takes one hundred fifty milliseconds, and it comes last.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 1, "title": "Mia's branch stays AUTHORIZED, with no repair",
         "chips": ["PostgreSQL 18 skips the update", "`conflict=update_missing`", "No message repairs the row"],
         "show": ALL,
         "code": {"title": "Output of the box, three servers", "lines": cut("box2 run_box1",
             "ALTER SUBSCRIPTION pay_ap_from_eu DISABLE;",
             "INSERT INTO payments VALUES...",
             "  ...status = 'CAPTURED' WHERE id...",
             "ALTER SUBSCRIPTION pay_ap_from_eu ENABLE;",
             "eu|CAPTURED",
             "us|CAPTURED",
             "ap|AUTHORIZED",
             "conflict=update_missing")},
         "beats": [
             {"say": "The box does it with three real servers. It pauses the line from Anna to Mia, so that line is slow.",
              "mark": ["ap"], "line": [0], "links": {E_A: "dashed"}},
             {"say": "Anna inserts the payment, and Ben captures it. The capture reaches Mia first.",
              "mark": ["us"], "line": [1, 2], "links": {E_A: "dashed"}, "move": [[E_T, "msg", 0], [U_T, "msg", 600, "back"], [U_A, "msg", 1400]]},
             {"say": "PostgreSQL 18 skips an update for a row that it does not have. Its docs list this as a conflict: the row to update is not there.",
              "voice": "Postgres eighteen skips an update for a row that it does not have. Its docs list this as a conflict: the row to update is not there.",
              "mark": ["ap"], "line": [7], "set": {"ap": {"bad": True}}, "links": {E_A: "dashed"},
              "notes": [["right", "update skipped", "danger"]]},
             {"say": "Then the line from Anna comes back, and the insert arrives. On the test Mac, Anna and Ben read CAPTURED, and Mia read AUTHORIZED.",
              "voice": "Then the line from Anna comes back, and the insert arrives. On the test Mac, Anna and Ben read captured, and Mia read authorized.",
              "mark": ["ap"], "line": [3, 4, 5, 6], "move": [[E_A, "msg", 0]], "set": {"ap": {"bad": True}},
              "notes": [["right", "ap: AUTHORIZED", "danger"]]},
             {"say": "No later message repairs the row, so Mia keeps the wrong state.",
              "mark": ["bap"], "set": {"ap": {"bad": True}}, "notes": [["top", "no repair comes", "danger"]]},
         ]},
        {"part": 1, "title": "Timestamps fail; a list of what each saw works",
         "chips": ["Ben's clock: 60 ms behind", "Stamp -15: the insert stays", "Hold until `{eu=1}` arrives"],
         "show": ALL,
         "code": {"title": "Output of OvertakeDemo", "lines": cut("run_OvertakeDemo",
             "-- timestamps, us clock -60 ms off --",
             "t=45  us ignores UPDATE CAPTURED: ts -15 < 0",
             "final: eu=AUTHORIZED  us=AUTHORIZED...",
             "-- causal --",
             "t=75  ap holds UPDATE CAPTURED:",
             "  ...it needs {eu=1} first",
             "t=150 ap applies UPDATE CAPTURED",
             "final: eu=CAPTURED  us=CAPTURED  ap=CAPTURED")},
         "beats": [
             {"say": "The first fix is a timestamp on each line. The line with the later time wins.",
              "mark": ["us"], "notes": [["top", "first fix: a timestamp", "plain"]]},
             {"say": "But in the demo, the clock of Ben runs 60 ms behind. So his capture at 45 ms gets the stamp minus 15.",
              "voice": "But in the demo, the clock of Ben runs sixty milliseconds behind. So his capture at forty-five milliseconds gets the stamp minus fifteen.",
              "mark": ["us"], "line": [0, 1], "set": {"us": {"bad": True}}, "notes": [["right", "stamp -15", "danger"]]},
             {"say": "The insert has the stamp 0, so it looks newer. Each region keeps the insert, and the capture is gone everywhere.",
              "voice": "The insert has the stamp zero, so it looks newer. Each region keeps the insert, and the capture is gone everywhere.",
              "mark": ["eu", "us"], "line": [2], "set": {"us": {"bad": True}}, "notes": [["top", "all read AUTHORIZED", "danger"]]},
             {"say": "What works is to carry what each change saw. The capture says: I saw change one of Anna.",
              "mark": ["us"], "line": [3], "move": [[U_A, "msg", 0]], "set": {"us": {"bad": False}}, "notes": [["right", "I saw eu change 1", "mint"]]},
             {"say": "Mia holds the capture until she has that change. At 150 ms, the insert comes, and then the capture.",
              "voice": "Mia holds the capture until she has that change. At one hundred fifty milliseconds, the insert comes, and then the capture.",
              "mark": ["ap"], "line": [4, 5, 6], "move": [[E_A, "msg", 0]]},
             {"say": "All three regions read CAPTURED. But how do we stop two branches that change one row at the same time?",
              "voice": "All three regions read captured. But how do we stop two branches that change one row at the same time?",
              "mark": ["bap"], "line": [7], "notes": [["top", "all read CAPTURED", "mint"]]},
         ]},
        # ================= part 3: a home region
        {"part": 2, "title": "One home branch writes each shop",
         "chips": ["M-0042 has its home in `eu`", "A far client pays the round trip", "A home move needs a stop"],
         "callout": ["insight", "Rule", "Give each row one home leader. Move the home only after the old leader stops."],
         "show": BASE, "links": TWO,
         "beats": [
             {"say": "Give each row a home region, and send each write of that row to its home leader. M-0042 has its home in Frankfurt.",
              "voice": "Give each row a home region, and send each write of that row to its home leader. M zero zero four two has its home in Frankfurt.",
              "mark": ["eu"], "notes": [["left", "home of M-0042: eu", "mint"]]},
             {"say": "A card reader in Virginia adds a hold to M-0042. Ben sends it to Anna, and the reader pays the round trip.",
              "voice": "A card reader in Virginia adds a hold to M zero zero four two. Ben sends it to Anna, and the reader pays the round trip.",
              "mark": ["us"], "move": B2A_HOLD, "notes": [["right", "a far write: slow", "plain"]]},
             {"say": "Now one leader puts all the writes of the row in order, so nothing conflicts. Most shops sell near their home, so most writes stay fast.",
              "mark": ["beu"], "set": {"beu": {"rows": 5, "fresh": True}}, "notes": [["top", "one writer: no conflict", "mint"]]},
             {"say": "The rule breaks when the home moves. Anna fails, and Ben takes the writes of M-0042.",
              "voice": "The rule breaks when the home moves. Anna fails, and Ben takes the writes of M zero zero four two.",
              "mark": ["eu"], "set": {"eu": {"bad": True}}, "notes": [["left", "the home moves", "danger"]]},
             {"say": "If Anna still writes during that change, two leaders write the same rows. So move a home only after the old leader stops its writes.",
              "mark": ["us"], "set": {"eu": {"bad": True}}, "notes": [["top", "stop, then move", "mint"]]},
         ]},
        {"part": 2, "title": "Two inserts of one new shop stop the line",
         "chips": ["A unique key in two copies", "`conflict=insert_exists`", "Later changes wait for a person"],
         "show": BASE, "links": TWO,
         "code": {"title": "Output of the box, two inserts", "lines": cut("box3 run_box2",
             "INSERT INTO merchant_holds VALUES",
             "  ('M-0077', '{h-eu}');",
             "  ('M-0077', '{h-us}');",
             " subname    | apply_error_count | ...",
             " us_from_eu |                 2 | ...",
             "ERROR:  conflict detected on relation...",
             "  ...conflict=insert_exists",
             "Key (merchant_id)=(M-0077)...")},
         "beats": [
             {"say": "Some rules, such as a unique key, must see each write. But each leader checks the rule only against its own copy.",
              "mark": ["eu", "us"], "notes": [["top", "each checks its own copy", "plain"]]},
             {"say": "During a cut, Anna and Ben each add a row for the new shop M-0077. Each insert succeeds, and each client gets an OK.",
              "voice": "During a cut, Anna and Ben each add a row for the new shop M zero zero seven seven. Each insert succeeds, and each client gets an OK.",
              "mark": ["beu", "bus"], "line": [0, 1, 2], "links": {E_T: "dashed", U_T: "dashed"},
              "set": {"beu": {"rows": 5, "fresh": True}, "bus": {"rows": 5, "fresh": True}}},
             {"say": "When the line comes back, PostgreSQL 18 reports a duplicate key conflict on both servers.",
              "voice": "When the line comes back, Postgres eighteen reports a duplicate key conflict on both servers.",
              "mark": ["us"], "line": [5, 6, 7], "move": A2B + B2A, "set": {"eu": {"bad": True}, "us": {"bad": True}},
              "notes": [["top", "duplicate key: both stop", "danger"]]},
             {"say": "On the test Mac, each apply worker stopped with an error. It started again 5 seconds later, with the same error.",
              "voice": "On the test Mac, each apply worker stopped with an error. It started again five seconds later, with the same error.",
              "mark": ["us"], "line": [3, 4], "set": {"eu": {"bad": True}, "us": {"bad": True}},
              "notes": [["right", "a retry each 5 s", "danger"]]},
             {"say": "Each later change on that line waits behind the bad insert, until a person fixes it.",
              "mark": ["tel"], "set": {"eu": {"bad": True}, "us": {"bad": True}}, "links": {E_T: "dashed", U_T: "dashed"},
              "notes": [["top", "waits for a person", "danger"]]},
         ]},
        {"part": 2, "title": "A balance rule has no merge at all",
         "chips": ["Ids: a range for each region", "600 + 600 against 1,000", "One place must decide"],
         "show": BASE, "links": TWO,
         "beats": [
             {"say": "Ids need the same care. Two leaders that count from one sequence give the same number two times.",
              "mark": ["beu", "bus"]},
             {"say": "So give each region its own range of ids, or use random ids, such as UUIDs.",
              "voice": "So give each region its own range of ids, or use random ids, such as U U I Ds.",
              "mark": ["eu", "us"], "notes": [["top", "a range for each region", "mint"]]},
             {"say": "A balance has no fix of this kind. The account holds 1,000, and Anna and Ben each approve 600.",
              "voice": "A balance has no fix of this kind. The account holds one thousand, and Anna and Ben each approve six hundred.",
              "mark": ["eu", "us"], "notes": [["left", "approve 600", "plain"], ["right", "approve 600", "plain"]]},
             {"say": "Each branch is right about its own copy. But if you keep both, the rule breaks, and if you drop one, a confirmed payment disappears.",
              "mark": ["tel"], "move": A2B + B2A, "notes": [["top", "600 + 600 > 1,000", "danger"]]},
             {"say": "Such a write must go to one place that orders it: the home leader of the account. But where two branches still write one row, which line wins?",
              "mark": ["eu"], "notes": [["top", "one place decides", "mint"]]},
         ]},
        # ================= part 4: last write wins, or keep both
        {"part": 3, "title": "The higher timestamp wins, with no error",
         "chips": ["`lastWriteWins(a, b)`", "Timestamp, then region name", "The loser is gone"],
         "show": BASE, "links": TWO,
         "code": {"title": "Conflicts.kt", "lines": cut("sol",
             "data class Write(",
             "    val id: String,",
             "    val region: String,",
             "    val timestamp: Long,",
             "fun lastWriteWins(a: Write, b: Write)...",
             "  if (compareValuesBy(a, b,",
             "    Write::timestamp, Write::region) >= 0)",
             "    a else b")},
         "beats": [
             {"say": "The usual default is last write wins. Each change carries a timestamp, and each leader keeps the higher one.",
              "mark": ["eu", "us"], "line": [3], "notes": [["top", "last write wins", "sand"]]},
             {"say": "In the lab code, a write has an id, a region and a timestamp.",
              "mark": ["beu"], "line": [0, 1, 2, 3]},
             {"say": "The function `lastWriteWins` compares the timestamps. On a tie, the region name decides, so each leader picks the same winner.",
              "voice": "The function last write wins compares the timestamps. On a tie, the region name decides, so each leader picks the same winner.",
              "mark": ["eu", "us"], "line": [4, 5, 6, 7], "move": A2B + B2A},
             {"say": "So the leaders agree, but the other write disappears with no error. DynamoDB global tables do this in their default mode.",
              "voice": "So the leaders agree, but the other write disappears with no error. Dynamo D B global tables do this in their default mode.",
              "mark": ["bus"], "notes": [["top", "a write gone, no error", "danger"]]},
             {"say": "How many confirmed holds can disappear like that?",
              "mark": ["tel"]},
         ]},
        {"part": 3, "title": "Closer writes lose more holds",
         "chips": ["`ContentionDemo`, seed 42", "300 ms: 75 of 600 lost", "10 ms: 330 lost"],
         "show": BASE, "links": TWO,
         "code": {"title": "Output of ContentionDemo", "lines": cut("run_ContentionDemo box4",
             "600 acknowledged writes (300 per region)...",
             "mean gap between writes   last...",
             "     5,000 ms per region       6  ( 1.0%)",
             "       300 ms per region      75  (12.5%)",
             "        50 ms per region     231  (38.5%)",
             "        10 ms per region     330  (55.0%)")},
         "beats": [
             {"say": "The lab measures it. In two regions, clients read the holds of M-0042, add one, and write the set back.",
              "voice": "The lab measures it. In two regions, clients read the holds of M zero zero four two, add one, and write the set back.",
              "mark": ["eu", "us"], "line": [0], "move": A2B + B2A},
             {"say": "Each write reaches the other region 20 to 80 ms later. There are 600 confirmed writes in all.",
              "voice": "Each write reaches the other region twenty to eighty milliseconds later. There are six hundred confirmed writes in all.",
              "mark": ["tel"], "line": [0, 1]},
             {"say": "Make a guess: with 300 ms between writes in a region, how many holds does last write wins lose?",
              "voice": "Make a guess: with three hundred milliseconds between writes in a region, how many holds does last write wins lose?",
              "mark": ["tel"]},
             {"say": "With 5,000 ms, it lost 6. With 300 ms, it lost 75, or 12.5 percent.",
              "voice": "With five thousand milliseconds, it lost six. With three hundred, it lost seventy-five, or twelve point five percent.",
              "mark": ["bus"], "line": [2, 3], "notes": [["top", "300 ms: 75 lost", "danger"]]},
             {"say": "With 10 ms, it lost 330, more than half. The more often two regions write one row inside the copy delay, the more writes disappear.",
              "voice": "With ten milliseconds, it lost three hundred thirty, more than half. The more often two regions write one row inside the copy delay, the more writes disappear.",
              "mark": ["bus"], "line": [4, 5], "notes": [["top", "10 ms: 330 lost", "danger"]]},
             {"say": "This model has no clock skew. In the lab test, a clock 200 ms behind also loses a write that saw each earlier write.",
              "voice": "This model has no clock skew. In the lab test, a clock two hundred milliseconds behind also loses a write that saw each earlier write.",
              "mark": ["eu"], "notes": [["left", "a slow clock: more loss", "danger"]]},
         ]},
        {"part": 3, "title": "Keep both lines as siblings, and lose none",
         "chips": ["The `seen` set and `order`", "Siblings: 0 holds lost", "More than 590 ids in one write"],
         "show": BASE, "links": TWO,
         "code": {"title": "Conflicts.kt", "lines": cut("sol",
             "fun order(a: Write, b: Write): Order...",
             "  a.id == b.id -> Order.SAME",
             "  a.id in b.seen -> Order.BEFORE",
             "  b.id in a.seen -> Order.AFTER",
             "  else -> Order.CONCURRENT",
             "val concurrent = current.filter {",
             "  order(it, incoming) == Order.CONCURRENT }",
             "return Applied(concurrent + incoming, ...")},
         "beats": [
             {"say": "The other way is to keep both. Each write carries its seen set: the ids of the writes that its leader knew.",
              "mark": ["beu"], "notes": [["top", "each line: what it saw", "mint"]]},
             {"say": "The function `order` reads only the seen sets, never the clocks. If B saw A, then A came before B.",
              "voice": "The function order reads only the seen sets, never the clocks. If B saw A, then A came before B.",
              "mark": ["eu", "us"], "line": [0, 1, 2, 3]},
             {"say": "If neither write saw the other, they are concurrent, also when the clocks say that they were an hour apart.",
              "mark": ["tel"], "line": [4], "notes": [["top", "neither saw: concurrent", "sand"]]},
             {"say": "A leader keeps both concurrent versions, called siblings, and the reader merges them. Holds are only added, so the union is a correct merge.",
              "mark": ["beu", "bus"], "line": [5, 6, 7], "set": {"beu": {"rows": 6, "fresh": True}, "bus": {"rows": 6, "fresh": True}},
              "notes": [["top", "siblings: 0 holds lost", "mint"]]},
             {"say": "The detector lost 0 holds at each rate. The price: in the lab test, one write carried more than 590 ids.",
              "voice": "The detector lost zero holds at each rate. The price: in the lab test, one write carried more than five hundred ninety ids.",
              "mark": ["bus"], "notes": [["right", "one write: 590+ ids", "danger"]]},
             {"say": "A delete is harder, because a union brings a removed hold back. So which real products let two branches write one row?",
              "mark": ["eu"], "notes": [["left", "a union undoes a delete", "danger"]]},
         ]},
        # ================= part 5: multi-region products
        {"part": 4, "title": "Two questions sort the real products",
         "chips": ["How many writers for one row?", "Does a write wait?", "MREC: the last writer wins"],
         "show": BASE, "links": TWO,
         "beats": [
             {"say": "Ask a multi-region product two questions. How many places take a write for one row, and does a write wait for another region?",
              "mark": ["tel"], "notes": [["top", "writers? does it wait?", "plain"]]},
             {"say": "Aurora Global Database has one primary region that takes writes, and up to 10 read-only regions. AWS says that the copy usually takes under a second.",
              "voice": "Aurora Global Database has one primary region that takes writes, and up to ten read-only regions. A W S says that the copy usually takes under a second.",
              "mark": ["eu"], "notes": [["left", "Aurora: one writer", "plain"]]},
             {"say": "CockroachDB copies each range of rows with Raft, and one leaseholder proposes the writes. A table `REGIONAL BY ROW` keeps the home region of each row.",
              "voice": "Cockroach D B copies each range of rows with Raft, and one leaseholder proposes the writes. A table that is regional by row keeps the home region of each row.",
              "mark": ["eu"], "notes": [["left", "CockroachDB: a home per row", "mint"]]},
             {"say": "DynamoDB global tables choose a mode. In MREC, the default, each region writes, and the last writer wins for the whole item.",
              "voice": "Dynamo D B global tables choose a mode. In M R E C, the default, each region writes, and the last writer wins for the whole item.",
              "mark": ["us"], "notes": [["right", "MREC: last writer wins", "danger"]]},
             {"say": "MRSC copies each write to another region before it returns. It needs exactly three regions.",
              "voice": "M R S C copies each write to another region before it returns. It needs exactly three regions.",
              "mark": ["us"], "notes": [["right", "MRSC: it waits", "mint"]]},
             {"say": "MySQL Group Replication takes writes on up to 9 servers. When two transactions change one row, the first one that the group orders commits.",
              "voice": "My S Q L Group Replication takes writes on up to nine servers. When two transactions change one row, the first one that the group orders commits.",
              "mark": ["eu", "us"], "notes": [["top", "MySQL: first commit wins", "plain"]]},
         ]},
        {"part": 4, "title": "One retried checkout charges the card twice",
         "chips": ["`IdempotencyDemo`, a toy model", "MREC: 2 charges", "A local check passes twice"],
         "show": BASE, "links": TWO,
         "code": {"title": "Output of IdempotencyDemo", "lines": cut("run_IdempotencyDemo box5",
             "-- MREC (eventual): the condition is...",
             "t=0    eu condition passes, card charged...",
             "t=200  us condition passes, card charged...",
             "charges: 2 for one checkout",
             "-- MRSC (strong): writes replicate...",
             "t=200  us ReplicatedWriteConflict...",
             "t=300  us ConditionalCheckFailed...",
             "charges: 1 for one checkout")},
         "beats": [
             {"say": "The lab has a toy model of the two DynamoDB modes, from the rules of the docs. The timings are made up.",
              "voice": "The lab has a toy model of the two Dynamo D B modes, from the rules of the docs. The timings are made up.",
              "mark": ["tel"]},
             {"say": "A checkout stores its idempotency key, and charges the card only when the key is new. The client times out and sends the same key again, to Virginia.",
              "mark": ["eu", "us"], "move": [[E_T, "req", 0], [U_T, "req", 700, "back"]]},
             {"say": "Make a guess: how many times does each mode charge the card?",
              "mark": ["tel"]},
             {"say": "In MREC, each region checks the key against its own copy. Both checks pass, and the card was charged 2 times.",
              "voice": "In M R E C, each region checks the key against its own copy. Both checks pass, and the card was charged two times.",
              "mark": ["eu", "us"], "line": [0, 1, 2, 3], "set": {"eu": {"bad": True}, "us": {"bad": True}},
              "notes": [["top", "MREC: 2 charges", "danger"]]},
             {"say": "In MRSC, the retry fails with a replicated write conflict, then finds the stored key. The card was charged 1 time.",
              "voice": "In M R S C, the retry fails with a replicated write conflict, then finds the stored key. The card was charged one time.",
              "mark": ["us"], "line": [4, 5, 6, 7], "notes": [["top", "MRSC: 1 charge", "mint"]]},
             {"say": "So for money, give each row one writer at a time. Keep last write wins for data where a lost write costs nothing, such as the name of a shop.",
              "mark": ["eu"], "notes": [["left", "money: one writer", "mint"], ["right", "shop name: LWW is fine", "plain"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker for the lab", "11 tests fail, then pass", "Docker for the boxes"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box1 box2 run_stubTest run_solutionTest run_ContentionDemo run_Contention-7",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.repl.l05.*'",
             "11 tests completed, 11 failed",
             "labs/sim/src/main/kotlin/sfz/repl/l05/Conflicts.kt",
             "./gradlew :sim:test --tests 'sfz.repl.l05.*'",
             "...the detector loses nothing and converges PASSED",
             "BUILD SUCCESSFUL in 5s",
             "./gradlew :sim:demo -Pmain=sfz.repl.l05.demo.OvertakeDemoKt",
             "ContentionDemoKt -Pargs='7'",
             "       300 ms per region      73  (12.2%)",
             "docker network create sfz-mm",
             "docker run -d --name sfz-$r --network sfz-mm...")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 11 tests failed at first.",
              "voice": "On the test Mac, all eleven tests failed at first.",
              "line": [2]},
             {"say": "In `Conflicts.kt`, write `lastWriteWins`, then `order` from the seen sets alone, then `applyDetecting`.",
              "voice": "In conflicts dot K T, write last write wins, then order from the seen sets alone, then apply detecting.",
              "line": [3]},
             {"say": "Run the tests again. With the reference answer, all 11 tests passed, also a property test with two to four regions.",
              "voice": "Run the tests again. With the reference answer, all eleven tests passed, also a property test with two to four regions.",
              "line": [4, 5, 6]},
             {"say": "Then run the demos. With seed 7, `ContentionDemo` lost 73 holds at 300 ms, and the same seed gives the same numbers.",
              "voice": "Then run the demos. With seed seven, contention demo lost seventy-three holds at three hundred milliseconds, and the same seed gives the same numbers.",
              "line": [7, 8, 9]},
             {"say": "The boxes of the lesson start real PostgreSQL servers in Docker, and make each conflict of this video.",
              "voice": "The boxes of the lesson start real Postgres servers in Docker, and make each conflict of this video.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "Back at the shop, the copies agree",
         "chips": ["One writer for each row of money", "Siblings where two write", "A `confl_` count above 0"],
         "show": BASE, "links": TWO,
         "code": {"title": "psql, on your subscriber", "lines": cut("box3",
             "SELECT subname, apply_error_count,",
             "  confl_insert_exists",
             "FROM pg_stat_subscription_stats...")},
         "beats": [
             {"say": "The next morning, each hold of M-0042 goes to Anna in Frankfurt. Ben sends his holds to her, and the copies agree.",
              "voice": "The next morning, each hold of M zero zero four two goes to Anna in Frankfurt. Ben sends his holds to her, and the copies agree.",
              "mark": ["eu"], "move": B2A_HOLD + [[E_T, "msg", 1600], [U_T, "msg", 2300, "back"]],
              "set": {"beu": {"rows": 5, "fresh": True}, "bus": {"rows": 5}}, "notes": [["top", "the copies agree", "mint"]]},
             {"say": "Two leaders that copy each other are not one database in two places. Each leader checks its rules against its own copy.",
              "mark": ["eu", "us"]},
             {"say": "In your code, look for the place that writes each row of money. Is it one home leader, or a product that waits for agreement?",
              "mark": ["beu"], "notes": [["top", "who writes each money row?", "sand"]]},
             {"say": "In PostgreSQL, watch the view `pg_stat_subscription_stats`. A count above 0 in a column that starts with `confl` is a conflict that the server settled without your code.",
              "voice": "In Postgres, watch the view P G stat subscription stats. A count above zero in a conflict column is a conflict that the server settled without your code.",
              "mark": ["us"], "line": [0, 1, 2], "notes": [["right", "alert on confl_ > 0", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"detecting", "morning", "nothing", "thing", "string", "pending", "setting", "during", "anything"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        panels = [st.get("code")] + [st.get("flat", {}).get("code")]
        for i, p in enumerate(panels):
            if not p:
                continue
            most, wide = (8, 44) if i == 0 else (14, 60)
            if len(p["lines"]) > most:
                bad.append(f"step {s + 1}: {len(p['lines'])} code lines")
            for l in p["lines"]:
                if len(l) > wide:
                    bad.append(f"step {s + 1}: code line of {len(l)}: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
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
    out = ROOT / "content/story/repl-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
