#!/usr/bin/env python3
"""The story video of repl-03, "When followers lag: read-your-writes, monotonic reads and consistent prefix": writes
content/story/repl-03.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl03_stage.py):
the same coffee shop notebook with copies at two branches, the same people and the same bookmark, and it plays alone.

The plan:
- The place: your coffee shop notebook, with copies at two branches, r1 and r2. Your payments app writes at the head shop and reads at a branch.
- The people: Anna, the head clerk who alone writes and numbers the lines (the leader). Mia, a coffee shop owner who refunds a payment. Leo, a support agent who keeps a payment page open.
- The stake: Mia refunds pay-41, her page reloads from r1, the refund is not there, and she taps Refund again.
- Steps 1 to 3 (part 1): the place and the stake; the lag in time becomes a lag in lines (20, 19 and 11 at 2,000 ms; pay-15 on r2 at 2,500 ms); eventual consistency with no number on "the end" (r2 2,500 ms behind is at 5 at 3,000 ms); each database reports the lag; the one form of each fix.
- Steps 4 to 9 (part 2): the refund vanishes (1,000 ms, 1,010 ms, r1 300 ms behind, position 0); two plain fixes; the bookmark in a sequence diagram (read-your-writes); Lag.kt readYourWrites (a wait of 290 ms, or the leader); a real PostgreSQL standby with replay paused (0/4004030, 0/4005CB8, 0/4000000, f, refund 7, replay_lag 0.0001 s and 5.06 s); the costs of the token, MySQL and MongoDB.
- Steps 10 to 12 (part 3): Leo watches pay-9 go back 3 times in 6 reloads (monotonic reads); a lag of 40 ms gives 0, and sticky routing breaks when its branch dies; the bookmark keeps the highest line seen: monotonicReads, 0 times.
- Steps 13 to 15 (part 4): one notebook shows a prefix (positions 40 and 41); two notebooks show 700 captures with no authorization over 201 refreshes; 20 ms and 20 ms give 0, 60 ms gives 20, a split by payment id gives 0; shardFor and the Kafka key; the limit: a daily total over many shards, causal consistency.
- Steps 16 and 17: how to do it on your computer (14 of 18 tests fail, then 18 pass); the return.
- The first fix that fails: read at the head shop for one minute after each change. It fails when a branch is more than one minute behind, for example after a restart. Sticky routing fails too, when its branch dies.
- The turn: the reader carries a position (a bookmark at the line of her change, and the highest line she saw) and refuses a copy below it. Lines that depend on each other go in one notebook.
- The real thing: the lag and monotonic and prefix output of AnomaliesDemo, readYourWrites, monotonicReads and shardFor of Lag.kt, the psql box on a real standby, the lab tests, in code panels; one sequence diagram.
- The cost or the limit: the token must follow the user to each device; a wait needs a limit; sticky routing gives uneven load; a key covers only the events that share it.
- The return: Mia's page reloads, and her refund is there. In your code, look for the router that picks the replica: does each read carry a position?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl03_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/repl-03"
LESSON = json.loads((ROOT / "content/lessons/repl-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "lag": (LAB / "solution/kotlin/sfz/repl/l03/Lag.kt").read_text(),
    "ryw": (LAB / "test/kotlin/sfz/repl/l03/ReadYourWritesTest.kt").read_text(),
    "mono": (LAB / "test/kotlin/sfz/repl/l03/MonotonicReadsTest.kt").read_text(),
    "note": (ROOT / "brief/retrofit/repl-03.md").read_text(),
    "task": "cd labs && " + LESSON["lab"]["run"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (AnomaliesDemo and the lab tests)
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A_1, A_2, R_1, R_2, L_1, L_2, B_1 = "a1", "a2", "m1", "m2", "l1", "l2", "b1"
BASE = ["book", "anna", "r1", "r2", "l1", "l2"]
OFF = {R_1: "hide", R_2: "hide", L_1: "hide", L_2: "hide", B_1: "hide"}
MIA = dict(OFF, **{R_1: "solid"})
LEO = dict(OFF, **{L_1: "solid", L_2: "solid"})
LAG = {"book": {"rows": 9}, "l1": {"rows": 7}, "l2": {"rows": 5}}

things = json.loads(json.dumps(STAGE["things"]))
# the bookmark stands next to the reader, not behind her: in the 16:9 frame, the stage place hides the head of Mia
things["mark"]["at"] = [10, -4]

SEQ_RYW = seq(["Mia", "Router", "Branch r1", "Anna"], [
    {"from": "Mia", "to": "Anna", "label": "refund pay-41"},
    {"from": "Anna", "to": "Mia", "label": "OK, line 2", "kind": "reply"},
    {"from": "Mia", "to": "Router", "label": "reload, bookmark 2"},
    {"from": "Router", "to": "Branch r1", "label": "your line?"},
    {"from": "Branch r1", "to": "Router", "label": "line 0", "kind": "reply"},
    {"from": "Router", "to": "Anna", "label": "read refunds"},
    {"from": "Anna", "to": "Router", "label": "refund pay-41", "kind": "reply"},
    {"from": "Router", "to": "Mia", "label": "refund pay-41", "kind": "reply"},
], label="Read-your-writes: the router compares the line of the branch with the bookmark, and reads at the leader")

STORY = {
    "slug": "repl-03", "lesson": "repl-03", "section": 0,
    "title": "A bookmark keeps each reader at or past what she saw",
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
        # ================= part 1: followers lag, with no limit
        {"part": 0, "title": "Mia's refund is not on the branch copy",
         "chips": ["One leader, two followers", "Writes at Anna, reads at a branch", "A change that vanishes"],
         "show": BASE + ["mia"], "set": LAG, "links": MIA,
         "beats": [
             {"say": "Your coffee shop keeps one notebook of payments. Only Anna, the head clerk, writes in it, and she numbers each line.",
              "mark": ["book"], "notes": [["top", "one notebook, numbered lines", "sand"]]},
             {"say": "Two branches, r1 and r2, copy her lines in order. Your payments app reads at a branch, so the head shop stays free.",
              "voice": "Two branches, R one and R two, copy her lines in order. Your payments app reads at a branch, so the head shop stays free.",
              "mark": ["r1", "r2"], "move": [[A_1, "msg", 0], [A_2, "msg", 400]],
              "notes": [["left", "branch r1: a copy", "sand"], ["right", "branch r2: a copy", "sand"]]},
             {"say": "In the code, Anna is the leader, and each branch is a follower.",
              "mark": ["anna"], "notes": [["top", "Anna: leader; branch: follower", "sand"]]},
             {"say": "Mia owns a coffee shop. She refunds payment `pay-41`, and her page reloads from r1.",
              "voice": "Mia owns a coffee shop. She refunds payment pay forty-one, and her page reloads from R one.",
              "mark": ["mia"], "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]]},
             {"say": "The refund list is empty, so Mia taps Refund again. Make a guess: why?",
              "mark": ["r1"], "notes": [["left", "r1: no refund", "danger"]]},
         ]},
        {"part": 0, "title": "At two seconds, r2 is nine payments behind",
         "chips": ["`AnomaliesDemo lag`", "At 2,000 ms: 20, 19 and 11", "Lag in time is lag in lines"],
         "show": BASE, "set": {"book": {"rows": 6}, "l1": {"rows": 6}, "l2": {"rows": 3}}, "links": OFF,
         "code": {"title": "Output of AnomaliesDemo lag", "lines": cut("box1 run_lag",
             "time   leader      r1      r2  pay-15 on r2",
             " 500 ms     5       4       0     not there",
             "1500 ms    15      14       6     not there",
             "2000 ms    20      19      11     not there",
             "2500 ms    20      20      16      captured",
             "3000 ms    20      20      20      captured")},
         "beats": [
             {"say": "Anna writes a payment every 100 ms. Branch r1 copies 20 ms behind her, and r2 900 ms behind.",
              "voice": "Anna writes a payment every one hundred milliseconds. Branch R one copies twenty milliseconds behind her, and R two nine hundred.",
              "mark": ["r1", "r2"], "move": [[A_1, "msg", 0], [A_2, "msg", 0], [A_1, "msg", 900], [A_2, "msg", 900]],
              "notes": [["left", "r1: 20 ms behind", "plain"], ["right", "r2: 900 ms behind", "plain"]]},
             {"say": "At 2,000 ms, Anna is at line 20, r1 at line 19, and r2 at line 11.",
              "voice": "At two thousand milliseconds, Anna is at line twenty, R one at line nineteen, and R two at line eleven.",
              "mark": ["r2"], "line": [3], "set": {"book": {"rows": 9}, "l1": {"rows": 8}, "l2": {"rows": 4}},
              "notes": [["left", "r1: line 19", "plain"], ["right", "r2: line 11", "danger"]]},
             {"say": "Anna wrote `pay-15` at 1,500 ms. Branch r2 shows it at 2,500 ms, and not at 2,000 ms.",
              "voice": "Anna wrote pay fifteen at one thousand five hundred milliseconds. Branch R two shows it at two thousand five hundred, and not at two thousand.",
              "mark": ["r2"], "line": [2, 3, 4], "move": [[A_2, "msg", 0]],
              "notes": [["right", "pay-15: one second late", "danger"]]},
             {"say": "A lag in time becomes a lag in lines: at this rate, 900 ms is 9 payments. At 10,000 writes a second, it is 9,000.",
              "voice": "A lag in time becomes a lag in lines: at this rate, nine hundred milliseconds is nine payments. At ten thousand writes a second, it is nine thousand.",
              "mark": ["l2"], "line": [3], "notes": [["top", "900 ms: 9 lines", "plain"]]},
         ]},
        {"part": 0, "title": "Eventually has no number on it",
         "chips": ["`replay_lag` in `pg_stat_replication`", "r2 2,500 ms behind: line 5 at 3,000 ms", "Nothing limits the lag"],
         "show": BASE, "set": LAG, "links": OFF,
         "code": {"title": "Output of AnomaliesDemo lag 2500", "lines": cut("run_lag_2500",
             "r1 is 20 ms behind, r2 is 2500 ms behind",
             "    time   leader         r1         r2",
             " 2000 ms       20         19          0",
             " 2500 ms       20         20          0",
             " 3000 ms       20         20          5",
             "once the writes stop at 2,000 ms, both",
             "followers converge: that is all",
             "\"eventually consistent\" promises")},
         "beats": [
             {"say": "Anna stops at line 20. At 3,000 ms, both branches are at line 20 too.",
              "voice": "Anna stops at line twenty. At three thousand milliseconds, both branches are at line twenty too.",
              "mark": ["r1", "r2"], "set": {"l1": {"rows": 9}, "l2": {"rows": 9}},
              "notes": [["left", "r1: line 20", "mint"], ["right", "r2: line 20", "mint"]]},
             {"say": "That is eventual consistency: the copies agree in the end. But nobody puts a number on the end.",
              "mark": ["book"], "line": [5, 6, 7], "notes": [["top", "eventual consistency", "sand"]]},
             {"say": "Put r2 2,500 ms behind, and it is still at line 5 at 3,000 ms.",
              "voice": "Put R two two thousand five hundred milliseconds behind, and it is still at line five at three thousand milliseconds.",
              "mark": ["r2"], "line": [0, 4], "set": {"l2": {"rows": 2}}, "notes": [["right", "r2: line 5 at 3,000", "danger"]]},
             {"say": "Each database reports its lag. PostgreSQL has `replay_lag`, MySQL has `SHOW REPLICA STATUS`, and Redis has offsets.",
              "voice": "Each database reports its lag. Postgres has replay lag, My S Q L has show replica status, and Redis has offsets.",
              "mark": ["anna"], "notes": [["top", "replay_lag on the primary", "plain"]]},
             {"say": "An old sales total surprises nobody. Trouble starts when the reader knows of something newer than the branch.",
              "mark": ["mia"], "add": ["mia"], "links": MIA, "notes": [["top", "stale is fine, until...", "sand"]]},
         ]},
        # ================= part 2: read your own writes
        {"part": 1, "title": "The reload reads line 0, ten milliseconds later",
         "chips": ["Refund at 1,000 ms, reload at 1,010 ms", "r1 is 300 ms behind", "Mia taps Refund again"],
         "show": BASE + ["mia"], "set": LAG, "links": MIA,
         "code": {"title": "ReadYourWritesTest.kt", "lines": cut("ryw",
             "Replica(\"r1\", lagMs = 300, leader = leader)",
             "client.write(merchant, 1_000,",
             "  \"refund-pay-41\", \"requested\")",
             "val read = client.read(merchant, 1_010,",
             "  \"refund-pay-41\", Route(replica))",
             "assertThat(read.position).isEqualTo(0)",
             "assertThat(read.value).isNull()")},
         "beats": [
             {"say": "Back to Mia. She asks for the refund of `pay-41` at 1,000 ms, and Anna commits it.",
              "voice": "Back to Mia. She asks for the refund of pay forty-one at one thousand milliseconds, and Anna commits it.",
              "mark": ["anna"], "line": [1, 2], "set": {"book": {"rows": 10, "fresh": True}},
              "notes": [["top", "refund committed at Anna", "plain"]]},
             {"say": "At 1,010 ms, her page reloads. The load balancer sends the read to r1, which is 300 ms behind.",
              "voice": "At one thousand ten milliseconds, her page reloads. The load balancer sends the read to R one, which is three hundred milliseconds behind.",
              "mark": ["r1"], "line": [0, 3, 4], "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]],
              "notes": [["left", "r1: 300 ms behind", "plain"]]},
             {"say": "Branch r1 does not have her line yet. The lab test reads position 0 and no value.",
              "voice": "Branch R one does not have her line yet. The lab test reads position zero and no value.",
              "mark": ["r1"], "line": [5, 6], "notes": [["left", "position 0, no refund", "danger"]]},
             {"say": "So Mia taps Refund again. An idempotency key in the database stops the second refund.",
              "mark": ["mia"], "notes": [["top", "an idempotency key saves it", "plain"]]},
             {"say": "Mia does not want an old copy. She wants to see her own change.",
              "mark": ["mia"]},
         ]},
        {"part": 1, "title": "One minute at the head shop is not enough",
         "chips": ["Read at the leader after a change", "Tests pass, the lag is small", "A follower more than one minute behind"],
         "show": BASE + ["mia"], "set": LAG, "links": MIA,
         "beats": [
             {"say": "The first plain fix: read each thing that a user can change at Anna's notebook. That is correct.",
              "mark": ["anna"], "notes": [["top", "fix 1: read at Anna", "plain"]]},
             {"say": "But most pages show the data of the user. Soon each read goes to the head shop again.",
              "mark": ["book"], "notes": [["top", "the leader gets each read", "danger"]]},
             {"say": "The second fix: read at Anna for one minute after each change. The tests pass, because the lag in tests is small.",
              "mark": ["anna"], "notes": [["top", "fix 2: one minute", "plain"]]},
             {"say": "Then branch r1 restarts and replays for longer than one minute. Each change in that window vanishes from the screen of its user.",
              "voice": "Then branch R one restarts and replays for longer than one minute. Each change in that window vanishes from the screen of its user.",
              "mark": ["r1"], "set": {"r1": {"sleep": True}}, "notes": [["left", "r1: over a minute behind", "danger"]]},
             {"say": "A clock does not tell you what a branch has. A line number does.",
              "mark": ["l1"], "set": {"r1": {"sleep": False}}, "notes": [["top", "compare lines, not clocks", "mint"]]},
         ]},
        {"part": 1, "title": "Mia carries a bookmark at her line",
         "chips": ["A token in the session", "Below the token: read at the leader", "The router compares two lines"],
         "flat": {"svg": SEQ_RYW},
         "beats": [
             {"say": "Here is the turn, from top to bottom. Mia sends the refund to Anna, and Anna answers: OK, line 2.",
              "voice": "Here is the turn, from top to bottom. Mia sends the refund to Anna, and Anna answers: OK, line two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Mia keeps a bookmark at line 2. In the code, the bookmark is a token in her session: the log position of her last write.",
              "voice": "Mia keeps a bookmark at line two. In the code, the bookmark is a token in her session: the log position of her last write.",
              "n": 2, "hi": ["m1"]},
             {"say": "The reload carries the bookmark to the router, the code that picks a branch. The router asks r1 for its last line: line 0.",
              "voice": "The reload carries the bookmark to the router, the code that picks a branch. The router asks R one for its last line: line zero.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Zero is below two, so the router reads at Anna, and Mia sees her refund.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "This promise is read-your-writes. Only the reads that a branch gets wrong go to the head shop.",
              "n": 8, "hi": ["p:Router"]},
         ]},
        {"part": 1, "title": "Wait a little, or go to the leader",
         "chips": ["`readYourWrites(...)` in `Lag.kt`", "A wait of 290 ms with a limit of 500", "A paused follower never catches up"],
         "show": BASE + ["mia", "mark"], "set": dict(LAG, mark={"text": "2"}), "links": MIA,
         "code": {"title": "Lag.kt", "lines": cut("lag",
             "if (!replica.alive) return Route(leader)",
             "if (replica.position(now) >=",
             "    session.lastWritten)",
             "  return Route(replica)",
             "val readyAt = replica.reaches(...",
             "  ?: return Route(leader)",
             "return if (wait <= maxWaitMs)",
             "  Route(replica, wait) else Route(leader)")},
         "beats": [
             {"say": "In the lab, `readYourWrites` makes the choice. If the branch has the bookmark line, read there.",
              "voice": "In the lab, read your writes makes the choice. If the branch has the bookmark line, read there.",
              "mark": ["mark"], "line": [1, 2, 3], "notes": [["top", "line 2 or later: read", "mint"]]},
             {"say": "Else ask when the branch gets there. Branch r1 reaches line 2 at 1,300 ms, so Mia waits 290 ms.",
              "voice": "Else ask when the branch gets there. Branch R one reaches line two at one thousand three hundred milliseconds, so Mia waits two hundred ninety.",
              "mark": ["r1"], "line": [4, 5], "notes": [["left", "wait 290 ms on r1", "plain"]]},
             {"say": "A follower that never catches up must not hold a read forever. So limit the wait: with 100 ms, the read goes to Anna.",
              "voice": "A follower that never catches up must not hold a read forever. So limit the wait: with one hundred milliseconds, the read goes to Anna.",
              "mark": ["anna"], "line": [6, 7], "notes": [["top", "limit 100 ms: Anna", "plain"]]},
             {"say": "A paused branch never reaches the line, so the read goes to Anna at once.",
              "mark": ["r1"], "line": [5], "set": {"r1": {"sleep": True}}, "notes": [["left", "paused: no wait", "danger"]]},
             {"say": "A fourth way makes each commit wait until a standby applies it: `remote_apply`. Each read is fresh, and each commit pays.",
              "voice": "A fourth way makes each commit wait until a standby applies it: remote apply. Each read is fresh, and each commit pays.",
              "mark": ["book"], "set": {"r1": {"sleep": False}}, "notes": [["top", "remote_apply: commits pay", "plain"]]},
         ]},
        {"part": 1, "title": "On a real standby, the check says false",
         "chips": ["`pg_last_wal_replay_lsn() >= token`", "Received past it, replayed none", "`replay_lag` shows the last lag"],
         "show": BASE + ["mia", "mark"], "set": dict(LAG, mark={"text": "2"}), "links": MIA,
         "code": {"title": "psql, standby and primary", "lines": cut("box2",
             "SELECT pg_current_wal_lsn() AS my_write;",
             "SELECT pg_wal_replay_pause();",
             "pg_last_wal_replay_lsn() >= '0/4004030'",
             "  AS has_my_write;",
             " received  | replayed  | has_my_write",
             " 0/4005CB8 | 0/4000000 | f",
             "SELECT pg_wal_replay_resume();")},
         "beats": [
             {"say": "Now a real PostgreSQL primary and standby. After the commit, `pg_current_wal_lsn()` gives the token: `0/4004030`.",
              "voice": "Now a real Postgres primary and standby. After the commit, P G current WAL L S N gives the token, a log position.",
              "mark": ["mark"], "line": [0], "notes": [["top", "token: 0/4004030", "sand"]]},
             {"say": "Replay on the standby is paused. The standby received WAL past the write, but it replayed none of it.",
              "voice": "Replay on the standby is paused. The standby received the log past the write, but it replayed none of it.",
              "mark": ["r1"], "line": [1, 4, 5], "set": {"r1": {"sleep": True}, "mark": {"text": "2", "bad": True}},
              "notes": [["left", "replayed 0/4000000", "danger"]]},
             {"say": "So the check says false, and the refund is not there. Right after the resume, it still said false.",
              "mark": ["r1"], "line": [2, 3, 5, 6], "notes": [["left", "has_my_write: f", "danger"]]},
             {"say": "The next read showed refund 7.",
              "voice": "The next read showed refund seven.",
              "mark": ["mark"], "set": {"r1": {"sleep": False}, "mark": {"text": "2", "bad": False, "fresh": True}},
              "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]], "notes": [["left", "refund 7 is there", "mint"]]},
             {"say": "While replay was paused, `replay_lag` on the primary read 0.0001 s. After the resume, it read 5.06 s.",
              "voice": "While replay was paused, replay lag on the primary read one ten-thousandth of a second. After the resume, it read five point zero six seconds.",
              "mark": ["anna"], "notes": [["top", "replay_lag: the last lag", "danger"]]},
         ]},
        {"part": 1, "title": "The bookmark must follow Mia to each device",
         "chips": ["The token on the server", "`WAIT_FOR_EXECUTED_GTID_SET`", "A phone and a laptop"],
         "show": BASE + ["mia", "mark"], "set": dict(LAG, mark={"text": "2", "fresh": True}), "links": MIA,
         "code": {"title": "In the lesson", "lines": cut("text",
             "pg_current_wal_lsn() after the commit",
             "pg_last_wal_replay_lsn() >= token",
             "WAIT_FOR_EXECUTED_GTID_SET",
             "\"majority\" read and write concern")},
         "beats": [
             {"say": "The token has a cost. It must live where each request of Mia finds it.",
              "mark": ["mark"], "notes": [["top", "where does the token live?", "plain"]]},
             {"say": "Mia uses a phone and a laptop. So keep the token on the server, under her account.",
              "mark": ["mia"], "notes": [["top", "on the server, per account", "mint"]]},
             {"say": "Other databases give the same promise. MySQL waits for a set of transaction ids with `WAIT_FOR_EXECUTED_GTID_SET`.",
              "voice": "Other databases give the same promise. My S Q L waits for a set of transaction ids with wait for executed G T I D set.",
              "mark": ["r1"], "line": [2]},
             {"say": "MongoDB gives it in causally consistent sessions, only with majority read and write concern.",
              "voice": "Mongo D B gives it in causally consistent sessions, only with majority read and write concern.",
              "mark": ["r2"], "line": [3]},
             {"say": "Mia changed something. But what if the reader changed nothing?",
              "mark": ["mia"]},
         ]},
        # ================= part 3: monotonic reads
        {"part": 2, "title": "Leo watches pay-9 go back in time",
         "chips": ["`AnomaliesDemo monotonic`", "6 reloads went back 3 times", "A second capture"],
         "show": BASE + ["leo"], "set": LAG, "links": LEO,
         "code": {"title": "Output of AnomaliesDemo monotonic", "lines": cut("box3 run_monotonic",
             "round robin, no token:",
             "1100 ms r1 at position 2: pay-9 is captured",
             "1150 ms r2 at position 1: pay-9 is author...",
             "1200 ms r1 at position 2: pay-9 is captured",
             "1250 ms r2 at position 1: pay-9 is author...",
             "went back 3 times")},
         "beats": [
             {"say": "Leo is a support agent. Payment `pay-9` was authorized at 0 ms and captured at 1,000 ms.",
              "voice": "Leo is a support agent. Payment pay nine was authorized at zero milliseconds and captured at one thousand.",
              "mark": ["leo"], "notes": [["top", "line 1: authorized; 2: captured", "plain"]]},
             {"say": "Leo keeps the page open and reloads it every 50 ms. The branches answer in turn.",
              "voice": "Leo keeps the page open and reloads it every fifty milliseconds. The branches answer in turn.",
              "mark": ["leo"], "move": [[L_1, "req", 0], [L_1, "back", 700, "back"], [L_2, "req", 1100], [L_2, "back", 1800, "back"]]},
             {"say": "At 1,100 ms, r1 at line 2 says captured. At 1,150 ms, r2 at line 1 says authorized.",
              "voice": "At one thousand one hundred milliseconds, R one at line two says captured. Fifty milliseconds later, R two at line one says authorized.",
              "mark": ["r1", "r2"], "line": [1, 2],
              "notes": [["left", "r1: captured", "plain"], ["right", "r2: authorized", "danger"]]},
             {"say": "Make a guess: in six reloads, how often does the page go back? The demo says three times.",
              "mark": ["leo"], "line": [3, 4, 5], "notes": [["top", "went back 3 times", "danger"]]},
             {"say": "Leo can act on the old screen and capture the payment a second time. Leo changed nothing, so the bookmark of Mia does not help.",
              "mark": ["leo"], "notes": [["top", "read-your-writes: no help", "danger"]]},
         ]},
        {"part": 2, "title": "Sticky routing holds until its branch dies",
         "chips": ["A hash of the user id", "r2 40 ms behind: 0 times", "The sticky branch dies"],
         "show": BASE + ["leo"], "set": LAG, "links": dict(LEO, **{L_2: "dashed"}),
         "code": {"title": "MonotonicReadsTest.kt", "lines": cut("mono",
             "val before = client.read(ops, 1_100,",
             "r1.alive = false",
             "val after = client.read(ops, 1_150,",
             "assertThat(before.value)",
             "  .isEqualTo(\"captured\")",
             "assertThat(after.node).isEqualTo(\"r2\")",
             "assertThat(after.value)",
             "  .isEqualTo(\"authorized\")")},
         "beats": [
             {"say": "Put r2 only 40 ms behind, and the six reloads go back zero times. A small lag makes the surprise rare, not impossible.",
              "voice": "Put R two only forty milliseconds behind, and the six reloads go back zero times. A small lag makes the surprise rare, not impossible.",
              "mark": ["r2"], "notes": [["right", "40 ms behind: 0 times", "plain"]]},
             {"say": "The usual fix is sticky routing. A hash of the user id sends each read of Leo to the same branch.",
              "mark": ["r1"], "move": [[L_1, "req", 0], [L_1, "back", 700, "back"]], "notes": [["left", "Leo always reads r1", "plain"]]},
             {"say": "The line of one branch only moves forward. But some users read much more, so the load is uneven.",
              "mark": ["l1"], "notes": [["top", "cost: uneven load", "plain"]]},
             {"say": "Then branch r1 dies. The lab test sends Leo to r2, and `pay-9` is authorized again.",
              "voice": "Then branch R one dies. The lab test sends Leo to R two, and pay nine is authorized again.",
              "mark": ["r2"], "line": [1, 2, 5, 6, 7], "set": {"r1": {"bad": True}}, "links": dict(LEO, **{L_1: "dashed"}),
              "move": [[L_2, "req", 0], [L_2, "back", 700, "back"]], "notes": [["right", "r2: authorized again", "danger"]]},
             {"say": "Sticky routing breaks at the worst moment. Leo needs a bookmark too.",
              "mark": ["leo"], "set": {"r1": {"bad": True}}, "links": dict(LEO, **{L_1: "dashed"})},
         ]},
        {"part": 2, "title": "The bookmark keeps the highest line Leo saw",
         "chips": ["`monotonicReads(...)` in `Lag.kt`", "Sticky first, then any at the token", "Went back 0 times"],
         "show": BASE + ["leo", "mark"], "set": dict(LAG, mark={"text": "2"}), "links": dict(LEO, **{L_2: "dashed"}),
         "code": {"title": "Lag.kt", "lines": cut("lag",
             "val token = maxOf(session.lastSeen,",
             "  session.lastWritten)",
             "val sticky = stickyReplica(...",
             "val order = listOfNotNull(sticky) +",
             "  replicas.filter {",
             "    it.alive && it !== sticky }",
             "return order.firstOrNull {",
             "  it.position(now) >= token }...")},
         "beats": [
             {"say": "Leo's session now remembers the highest line of each read. Leo saw line 2, so the bookmark says 2.",
              "voice": "Leo's session now remembers the highest line of each read. Leo saw line two, so the bookmark says two.",
              "mark": ["mark"], "notes": [["top", "highest line seen: 2", "sand"]]},
             {"say": "In `monotonicReads`, the token is the larger of the last line seen and the last write.",
              "voice": "In monotonic reads, the token is the larger of the last line seen and the last write.",
              "mark": ["mark"], "line": [0, 1]},
             {"say": "The router tries the sticky branch first, then each branch at or past the token, then Anna.",
              "mark": ["r1"], "line": [2, 3, 4, 5, 6], "move": [[L_1, "req", 0], [L_1, "back", 700, "back"]]},
             {"say": "Branch r2 at line 1 never answers Leo. The six reloads went back zero times.",
              "voice": "Branch R two at line one never answers Leo. The six reloads went back zero times.",
              "mark": ["r2"], "set": {"mark": {"text": "2", "fresh": True}}, "notes": [["top", "went back 0 times", "mint"]]},
             {"say": "This promise is monotonic reads: after you saw a state, no later read shows an older one.",
              "mark": ["leo"], "notes": [["top", "monotonic reads", "sand"]]},
         ]},
        # ================= part 4: consistent prefix
        {"part": 3, "title": "One notebook shows its lines in order",
         "chips": ["Positions 40 and 41", "A prefix of one log", "Shards have a log each"],
         "show": ["book", "anna", "r1", "r2", "l1", "l2", "leo"], "set": LAG, "links": LEO,
         "beats": [
             {"say": "Inside one notebook, a branch at line 41 shows each line up to 41, in order, and nothing after it.",
              "voice": "Inside one notebook, a branch at line forty-one shows each line up to forty-one, in order, and nothing after it.",
              "mark": ["l1"], "notes": [["top", "a prefix of the notebook", "sand"]]},
             {"say": "The authorization of `pay-1` is line 40, and its capture is line 41. No branch shows the capture alone.",
              "voice": "The authorization of pay one is line forty, and its capture is line forty-one. No branch shows the capture alone.",
              "mark": ["book"], "notes": [["top", "line 40 before line 41", "mint"]]},
             {"say": "Now the shop grows. Large data splits into shards, and each shard has its own leader and its own notebook.",
              "mark": ["book2"], "add": ["book2"], "remove": ["l1"], "links": dict(LEO, **{B_1: "solid", A_1: "hide"}),
              "notes": [["top", "a shard: its own notebook", "sand"]]},
             {"say": "Nothing puts the lines of one notebook in order with the lines of the other notebook.",
              "mark": ["book2", "book"], "links": dict(LEO, **{B_1: "solid", A_1: "hide"})},
         ]},
        {"part": 3, "title": "A capture shows before its authorization",
         "chips": ["`AnomaliesDemo prefix`", "700 captures with no authorization", "Two logs copied apart"],
         "show": ["book", "anna", "r1", "r2", "l2", "leo", "book2"], "set": LAG, "links": dict(LEO, **{B_1: "solid", A_1: "hide"}),
         "code": {"title": "Output of AnomaliesDemo prefix", "lines": cut("box4 run_prefix",
             "a shard per event type (shard 0's",
             "follower 400 ms behind, shard 1's 20 ms):",
             "at 100 ms the dashboard shows pay-1",
             "captured, with no authorization",
             "captures without an authorization,",
             "summed over 201 refreshes: 700")},
         "beats": [
             {"say": "Your team splits the shards by kind of event. Authorizations go to Anna's notebook, and captures go to notebook 2.",
              "voice": "Your team splits the shards by kind of event. Authorizations go to Anna's notebook, and captures go to a second notebook.",
              "mark": ["book2"], "line": [0], "move": [[B_1, "msg", 0], [A_2, "msg", 300]],
              "notes": [["left", "notebook 2: captures", "plain"], ["right", "Anna: authorizations", "plain"]]},
             {"say": "Branch r1 copies the captures 20 ms behind. Branch r2 copies the authorizations 400 ms behind.",
              "voice": "Branch R one copies the captures twenty milliseconds behind. Branch R two copies the authorizations four hundred milliseconds behind.",
              "mark": ["r1", "r2"], "line": [1], "notes": [["left", "r1: 20 ms behind", "plain"], ["right", "r2: 400 ms behind", "plain"]]},
             {"say": "Leo's fraud dashboard reads both branches every 10 ms. Make a guess: what does it show at 100 ms?",
              "voice": "Leo's fraud dashboard reads both branches every ten milliseconds. Make a guess: what does it show at one hundred milliseconds?",
              "mark": ["leo"], "move": [[L_1, "req", 0], [L_2, "req", 0], [L_1, "back", 700, "back"], [L_2, "back", 700, "back"]]},
             {"say": "It shows `pay-1` captured, with no authorization. The effect comes before its cause.",
              "voice": "It shows pay one captured, with no authorization. The effect comes before its cause.",
              "mark": ["leo"], "line": [2, 3], "notes": [["top", "captured, not authorized", "danger"]]},
             {"say": "Over 201 refreshes, it counted 700: 20 captures, each one alone for 350 ms.",
              "voice": "Over two hundred one refreshes, it counted seven hundred: twenty captures, each one alone for three hundred fifty milliseconds.",
              "mark": ["book2"], "line": [4, 5], "notes": [["top", "700 captures with no cause", "danger"]]},
         ]},
        {"part": 3, "title": "Two notebooks cause it, and lag sets how often",
         "chips": ["`shardFor`: the payment id", "20 and 20 ms: 0; 60 and 20 ms: 20", "A total over many shards"],
         "show": ["book", "anna", "r1", "r2", "l2", "leo", "book2"], "set": LAG, "links": dict(LEO, **{B_1: "solid", A_1: "hide"}),
         "code": {"title": "Lag.kt", "lines": cut("lag",
             "fun shardFor(event: PaymentEvent,",
             "  shards: Int): Int = Math.floorMod(",
             "  event.paymentId.hashCode(), shards)")},
         "beats": [
             {"say": "Is the lag the cause? With both branches 20 ms behind, the count is zero.",
              "voice": "Is the lag the cause? With both branches twenty milliseconds behind, the count is zero.",
              "mark": ["r1", "r2"], "notes": [["top", "20 and 20 ms: 0", "plain"]]},
             {"say": "With 60 ms and 20 ms, it is 20.",
              "voice": "With sixty milliseconds and twenty, it is twenty.",
              "mark": ["r2"], "notes": [["top", "60 and 20 ms: 20", "plain"]]},
             {"say": "So the two notebooks cause the surprise, and the lag decides how often you see it.",
              "mark": ["book2", "book"], "notes": [["top", "two logs: the cause", "danger"]]},
             {"say": "The fix keeps each payment in one notebook. `shardFor` picks the shard from the payment id, and the count is zero.",
              "voice": "The fix keeps each payment in one notebook. Shard for picks the shard from the payment id, and the count is zero.",
              "mark": ["book"], "line": [0, 1, 2], "remove": ["book2"], "add": ["l1"], "links": dict(LEO, **{B_1: "hide", A_1: "solid"}),
              "notes": [["top", "one payment, one notebook", "mint"]]},
             {"say": "This promise is consistent prefix reads. Kafka keeps order only in one partition, so the payment id is the key of each message.",
              "mark": ["l1"], "links": dict(LEO, **{B_1: "hide", A_1: "solid"}), "notes": [["top", "Kafka: key = payment id", "plain"]]},
             {"say": "The limit: a daily total from payments on many shards can still mix shards at two positions. That needs causal consistency.",
              "mark": ["book"], "links": dict(LEO, **{B_1: "hide", A_1: "solid"}), "notes": [["top", "limit: totals over shards", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "14 of 18 tests fail, then 18 pass", "Three functions in Lag.kt"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box3 box4 run_stubTest run_solutionTest note",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.repl.l03.demo.AnomaliesDemoKt",
             "  -Pargs='lag' -q",
             "./gradlew :sim:test --tests 'sfz.repl.l03.*'",
             "18 tests completed, 14 failed",
             "labs/sim/src/main/kotlin/sfz/repl/l03/Lag.kt",
             "Write readYourWrites",
             "Write monotonicReads",
             "Write shardFor",
             "./gradlew :sim:test --tests 'sfz.repl.l03.*'",
             "...never moves backwards PASSED",
             "BUILD SUCCESSFUL in 5s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the demo with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the demo with Gradle, with no Docker.",
              "line": [0, 1, 2]},
             {"say": "A virtual clock runs it, so you can read each step in the output.",
              "line": [0, 1, 2]},
             {"say": "Change the argument to `monotonic` or `prefix` to see the other two surprises.",
              "voice": "Change the argument to monotonic or prefix to see the other two surprises.",
              "line": [1, 2]},
             {"say": "Then run the lab tests. On the test Mac, 14 of the 18 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, fourteen of the eighteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Open `Lag.kt`, and write three functions: `readYourWrites`, `monotonicReads` and `shardFor`.",
              "voice": "Open lag dot K T, and write three functions: read your writes, monotonic reads and shard for.",
              "line": [5, 6, 7, 8]},
             {"say": "Run the tests again. With the reference answer, all 18 tests passed in 5 seconds.",
              "voice": "Run the tests again. With the reference answer, all eighteen tests passed in five seconds.",
              "line": [9, 10, 11]},
         ]},
        {"part": 3, "title": "Back at the coffee shop, the refund is there",
         "chips": ["A position on each read", "Compare lines, not clocks", "A router with no token"],
         "show": BASE + ["mia", "mark"], "set": dict(LAG, book={"rows": 10, "fresh": True}, l1={"rows": 10}, mark={"text": "2"}),
         "links": MIA,
         "code": {"title": "psql, on a standby", "lines": cut("box2 text",
             "pg_last_wal_replay_lsn() >= token",
             "SELECT application_name, replay_lsn,",
             "  replay_lag FROM pg_stat_replication;")},
         "beats": [
             {"say": "Back at the coffee shop. Mia refunds a payment, and her bookmark says line 2.",
              "voice": "Back at the coffee shop. Mia refunds a payment, and her bookmark says line two.",
              "mark": ["mark"], "notes": [["top", "bookmark: line 2", "sand"]]},
             {"say": "Her page reloads, and the router sees r1 at line 2 or later. Mia reads there, and the refund is there.",
              "voice": "Her page reloads, and the router sees R one at line two or later. Mia reads there, and the refund is there.",
              "mark": ["mia"], "set": {"mark": {"text": "2", "fresh": True}}, "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]],
              "line": [0], "notes": [["left", "r1: the refund is there", "mint"]]},
             {"say": "Three surprises, one fix. The reader carries a position, and it refuses a copy below it.",
              "mark": ["mark"], "notes": [["top", "carry a position", "mint"]]},
             {"say": "In your code, look for the router that picks the replica. Round robin, or a fresh-enough time, loses changes.",
              "mark": ["r1", "r2"], "notes": [["top", "find your replica router", "sand"]]},
             {"say": "Put the position of the last write in the session. Then put `replay_lag` on a graph next to your error rate.",
              "voice": "Put the position of the last write in the session. Then put replay lag on a graph next to your error rate.",
              "mark": ["anna"], "line": [1, 2], "notes": [["top", "graph replay_lag", "plain"]]},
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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "something", "routing"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note too long: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/repl-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
