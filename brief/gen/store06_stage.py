"""The stage of lesson store-06: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop, which keeps its account balances on a whiteboard, quick to change. Leo does a refund
   of 25.00 from account 42 to account 17042.
2. The people: Leo at the counter, who makes the change, and Nina, the owner, who keeps the file and rebuilds the board.
3. The stake: the refund must survive a power cut whole. Plan 1 copies two lines to the file at COMMIT, and a cut
   between the two copies debits one account and credits nothing.
4. The search: one refund, from near: the two board lines, the notebook by the door, the place of each line (LSN).
5. The first fix: write each change in the notebook first and force only the notebook at COMMIT, 200 bytes. Two rules
   keep the notebook ahead; `fsync = off` breaks the second one.
6. The turn: after a cut, Nina starts at the last tick (the checkpoint) and replays the notebook. A copy cut in half (a
   torn page) needs one more thing: a full copy of each page at its first change after a tick.
7. The return: the next power cut, the board comes back whole. In your code: are `fsync` and `synchronous_commit` on?

The picture is the analogy of the lesson (brief/retrofit/store-06.md): the whiteboard of stock counts, the notebook by
the door (the course's picture of the write-ahead log: "the database's notebook on disk"), the tick of the owner each
evening (a checkpoint). The table file is the sheet in the back office. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Leo is on the centre line in front, the whiteboard on the
centre line at the back. The notebook and the file are a mirror pair: Leo writes to the notebook along v = -4, the
notebook replays to the board along u = -6, and the board goes to the file along v = 6. Nina and the lamp are a mirror
pair in front.
"""

