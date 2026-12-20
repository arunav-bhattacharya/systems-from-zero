#!/usr/bin/env python3
"""The story video of repl-04, "PostgreSQL replication, backups and failover": writes content/story/repl-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl04_stage.py): the same coffee shop, the
same people (Leo, Nina, Ivy) and the same objects (the head board, Nina's board, the notebook by the door, the slot
note, the power lamp, the camera, the spare board), and it plays alone.

The plan:
- The place: your coffee shop keeps its balances and fee rules on a whiteboard, and each change in the notebook by the door. A second branch keeps its own board, and each notebook line is read to it over the phone.
- The people: Leo at the head shop (the primary), Nina at the branch board (the standby), and Ivy, who runs a long report on Nina's board.
- The stake: Leo wants a second board, so that a dead head shop or a bad mistake loses nothing. One morning a cleanup script deletes the 8 fee rules with no WHERE.
- Steps 1 to 3 (part 1): the board, the notebook and the branch; pg_basebackup -R and the three processes (a sequence diagram: walsender, walreceiver, startup); replay paused: 196,456 bytes behind, a count of 7, then 1,007; the standby refuses each write.
- Steps 4 to 6 (part 2): four points where COMMIT can answer, 0.20 to 0.23 ms against 0.32 to 0.39 ms; the first fix that fails, a synchronous standby that is down: the INSERT waits 24 s past a statement timeout of 5 s (a sequence diagram of the wait and the cancel); the row is committed; ANY 1 and SET LOCAL (0.8 ms).
- Steps 7 and 8 (part 3): no slot, a checkpoint removes old lines; the slot note keeps 92 MB, pg_wal 64 MB to 144 MB; the limit: idle_replication_slot_timeout 10 s marks the slot lost after 12 s, and Nina must start again.
- Steps 9 and 10 (part 4): Ivy's report counts 2,006 and is cancelled after 7.19 to 7.54 s, confl_snapshot 1; each fix moves the cost (feedback bloats the primary, a long delay lets the standby lag); a report standby of its own.
- Steps 11 to 13 (part 5): refund 8 is lost, pg_promote, timeline 2, id 40; the old primary comes back and also gives id 40: split brain; the fence (a Patroni lease of 30 s, the power), pg_rewind, the pgJDBC host list.
- Steps 14 to 16 (part 6): the DELETE reaches both boards in milliseconds, so a standby is no backup; a photo (base backup, 40,754 kB) plus the archived notebook pages; recovery stops before transaction 852, COPY 8; Pitr.recover of the lab; a backup that nobody restored is a hope.
- Steps 17 and 18: how to do it on your computer (the lab, 27 tests); the return.
- The first fix that fails: a synchronous standby as the safety copy. When Nina is down, COMMIT waits 24 seconds, and Nina still copies each mistake within milliseconds.
- The turn: a slot with a limit keeps the lines for Nina; a fence stops a second head shop; a photo of the board plus the archived notebook pages gives the board back as it was one moment before the DELETE.
- The real thing: the psql boxes and their measured output (pg_stat_replication, the SyncRep warning, pg_replication_slots, the recovery conflict, pg_promote, the restore log), Standby.replay, Failover.failover and Pitr.recover of the lab, in code panels, and two sequence diagrams.
- The cost or the limit: each synchronous level adds a round trip to each commit, and a down standby stops commits; a slot can fill the disk, and its limit costs the standby; replay cancels reports or bloats the primary; a fence is the hard part of a failover; a restore takes time, so time it.
- The return: the board has its 8 fee rules again. In your code, look for the synchronous_commit of your payment transactions, the alert on the WAL of each slot, and the date of your last restore test.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl04_stage import STAGE         # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = ROOT / "brief/gen/runs/repl-04"   # the measured output of the test Mac (copied from the run of the lesson writer)
LESSON = json.loads((ROOT / "content/lessons/repl-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "streaming": (LAB / "solution/kotlin/sfz/repl/l04/Streaming.kt").read_text(),
    "failover": (LAB / "solution/kotlin/sfz/repl/l04/Failover.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "box5": _try_text(4), "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):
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


L_H, L_S = "lh", "ls"
BASE = ["book", "leo", "hb", "sb", "nina", "lamp"]
R7 = ["fees 8", "refs 7", "", ""]
R1007 = ["fees 8", "r 1,007", "", ""]
R2006 = ["fees 8", "r 2,006", "", ""]
START = {"hb": {"rows": R7}, "sb": {"rows": R7}, "lamp": {"on": True}, "book": {"rows": 6, "fresh": False}}
S1007 = dict(START, hb={"rows": R1007}, sb={"rows": R1007})
DOWN = {L_S: "dashed"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the archive of full notebook pages (archive_mode = on). An archived WAL file is still the notebook, so it
# is a second Ledger, in the place of the slot note (the slot note is not in the backup steps).
things["arch"] = {"kind": "Ledger", "at": [-12, 2], "phone": None, "name": "Archive (old pages)",
                  "opts": {"rows": 6, "fresh": False}}

SEQ_STREAM = seq(["walsender", "walreceiver", "startup", "a query"], [
    {"from": "walsender", "to": "walreceiver", "label": "a new WAL record"},
    {"from": "walreceiver", "to": "walreceiver", "label": "write"},
    {"from": "walreceiver", "to": "walreceiver", "label": "flush"},
    {"from": "walreceiver", "to": "startup", "label": "flushed WAL", "kind": "async"},
    {"from": "startup", "to": "startup", "label": "replay"},
    {"from": "a query", "to": "startup", "label": "SELECT"},
    {"from": "startup", "to": "a query", "label": "only replayed rows", "kind": "reply"},
], label="Streaming: the walsender sends, the walreceiver writes and flushes, the startup process replays")

SEQ_WAIT = seq(["App", "Primary", "Standby", "Second session"], [
    {"from": "App", "to": "Primary", "label": "INSERT, statement_timeout 5s"},
    {"from": "Primary", "to": "Primary", "label": "commit on its disk"},
    {"from": "Primary", "to": "Standby", "label": "WAL: no answer", "kind": "async"},
    {"from": "Primary", "to": "Primary", "label": "wait: SyncRep, 24 s"},
    {"from": "Second session", "to": "Primary", "label": "pg_cancel_backend"},
    {"from": "Primary", "to": "App", "label": "WARNING ... INSERT 0 1", "kind": "reply"},
], label="A synchronous commit with the standby down: the wait ends only at a cancel, and the row stays committed")

STORY = {
    "slug": "repl-04", "lesson": "repl-04", "section": 0,
    "title": "A second board copies each line, and each mistake",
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
        # ================= part 1: a standby replays the primary's WAL
        {"part": 0, "title": "A second board follows the notebook by the door",
         "chips": ["One primary, one standby", "Each line read over the phone", "Is a copy a backup?"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Your coffee shop keeps its balances and its fee rules on a whiteboard. Leo writes each change in the notebook by the door first.",
              "mark": ["hb"], "move": [[L_H, "write", 0]], "notes": [["top", "the notebook comes first", "sand"]]},
             {"say": "A second branch keeps its own board. Nina hears each notebook line over the phone and writes it on her board.",
              "mark": ["sb"], "move": [[L_S, "msg", 0], [L_S, "msg", 700]], "notes": [["right", "Nina: the branch board", "sand"]]},
             {"say": "In the code, the head board is the primary, and Nina's board is a standby. The notebook is the write-ahead log, the WAL.",
              "voice": "In the code, the head board is the primary, and Nina's board is a standby. The notebook is the write-ahead log, the W A L.",
              "mark": ["book"], "notes": [["top", "notebook: the WAL", "sand"]]},
             {"say": "Leo wants the second board for a bad day: a dead head shop, or a bad mistake.",
              "mark": ["leo"]},
             {"say": "Make a guess: does a copy that follows each line also save you from a mistake?",
              "mark": ["sb"]},
         ]},
        {"part": 0, "title": "Three processes carry each line to Nina's board",
         "chips": ["`pg_basebackup -R`", "Sent, written, flushed, replayed", "A query sees only replay"],
         "flat": {"svg": SEQ_STREAM},
         "beats": [
             {"say": "A standby is a copy of the data folder that never ends its crash recovery. It replays the WAL onto the same pages.",
              "voice": "A standby is a copy of the data folder that never ends its crash recovery. It replays the W A L onto the same pages.",
              "n": 0},
             {"say": "One command builds it: `pg_basebackup -R`. It copies the live primary and writes the connection to it.",
              "voice": "One command builds it: P G base backup with the R option. It copies the live primary and writes the connection to it.",
              "n": 0},
             {"say": "Then the walsender on the primary sends each new record. The walreceiver on the standby writes it and flushes it to disk.",
              "voice": "Then the wall sender on the primary sends each new record. The wall receiver on the standby writes it and flushes it to disk.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "The startup process replays the flushed WAL. A query on the standby sees only the replayed rows.",
              "voice": "The startup process replays the flushed W A L. A query on the standby sees only the replayed rows.",
              "n": 7, "hi": ["m3", "m4", "m6"]},
             {"say": "On the primary, the view `pg_stat_replication` shows each step as a log position, an LSN.",
              "voice": "On the primary, the view P G stat replication shows each step as a log position, an L S N.",
              "n": 7, "hi": ["p:walreceiver", "p:startup"]},
         ]},
        {"part": 0, "title": "Paused replay: the lines wait, the board stays",
         "chips": ["`pg_wal_replay_pause()`", "196,456 bytes behind, a count of 7", "The standby refuses writes"],
         "show": BASE, "set": START,
         "code": {"title": "psql, primary and standby", "lines": cut("box1 run_r04-box1",
             "SELECT pg_wal_replay_pause();",
             " flush_lsn | replay_lsn",
             " 0/40BFB10 | 0/408FBA8",
             " replay_behind_bytes",
             "              196456",
             "SELECT count(*) FROM refunds;",
             "     7",
             "  1007")},
         "beats": [
             {"say": "Now Nina pauses replay, and Leo adds 1,000 refunds.",
              "voice": "Now Nina pauses replay, and Leo adds one thousand refunds.",
              "mark": ["hb"], "line": [0], "set": {"hb": {"rows": ["fees 8", "!r 1,007", "", ""]}},
              "move": [[L_H, "write", 0], [L_S, "msg", 400], [L_S, "msg", 800]]},
             {"say": "What count do you expect on her board? The lines reached her disk, so the flush position moves.",
              "mark": ["sb"], "line": [1, 2]},
             {"say": "But replay stays 196,456 bytes behind, and a count on the standby says 7.",
              "voice": "But replay stays one hundred ninety-six thousand four hundred fifty-six bytes behind, and a count on the standby says seven.",
              "mark": ["sb"], "line": [3, 4, 5, 6], "notes": [["right", "count on the standby: 7", "danger"]]},
             {"say": "After the resume, the count one second later says 1,007. The WAL was already on her disk.",
              "voice": "After the resume, the count one second later says one thousand seven. The W A L was already on her disk.",
              "mark": ["sb"], "line": [7], "set": {"sb": {"rows": ["fees 8", "!r 1,007", "", ""]}},
              "notes": [["right", "after the resume: 1,007", "mint"]]},
             {"say": "An INSERT on the standby fails: it cannot execute INSERT in a read-only transaction. So when does Leo tell a customer done?",
              "voice": "An insert on the standby fails: it cannot execute insert in a read-only transaction. So when does Leo tell a customer done?",
              "mark": ["nina"], "notes": [["right", "read-only: no writes", "plain"]]},
         ]},
        # ================= part 2: what COMMIT waits for
        {"part": 1, "title": "COMMIT can answer at four points",
         "chips": ["`synchronous_commit`", "0.20-0.23 ms against 0.32-0.39 ms", "One round trip per commit"],
         "show": BASE, "set": S1007,
         "code": {"title": "pgbench, 500 commits, test Mac", "lines": cut("run_r04-commit",
             "local run 1: latency average = 0.221 ms",
             "local run 2: latency average = 0.203 ms",
             "local run 3: latency average = 0.225 ms",
             "on run 1: latency average = 0.394 ms",
             "on run 2: latency average = 0.370 ms",
             "on run 3: latency average = 0.323 ms")},
         "beats": [
             {"say": "Leo can answer when the line is in his own notebook. That level of `synchronous_commit` is `local`.",
              "voice": "Leo can answer when the line is in his own notebook. That level of synchronous commit is local.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "local: Leo's notebook", "plain"]]},
             {"say": "Or he waits for Nina. `remote_write` waits for her write, `on` for her flush, and `remote_apply` for her replay.",
              "voice": "Or he waits for Nina. Remote write waits for her write, on for her flush, and remote apply for her replay.",
              "mark": ["nina"], "move": [[L_S, "msg", 0]], "notes": [["right", "write, flush, replay", "plain"]]},
             {"say": "Each wait costs one round trip to Nina on each commit. On the test Mac, `local` took 0.20 to 0.23 ms.",
              "voice": "Each wait costs one round trip to Nina on each commit. On the test Mac, local took zero point two to zero point two three milliseconds.",
              "mark": ["leo"], "line": [0, 1, 2]},
             {"say": "With `on`, each commit took 0.32 to 0.39 ms. Both servers ran on one Mac, so this is the smallest round trip.",
              "voice": "With on, each commit took zero point three two to zero point three nine milliseconds. Both servers ran on one Mac, so this is the smallest round trip.",
              "mark": ["sb"], "line": [3, 4, 5], "notes": [["top", "on: one round trip more", "plain"]]},
             {"say": "A standby in another region adds the network time to each commit.",
              "mark": ["sb"]},
         ]},
        {"part": 1, "title": "A down standby holds the commit 24 seconds",
         "chips": ["`synchronous_standby_names = 'standby1'`", "The INSERT waits 24 s", "The timeout does not end it"],
         "show": BASE, "set": S1007, "links": DOWN,
         "code": {"title": "psql on the primary", "lines": cut("box2 run_r04-box2",
             "SET statement_timeout = '5s';",
             "INSERT INTO refunds (payment_id, ...",
             "WARNING:  canceling wait for synchronous",
             "  replication due to user request",
             "DETAIL:  The transaction has already",
             "  committed locally, but might not ...",
             "INSERT 0 1",
             "Time: 24022.628 ms (00:24.023)")},
         "beats": [
             {"say": "So Leo tries a first fix. He names Nina in `synchronous_standby_names`, and each commit waits for her flush.",
              "voice": "So Leo tries a first fix. He names Nina in synchronous standby names, and each commit waits for her flush.",
              "mark": ["nina"], "notes": [["top", "first fix: a synchronous standby", "plain"]]},
             {"say": "Then Nina's line goes dead. An INSERT waits, with a statement timeout of 5 seconds.",
              "voice": "Then Nina's line goes dead. An insert waits, with a statement timeout of five seconds.",
              "mark": ["leo"], "dim": ["nina", "sb"], "line": [0, 1], "notes": [["right", "Nina is down", "danger"]]},
             {"say": "How long does it wait? On the test Mac, it waited 24 seconds, until a cancel from a second session.",
              "voice": "How long does it wait? On the test Mac, it waited twenty-four seconds, until a cancel from a second session.",
              "mark": ["leo"], "dim": ["nina", "sb"], "line": [7], "notes": [["top", "24 s, past the timeout", "danger"]]},
             {"say": "The timeout did not end the wait. The PostgreSQL docs say that such a commit can never complete.",
              "voice": "The timeout did not end the wait. The Postgres docs say that such a commit can never complete.",
              "mark": ["leo"], "dim": ["nina", "sb"]},
             {"say": "The cancel gives a warning: the transaction already committed locally. A count then finds the row on Leo's board.",
              "mark": ["hb"], "dim": ["nina", "sb"], "line": [2, 3, 4, 5, 6], "set": {"hb": {"rows": ["fees 8", "!r 1,008", "", ""]}},
              "notes": [["left", "committed, not replicated", "danger"]]},
         ]},
        {"part": 1, "title": "The wait delays the answer, never the commit",
         "chips": ["`ANY 1 (s1, s2)`", "`SET LOCAL synchronous_commit = local`", "One down standby stops commits"],
         "flat": {"svg": SEQ_WAIT},
         "beats": [
             {"say": "Here is the order. The app sends the INSERT, and the primary commits it on its own disk.",
              "voice": "Here is the order. The app sends the insert, and the primary commits it on its own disk.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The WAL goes to the standby, and no answer comes. The primary waits, and the wait event is SyncRep.",
              "voice": "The W A L goes to the standby, and no answer comes. The primary waits, and the wait event is sync rep.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Only a cancel ends the wait, and the app gets the warning and the row. Synchronous replication delays the answer.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "It never takes back a commit. So run two standbys with `ANY 1 (s1, s2)`, and one can be down.",
              "voice": "It never takes back a commit. So run two standbys with any one of S one and S two, and one can be down.",
              "n": 6, "hi": ["p:Standby"]},
             {"say": "And choose for each transaction. With `SET LOCAL synchronous_commit = local`, one commit returned in 0.8 ms with the standby still down.",
              "voice": "And choose for each transaction. With set local synchronous commit equals local, one commit returned in zero point eight milliseconds with the standby still down.",
              "n": 6, "hi": ["m1"]},
         ]},
        # ================= part 3: a slot keeps WAL for a standby
        {"part": 2, "title": "The slot note keeps 92 MB for Nina",
         "chips": ["A physical slot, `standby1`", "0 bytes before, 92 MB after", "The disk can fill up"],
         "show": BASE + ["slot"], "set": S1007, "links": DOWN,
         "code": {"title": "psql on the primary, standby stopped", "lines": cut("box3 run_r04-box2",
             " slot_name | active | wal_status | retained",
             " standby1  | f      | reserved   | 0 bytes",
             " files | pg_wal",
             "     5 | 64 MB",
             "CREATE TABLE wal_filler AS SELECT ...",
             "CHECKPOINT;",
             " standby1  | f      | reserved   | 92 MB",
             "    10 | 144 MB")},
         "beats": [
             {"say": "While Nina is away, Leo runs a checkpoint. A checkpoint removes old notebook pages that crash recovery no longer needs.",
              "mark": ["book"], "dim": ["nina", "sb"]},
             {"say": "It does not ask Nina. With no note, she comes back to a gap, and her board must be built again.",
              "mark": ["sb"], "dim": ["nina"], "notes": [["right", "a gap: build again", "danger"]]},
             {"say": "So a note by the notebook says: keep each line from here for Nina. In the code, that note is a replication slot.",
              "mark": ["slot"], "line": [0, 1], "notes": [["top", "slot: keep lines for Nina", "sand"]]},
             {"say": "With Nina stopped, Leo writes a table of 1,000,000 rows and runs `CHECKPOINT`. Make a guess: what does the slot hold now?",
              "voice": "With Nina stopped, Leo writes a table of one million rows and runs a checkpoint. Make a guess: what does the slot hold now?",
              "mark": ["leo"], "dim": ["nina", "sb"], "line": [4, 5], "set": {"book": {"rows": 11, "fresh": True}},
              "move": [[L_H, "write", 0], [L_H, "write", 500]]},
             {"say": "The slot held 0 bytes before and 92 MB after. The folder `pg_wal` grew from 64 MB to 144 MB.",
              "voice": "The slot held zero bytes before and ninety-two megabytes after. The folder P G W A L grew from sixty-four to one hundred forty-four megabytes.",
              "mark": ["slot"], "dim": ["nina", "sb"], "line": [3, 6, 7], "notes": [["top", "slot: 92 MB of lines", "plain"]]},
         ]},
        {"part": 2, "title": "A slot with a limit saves Leo, costs Nina",
         "chips": ["`idle_replication_slot_timeout`", "After 12 s: `lost`, `idle_timeout`", "Nina must start again"],
         "show": BASE + ["slot"], "set": dict(S1007, book={"rows": 11, "fresh": False}), "links": DOWN,
         "code": {"title": "psql on the primary, then the standby log", "lines": cut("box3 run_r04-idle",
             "ALTER SYSTEM SET",
             "  idle_replication_slot_timeout = '10s';",
             "CHECKPOINT;",
             " slot_name | active | wal_status",
             " standby1  | f      | lost",
             "FATAL:  could not start WAL streaming:",
             "  ERROR:  can no longer access",
             "  replication slot \"standby1\"")},
         "beats": [
             {"say": "If Nina never comes back, the note keeps lines until the disk is full. Then the primary stops, and each payment stops.",
              "mark": ["book"], "dim": ["nina", "sb"], "notes": [["top", "a full disk stops payments", "danger"]]},
             {"say": "Two settings set a limit, and both were off. `max_slot_wal_keep_size` was -1, and `idle_replication_slot_timeout` was 0.",
              "voice": "Two settings set a limit, and both were off. Max slot W A L keep size was minus one, and idle replication slot timeout was zero.",
              "mark": ["slot"], "dim": ["nina", "sb"]},
             {"say": "Set the idle timeout to 10 seconds, and stop Nina. After 12 seconds, the next checkpoint marks the slot lost.",
              "voice": "Set the idle timeout to ten seconds, and stop Nina. After twelve seconds, the next checkpoint marks the slot lost.",
              "mark": ["slot"], "dim": ["nina", "sb"], "line": [0, 1, 2, 3, 4], "set": {"book": {"rows": 6}},
              "notes": [["top", "lost: idle_timeout", "danger"]]},
             {"say": "When Nina starts, she cannot use the slot, and she must be built again with `pg_basebackup`.",
              "voice": "When Nina starts, she cannot use the slot, and she must be built again with P G base backup.",
              "mark": ["sb"], "line": [5, 6, 7], "links": {L_S: "solid"}, "notes": [["right", "no slot: build again", "danger"]]},
             {"say": "The limit saves the primary, and it costs the standby. So drop each unused slot, and alert on the WAL that each slot holds.",
              "voice": "The limit saves the primary, and it costs the standby. So drop each unused slot, and alert on the W A L that each slot holds.",
              "mark": ["slot"], "notes": [["top", "alert: WAL of each slot", "mint"]]},
         ]},
        # ================= part 4: replay cancels reports on a standby
        {"part": 3, "title": "Replay cancels Ivy's report after five seconds",
         "chips": ["`max_standby_streaming_delay` = 5 s", "Cancelled after 7.19 to 7.54 s", "A conflict with recovery"],
         "show": BASE + ["ivy"], "set": dict(START, hb={"rows": R2006}, sb={"rows": R2006}),
         "code": {"title": "psql on the standby", "lines": cut("box4 run_r04-box3-exact",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "  2006",
             "SELECT pg_sleep(15);",
             "ERROR:  canceling statement due to",
             "  conflict with recovery",
             "Time: 7491.671 ms (00:07.492)",
             " datname | confl_snapshot | confl_lock",
             " course  |              1 |          0")},
         "beats": [
             {"say": "Nina's board also answers read-only queries. Ivy runs a long report there: she counts 2,006 refunds and keeps her view for 15 seconds.",
              "voice": "Nina's board also answers read-only queries. Ivy runs a long report there: she counts two thousand six refunds and keeps her view for fifteen seconds.",
              "mark": ["ivy"], "line": [0, 1, 2], "notes": [["right", "Ivy: count 2006", "plain"]]},
             {"say": "Leo deletes 2,000 refunds and runs `VACUUM`, a cleanup of old row versions. That cleanup line reaches Nina.",
              "voice": "Leo deletes two thousand refunds and runs vacuum, a cleanup of old row versions. That cleanup line reaches Nina.",
              "mark": ["leo"], "set": {"hb": {"rows": ["fees 8", "!refs 6", "", ""]}},
              "move": [[L_H, "write", 0], [L_S, "msg", 600]], "notes": [["top", "DELETE, then VACUUM", "plain"]]},
             {"say": "Leo does not know about Ivy's view, but replay must remove rows that Ivy still reads. Who wins?",
              "mark": ["sb"]},
             {"say": "Replay comes first. It waits 5 seconds, the value of `max_standby_streaming_delay`, then cancels Ivy's report.",
              "voice": "Replay comes first. It waits five seconds, the value of max standby streaming delay, then cancels Ivy's report.",
              "mark": ["ivy"], "line": [3, 4], "set": {"sb": {"rows": ["fees 8", "!refs 6", "", ""]}},
              "notes": [["right", "conflict with recovery", "danger"]]},
             {"say": "In four runs, her report ended after 7.19 to 7.54 seconds. The count of snapshot conflicts is 1.",
              "voice": "In four runs, her report ended after seven point one nine to seven point five four seconds. The count of snapshot conflicts is one.",
              "mark": ["ivy"], "line": [5, 6, 7]},
         ]},
        {"part": 3, "title": "Each fix moves the cost to another board",
         "chips": ["`hot_standby_feedback = on`", "A long delay: Nina lags", "Feedback: Leo's table bloats"],
         "show": BASE + ["ivy"], "set": dict(START, hb={"rows": ["fees 8", "refs 6", "", ""]}, sb={"rows": ["fees 8", "refs 6", "", ""]}),
         "beats": [
             {"say": "One fix is `hot_standby_feedback`. Nina tells Leo the oldest view that Ivy uses, and his cleanup keeps those rows.",
              "voice": "One fix is hot standby feedback. Nina tells Leo the oldest view that Ivy uses, and his cleanup keeps those rows.",
              "mark": ["hb"], "move": [[L_S, "msg", 0, "back"]], "notes": [["left", "feedback: dead rows stay", "plain"]]},
             {"say": "The docs warn of table bloat on the primary: dead rows stay as long as the report runs.",
              "mark": ["hb"], "notes": [["left", "bloat on the primary", "danger"]]},
             {"say": "The other fix is a long delay. The reports finish, but Nina falls behind Leo.",
              "mark": ["sb"], "notes": [["right", "a long delay: lag", "danger"]]},
             {"say": "Then a failover must first replay that backlog, and each `remote_apply` commit waits for it.",
              "voice": "Then a failover must first replay that backlog, and each remote apply commit waits for it.",
              "mark": ["nina"]},
             {"say": "So give long reports a standby of their own, where lag hurts nobody. Keep Nina close behind Leo, because one day the head shop dies.",
              "mark": ["nina"], "notes": [["right", "Nina: for failover only", "mint"]]},
         ]},
        # ================= part 5: failover, promote, then fence
        {"part": 4, "title": "Leo's shop dies, and refund 8 is gone",
         "chips": ["`pg_promote()`", "Timeline 2, the next id is 40", "Refund 8 is on no copy"],
         "show": BASE, "set": START,
         "code": {"title": "Failover.kt", "lines": cut("failover",
             "val chosen = standbys",
             "  .filter { it.running && ...",
             "  .maxByOrNull { it.flushLsn }",
             "chosen.replay()",
             "val lost = acknowledged.filter {",
             "  it.end > chosen.flushLsn }",
             "return FailoverResult(chosen, lost)")},
         "beats": [
             {"say": "In the worst case, refund 7 reaches Nina. Then her line drops, Leo commits refund 8, and his shop dies.",
              "voice": "In the worst case, refund seven reaches Nina. Then her line drops, Leo commits refund eight, and his shop dies.",
              "mark": ["hb"], "move": [[L_S, "msg", 0]], "links": DOWN, "dim": ["leo"],
              "set": {"hb": {"rows": ["fees 8", "!refs 8", "", ""]}, "lamp": {"on": False}},
              "notes": [["left", "refund 8: committed", "danger"]]},
             {"say": "You promote Nina's board with `pg_promote()`. It returns true, and the log selects a new timeline, ID 2.",
              "voice": "You promote Nina's board with P G promote. It returns true, and the log selects a new timeline, I D two.",
              "mark": ["sb"], "dim": ["leo", "hb"], "links": DOWN, "notes": [["right", "promoted: timeline 2", "mint"]]},
             {"say": "In the code, promotion picks the standby with the highest flush position. It replays what that standby flushed.",
              "mark": ["sb"], "dim": ["leo", "hb"], "links": DOWN, "line": [0, 1, 2, 3]},
             {"say": "Each acknowledged commit after that position is lost. Refund 8 is on no copy, but the customer heard committed.",
              "voice": "Each acknowledged commit after that position is lost. Refund eight is on no copy, but the customer heard committed.",
              "mark": ["sb"], "dim": ["leo", "hb"], "links": DOWN, "line": [4, 5, 6]},
             {"say": "The next refund on Nina's board gets id 40, not 9. A sequence can skip values after a crash, so ids have gaps.",
              "voice": "The next refund on Nina's board gets I D forty, not nine. A sequence can skip values after a crash, so ids have gaps.",
              "mark": ["sb"], "dim": ["leo", "hb"], "links": DOWN, "set": {"sb": {"rows": ["fees 8", "!ref 40", "", ""]}},
              "notes": [["right", "next id: 40", "plain"]]},
         ]},
        {"part": 4, "title": "The old head shop returns and also gives 40",
         "chips": ["`pg_is_in_recovery()` says `f`", "Two refunds with id 40", "Split brain"],
         "show": BASE, "set": dict(START, sb={"rows": ["fees 8", "ref 40", "", ""]}, hb={"rows": ["fees 8", "refs 8", "", ""]}),
         "links": DOWN,
         "code": {"title": "Old primary, then promoted standby", "lines": cut("box5 run_r04-box4",
             " refund_id | amount_minor",
             "         7 |         1111",
             "         8 |         3333",
             "        40 |         5555",
             " refund_id | amount_minor",
             "         7 |         1111",
             "        40 |         4444")},
         "beats": [
             {"say": "Then the power comes back at the head shop. Leo's server starts, and it is not in recovery.",
              "mark": ["lamp"], "set": {"lamp": {"on": True}}, "notes": [["left", "pg_is_in_recovery: f", "danger"]]},
             {"say": "A program still reaches Leo and adds a refund. It also gets id 40.",
              "voice": "A program still reaches Leo and adds a refund. It also gets I D forty.",
              "mark": ["hb"], "set": {"hb": {"rows": ["fees 8", "!ref 40", "", ""], "torn": True}, "lamp": {"on": True}},
              "line": [0, 1, 2, 3], "move": [[L_H, "write", 0]]},
             {"say": "Now two primaries give out the same ids for different refunds. That is split brain.",
              "mark": ["hb", "sb"], "set": {"hb": {"rows": ["fees 8", "!ref 40", "", ""], "torn": True}, "lamp": {"on": True}},
              "line": [3, 6], "notes": [["top", "split brain: two primaries", "danger"]]},
             {"say": "Leo's board has refund 8, and Nina's does not. The data of the two copies goes apart.",
              "voice": "Leo's board has refund eight, and Nina's does not. The data of the two copies goes apart.",
              "mark": ["hb"], "set": {"hb": {"rows": ["fees 8", "!ref 40", "", ""], "torn": True}, "lamp": {"on": True}},
              "line": [2, 5]},
             {"say": "So the promotion is the easy half. How do you keep the old head shop quiet?",
              "mark": ["leo"], "set": {"hb": {"rows": ["fees 8", "!ref 40", "", ""], "torn": True}, "lamp": {"on": True}}},
         ]},
        {"part": 4, "title": "Fence the old primary before it takes a write",
         "chips": ["A lease: `ttl` 30 s, `loop_wait` 10 s", "`pg_rewind`, `targetServerType`", "The fence is the hard part"],
         "callout": ["warn", "Rule", "Fence the old primary before it takes a write."],
         "show": BASE, "set": dict(START, sb={"rows": ["fees 8", "ref 40", "", ""]}, hb={"rows": ["fees 8", "ref 40", "", ""]}),
         "links": DOWN,
         "code": {"title": "pgJDBC: a list of hosts", "lines": cut("text",
             "jdbc:postgresql://db-a:5432,db-b:5432/",
             "  payments?targetServerType=primary")},
         "beats": [
             {"say": "A fence makes sure that the old primary cannot write. One fence is a lease: Patroni keeps a leader key in a store such as etcd.",
              "voice": "A fence makes sure that the old primary cannot write. One fence is a lease: Patroni keeps a leader key in a store such as E T C D.",
              "mark": ["leo"], "notes": [["top", "a lease: the leader key", "sand"]]},
             {"say": "The key lives 30 seconds, and the loop runs each 10 seconds. A server that cannot renew the key accepts no more writes.",
              "voice": "The key lives thirty seconds, and the loop runs each ten seconds. A server that cannot renew the key accepts no more writes.",
              "mark": ["leo"], "notes": [["top", "ttl 30s, loop_wait 10s", "plain"]]},
             {"say": "Another fence is at the network or the machine: take its address away, or cut its power.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "dim": ["leo", "hb"], "notes": [["left", "fenced: power off", "mint"]]},
             {"say": "Later, `pg_rewind` removes the last commits of the old primary, and it comes back as a standby. It needs data checksums, and on the test Mac they were on.",
              "voice": "Later, P G rewind removes the last commits of the old primary, and it comes back as a standby. It needs data checksums, and on the test Mac they were on.",
              "mark": ["hb"], "set": {"lamp": {"on": False}}, "dim": ["leo"], "notes": [["left", "pg_rewind: back as a standby", "plain"]]},
             {"say": "Programs find the new primary with a list of hosts. With `targetServerType=primary`, pgJDBC connects only to a server that accepts writes.",
              "voice": "Programs find the new primary with a list of hosts. With target server type primary, P G J D B C connects only to a server that accepts writes.",
              "mark": ["sb"], "set": {"lamp": {"on": False}}, "dim": ["leo"], "line": [0, 1]},
         ]},
        # ================= part 6: backups, base backup plus archived WAL
        {"part": 5, "title": "One DELETE wipes both boards in milliseconds",
         "chips": ["`DELETE` with no `WHERE`", "`DELETE 8`, on each copy", "A standby is no backup"],
         "show": BASE, "set": START,
         "code": {"title": "psql on the primary", "lines": cut("box6 run_r04-box5",
             "SELECT count(*) FROM merchant_fee_schedules;",
             "     8",
             "SELECT now() AS before_the_mistake;",
             " 2026-12-20 15:09:58.872116+00",
             "DELETE FROM merchant_fee_schedules;",
             "DELETE 8")},
         "beats": [
             {"say": "Now the bad mistake. One morning, a cleanup script deletes the fee rules, and it forgot its WHERE.",
              "voice": "Now the bad mistake. One morning, a cleanup script deletes the fee rules, and it forgot its where clause.",
              "mark": ["hb"], "line": [0, 1, 4]},
             {"say": "The head board loses all 8 fee rules. What does Nina's board show a few milliseconds later?",
              "voice": "The head board loses all eight fee rules. What does Nina's board show a few milliseconds later?",
              "mark": ["hb"], "line": [5], "set": {"hb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True}},
              "move": [[L_H, "write", 0]], "notes": [["left", "DELETE 8", "danger"]]},
             {"say": "The DELETE line goes over the phone, and Nina replays it too. Her fee rules are gone as well.",
              "voice": "The delete line goes over the phone, and Nina replays it too. Her fee rules are gone as well.",
              "mark": ["sb"], "set": {"hb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True},
                                      "sb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True}},
              "move": [[L_S, "msg", 0]], "notes": [["right", "the wipe is copied", "danger"]]},
             {"say": "That is the usual mistake: to treat a standby as the backup. It copies each DELETE, so it cannot undo one.",
              "voice": "That is the usual mistake: to treat a standby as the backup. It copies each delete, so it cannot undo one.",
              "mark": ["sb"], "set": {"hb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True},
                                      "sb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True}},
              "notes": [["top", "a standby is no backup", "danger"]]},
             {"say": "But Leo kept a time from one second before the mistake. What can give the old board back?",
              "mark": ["leo"], "line": [2, 3],
              "set": {"hb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True}, "sb": {"rows": ["!fees 0", "refs 7", "", ""], "torn": True}}},
         ]},
        {"part": 5, "title": "A photo plus the archived pages undoes DELETE",
         "chips": ["Base backup, archive, `recovery_target_time`", "Stops before transaction 852", "`COPY 8` back to the primary"],
         "show": BASE + ["camera", "arch"],
         "set": dict(START, hb={"rows": ["fees 0", "refs 7", "", ""], "torn": True}, sb={"rows": ["fees 0", "refs 7", "", ""], "torn": True}),
         "code": {"title": "Log of the restore server", "lines": cut("box6 run_r04-box5b",
             "LOG:  starting point-in-time recovery",
             "LOG:  restored log file",
             "  \"000000010000000000000005\" from archive",
             "LOG:  recovery stopping before commit",
             "  of transaction 852",
             "LOG:  archive recovery complete",
             "COPY 8")},
         "beats": [
             {"say": "Earlier, Leo took a photo of his board: a base backup with `pg_basebackup`. It copied 40,754 kB.",
              "voice": "Earlier, Leo took a photo of his board: a base backup with P G base backup. It copied forty thousand seven hundred fifty-four kilobytes.",
              "mark": ["camera"], "notes": [["top", "photo: a base backup", "sand"]]},
             {"say": "And each full notebook page goes to an archive. In the code, `archive_mode` is on, and `archive_command` copies each full WAL file.",
              "voice": "And each full notebook page goes to an archive. In the code, archive mode is on, and archive command copies each full W A L file.",
              "mark": ["arch"], "move": [], "notes": [["top", "archive: the old WAL pages", "sand"]]},
             {"say": "A spare board starts from the photo. It replays the archived pages up to the saved time, the `recovery_target_time`.",
              "voice": "A spare board starts from the photo. It replays the archived pages up to the saved time, the recovery target time.",
              "mark": ["spare"], "add": ["spare"], "line": [0, 1, 2]},
             {"say": "Recovery stops before the commit of transaction 852, the DELETE. The spare board has all 8 fee rules and refund 7.",
              "voice": "Recovery stops before the commit of transaction eight hundred fifty-two, the delete. The spare board has all eight fee rules and refund seven.",
              "mark": ["spare"], "line": [3, 4, 5], "set": {"spare": {"rows": ["!fees 8", "!refs 7", "", ""]}},
              "notes": [["top", "stops before transaction 852", "mint"]]},
             {"say": "This is point-in-time recovery. A data-only dump copies the rows back to Leo's board: COPY 8.",
              "voice": "This is point-in-time recovery. A data-only dump copies the rows back to Leo's board: copy eight.",
              "mark": ["hb"], "line": [6], "set": {"spare": {"rows": ["fees 8", "refs 7", "", ""]},
                                                    "hb": {"rows": ["!fees 8", "refs 7", "", ""], "torn": False}},
              "notes": [["top", "COPY 8: rules back", "mint"]]},
         ]},
        {"part": 5, "title": "Recovery replays the chain, and stops at the target",
         "chips": ["`Pitr.recover`", "A hole in the archive is an error", "A backup nobody restored is a hope"],
         "show": BASE + ["camera", "arch"],
         "set": dict(START, hb={"rows": ["fees 8", "refs 7", "", ""]}),
         "code": {"title": "Failover.kt, object Pitr", "lines": cut("failover",
             "for (record in archive) {",
             "  if (record.end <= backup.lsn) continue",
             "  check(record.start == position) { ...",
             "  val pastTarget = ...",
             "  if (pastTarget) return Recovered(...",
             "  applyRecord(record, data)",
             "  position = record.end",
             "}")},
         "beats": [
             {"say": "In the lab, recovery skips each record that the photo already has.",
              "mark": ["camera"], "line": [0, 1]},
             {"say": "Each next record must start where the last one ended. A page that is not in the archive breaks the chain, and recovery stops with an error.",
              "mark": ["arch"], "line": [2], "notes": [["top", "the archive is a chain", "plain"]]},
             {"say": "The first record past the target time is not applied. Recovery stops just before it.",
              "mark": ["arch"], "line": [3, 4, 5, 6]},
             {"say": "A `pg_dump` alone is a photo of one moment, and each later change is lost. The photo with the archive can stop at any moment that the archive covers.",
              "voice": "A P G dump alone is a photo of one moment, and each later change is lost. The photo with the archive can stop at any moment that the archive covers.",
              "mark": ["camera"]},
             {"say": "A backup that nobody restored is only a hope. Restore one on a schedule into a spare server, and time it: that time is how long you are down.",
              "mark": ["hb"], "notes": [["top", "restore on a schedule", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "27 tests fail, then pass", "Docker must run for the boxes"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_r04-stub run_solutionTest",
             "cd labs",
             "docker compose -f env/postgres-ha.yml up -d --wait",
             "./gradlew :sql:test --tests 'sfz.repl.l04.*'",
             "27 tests completed, 27 failed",
             "labs/sql/src/main/kotlin/sfz/repl/l04/Streaming.kt",
             "labs/sql/src/main/kotlin/sfz/repl/l04/Failover.kt",
             "./gradlew :sql:test --tests 'sfz.repl.l04.*'",
             "... with ANY 1 of two standbys, one is enough() PASSED",
             "... answers at once, even with the standby down() PASSED",
             "BUILD SUCCESSFUL")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start a primary and a standby with Docker for the psql boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start a primary and a standby with Docker for the P S Q L boxes.",
              "line": [0, 1]},
             {"say": "The lab is a model of streaming replication, and its tests need no Docker. On the test Mac, all 27 tests failed at first.",
              "voice": "The lab is a model of streaming replication, and its tests need no Docker. On the test Mac, all twenty-seven tests failed at first.",
              "line": [2, 3]},
             {"say": "Write replay, the commit check and the checkpoint in `Streaming.kt`. Then write failover and recovery in `Failover.kt`.",
              "voice": "Write replay, the commit check and the checkpoint in streaming dot K T. Then write failover and recovery in failover dot K T.",
              "line": [4, 5]},
             {"say": "Run the tests again. With the reference answer, all 27 tests passed.",
              "voice": "Run the tests again. With the reference answer, all twenty-seven tests passed.",
              "line": [6, 7, 8, 9]},
         ]},
        {"part": 5, "title": "Back at the shop, the fee rules are back",
         "chips": ["Standby, slot, fence, backup", "Each copy saves you from one thing", "An untested restore"],
         "show": BASE + ["slot"], "set": START,
         "code": {"title": "psql, on your servers", "lines": cut("box2 box3",
             "SET LOCAL synchronous_commit = local;",
             "SELECT slot_name, active, wal_status,",
             "  pg_size_pretty(pg_wal_lsn_diff(",
             "  pg_current_wal_lsn(), restart_lsn))",
             "  AS retained FROM pg_replication_slots;")},
         "beats": [
             {"say": "The board has its 8 fee rules again. Nina follows each line, and her slot has a limit.",
              "voice": "The board has its eight fee rules again. Nina follows each line, and her slot has a limit.",
              "mark": ["hb"], "move": [[L_H, "write", 0], [L_S, "msg", 400]],
              "set": {"hb": {"rows": ["!fees 8", "refs 7", "", ""]}}, "notes": [["top", "8 fee rules again", "mint"]]},
             {"say": "The standby saves you from a dead head shop. The photo and the archive save you from a mistake.",
              "mark": ["sb"], "notes": [["top", "two copies, two jobs", "plain"]]},
             {"say": "In your code, look for the `synchronous_commit` of your payment transactions.",
              "voice": "In your code, look for the synchronous commit of your payment transactions.",
              "mark": ["leo"], "line": [0]},
             {"say": "On your servers, put an alert on the WAL that each slot holds.",
              "voice": "On your servers, put an alert on the W A L that each slot holds.",
              "mark": ["slot"], "line": [1, 2, 3, 4]},
             {"say": "And ask your team one question: when did we last restore a backup, and how long did it take?",
              "mark": ["hb"], "notes": [["top", "when was your last restore?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "during", "streaming", "warning"}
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
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
                elif len(sent.split()) > 20:
                    print(f"note: step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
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
    out = ROOT / "content/story/repl-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
