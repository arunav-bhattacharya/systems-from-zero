"""The stage of lesson repl-04: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop keeps its balances on a whiteboard and each change in the notebook by the door. A second
   branch keeps its own board, and each notebook line is read to it over the phone.
2. The people: Leo at the head shop (the primary), Nina at the branch board (the standby), and Ivy, who runs a long
   report on Nina's board.
3. The stake: one morning Leo runs a DELETE with no WHERE, and the fee rules vanish from both boards at once.
4. The search: the place of one line on its way: sent, written, flushed, replayed.
5. The first fix that fails: a synchronous standby as the safety copy. When Nina is down, COMMIT waits 24 seconds, and
   a standby copies each mistake within milliseconds.
6. The turn: a slot with a limit keeps the lines for Nina; a fence stops a second head shop; a photo of the board (a
   base backup) plus the archived notebook lines gives the board back as it was before the DELETE.
7. The return: the board has its 8 fee rules again. In your code: when did your team last restore a backup?

The picture is the analogy of the lesson (brief/retrofit/repl-04.md and the key "analogy"): the whiteboard and the
notebook by the door of store-06 (board = data pages, notebook = WAL); a second branch board rebuilt from lines read
over the phone (the standby); a note "keep the lines for the branch" (the slot); a photo of the board plus the
notebook lines (point-in-time recovery). The photo is the snapshot picture of cache-09. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook and Leo are on the centre line at the back.
The head board and Nina's board are a mirror pair with links from Leo along u = -4 and v = 4. The slot note and the
camera are a mirror pair on each side of the notebook; the power lamp and Nina are a mirror pair in front of the boards. Ivy
(step 4) and the spare board (step 6) take the same place on the centre line in front.
"""

L_H, L_S = "lh", "ls"   # Leo to the head board, Leo to Nina's board (the phone line)

