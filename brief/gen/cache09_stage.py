"""The stage of lesson cache-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop, where the payment notes of the day go on a whiteboard (the board of store-06: the
   memory of Redis).
2. The people: Anna, who writes the board (the primary), and Ben, who runs a second coffee shop with a copy (the
   replica). Three watchers stand by from the fourth chapter and act in the last (the Sentinels).
3. The stake: Anna says OK for payment 981, the lights go out, and the board is wiped. Each retry of the next 24 hours
   finds no note and charges again.
4. The search: one note, from near: which copy holds it when the board is wiped?
5. The first fix: stop the counter and photograph the board (SAVE). Each customer waits almost half a second.
6. The turn: a photographer works in the back with the trick of the recipe binder (BGSAVE, fork, copy-on-write);
   each change also goes in the notebook by the door (the append-only file); Ben copies each line and keeps a bookmark
   (the replica and its offset). The limit: Anna can say OK and faint before Ben has the line, and WAIT undoes nothing.
7. The return: the board now survives a restart, and Ben can take over. In your code: which note must also live in
   the database?

The picture is the analogy of the lesson (brief/retrofit/cache-09.md): the whiteboard and the notebook by the door
of store-06, a photo for the snapshot, the recipe binder of os-07 for copy-on-write, and a second coffee shop with a
bookmark for the replica. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The places are nine cells apart (eight on the phone).
Anna stands in the centre. The board (right) and the notebook (left) behind her are a mirror pair, each with a link to
her. The camera is on the centre line at the back and looks at the board. Ben's second shop (front left) and the
three watchers (front right), eleven cells from Anna, are a second mirror pair, each with a link to her. The recipe binder stands at the front
on the centre line, in the chapter on copy-on-write only.
"""

A_B, A_N, B_C, A_R, W_A = "ab", "an", "bc", "ar", "wa"

