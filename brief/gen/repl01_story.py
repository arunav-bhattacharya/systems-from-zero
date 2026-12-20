#!/usr/bin/env python3
"""The story video of repl-01, "One leader, many followers: sync, async and failover": writes content/story/repl-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl01_stage.py): the same coffee shop
notebook with a copy at two branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop notebook of payments, now with a copy at two other branches. Payment pay-77 gets two changes, one millisecond apart.
- The people: Anna, the head clerk (the leader), who alone writes and numbers the lines. Ben (f1) and Nina (f2) keep the two branch copies (the followers).
- The stake: with no head clerk, Ben ends with refunded and Nina with captured, and nobody knows. Later the head shop burns down, 4 customers who heard "noted" have lines on no branch, and their line numbers come back as refunds.
- Steps 1 to 3 (part 1): two copies with no leader end with two answers (OrderDemo); one head clerk numbers each line, and the followers copy in number order; leader, follower, position, primary and standby.
- Steps 4 to 6 (part 2): three moments for "noted" (sealed interface Mode); the head shop burns at 1,001 ms: 250 OKs, Ben at 246, 4 lost; the CommitDemo table (0, 40, 100 ms; 250, 241, 226; lost 4, 0, 0), the near follower (2 and 70 ms), synchronous_commit.
- Steps 7 and 8 (part 3): MySQL semi-sync with no replica: 10.011 s once, then 4.5 ms, status OFF, no error; isAcknowledged of the lab; 149 lost in the lab; PostgreSQL stops the payments; watch the status, not the setting.
- Steps 9 to 11 (part 4): a new branch starts from a photo (a snapshot) and its line number; Ben misses lines 21 to 51, sees a gap at 52 and asks for each line after 20 (CatchUpDemo); Node.apply skips and stops; the lines are gone: a new snapshot at 100; a replication slot, idle_replication_slot_timeout, the Redis backlog.
- Steps 12 to 14 (part 5): only silence: heartbeats, a timeout of 10 s in MongoDB, the bet of each timeout; a sequence diagram of notice, choose, redirect; Cluster.failover of the lab: Ben at 246 takes over, and his next id is 247.
- Steps 15 to 17 (part 6): ids 247 to 250 come back as refunds while the sticky note says payment (FailoverDemo), GitHub 2012; wait for one loses nothing; split brain, a fence first, GitHub 2018.
- Steps 18 and 19: how to do it on your computer (the 22 tests of the lab); the return.
- The first fix that fails: semi-sync, "noted after one branch phones back". On a bad day MySQL waits 10 seconds once, then stops waiting with no error, and a crash in the lab loses 149 noted payments.
- The turn: a gap in the numbers tells a branch what it missed; the branch with the most lines takes over; the old head shop gets a fence before the new head starts.
- The real thing: OrderDemo, CommitDemo, CatchUpDemo and FailoverDemo output, Mode, isAcknowledged, Node.apply and Cluster.failover of Replication.kt, the MySQL box of semi-sync, in code panels, one sequence diagram and one table.
- The cost or the limit: wait for one costs a round trip to the nearest follower, wait for both stops at one frozen follower; a kept log fills the disk of the leader; each timeout is a bet; asynchronous failover gives old ids to new rows.
- The return: at the next crash, with a wait for Ben and a fence, Ben has each of the 241 noted lines. In your code, look for what your leader waits for: synchronous_commit, synchronous_standby_names, Rpl_semi_sync_source_status.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl01_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/repl-01"
LESSON = json.loads((ROOT / "content/lessons/repl-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "code": (LAB / "solution/kotlin/sfz/repl/l01/Replication.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n./gradlew :sim:demo -Pmain=sfz.repl.l01.demo.FailoverDemoKt -q",
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (brief/gen/runs/repl-01)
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


A_B, A_N, C_A, C_B = "ab", "an", "ca", "cb"
BASE = ["book", "anna", "ben", "nina", "lb", "ln"]
MID = {"book": {"rows": 8, "fresh": False}, "lb": {"rows": 7}, "ln": {"rows": 6}}
HIDE_C = {C_A: "hide", C_B: "hide"}
DEAD = {A_B: "dashed", A_N: "dashed", **HIDE_C}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a photo of the notebook (a snapshot), a stopwatch (the timeout of a failover), a gate (the fence)
things["photo"] = {"kind": "Photo", "at": [0, -13], "phone": None, "name": "Photo at line 100"}
things["watch"] = {"kind": "Stopwatch", "at": [-1, -4], "phone": None, "name": "Timeout", "opts": {"value": 0.3}}
things["gate"] = {"kind": "Gate", "at": [-1, -4], "phone": None, "name": "Fence", "opts": {"state": "open"}}

SEQ_FAIL = seq(["Anna", "Ben", "Nina", "Clients"], [
    {"from": "Anna", "to": "Ben", "label": "lines to 246", "kind": "async"},
    {"from": "Anna", "to": "Nina", "label": "lines to 238", "kind": "async"},
    {"from": "Anna", "to": "Anna", "label": "dies at 1,001 ms"},
    {"from": "Ben", "to": "Ben", "label": "timeout: no heartbeat"},
    {"from": "Ben", "to": "Nina", "label": "I am at 246"},
    {"from": "Nina", "to": "Ben", "label": "238: you lead", "kind": "reply"},
    {"from": "Clients", "to": "Ben", "label": "a new payment"},
    {"from": "Ben", "to": "Clients", "label": "OK: id 247", "kind": "reply"},
], label="Failover: the leader dies, a follower notices the silence, the followers choose Ben, the clients move to Ben")

# the columns "commit max" and "new leader" are cut ("..."): the waits did not vary, and f1 is the new leader in each row
COMMIT_TABLE = cut("run_commit",
    "mode                commit p50 ... said OK ... lost",
    "async                     0 ms ...     250 ...    4",
    "sync, 1 of 2 followers   40 ms ...     241 ...    0",
    "sync, both followers    100 ms ...     226 ...    0")
NEAR_TABLE = cut("run_commit_2_70",
    "async                     0 ms ...     250 ...    0",
    "sync, 1 of 2 followers    4 ms ...     250 ...    0",
    "sync, both followers    140 ms ...     216 ...    0")

STORY = {
    "slug": "repl-01", "lesson": "repl-01", "section": 0,
    "title": "One head clerk, two branch copies: a leader, its followers and a failover",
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
        # ================= part 1: one leader puts the changes in order
        {"part": 0, "title": "Two branches copy the notebook, and nobody leads",
         "chips": ["Each client writes to both copies", "`captured` at 0 ms, `refunded` at 1 ms", "Two copies, two answers"],
         "show": BASE + ["ca", "cb"], "links": {A_B: "hide", A_N: "hide"},
         "beats": [
             {"say": "Your coffee shop keeps one notebook of payments. Now two other branches keep a copy, with Ben and Nina.",
              "mark": ["ben", "nina"], "notes": [["top", "one notebook, two copies", "sand"]]},
             {"say": "In the code, each copy is one database server, and each line in it is one change.",
              "mark": ["lb", "ln"], "notes": [["top", "each copy: one database", "sand"]]},
             {"say": "Client A sends `captured` for payment `pay-77` at 0 ms. Client B sends `refunded` at 1 ms.",
              "voice": "Client A sends captured for payment pay seventy-seven at zero milliseconds. Client B sends refunded at one millisecond.",
              "mark": ["ca", "cb"], "move": [[C_A, "req", 0], [C_B, "req", 400]],
              "notes": [["top", "one payment: pay-77", "sand"]]},
             {"say": "Each client sends its change to both copies. Make a guess: do the two copies end the same?",
              "mark": ["ca", "cb"]},
         ]},
        {"part": 0, "title": "Each copy hears the two changes in another order",
         "chips": ["`OrderDemo`, no leader", "X at 2 and 10 ms, Y at 4 and 8 ms", "Nothing repairs it later"],
         "show": BASE + ["ca", "cb"], "links": {A_B: "hide", A_N: "hide"},
         "code": {"title": "Output of OrderDemo", "lines": cut("run_order box1",
             "No leader: each client writes to both copies",
             "    2 ms  copy X applies captured",
             "    4 ms  copy Y applies refunded",
             "    8 ms  copy Y applies captured",
             "   10 ms  copy X applies refunded",
             "copy X says pay-77 is refunded,",
             "copy Y says captured")},
         "beats": [
             {"say": "Ben keeps copy X. It is 2 ms from client A and 9 ms from client B.",
              "voice": "Ben keeps copy X. It is two milliseconds from client A and nine milliseconds from client B.",
              "mark": ["ben"], "move": [[C_A, "req", 0]]},
             {"say": "So Ben applies `captured` at 2 ms and `refunded` at 10 ms. Ben ends with refunded.",
              "voice": "So Ben applies captured at two milliseconds and refunded at ten. Ben ends with refunded.",
              "mark": ["ben"], "line": [1, 4], "set": {"lb": {"rows": 5}},
              "notes": [["left", "Ben (copy X): refunded", "danger"]]},
             {"say": "Nina keeps copy Y, near client B. She gets the two changes in the other order, and she ends with captured.",
              "mark": ["nina"], "line": [2, 3], "set": {"lb": {"rows": 5}, "ln": {"rows": 5}}, "move": [[C_B, "req", 0]],
              "notes": [["right", "Nina (copy Y): captured", "danger"]]},
             {"say": "Each copy did what it was told, and no copy knows that it is wrong. Nothing repairs this later.",
              "mark": ["lb", "ln"], "line": [5, 6], "set": {"lb": {"rows": 5}, "ln": {"rows": 5}}},
             {"say": "With other delays, the two copies can agree. That is luck, because the next pair of changes can come in the other order.",
              "mark": ["ca", "cb"], "set": {"lb": {"rows": 5}, "ln": {"rows": 5}}},
         ]},
        {"part": 0, "title": "One head clerk numbers each line, and both agree",
         "chips": ["One writer: the leader", "Position 1 captured, 2 refunded", "Writes go only to the leader"],
         "show": BASE,
         "code": {"title": "Output of OrderDemo, second half", "lines": cut("run_order",
             "One leader (copy X): it puts the updates",
             "    2 ms  leader X logs position 1: captured",
             "8 ms  follower Y applies position 1",
             "   10 ms  leader X logs position 2: refunded",
             "16 ms  follower Y applies position 2",
             "leader X says pay-77 is refunded,",
             "follower Y says refunded")},
         "beats": [
             {"say": "So the shop changes the rule. Only Anna, the head clerk, writes in the notebook.",
              "mark": ["anna"], "line": [0]},
             {"say": "Anna gives each line the next number. Line 1 is captured, and line 2 is refunded.",
              "voice": "Anna gives each line the next number. Line one is captured, and line two is refunded.",
              "mark": ["book"], "line": [1, 3], "set": {"book": {"rows": 5, "fresh": True}},
              "notes": [["top", "1: captured, 2: refunded", "sand"]]},
             {"say": "Ben and Nina copy her lines in number order, and they never write lines of their own. Both now say refunded.",
              "mark": ["ben", "nina"], "line": [2, 4, 5, 6], "set": {"book": {"rows": 5}, "lb": {"rows": 5}, "ln": {"rows": 5}},
              "move": [[A_B, "msg", 0], [A_N, "msg", 300]],
              "notes": [["left", "Ben: refunded", "mint"], ["right", "Nina: refunded", "mint"]]},
             {"say": "In the code, Anna is the leader, and Ben and Nina are followers. The number of a line is its position.",
              "mark": ["anna"], "set": {"book": {"rows": 5}, "lb": {"rows": 5}, "ln": {"rows": 5}},
              "notes": [["top", "a line number: a position", "sand"]]},
             {"say": "Postgres calls the leader the primary, and its log the write-ahead log. But when may Anna tell a client noted?",
              "mark": ["book"], "set": {"book": {"rows": 5}, "lb": {"rows": 5}, "ln": {"rows": 5}}},
         ]},
        # ================= part 2: when the leader says OK
        {"part": 1, "title": "Anna can say noted at three moments",
         "chips": ["`Mode`: async, sync, semi-sync", "f1 is 20 ms away, f2 50 ms", "The OK decides what a crash takes"],
         "show": BASE, "set": MID,
         "code": {"title": "Replication.kt", "lines": cut("code",
             "sealed interface Mode {",
             "  data object Async : Mode",
             "  data class Sync(val followers: Int) : Mode",
             "  data class SemiSync(val timeoutMs: Long)",
             "    : Mode",
             "}")},
         "beats": [
             {"say": "A client pays and waits until Anna says noted. In the code, noted is the acknowledgement, the OK.",
              "mark": ["anna"], "notes": [["top", "noted: the OK", "sand"]]},
             {"say": "Anna can say noted when her ink is dry. That is asynchronous: the branches get the line later.",
              "mark": ["book"], "line": [1], "notes": [["top", "async: OK at once", "plain"]]},
             {"say": "Or she waits until one branch phones back. MySQL calls this semi-synchronous.",
              "voice": "Or she waits until one branch phones back. My S Q L calls this semi-synchronous.",
              "mark": ["ben"], "line": [3, 4], "move": [[A_B, "msg", 0], [A_B, "back", 900, "back"]],
              "notes": [["left", "wait for one", "plain"]]},
             {"say": "Or she waits until both branches phone back. That is synchronous.",
              "mark": ["nina"], "line": [2], "move": [[A_B, "msg", 0], [A_N, "msg", 200], [A_B, "back", 900, "back"], [A_N, "back", 1500, "back"]],
              "notes": [["right", "wait for both", "plain"]]},
             {"say": "In the lab, Ben is 20 ms from Anna, and Nina is 50 ms, one way. A payment comes every 4 ms.",
              "voice": "In the lab, Ben is twenty milliseconds from Anna, and Nina is fifty, one way. A payment comes every four milliseconds.",
              "mark": ["ben", "nina"], "notes": [["left", "Ben: 20 ms away", "plain"], ["right", "Nina: 50 ms away", "plain"]]},
         ]},
        {"part": 1, "title": "The head shop burns, and four noted payments vanish",
         "chips": ["Noted at once, crash at 1,001 ms", "250 OKs, Ben at 246", "4 noted payments on no branch"],
         "show": BASE, "set": MID,
         "code": {"title": "Output of FailoverDemo", "lines": cut("run_failover",
             "mode: asynchronous",
             "1,001 ms  the leader dies at position 250;",
             "  clients have heard OK for 250 payments",
             "  f1 has applied up to position 246",
             "  f2 has applied up to position 238")},
         "beats": [
             {"say": "First, Anna says noted at once. At 1,001 ms, the head shop burns down.",
              "voice": "First, Anna says noted at once. At one thousand one milliseconds, the head shop burns down.",
              "mark": ["anna"], "line": [0, 1], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"},
              "notes": [["top", "the head shop burns", "danger"]]},
             {"say": "Make a guess: Anna said noted 250 times. How many of those lines does Ben have?",
              "voice": "Make a guess: Anna said noted two hundred fifty times. How many of those lines does Ben have?",
              "mark": ["ben"], "line": [2], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"}},
             {"say": "Ben has lines up to 246, and Nina up to 238. Lines 247 to 250 were still on the phone line.",
              "voice": "Ben has lines up to two hundred forty-six, and Nina up to two hundred thirty-eight. Lines two hundred forty-seven to two hundred fifty were still on the phone line.",
              "mark": ["ben"], "line": [3, 4], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"},
              "notes": [["left", "Ben: line 246", "plain"], ["right", "Nina: line 238", "plain"]]},
             {"say": "So 4 clients heard noted, and their payments are on no branch. A follower is usually a few milliseconds behind, but nothing limits the gap.",
              "voice": "So four clients heard noted, and their payments are on no branch. A follower is usually a few milliseconds behind, but nothing limits the gap.",
              "mark": ["lb"], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"},
              "notes": [["top", "4 noted payments lost", "danger"]]},
         ]},
        {"part": 1, "title": "Each wait buys safety with time",
         "chips": ["`CommitDemo`: three OK rules", "0, 40 or 100 ms for each payment", "Wait for both stops at one frozen branch"],
         "flat": {"code": {"title": "Output of CommitDemo, then with -Pargs='2 70'", "lines": COMMIT_TABLE + [""] + cut("run_commit_2_70",
             "leader -> f1 2 ms, leader -> f2 70 ms (one way)") + NEAR_TABLE}},
         "beats": [
             {"say": "The lab runs the same crash with each rule. Noted at once costs 0 ms, and it lost 4 payments.",
              "voice": "The lab runs the same crash with each rule. Noted at once costs zero milliseconds, and it lost four payments.",
              "line": [0, 1]},
             {"say": "Wait for one costs 40 ms, one round trip to Ben. Anna said noted 241 times, and none was lost.",
              "voice": "Wait for one costs forty milliseconds, one round trip to Ben. Anna said noted two hundred forty-one times, and none was lost.",
              "line": [2]},
             {"say": "Wait for both costs 100 ms, the round trip to Nina. One frozen branch then stops each payment.",
              "voice": "Wait for both costs one hundred milliseconds, the round trip to Nina. One frozen branch then stops each payment.",
              "line": [3]},
             {"say": "Now put Ben 2 ms away and Nina 70 ms. Wait for one costs 4 ms, and noted at once loses nothing.",
              "voice": "Now put Ben two milliseconds away and Nina seventy. Wait for one costs four milliseconds, and noted at once loses nothing.",
              "line": [5, 6, 7]},
             {"say": "Wait for both costs 140 ms, because it still waits for Nina. In Postgres, the setting synchronous commit chooses the wait.",
              "voice": "Wait for both costs one hundred forty milliseconds, because it still waits for Nina. In Postgres, the setting synchronous commit chooses the wait.",
              "line": [8]},
         ]},
        # ================= part 3: semi-sync on a bad day
        {"part": 2, "title": "MySQL waits ten seconds once, then stops waiting",
         "chips": ["Semi-sync with no replica", "10.011 s, then 4.5 ms", "OK, with no error"],
         "show": BASE, "set": MID, "links": {A_B: "dashed", A_N: "dashed"},
         "code": {"title": "mysql as root, MySQL 8.4.13", "lines": cut("box3",
             "SET GLOBAL rpl_semi_sync_source_enabled",
             "  = ON;",
             "INSERT INTO pay (amount) VALUES (3000);",
             "Query OK, 1 row affected (10.01 sec)",
             "INSERT INTO pay (amount) VALUES (3000);",
             "Query OK, 1 row affected (0.00 sec)",
             "SHOW STATUS LIKE",
             "  'Rpl_semi_sync_source_status';")},
         "beats": [
             {"say": "So Anna picks wait for one. Then, one bad day, no branch phones back.",
              "mark": ["anna"], "dim": ["ben", "nina"], "move": [[A_B, "msg", 0], [A_N, "msg", 300]]},
             {"say": "The lab turns on semi-sync on a MySQL server with no replica. Its timeout is 10,000 ms.",
              "voice": "The lab turns on semi-sync on a My S Q L server with no replica. Its timeout is ten thousand milliseconds.",
              "mark": ["anna"], "line": [0, 1], "dim": ["ben", "nina"], "notes": [["top", "timeout: 10000 ms", "plain"]]},
             {"say": "The first insert waited 10.011 seconds, and then it got OK. No error, no warning.",
              "voice": "The first insert waited ten point zero one one seconds, and then it got OK. No error, no warning.",
              "mark": ["anna"], "line": [2, 3], "dim": ["ben", "nina"], "notes": [["top", "10.011 s, then OK", "danger"]]},
             {"say": "The second insert returned in 4.5 ms. The status went from on to off.",
              "voice": "The second insert returned in four point five milliseconds. The status went from on to off.",
              "mark": ["book"], "line": [4, 5, 6, 7], "dim": ["ben", "nina"], "notes": [["top", "status: OFF", "danger"]]},
             {"say": "The manual says that the source reverts to asynchronous replication. Anna is back to noted at once, and she tells nobody.",
              "mark": ["anna"], "dim": ["ben", "nina"], "notes": [["top", "async again, in silence", "danger"]]},
         ]},
        {"part": 2, "title": "The lab crash then loses 149 noted payments",
         "chips": ["`isAcknowledged` in semi-sync", "500 ms once, then 4 ms or less", "149 noted payments lost"],
         "callout": ["warn", "Rule", "Watch the status, not the setting."],
         "show": BASE, "set": MID, "links": {A_B: "dashed", A_N: "dashed"},
         "code": {"title": "Replication.kt", "lines": cut("code",
             "is Mode.SemiSync -> when {",
             "  !semiSyncOn -> true",
             "  followers.any(::has) -> true",
             "  waitedMs >= mode.timeoutMs -> {",
             "    semiSyncOn = false",
             "    true",
             "  }",
             "  else -> false")},
         "beats": [
             {"say": "The lab code does the same. If a branch has the line, the answer is OK.",
              "mark": ["anna"], "line": [2], "dim": ["ben", "nina"]},
             {"say": "After the timeout, the code switches semi-sync off and says OK. From then on, each OK comes at once.",
              "mark": ["anna"], "line": [1, 3, 4, 5], "dim": ["ben", "nina"]},
             {"say": "Both branches stalled, with a timeout of 500 ms. The first payment waited 500 ms, and each later one 4 ms or less.",
              "voice": "Both branches stalled, with a timeout of five hundred milliseconds. The first payment waited five hundred milliseconds, and each later one four or less.",
              "mark": ["anna"], "line": [3], "dim": ["ben", "nina"], "notes": [["top", "500 ms, then 4 ms", "plain"]]},
             {"say": "Then the crash lost 149 noted payments. The setting had synchronous in its name all the time.",
              "voice": "Then the crash lost one hundred forty-nine noted payments. The setting had synchronous in its name all the time.",
              "mark": ["book"], "dim": ["anna", "ben", "nina"], "notes": [["left", "MySQL: lost 149", "danger"]]},
             {"say": "Postgres does the opposite: it keeps its promise and stops the payments. So watch the status, not the setting.",
              "mark": ["anna"], "notes": [["left", "MySQL: lost 149", "danger"], ["right", "Postgres: commits wait", "plain"]]},
         ]},
        # ================= part 4: a new follower: snapshot and position
        {"part": 3, "title": "New branches start from a photo and a number",
         "chips": ["A snapshot and its position", "Then each entry after it", "One too late: a payment is missing"],
         "show": BASE + ["photo"], "set": MID,
         "code": {"title": "Replication.kt", "lines": cut("code",
             "fun snapshot(): Snapshot =",
             "  Snapshot(position, rows.toMap())",
             "fun restore(snapshot: Snapshot) {",
             "  rows.putAll(snapshot.rows)",
             "  position = snapshot.position",
             "fun entriesAfter(after: Long)")},
         "beats": [
             {"say": "How does a new branch get two terabytes of lines? Anna cannot stop the payments while somebody copies.",
              "mark": ["book"]},
             {"say": "So she takes a photo of the notebook while she writes, and she notes the line number on it.",
              "mark": ["photo"], "line": [0, 1], "notes": [["top", "photo at line 100", "sand"]]},
             {"say": "In the code, the photo is a snapshot: a copy of the data at one moment, with its position.",
              "mark": ["photo"], "line": [0, 1], "notes": [["top", "photo: a snapshot", "sand"]]},
             {"say": "The new branch loads the photo. Then it asks Anna for each line after that number.",
              "mark": ["ben"], "line": [2, 3, 4, 5], "move": [[A_B, "ping", 0, "back"], [A_B, "msg", 900]]},
             {"say": "Start one line too late, and a payment is not there, with nothing to say so. Start too early, and a line is applied two times.",
              "mark": ["lb"], "notes": [["left", "one too late: one missing", "danger"]]},
         ]},
        {"part": 3, "title": "A gap tells Ben which lines he missed",
         "chips": ["The link to f1 is cut, 200 to 500 ms", "Gap after 20, then at 53", "One round trip fixes it"],
         "show": BASE, "set": {"book": {"rows": 6, "fresh": False}, "lb": {"rows": 3}, "ln": {"rows": 6}},
         "code": {"title": "Output of CatchUpDemo", "lines": cut("run_catchup",
             "  199 ms  leader at  20, f1 at  20",
             "  499 ms  leader at  50, f1 at  20",
             "  516 ms  leader at  52, f1 at  20",
             "  (entry 52 arrived at 515:",
             "   f1 sees a gap after 20 and asks",
             "   for everything after 20)",
             "  526 ms  leader at  53, f1 at  53",
             "  (entries 21 to 53 arrived at 525)")},
         "beats": [
             {"say": "The same position helps a branch that was away. Ben's line goes dead from 200 ms to 500 ms, and Ben stays at line 20.",
              "voice": "The same position helps a branch that was away. Ben's line goes dead from two hundred to five hundred milliseconds, and Ben stays at line twenty.",
              "mark": ["ben"], "line": [0, 1], "links": {A_B: "dashed"}, "set": {"book": {"rows": 9}},
              "notes": [["left", "Ben: line 20", "plain"]]},
             {"say": "At 515 ms, line 52 arrives. Ben sees a gap after 20, and he does not copy line 52.",
              "voice": "At five hundred fifteen milliseconds, line fifty-two arrives. Ben sees a gap after twenty, and he does not copy line fifty-two.",
              "mark": ["ben"], "line": [2, 3, 4], "set": {"book": {"rows": 9}}, "move": [[A_B, "msg", 0]],
              "notes": [["left", "line 52: a gap", "danger"]]},
             {"say": "So Ben asks Anna for each line after 20. At 525 ms, lines 21 to 53 arrive.",
              "voice": "So Ben asks Anna for each line after twenty. At five hundred twenty-five milliseconds, lines twenty-one to fifty-three arrive.",
              "mark": ["ben"], "line": [5, 6, 7], "set": {"book": {"rows": 9}, "lb": {"rows": 9}},
              "move": [[A_B, "ping", 0, "back"], [A_B, "msg", 900], [A_B, "msg", 1100], [A_B, "msg", 1300]],
              "notes": [["left", "Ben: line 53", "mint"]]},
             {"say": "The gap is the signal, and one round trip fixes it.",
              "mark": ["lb"], "set": {"book": {"rows": 9}, "lb": {"rows": 9}}},
         ]},
        {"part": 3, "title": "Node.apply stops at the gap, and old lines go",
         "chips": ["Skip a resend, stop at a gap", "Oldest kept 81: a snapshot at 100", "A slot can fill the disk"],
         "show": BASE + ["photo"], "set": {"book": {"rows": 9, "fresh": False}, "lb": {"rows": 9}, "ln": {"rows": 6}},
         "code": {"title": "Replication.kt", "lines": cut("code",
             "for (entry in entries) {",
             "  if (entry.position <= position) continue",
             "  if (entry.position != position + 1) break",
             "  rows[entry.id] = entry.payment",
             "  log += entry",
             "  position = entry.position",
             "  applied++",
             "}")},
         "beats": [
             {"say": "In the lab, `Node.apply` does this. It skips each line that the branch has, because a reconnect can send it again.",
              "voice": "In the lab, the function apply of a node does this. It skips each line that the branch has, because a reconnect can send it again.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "It stops at the first gap, and it applies the next line in order.",
              "mark": ["ben"], "line": [2, 3, 4, 5, 6]},
             {"say": "This works only while Anna keeps the lines. When she keeps only her last 20, the oldest is 81, so Ben gets a new photo at 100.",
              "voice": "This works only while Anna keeps the lines. When she keeps only her last twenty, the oldest is eighty-one, so Ben gets a new photo at one hundred.",
              "mark": ["photo"], "notes": [["top", "oldest 81: photo at 100", "danger"]]},
             {"say": "In Postgres, a replication slot keeps each line after the position of one branch. A branch that stays away fills the disk of the leader.",
              "voice": "In Postgres, a replication slot keeps each line after the position of one branch. A branch that stays away fills the disk of the leader.",
              "mark": ["book"], "notes": [["top", "a slot: Ben's position", "plain"]]},
             {"say": "Redis keeps a fixed backlog instead. It sent 3,700 bytes for 100 missed writes, and a full copy after 1,000.",
              "voice": "Redis keeps a fixed backlog instead. It sent three thousand seven hundred bytes for one hundred missed writes, and a full copy after one thousand.",
              "mark": ["anna"], "notes": [["top", "Redis: 3,700 bytes of backlog", "plain"]]},
         ]},
        # ================= part 5: failover: notice, choose, redirect
        {"part": 4, "title": "Silence is all that Ben hears",
         "chips": ["Heartbeats and a timeout", "MongoDB: 10 s by default", "A short timeout replaces a slow leader"],
         "show": BASE + ["watch"], "set": MID, "links": {A_B: "dashed", A_N: "dashed"},
         "beats": [
             {"say": "At 1,001 ms, the head shop goes silent again. Nothing tells Ben that it burned: he only hears that the lines stop.",
              "voice": "At one thousand one milliseconds, the head shop goes silent again. Nothing tells Ben that it burned: he only hears that the lines stop.",
              "mark": ["ben"], "dim": ["anna", "book"]},
             {"say": "A database also sends heartbeats. A heartbeat is a small message that says I am here.",
              "mark": ["anna"], "dim": ["book"], "move": [[A_B, "ping", 0], [A_N, "ping", 300]]},
             {"say": "When the heartbeats stop, each branch waits for a timeout. MongoDB waits 10 seconds by default.",
              "voice": "When the heartbeats stop, each branch waits for a timeout. Mongo D B waits ten seconds by default.",
              "mark": ["watch"], "dim": ["anna", "book"], "set": {"watch": {"value": 0.8}},
              "notes": [["top", "no heartbeat for 10 s", "plain"]]},
             {"say": "Each timeout is a bet: a long one means that writes fail for the full time. A short one replaces a leader that was only slow.",
              "mark": ["watch"], "dim": ["anna", "book"], "set": {"watch": {"value": 0.8}},
              "notes": [["left", "long: writes fail", "danger"], ["right", "short: a slow leader goes", "danger"]]},
             {"say": "A database cannot tell a dead leader from a slow one. For this reason, many teams fail over by hand.",
              "mark": ["anna"], "dim": ["book"], "set": {"watch": {"value": 0.8}}},
         ]},
        {"part": 4, "title": "Notice, choose, redirect: the three steps of failover",
         "chips": ["Notice, choose, redirect", "f1 at 246, f2 at 238", "Some followers cannot reach the others"],
         "flat": {"svg": SEQ_FAIL},
         "beats": [
             {"say": "Here is the order, from top to bottom. Ben has lines up to 246, Nina up to 238, and then Anna dies.",
              "voice": "Here is the order, from top to bottom. Ben has lines up to two hundred forty-six, Nina up to two hundred thirty-eight, and then Anna dies.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "First, notice: Ben gets no heartbeat until his timeout ends.",
              "n": 4, "hi": ["m3"]},
             {"say": "Second, choose: the branch with the most lines loses the least. Nina has fewer lines, so she agrees that Ben leads.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "That agreement is consensus. It must work also when some branches cannot reach the others.",
              "n": 6, "hi": ["p:Ben", "p:Nina"]},
             {"say": "Third, redirect: a DNS name, a proxy or the client library sends each client to Ben. When Anna comes back, she joins as a follower.",
              "voice": "Third, redirect: a D N S name, a proxy or the client library sends each client to Ben. When Anna comes back, she joins as a follower.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 4, "title": "Ben takes over, and his next id is 247",
         "chips": ["`Cluster.failover()`", "Promote f1, the most lines", "Next id 247, already heard"],
         "show": BASE, "set": MID, "links": {A_B: "dashed", A_N: "dashed"},
         "code": {"title": "Replication.kt", "lines": cut("code",
             "val chosen = followers.filter { it.alive }",
             "  .maxByOrNull { it.position }",
             "chosen.nextId =",
             "  (chosen.rows.keys.maxOrNull() ?: 0) + 1",
             "val lost = acknowledged.filter {",
             "  it.entry.position > chosen.position }",
             "promote(chosen)")},
         "beats": [
             {"say": "In the lab, `Cluster.failover` takes the live follower with the highest position. That is Ben.",
              "voice": "In the lab, the failover function of the cluster takes the live follower with the highest position. That is Ben.",
              "mark": ["ben"], "line": [0, 1], "dim": ["anna", "book"],
              "notes": [["left", "Ben: line 246, the leader", "mint"], ["right", "Nina: line 238", "plain"]]},
             {"say": "A database sets the next id to one more than the highest row that it has. So Ben's next id is 247.",
              "voice": "A database sets the next id to one more than the highest row that it has. So Ben's next id is two hundred forty-seven.",
              "mark": ["lb"], "line": [2, 3], "dim": ["anna", "book"], "notes": [["left", "next id: 247", "plain"]]},
             {"say": "The lost writes are the OKs past his position. Clients heard noted for them, and Ben never saw them.",
              "mark": ["ben"], "line": [4, 5], "dim": ["anna", "book"], "notes": [["top", "lost: OKs past line 246", "danger"]]},
             {"say": "Then `promote` makes Ben the leader. But 4 clients already heard noted for a line 247.",
              "voice": "Then promote makes Ben the leader. But four clients already heard noted for a line two hundred forty-seven.",
              "mark": ["ben"], "line": [6], "dim": ["anna", "book"]},
         ]},
        # ================= part 6: what a failover breaks
        {"part": 5, "title": "Line 247 now means a payment and a refund",
         "chips": ["`FailoverDemo`, asynchronous", "Refunds get ids 247 to 250", "Cache and database disagree"],
         "show": BASE + ["sticky"], "set": dict(MID, sticky={"total": "247", "bad": False}), "links": {A_B: "dashed", A_N: "dashed"},
         "code": {"title": "Output of FailoverDemo", "lines": cut("run_failover",
             "acknowledged but not on f1:",
             "  [pay-247, pay-248, pay-249, pay-250]",
             "the new leader stores refund-1 as id 247",
             "  <- the cache says id 247 is pay-247",
             "the new leader stores refund-4 as id 250",
             "  <- the cache says id 250 is pay-250")},
         "beats": [
             {"say": "Payments 247 to 250 now exist on no machine that runs.",
              "voice": "Payments two hundred forty-seven to two hundred fifty now exist on no machine that runs.",
              "mark": ["ben"], "line": [0, 1], "dim": ["anna", "book"]},
             {"say": "By the till, a sticky note keeps id 247 as a payment. In the code, the sticky note is a cache, written at the OK.",
              "voice": "By the till, a sticky note keeps id two hundred forty-seven as a payment. In the code, the sticky note is a cache, written at the OK.",
              "mark": ["sticky"], "dim": ["anna", "book"], "notes": [["right", "cache: 247 = pay-247", "sand"]]},
             {"say": "Now Ben writes 4 refunds, and they get ids 247 to 250.",
              "voice": "Now Ben writes four refunds, and they get ids two hundred forty-seven to two hundred fifty.",
              "mark": ["lb"], "line": [2, 4], "dim": ["anna", "book"], "set": {"lb": {"rows": 9, "fresh": True}},
              "notes": [["left", "Ben: 247 = refund-1", "plain"]]},
             {"say": "So id 247 means a payment in the cache and a refund in the database.",
              "voice": "So id two hundred forty-seven means a payment in the cache and a refund in the database.",
              "mark": ["sticky"], "line": [3, 5], "dim": ["anna", "book"], "set": {"lb": {"rows": 9}, "sticky": {"total": "247", "bad": True}},
              "notes": [["top", "one id, two meanings", "danger"]]},
             {"say": "GitHub had this problem in 2012. For seven minutes, some users saw 16 private repositories of other people.",
              "voice": "GitHub had this problem in twenty twelve. For seven minutes, some users saw sixteen private repositories of other people.",
              "mark": ["sticky"], "dim": ["anna", "book"], "set": {"lb": {"rows": 9}, "sticky": {"total": "247", "bad": True}}},
         ]},
        {"part": 5, "title": "Wait for one loses nothing; two leaders lose more",
         "chips": ["`-Pargs='sync'`", "241 OKs, lost: none", "Two leaders give out the same ids"],
         "show": BASE + ["sticky"], "set": dict(MID, sticky={"total": "241", "bad": False}),
         "code": {"title": "Output of FailoverDemo, sync", "lines": cut("run_failover_sync",
             "mode: wait for 1 of 2 followers",
             "  clients have heard OK for 241 payments",
             "  f1 has applied up to position 246",
             "  promote f1, the most up to date;",
             "  acknowledged but not on f1: [none]")},
         "beats": [
             {"say": "Now run the same crash with wait for one. Clients heard OK for 241 payments, and Ben had each of them.",
              "voice": "Now run the same crash with wait for one. Clients heard OK for two hundred forty-one payments, and Ben had each of them.",
              "mark": ["ben"], "line": [0, 1, 2], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"},
              "notes": [["left", "Ben: each noted line", "mint"]]},
             {"say": "No client heard of a payment 247, so no old id is in the cache.",
              "voice": "No client heard of a payment two hundred forty-seven, so no old id is in the cache.",
              "mark": ["sticky"], "line": [4], "dim": ["anna", "book"], "links": {A_B: "dashed", A_N: "dashed"},
              "notes": [["right", "cache: last id 241", "mint"]]},
             {"say": "But what if Anna did not burn? Her line to the branches is cut, and clients that reach her still pay.",
              "mark": ["anna"], "add": ["ca"], "links": {A_B: "hide", A_N: "hide", C_A: "hide"},
              "notes": [["top", "Anna is only cut off", "danger"]]},
             {"say": "Now two leaders take writes and give out the same ids. That is split brain.",
              "mark": ["anna", "ben"], "links": {A_B: "hide", A_N: "hide", C_A: "hide"},
              "notes": [["top", "split brain: two leaders", "danger"]]},
             {"say": "No tool can merge the two notebooks later. How does the shop stop the old head?",
              "mark": ["book"], "links": {A_B: "hide", A_N: "hide", C_A: "hide"}},
         ]},
        {"part": 5, "title": "Fence the old head before the new one starts",
         "chips": ["Turn off, cut off, or end the lease", "GitHub 2018: 43 s, then 24 h", "Promote only after the fence"],
         "callout": ["warn", "Rule", "Fence the old leader before you promote a new one."],
         "show": BASE + ["gate"], "set": MID, "links": {A_B: "hide", A_N: "hide"},
         "beats": [
             {"say": "The fix is a fence. Before Ben starts, make sure that Anna cannot write.",
              "mark": ["gate"], "set": {"gate": {"state": "closed"}}, "notes": [["top", "fencing: Anna cannot write", "mint"]]},
             {"say": "Turn her server off, cut her network, or let her lease end. Then promote Ben.",
              "mark": ["anna"], "dim": ["book"], "set": {"gate": {"state": "closed"}}},
             {"say": "GitHub in 2018 had both problems. A cut of 43 seconds sent writes to leaders on the West Coast for nearly 40 minutes.",
              "voice": "GitHub in twenty eighteen had both problems. A cut of forty-three seconds sent writes to leaders on the West Coast for nearly forty minutes.",
              "mark": ["ben"], "set": {"gate": {"state": "closed"}}, "notes": [["top", "a cut of 43 s", "danger"]]},
             {"say": "The old leaders held writes that the West never got. The service was degraded for 24 hours and 11 minutes.",
              "voice": "The old leaders held writes that the West never got. The service was degraded for twenty-four hours and eleven minutes.",
              "mark": ["book"], "set": {"gate": {"state": "closed"}}, "notes": [["top", "degraded: 24 h 11 min", "danger"]]},
             {"say": "Then GitHub stopped promotion across regions.",
              "mark": ["gate"], "set": {"gate": {"state": "closed"}}},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "22 tests fail, then pass", "A virtual clock"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest run_failover",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.repl.l01.*'",
             "22 tests completed, 22 failed",
             "labs/sim/src/main/kotlin/sfz/repl/l01/Replication.kt",
             "... never loses an acknowledged write PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.repl.l01.demo.FailoverDemoKt -q",
             "acknowledged but not on f1: [pay-247, ...",
             " 1101 ms  the new leader stores refund-1 as id 247")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "A virtual clock runs the branches, so each run gives the same numbers. On the test Mac, all 22 tests failed at first.",
              "voice": "A virtual clock runs the branches, so each run gives the same numbers. On the test Mac, all twenty-two tests failed at first.",
              "line": [2]},
             {"say": "Open `Replication.kt`. Write `Node.apply`, `Cluster.isAcknowledged` for the three modes, and `Cluster.failover`.",
              "voice": "Open replication dot K T. Write apply for the node, is acknowledged for the three modes, and failover for the cluster.",
              "line": [3]},
             {"say": "Run the tests again. With the reference answer, all 22 tests passed, also the property test of wait for one.",
              "voice": "Run the tests again. With the reference answer, all twenty-two tests passed, also the property test of wait for one.",
              "line": [4, 5]},
             {"say": "Last, run the failover demo, and predict the ids of the four refunds before you read them.",
              "line": [6, 7, 8, 9]},
         ]},
        {"part": 5, "title": "The next crash loses nothing, and no id repeats",
         "chips": ["Wait for one, and a fence", "Ben has each of 241 OKs", "A silent switch to async"],
         "show": BASE + ["sticky"], "set": dict(MID, sticky={"total": "241", "bad": False, "fresh": True}),
         "links": {A_B: "hide", A_N: "hide"},
         "code": {"title": "What to read on your servers", "lines": cut("box3 text",
             "SHOW STATUS LIKE",
             "  'Rpl_semi_sync_source_status';",
             "",
             "synchronous_standby_names",
             "synchronous_commit")},
         "beats": [
             {"say": "Months later, the head shop burns again. Anna waited for Ben, and the shop fenced her before Ben started.",
              "mark": ["anna"], "dim": ["anna", "book"]},
             {"say": "Ben has each of the 241 noted lines, and the sticky note agrees with his notebook. Nothing is lost, and no id repeats.",
              "voice": "Ben has each of the two hundred forty-one noted lines, and the sticky note agrees with his notebook. Nothing is lost, and no id repeats.",
              "mark": ["ben"], "dim": ["anna", "book"],
              "notes": [["left", "Ben: each noted line", "mint"], ["right", "cache: last id 241", "mint"]]},
             {"say": "In your code, look for what your leader waits for before it says OK.",
              "mark": ["anna"], "notes": [["top", "what is your OK rule?", "sand"]]},
             {"say": "On MySQL, put the semi-sync status on a dashboard, and alert when it is off.",
              "voice": "On My S Q L, put the semi-sync status on a dashboard, and alert when it is off.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "On Postgres, read synchronous standby names and synchronous commit. And before each failover, check the fence.",
              "mark": ["anna"], "line": [3, 4]},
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
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "warning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/repl-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for s in STORY["steps"] if s.get("code") or (s.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps ({code} with code), {words} spoken words, "
          f"about {words / 150:.1f} min")