LB, BW, WF = "lb", "bw", "wf"     # Leo to the notebook, the notebook to the board, the board to the file

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. A whiteboard with two account lines stands at the back, in the middle. An open "
           "notebook lies on the left, and a paper sheet, the file of the back office, stands on the right. Leo stands "
           "in front, in the middle. Nina, the owner, stands on the front right, and a floor lamp stands on the front "
           "left.",
    "legend": [["a change that goes into the notebook", "write"], ["a page copied to the file", "msg"],
               ["a notebook line replayed onto the board", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -190, 340, 460]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -172]},
        "left": {"wide": [-205, 132], "phone": [0, 184]},
        "right": {"wide": [205, 132], "phone": [0, 215]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [-6, 6], "phone": [-5, 5], "name": "Whiteboard (pages in memory)",
                  "tag": "over", "opts": {"rows": ["#42", "#17042", "", ""]}},
        "book": {"kind": "Ledger", "at": [-6, -4], "phone": [-5, -2], "name": "Notebook (WAL)", "tag": "over",
                 "opts": {"rows": 6, "fresh": False}},
        "file": {"kind": "LineSheet", "at": [4, 6], "phone": [2, 5], "name": "File (on disk)",
                 "opts": {"title": "table", "lines": ["line", "line", "line", "line"]}},
        "leo": {"kind": "Person", "at": [4, -4], "phone": [2, -2], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "nina": {"kind": "Person", "at": [8, -4], "phone": [7, -3], "name": "Nina, owner",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "lamp": {"kind": "FloorLamp", "at": [4, -8], "phone": [3, -7], "name": "Power", "opts": {"on": True}},
    },
    "links": {
        LB: ["leo", "book", {"heads": "end"}],
        BW: ["book", "board", {"heads": "end"}],
        WF: ["board", "file", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a commit forces the log, and the pages wait in memory
            "part": 0,
            "title": "The refund logs 200 bytes, not 16 KB",
            "chips": ["`COMMIT` forces the log with one fsync", "Pages 0 and 132 stay dirty in memory",
                      "Plan 1: a cut between two page writes"],
            "show": ["board", "book", "file", "leo", "nina", "lamp"],
            "links": {BW: "hide"},
            "set": {"board": {"rows": ["#42", "#17042", "", ""]}, "book": {"rows": 6, "fresh": False}},
            "beats": [
                {"say": "Your coffee shop keeps its balances on a whiteboard. Leo does a refund of 25.00 from account 42 to account 17042.",
                 "voice": "Your coffee shop keeps its balances on a whiteboard. Leo does a refund of twenty-five from account forty-two to account seventeen thousand forty-two.",
                 "mark": ["board"],
                 "notes": [["top", "the board: pages 0 and 132 in memory", "sand"]]},
                {"say": "Plan 1 copies both lines to the file at COMMIT. A power cut between the copies debits one account and credits nothing.",
                 "voice": "Plan one copies both lines to the file at commit. A power cut between the copies debits one account and credits nothing.",
                 "mark": ["file"], "move": [[WF, "msg", 0]],
                 "set": {"file": {"lines": ["line", "new", "line", "torn"]}},
                 "notes": [["right", "two random writes, and not safe", "danger"]]},
                {"say": "So Leo first writes each change in the notebook by the door. At COMMIT, he forces it to disk: 200 bytes, not two 8 KB pages.",
                 "voice": "So Leo first writes each change in the notebook by the door. At commit, he forces it to disk: two hundred bytes, not two pages of eight kilobytes.",
                 "mark": ["book"], "set": {"file": {"lines": ["line", "line", "line", "line"]},
                                           "board": {"rows": ["!#42", "!#17042", "", ""]}, "book": {"rows": 9, "fresh": True}},
                 "move": [[LB, "write", 0], [LB, "write", 450], [LB, "write", 900]],
                 "notes": [["left", "one write at the end of one file", "mint"]]},
                {"say": "In the code, the notebook is the write-ahead log. Which rules keep it ahead of the board?",
                 "mark": ["book"],
                 "notes": [["top", "the notebook: the write-ahead log", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: the commit rule and the WAL rule
            "part": 1,
            "title": "The log goes to disk before each page",
            "chips": ["The flush LSN passes the `COMMIT` record", "3 records, 200 bytes; page LSN 0/25F3648",
                      "`fsync = off` can corrupt the data for good"],
            "callout": ["insight", "Rule", "The log reaches the disk before COMMIT returns and before the page."],
            "show": ["board", "book", "file", "leo", "nina", "lamp"],
            "links": {BW: "hide"},
            "set": {"board": {"rows": ["!#42", "!#17042", "", ""]}, "book": {"rows": 9, "fresh": True}},
            "beats": [
                {"say": "Each notebook line has a place, the LSN. A board line keeps the LSN of its last change.",
                 "voice": "Each notebook line has a place, the L S N. A board line keeps the L S N of its last change.",
                 "mark": ["book", "board"],
                 "notes": [["top", "page LSN: the end of its last record", "plain"]]},
                {"say": "Rule one: COMMIT returns only after the commit line is on disk.",
                 "voice": "Rule one: commit returns only after the commit line is on disk.",
                 "mark": ["book"], "move": [[LB, "write", 0]],
                 "notes": [["left", "the commit rule: the commit is durable", "mint"]]},
                {"say": "Rule two: a board line goes to the file only after the notebook reaches its LSN.",
                 "voice": "Rule two: a board line goes to the file only after the notebook reaches its L S N.",
                 "mark": ["file"], "move": [[WF, "msg", 0]],
                 "notes": [["right", "the WAL rule: the log goes first", "mint"]]},
                {"say": "`synchronous_commit = off` drops rule one: a crash loses the last commits, not half of one.",
                 "voice": "Synchronous commit off drops rule one: a crash loses the last commits, not half of one.",
                 "mark": ["leo"],
                 "notes": [["left", "risk: 3 times wal_writer_delay, 200 ms", "plain"]]},
                {"say": "`fsync = off` breaks rule two, and a power cut can corrupt the data for good. So what happens after a cut?",
                 "voice": "F sync off breaks rule two, and a power cut can corrupt the data for good. So what happens after a cut?",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}},
                 "notes": [["right", "fsync = off: unrecoverable corruption", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: recovery replays from the checkpoint; the open change counts as aborted
            "part": 2,
            "title": "Replay the notebook from the last tick",
            "chips": ["`redo starts at 0/24FE8B8`", "A record applies only above the page LSN",
                      "No commit record: the change is aborted"],
            "show": ["board", "book", "file", "leo", "nina", "lamp"],
            "links": {LB: "hide"},
            "set": {"board": {"rows": ["#42", "#17042", "", ""]}, "book": {"rows": 9, "fresh": False}, "lamp": {"on": True}},
            "beats": [
                {"say": "Nina, the owner, copies the board to the file and ticks the notebook. In the code, that tick is a checkpoint.",
                 "mark": ["nina"], "move": [[WF, "msg", 0], [WF, "msg", 400]],
                 "notes": [["right", "a checkpoint: each 5 min, or at 1 GB of log", "plain"]]},
                {"say": "Then the power goes out and wipes the board, with a change of Leo still open.",
                 "mark": ["board"], "set": {"lamp": {"on": False}, "board": {"rows": ["", "", "", ""], "torn": True}},
                 "notes": [["top", "a crash: the pages in memory are gone", "danger"]]},
                {"say": "Nina copies the file back, then replays each notebook line after the last tick.",
                 "mark": ["book"], "set": {"lamp": {"on": True}, "board": {"rows": ["#42", "#17042", "", ""], "torn": False}},
                 "move": [[BW, "back", 0], [BW, "back", 450], [BW, "back", 900]],
                 "notes": [["top", "redo from the redo point of the tick", "mint"]]},
                {"say": "Transaction 868 of Leo has lines in the notebook, but no commit line. So it counts as aborted.",
                 "voice": "Transaction eight hundred sixty-eight of Leo has lines in the notebook, but no commit line. So it counts as aborted.",
                 "mark": ["book"],
                 "notes": [["left", "pg_xact_status: aborted", "plain"]]},
                {"say": "The committed 777 of account 4 survived. But what if a copy to the file stopped halfway?",
                 "voice": "The committed seven hundred seventy-seven of account four survived. But what if a copy to the file stopped halfway?",
                 "mark": ["file"],
                 "notes": [["right", "account 4: 777, as committed", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: torn pages and full-page images; back to the first scene
            "part": 3,
            "title": "A full copy after each tick fixes a tear",
            "chips": ["A full-page image at the first change", "120 images: 901,640 bytes, not 21,418",
                      "A checksum finds a torn page, and cannot fix it"],
            "callout": ["warn", "Rule", "Keep fsync on, on each server of money."],
            "show": ["board", "book", "file", "leo", "nina", "lamp"],
            "links": {LB: "hide"},
            "set": {"board": {"rows": ["#42", "#17042", "", ""]}, "book": {"rows": 9, "fresh": False}, "lamp": {"on": True}},
            "beats": [
                {"say": "A power cut can leave a page of 8 KB half new and half old: a torn page.",
                 "voice": "A power cut can leave a page of eight kilobytes half new and half old: a torn page.",
                 "mark": ["file"], "set": {"file": {"lines": ["line", "line", "torn", "line"]}, "lamp": {"on": False}},
                 "move": [[WF, "msg", 0]],
                 "notes": [["right", "a drive writes whole sectors only", "danger"]]},
                {"say": "So after each tick, the first change of a page logs the full page.",
                 "mark": ["book"], "set": {"lamp": {"on": True}, "book": {"rows": 11, "fresh": True}},
                 "move": [[LB, "write", 0]],
                 "notes": [["left", "a full-page image (FPI)", "plain"]]},
                {"say": "Recovery restores the page from that copy.",
                 "mark": ["file"], "set": {"file": {"lines": ["line", "line", "new", "line"]}},
                 "move": [[BW, "back", 0], [WF, "msg", 600]],
                 "notes": [["right", "the image, then the small records", "mint"]]},
                {"say": "After a tick, 120 full copies made 901,640 bytes of log. The same updates again made 21,418.",
                 "voice": "After a tick, one hundred twenty full copies made nine hundred one thousand six hundred forty bytes of log. The same updates again made twenty-one thousand four hundred eighteen.",
                 "mark": ["book"],
                 "notes": [["left", "with lz4: 302,231 to 302,900 bytes", "plain"]]},
                {"say": "At the next power cut, the board comes back whole. Do your payment servers keep `fsync` on?",
                 "voice": "At the next power cut, the board comes back whole. Do your payment servers keep F sync on?",
                 "mark": ["board"], "set": {"file": {"lines": ["line", "line", "line", "line"]}},
                 "notes": [["top", "SHOW fsync; SHOW synchronous_commit;", "mint"]]},
            ],
        },
    ],
}