BASE = ["book", "leo", "hb", "sb", "nina", "lamp"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Leo stands at the back in front of the notebook by the door. The head board "
           "stands on the left and Nina's board, a second branch, on the right, with Nina in front of it. A floor lamp "
           "for the power stands in front of the head board. Later a clipboard note, a camera, Ivy and a spare board "
           "come in.",
    "legend": [["a notebook line, read over the phone", "msg"], ["a change on the head board", "write"]],
    "view": {"wide": [-350, -176, 700, 374], "phone": [-170, -218, 340, 450]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 180]},
        "right": {"wide": [218, -72], "phone": [0, 211]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-10, 10], "name": "Notebook (WAL)", "tag": "over",
                 "opts": {"rows": 6, "fresh": False}},
        "leo": {"kind": "Person", "at": [-4, 4], "phone": [-7, 7], "name": "Leo, head shop",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "phone", "skin": "medium",
                         "hair": "#2b211c"}},
        "hb": {"kind": "WallBoard", "at": [-4, -7], "phone": [-6, -1], "name": "Head board",
               "opts": {"rows": ["fees 8", "refs 7", "", ""]}},
        "sb": {"kind": "WallBoard", "at": [7, 4], "phone": [1, 6], "name": "Nina's board",
               "opts": {"rows": ["fees 8", "refs 7", "", ""]}},
        "nina": {"kind": "Person", "at": [7, 0], "phone": [6, -2], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "light",
                          "hair": "#6b4a2e"}},
        "lamp": {"kind": "FloorLamp", "at": [0, -7], "phone": [3, -7], "name": "Power", "opts": {"on": True}},
        "slot": {"kind": "Form", "at": [-12, 2], "phone": [-12, 6], "name": "Slot note",
                 "opts": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}, {"short": True}]}},
        "camera": {"kind": "OldCamera", "at": [-2, 12], "phone": [-2, 2], "name": "Photo"},
        "ivy": {"kind": "Person", "at": [5, -5], "phone": [0, 0], "name": "Ivy, reports",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "laptop", "skin": "deep",
                         "hair": "#1f1a17"}},
        "spare": {"kind": "WallBoard", "at": [3, -3], "phone": [2, -2], "name": "Spare board",
                  "opts": {"rows": ["", "", "", ""]}},
    },
    "links": {
        L_H: ["leo", "hb", {"heads": "end"}],
        L_S: ["leo", "sb", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a standby replays the WAL
            "part": 0,
            "title": "Nina's board shows only replayed lines",
            "chips": ["`pg_basebackup -R`, then streaming", "replay_lsn 196,456 bytes behind",
                      "The standby refuses each write"],
            "show": BASE,
            "beats": [
                {"say": "Your coffee shop keeps balances on a whiteboard, and each change in the notebook by the door.",
                 "mark": ["hb"], "move": [[L_H, "write", 0]],
                 "notes": [["top", "the notebook: the write-ahead log", "sand"]]},
                {"say": "A second branch keeps its own board. Nina hears each notebook line over the phone and replays it.",
                 "mark": ["sb"], "move": [[L_S, "msg", 0], [L_S, "msg", 600]],
                 "notes": [["right", "a standby: recovery that never ends", "sand"]]},
                {"say": "Nina pauses replay, and Leo adds 1,000 refunds. Her board still counts 7.",
                 "voice": "Nina pauses replay, and Leo adds one thousand refunds. Her board still counts seven.",
                 "mark": ["sb"], "set": {"hb": {"rows": ["fees 8", "!r 1,007", "", ""]}},
                 "move": [[L_H, "write", 0], [L_S, "msg", 300], [L_S, "msg", 700]],
                 "notes": [["right", "count on the standby: 7", "danger"]]},
                {"say": "The lines wait on her disk, 196,456 bytes ahead. After the resume, she shows 1,007.",
                 "voice": "The lines wait on her disk, one hundred ninety-six thousand four hundred fifty-six bytes ahead. After the resume, she shows one thousand seven.",
                 "mark": ["sb"], "set": {"sb": {"rows": ["fees 8", "!r 1,007", "", ""]}},
                 "notes": [["right", "after the resume: 1,007", "mint"]]},
                {"say": "Nina refuses each write of her own. So when is a change done for Leo's customer?",
                 "mark": ["leo"],
                 "notes": [["right", "cannot execute INSERT: read-only", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: what COMMIT waits for
            "part": 1,
            "title": "A down standby holds COMMIT 24 seconds",
            "chips": ["`synchronous_commit`, `synchronous_standby_names`", "on: one call to the standby per commit",
                      "A stopped standby: COMMIT waits"],
            "callout": ["warn", "Rule", "Run two standbys with ANY 1, so that one can be down."],
            "show": BASE,
            "set": {"hb": {"rows": ["fees 8", "r 1,007", "", ""]}, "sb": {"rows": ["fees 8", "r 1,007", "", ""]}},
            "beats": [
                {"say": "Leo can answer at four points: his notebook, or Nina's write, flush or replay.",
                 "mark": ["leo"], "move": [[L_S, "msg", 0]],
                 "notes": [["top", "local, remote_write, on, remote_apply", "plain"]]},
                {"say": "Each wait adds one call to Nina for each commit.",
                 "mark": ["nina"], "move": [[L_S, "msg", 0]],
                 "notes": [["top", "local 0.20-0.23 ms; on 0.32-0.39 ms", "plain"]]},
                {"say": "Then Nina's line goes dead. An INSERT waits 24 seconds, past a statement timeout of 5 seconds.",
                 "voice": "Then Nina's line goes dead. An insert waits twenty-four seconds, past a statement timeout of five seconds.",
                 "mark": ["leo"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["top", "statement_timeout did not end the wait", "danger"]]},
                {"say": "A cancel ends the wait, but the row is already on Leo's board. The wait delays the answer; it never takes back a commit.",
                 "mark": ["hb"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["left", "committed locally, not replicated", "danger"]]},
                {"say": "With SET LOCAL, one commit skips the wait in 0.8 ms. But while Nina is away, who keeps her lines?",
                 "voice": "With set local, one commit skips the wait in zero point eight milliseconds. But while Nina is away, who keeps her lines?",
                 "mark": ["leo"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["left", "synchronous_commit = local: 0.8 ms", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: a slot keeps the WAL
            "part": 2,
            "title": "The slot keeps 92 MB for absent Nina",
            "chips": ["A physical slot, `standby1`", "0 bytes before, 92 MB after",
                      "A lost standby fills the disk"],
            "show": BASE + ["slot"],
            "set": {"hb": {"rows": ["fees 8", "r 1,007", "", ""]}, "sb": {"rows": ["fees 8", "r 1,007", "", ""]}},
            "beats": [
                {"say": "A note by the notebook says: keep each line for Nina. That note is a replication slot.",
                 "mark": ["slot"],
                 "notes": [["top", "pg_replication_slots: standby1", "sand"]]},
                {"say": "Nina goes away. Leo writes a table of 1,000,000 rows and runs a checkpoint.",
                 "voice": "Nina goes away. Leo writes a table of one million rows and runs a checkpoint.",
                 "mark": ["leo"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "set": {"book": {"rows": 11, "fresh": True}}, "move": [[L_H, "write", 0], [L_H, "write", 500]]},
                {"say": "The slot held 0 bytes before and 92 MB after. The WAL folder grew from 64 MB to 144 MB.",
                 "voice": "The slot held zero bytes before and ninety-two megabytes after. The W A L folder grew from sixty-four to one hundred forty-four megabytes.",
                 "mark": ["slot"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["top", "pg_wal: 5 files, then 10 files", "plain"]]},
                {"say": "If Nina never comes back, the note keeps lines until the disk is full.",
                 "mark": ["book"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["top", "a full disk stops each payment", "danger"]]},
                {"say": "With a 10 s timeout, the slot is lost, and Nina must start again. Can her board do other work?",
                 "voice": "With a ten second timeout, the slot is lost, and Nina must start again. Can her board do other work?",
                 "mark": ["slot"], "dim": ["nina", "sb"], "links": {L_S: "dashed"},
                 "notes": [["top", "wal_status lost: idle_timeout", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: replay cancels a report on the standby
            "part": 3,
            "title": "Replay cancels Ivy's report after 5 s",
            "chips": ["`max_standby_streaming_delay` = 5 s", "Cancelled after 7.19 to 7.54 s",
                      "Feedback bloats; a long delay lags"],
            "show": BASE + ["ivy"],
            "set": {"hb": {"rows": ["fees 8", "r 2,006", "", ""]}, "sb": {"rows": ["fees 8", "r 2,006", "", ""]}},
            "beats": [
                {"say": "Ivy runs a long report on Nina's board. She counts 2,006 refunds and keeps her view for 15 seconds.",
                 "voice": "Ivy runs a long report on Nina's board. She counts two thousand six refunds and keeps her view for fifteen seconds.",
                 "mark": ["ivy"],
                 "notes": [["right", "REPEATABLE READ: count 2006", "plain"]]},
                {"say": "Leo deletes 2,000 refunds, and a cleanup removes the old rows. That cleanup line reaches Nina.",
                 "voice": "Leo deletes two thousand refunds, and a cleanup removes the old rows. That cleanup line reaches Nina.",
                 "mark": ["leo"], "set": {"hb": {"rows": ["fees 8", "!refs 6", "", ""]}},
                 "move": [[L_H, "write", 0], [L_S, "msg", 500]],
                 "notes": [["top", "DELETE, then VACUUM", "plain"]]},
                {"say": "Replay waits 5 seconds for Ivy, then cancels her report: a conflict with recovery.",
                 "voice": "Replay waits five seconds for Ivy, then cancels her report: a conflict with recovery.",
                 "mark": ["ivy"], "set": {"sb": {"rows": ["fees 8", "!refs 6", "", ""]}},
                 "notes": [["right", "canceling statement: conflict", "danger"]]},
                {"say": "Feedback to Leo keeps the old rows, and his table bloats. A longer wait lets Nina fall behind.",
                 "mark": ["hb", "sb"],
                 "notes": [["top", "hot_standby_feedback: bloat; delay: lag", "plain"]]},
                {"say": "So give Ivy a board of her own, and keep Nina close behind Leo. Then the head shop dies.",
                 "mark": ["nina"],
                 "notes": [["right", "one standby for reports, one for failover", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: failover, promote, then fence
            "part": 4,
            "title": "Two head boards give out refund 40",
            "chips": ["`pg_promote()`, new timeline 2", "Refund 8 is lost; both give id 40",
                      "Two primaries: split brain"],
            "callout": ["warn", "Rule", "Fence the old primary before it takes a write."],
            "show": BASE,
            "set": {"hb": {"rows": ["fees 8", "refs 7", "", ""]}, "sb": {"rows": ["fees 8", "refs 7", "", ""]}},
            "beats": [
                {"say": "Refund 7 reaches Nina. Then her line drops, Leo commits refund 8, and his shop dies.",
                 "voice": "Refund seven reaches Nina. Then her line drops, Leo commits refund eight, and his shop dies.",
                 "mark": ["hb"], "move": [[L_S, "msg", 0]], "links": {L_S: "dashed"},
                 "set": {"hb": {"rows": ["fees 8", "!refs 8", "", ""]}, "lamp": {"on": False}},
                 "dim": ["leo"],
                 "notes": [["left", "refund 8: committed, then a crash", "danger"]]},
                {"say": "Nina's board is promoted. Refund 8 is on no copy, and the next refund gets id 40.",
                 "voice": "Nina's board is promoted. Refund eight is on no copy, and the next refund gets I D forty.",
                 "mark": ["sb"], "dim": ["leo", "hb"], "links": {L_S: "dashed"},
                 "set": {"sb": {"rows": ["fees 8", "!ref 40", "", ""]}},
                 "notes": [["right", "pg_promote(): t, timeline 2", "plain"]]},
                {"say": "Then the old head shop comes back and takes a refund, also as id 40. That is split brain.",
                 "voice": "Then the old head shop comes back and takes a refund, also as I D forty. That is split brain.",
                 "mark": ["hb"], "links": {L_S: "dashed"},
                 "set": {"hb": {"rows": ["fees 8", "!ref 40", "", ""], "torn": True}, "lamp": {"on": True}},
                 "notes": [["left", "pg_is_in_recovery: f, id 40", "danger"]]},
                {"say": "A fence stops it. Patroni's leader key lives 30 s, or you cut the power.",
                 "voice": "A fence stops it. Patroni's leader key lives thirty seconds, or you cut the power.",
                 "mark": ["lamp"], "dim": ["leo", "hb"], "links": {L_S: "dashed"},
                 "set": {"lamp": {"on": False}, "hb": {"torn": False}},
                 "notes": [["left", "fenced: the old primary cannot write", "mint"]]},
                {"say": "Then `pg_rewind` makes the old primary a standby. But who undoes a mistake that each copy repeats?",
                 "voice": "Then P G rewind makes the old primary a standby. But who undoes a mistake that each copy repeats?",
                 "mark": ["hb"], "dim": ["leo"], "links": {L_S: "dashed"},
                 "notes": [["left", "pg_rewind needs data checksums", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: base backup plus archived WAL; back to the first scene
            "part": 5,
            "title": "A photo plus the notebook undoes DELETE",
            "chips": ["Base backup, WAL archive, `recovery_target_time`", "Stops before transaction 852",
                      "A backup that nobody restored is a hope"],
            "show": BASE + ["camera"],
            "set": {"hb": {"rows": ["fees 8", "refs 7", "", ""]}, "sb": {"rows": ["fees 8", "refs 7", "", ""]},
                    "lamp": {"on": True}},
            "beats": [
                {"say": "Leo runs a DELETE with no WHERE, and the 8 fee rules vanish. Nina's board copies the wipe.",
                 "voice": "Leo runs a delete with no where, and the eight fee rules vanish. Nina's board copies the wipe.",
                 "mark": ["hb", "sb"], "move": [[L_H, "write", 0], [L_S, "msg", 300]],
                 "set": {"hb": {"rows": ["fees 0", "refs 7", "", ""], "torn": True},
                         "sb": {"rows": ["fees 0", "refs 7", "", ""], "torn": True}},
                 "notes": [["top", "DELETE 8, on each copy", "danger"]]},
                {"say": "So you photograph the board first: a base backup. Each full notebook page goes to an archive.",
                 "mark": ["camera"],
                 "notes": [["top", "pg_basebackup: 40,754 kB; archive_mode on", "sand"]]},
                {"say": "A spare board starts from the photo and replays the notebook. It stops before transaction 852, the DELETE.",
                 "voice": "A spare board starts from the photo and replays the notebook. It stops before transaction eight hundred fifty-two, the delete.",
                 "mark": ["spare"], "add": ["spare"], "set": {"spare": {"rows": ["!fees 8", "!refs 7", "", ""]}},
                 "notes": [["top", "recovery stopping before commit of 852", "mint"]]},
                {"say": "It has all 8 fee rules and refund 7. A dump copies the rows back: COPY 8.",
                 "voice": "It has all eight fee rules and refund seven. A dump copies the rows back: copy eight.",
                 "mark": ["hb"], "set": {"hb": {"rows": ["!fees 8", "refs 7", "", ""], "torn": False}},
                 "notes": [["top", "pg_dump --data-only: COPY 8", "mint"]]},
                {"say": "Your board has its fee rules again. When did your team last restore a backup?",
                 "mark": ["hb"], "remove": ["spare"],
                 "set": {"sb": {"rows": ["fees 8", "refs 7", "", ""], "torn": False}},
                 "notes": [["top", "restore on a schedule, and time it", "mint"]]},
            ],
        },
    ],
}