BASE = ["anna", "board", "book", "camera"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. Anna stands in the centre. Behind her, a whiteboard with the payment notes stands "
           "on the right, and a notebook lies by the door on the left. An old camera on three legs at the back looks at "
           "the board. Later, Ben's second coffee shop stands at the front left and three watchers at the front right.",
    "legend": [["a change", "write"], ["a full photo", "heavy"], ["a line to the second shop", "msg"],
               ["a ping", "ping"]],
    "view": {"wide": [-350, -214, 700, 416], "phone": [-170, -234, 340, 492]},
    "slots": {
        "top": {"wide": [0, -190], "phone": [0, -210]},
        "left": {"wide": [-236, 178], "phone": [0, 200]},
        "right": {"wide": [236, 178], "phone": [0, 228]},
    },
    "things": {
        "anna": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Anna",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "board": {"kind": "WallBoard", "at": [0, 9], "phone": [0, 8], "name": "Whiteboard", "tag": "over",
                  "opts": {"rows": []}},
        "book": {"kind": "Ledger", "at": [-9, 0], "phone": [-8, 0], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 0, "fresh": False}},
        "camera": {"kind": "OldCamera", "at": [-9, 9], "phone": [-8, 8], "name": "Photo", "tag": "over"},
        "ben": {"kind": "ServiceDesk", "at": [0, -11], "phone": [0, -9], "name": "Ben's shop",
                "opts": {"sign": "copy", "skin": "deep", "hair": "#1f1a17", "shirt": "blue"}},
        "watch": {"kind": "Crowd", "at": [11, 0], "phone": [9, 0], "name": "Watchers",
                  "opts": {"people": 3, "face": "left"}},
        "binder": {"kind": "RecipeBook", "at": [6, -6], "phone": [6, -6], "name": "Recipe binder"},
    },
    "links": {
        A_B: ["anna", "board", {"heads": "end"}],
        A_N: ["anna", "book", {"heads": "end"}],
        B_C: ["board", "camera", {"heads": "end"}],
        A_R: ["anna", "ben", {"heads": "end"}],
        W_A: ["watch", "anna", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: what a restart forgets
            "part": 0,
            "title": "A wiped board loses an approved note",
            "chips": ["`CONFIG GET save`: `3600 1 300 100 60 10000`", "`SIGKILL`, a restart, and `GET` gives `(nil)`",
                      "A retry within 24 hours charges again"],
            "show": BASE,
            "set": {"board": {"rows": []}, "book": {"rows": 0, "fresh": False}},
            "links": {A_N: "dashed"},
            "beats": [
                {"say": "Your coffee shop keeps the payment notes of the day on a whiteboard. Anna writes payment 981 as approved and says OK.",
                 "voice": "Your coffee shop keeps the payment notes of the day on a whiteboard. Anna writes payment nine hundred eighty-one as approved and says okay.",
                 "mark": ["board"], "set": {"board": {"rows": ["!981: ok"]}}, "move": [[A_B, "write", 0]],
                 "notes": [["top", "the whiteboard: the memory of Redis", "sand"]]},
                {"say": "Then the lights go out, and the board is wiped.",
                 "mark": ["board"], "set": {"board": {"rows": []}},
                 "notes": [["top", "SIGKILL, then a restart", "danger"]]},
                {"say": "No photo of the board holds the note yet. So payment 981 is gone, after Anna said OK.",
                 "voice": "No photo of the board holds the note yet. So payment nine hundred eighty-one is gone, after Anna said okay.",
                 "mark": ["camera"],
                 "notes": [["top", "GET payment:981 gives (nil)", "danger"]]},
                {"say": "In the code, the board is the memory of Redis, and a photo is a snapshot.",
                 "mark": ["camera"],
                 "notes": [["right", "after BGSAVE and a kill: \"approved\"", "mint"]]},
                {"say": "Each retry of the next 24 hours finds no note and charges again. So when does Anna take a photo?",
                 "voice": "Each retry of the next twenty-four hours finds no note and charges again. So when does Anna take a photo?",
                 "mark": ["anna"],
                 "notes": [["top", "a cache fills again; payment notes do not", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: fork and copy-on-write
            "part": 1,
            "title": "A copied page keeps the counter open",
            "chips": ["`BGSAVE`: `fork()` and copy-on-write", "`SAVE`: 5 to 8 updates; `BGSAVE`: 726 to 1,183",
                      "Each changed page costs memory: 9.0 to 11.9 MB"],
            "show": BASE,
            "set": {"board": {"rows": ["981: ok"]}, "book": {"rows": 0, "fresh": False}},
            "links": {A_N: "dashed"},
            "beats": [
                {"say": "Anna can stop the counter and photograph the board. With 1,000,000 payments, that stop took 401 to 486 ms.",
                 "voice": "Anna can stop the counter and photograph the board. With one million payments, that stop took almost half a second.",
                 "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [[B_C, "heavy", 0]],
                 "notes": [["top", "SAVE: 401 to 486 ms on one thread", "plain"]]},
                {"say": "Only 5 to 8 updates got through. In the code, that is `SAVE`.",
                 "voice": "Only five to eight updates got through. In the code, that is the save command.",
                 "mark": ["anna"], "set": {"camera": {"flash": False}},
                 "notes": [["top", "the slowest update waited 398 to 482 ms", "danger"]]},
                {"say": "So she uses the trick of the recipe binder, and a photographer works in the back.",
                 "mark": ["binder"], "add": ["binder"],
                 "notes": [["right", "the binder: copy-on-write", "sand"]]},
                {"say": "A line that Anna changes gets a copy of its page first. The photo sees the old page.",
                 "mark": ["board"], "set": {"board": {"rows": ["!981: ok"]}}, "move": [[A_B, "write", 0]],
                 "notes": [["right", "copied pages: 9.0 to 11.9 MB", "plain"]]},
                {"say": "That is `BGSAVE`: a fork and copy-on-write. But each photo is only as new as its moment.",
                 "voice": "That is B G save: a fork and copy-on-write. But each photo is only as new as its moment.",
                 "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [[B_C, "heavy", 0]],
                 "notes": [["top", "BGSAVE: 726 to 1,183 updates got through", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the append-only file, and when it reaches the disk
            "part": 2,
            "title": "Each change also goes in the notebook",
            "chips": ["`appendonly yes`, `appendfsync everysec`", "Process killed: the counter equals the last reply",
                      "A dead machine loses about 1 second"],
            "show": BASE,
            "set": {"board": {"rows": ["981: ok"]}, "book": {"rows": 4, "fresh": False}},
            "beats": [
                {"say": "Now Anna also writes each change in the notebook by the door. Anna rebuilds a wiped board from it.",
                 "mark": ["book"], "set": {"book": {"rows": 5, "fresh": True}},
                 "move": [[A_B, "write", 0], [A_N, "write", 300]],
                 "notes": [["top", "the notebook: the append-only file", "sand"]]},
                {"say": "In the code, the notebook is the append-only file. But a write to a file is not yet on the disk.",
                 "mark": ["book"],
                 "notes": [["left", "write(): the page cache only", "plain"]]},
                {"say": "By default, `appendfsync everysec` forces the notebook to disk once a second.",
                 "voice": "By default, Redis forces the notebook to disk once a second.",
                 "mark": ["book"],
                 "notes": [["left", "everysec: fsync once a second", "plain"]]},
                {"say": "Kill only the process, and the kernel still writes the page cache. The counter came back equal to the last reply.",
                 "mark": ["board"], "set": {"board": {"rows": ["84849"]}},
                 "notes": [["right", "last reply 84849, counter 84849", "mint"]]},
                {"say": "A dead machine loses about 1 second of changes. But what if the machine never comes back?",
                 "voice": "A dead machine loses about one second of changes. But what if the machine never comes back?",
                 "mark": ["anna"],
                 "notes": [["top", "machine dies: about 1 second lost", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a replica catches up after a break
            "part": 3,
            "title": "Ben catches up from his bookmark",
            "chips": ["`replicaof`, `PSYNC <ID> <offset>`", "Short break: 4412 bytes; long break: a full resync",
                      "The backlog is 1 MB by default"],
            "show": BASE + ["ben", "watch"],
            "set": {"board": {"rows": ["981: ok"]}, "book": {"rows": 6, "fresh": False},
                    "ben": {"sign": "copy"}},
            "beats": [
                {"say": "Ben runs a second coffee shop and copies each line of the notebook, with a bookmark at the last one.",
                 "mark": ["ben"], "move": [[A_R, "msg", 0], [A_R, "msg", 700]],
                 "notes": [["left", "Ben's shop: a read-only copy", "sand"]]},
                {"say": "In the code, Ben is a replica, and his bookmark is the offset.",
                 "mark": ["ben"],
                 "notes": [["left", "one replication ID and one offset", "plain"]]},
                {"say": "After a short break, Ben sends his bookmark and gets only the lines that he missed.",
                 "mark": ["ben"], "move": [[A_R, "msg", 0]],
                 "notes": [["left", "accepted: 4412 bytes of backlog", "mint"]]},
                {"say": "Anna keeps only the newest lines, 1 MB by default. After a long break, Ben needs a full new photo.",
                 "voice": "Anna keeps only the newest lines, one megabyte by default. After a long break, Ben needs a full new photo.",
                 "mark": ["anna"], "move": [[A_R, "heavy", 0]],
                 "notes": [["left", "lack of backlog: a full resync", "danger"]]},
                {"say": "So size the backlog for the longest break. But what if Anna faints before Ben gets her last line?",
                 "mark": ["anna"],
                 "notes": [["top", "2 MB a second for 60 s: 120 MB", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: WAIT, and Sentinel moves the primary; back to the first scene
            "part": 4,
            "title": "Three watchers move the counter to Ben",
            "chips": ["`WAIT 1 500`, three Sentinels, a quorum of 2", "`+switch-master` 4.6 to 5.1 s after the pause",
                      "`WAIT` counts copies and undoes nothing"],
            "callout": ["warn", "Rule", "A failover can lose a write, so keep the last defence outside Redis."],
            "show": BASE + ["ben", "watch"],
            "set": {"board": {"rows": ["981: ok"]}, "book": {"rows": 6, "fresh": False},
                    "ben": {"sign": "copy"}},
            "beats": [
                {"say": "Anna says OK and faints before her last line reaches Ben. Ben takes over without that write.",
                 "voice": "Anna says okay and faints before her last line reaches Ben. Ben takes over without that write.",
                 "mark": ["ben"], "dim": ["anna"],
                 "notes": [["top", "OK on the primary, no copy on the replica", "danger"]]},
                {"say": "In the code, `WAIT` counts the replicas with a write. It undoes nothing.",
                 "voice": "In the code, the wait command counts the replicas with a write. It undoes nothing.",
                 "mark": ["ben"], "dim": ["anna"],
                 "notes": [["left", "WAIT 1 1000 gave 0 after 1.05 s", "plain"]]},
                {"say": "Three watchers ping Anna. When 2 of them agree that she is down, they make Ben the new primary.",
                 "voice": "Three watchers ping Anna. When two of them agree that she is down, they make Ben the new primary.",
                 "mark": ["watch"], "dim": ["anna"], "set": {"ben": {"sign": "primary"}},
                 "move": [[W_A, "ping", 0], [W_A, "ping", 600], [W_A, "ping", 1200]],
                 "notes": [["right", "+sdown, +odown, +switch-master", "plain"]]},
                {"say": "On the test Mac, that took 4.6 to 5.1 seconds. The watchers are Sentinels.",
                 "voice": "On the test Mac, that took about five seconds. The watchers are Sentinels.",
                 "mark": ["watch"], "dim": ["anna"],
                 "notes": [["right", "quorum: 2 of 3 Sentinels", "plain"]]},
                {"say": "Now the board survives a restart, and Ben can take over. Which note in your code must also live in the database?",
                 "mark": ["board"],
                 "notes": [["top", "which note must live in your database?", "mint"]]},
            ],
        },
    ],
}
