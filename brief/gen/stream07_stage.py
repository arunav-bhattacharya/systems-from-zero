"""The stage of lesson stream-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your coffee shop. Ivy counts the payments of each card from two notebooks onto the
   whiteboard, and a letter goes to each cardholder whose count reaches 10.
2. The people: Ivy, the clerk who counts (the operator with its state), and Omar, the manager who puts the coloured
   slips into the notebooks and takes the photo (the checkpoint coordinator).
3. The stake: Ivy faints and starts again, and rows go out two times: 1,051 rows for 1,000 payments. Later, 135 or
   150 letters go out where 90 were due.
4. The search: one faint, from near: what do the board, the two bookmarks and the outbox say at that moment?
5. The first fix: move the bookmark after each 100 rows, then take the photo while Ivy keeps reading both notebooks.
   Rows come twice, and 23 of 30 crashed runs count too high.
6. The turn: a coloured slip in each notebook, and Ivy waits for both slips (barriers and alignment), so the photo and
   the two bookmarks describe one moment. An unaligned photo keeps the waiting lines. A sink by key or a sealed tray
   keeps the outbox right. The limit: a letter leaves the shop, and no photo calls it back.
7. The return: the next morning Ivy faints again, the board and the bookmarks agree, and each cardholder gets one
   letter. In your code: which side effect runs inside the job?

The picture is the analogy of the lesson (brief/retrofit/stream-07.md): the café notebooks of the track (two logs,
each with a bookmark: the offset), the whiteboard (the state, as in store-06 and stream-05), a photo of the board with
both bookmarks (the checkpoint, the photo of cache-09), and the coloured slip (the barrier). The outbox tray is the
sink, the post box is the world outside the shop, and the safe at head office is durable remote storage. Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ivy sits in the centre. The two notebooks are a mirror
pair at the front (u = 0 and v = 0), each with its bookmark beside it, and Omar stands between them on the centre line
at the front. At the back, the board (right) and the outbox (left) are a mirror pair with
links to Ivy. The camera is on the centre line at the back and looks at the board. The post box (left, behind the outbox) and
the safe (right, behind the board) stand at the far back as a mirror pair.
"""

A_I, B_I, I_W, I_O, C_W, O_P, W_S = "ai", "bi", "iw", "io", "cw", "op", "ws"

BASE = ["ivy", "board", "bookA", "bookB", "bmA", "bmB", "camera", "outbox", "omar"]
ALL = BASE + ["post", "safe"]

BOARD0 = ["c-1: 0", "c-2: 0", "c-3: 0"]
BOARD2 = ["c-1: 3", "c-2: 7", "c-3: 6"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office of a coffee shop. Ivy sits behind a desk in the middle. Two open notebooks of "
           "payments lie at the front, each with a red bookmark beside it, and Omar stands between them. Behind Ivy, a "
           "whiteboard with the count of each card stands on the right and an outbox tray on the left. An old camera on "
           "three legs at the back looks at the board. A post box and a safe stand at the far back.",
    "legend": [["a payment line that Ivy reads", "msg"], ["a coloured slip: a barrier", "ping"],
               ["a row to the outbox", "write"], ["a row or letter sent twice", "poison"],
               ["a full copy of the board", "heavy"]],
    "view": {"wide": [-350, -236, 700, 440], "phone": [-170, -250, 340, 500]},
    "slots": {
        "top": {"wide": [0, -212], "phone": [0, -230]},
        "left": {"wide": [-236, 150], "phone": [0, 196]},
        "right": {"wide": [236, 150], "phone": [0, 224]},
    },
    "things": {
        "ivy": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Ivy, the counter",
                "opts": {"sign": "count", "skin": "medium", "hair": "#2b211c", "bun": True, "shirt": "green"}},
        "board": {"kind": "WallBoard", "at": [0, 9], "phone": [0, 6], "name": "Whiteboard", "tag": "over",
                  "opts": {"rows": BOARD0}},
        "outbox": {"kind": "LetterTray", "at": [-9, 0], "phone": [-6, 0], "name": "Outbox (the sink)",
                   "opts": {"letters": 0}},
        "camera": {"kind": "OldCamera", "at": [-9, 9], "phone": [-6, 6], "name": "Photo", "tag": "over"},
        "bookA": {"kind": "Ledger", "at": [0, -9], "phone": [0, -8], "name": "Notebook A",
                  "opts": {"rows": 4, "fresh": False}},
        "bookB": {"kind": "Ledger", "at": [9, 0], "phone": [8, 0], "name": "Notebook B",
                  "opts": {"rows": 4, "fresh": False}},
        "bmA": {"kind": "Bookmark", "at": [-5, -9], "phone": None, "name": "Mark A", "opts": {"text": "4"}},
        "bmB": {"kind": "Bookmark", "at": [9, 5], "phone": None, "name": "Mark B", "opts": {"text": "5"}},
        "omar": {"kind": "Person", "at": [9, -9], "phone": [7, -7], "name": "Omar, manager",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
        "post": {"kind": "PostBox", "at": [-16, 0], "phone": [-9, 0], "name": "Post box", "tag": "over"},
        "safe": {"kind": "Vault", "at": [0, 16], "phone": [-11, 5], "name": "Safe", "tag": "over"},
    },
    "links": {
        A_I: ["bookA", "ivy", {"heads": "end"}],
        B_I: ["bookB", "ivy", {"heads": "end"}],
        I_W: ["ivy", "board", {"heads": "end"}],
        I_O: ["ivy", "outbox", {"heads": "end"}],
        C_W: ["camera", "board", {"heads": "end"}],
        O_P: ["outbox", "post", {"heads": "end"}],
        W_S: ["board", "safe", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a restart repeats rows, unless the rows and the offset go together
            "part": 0,
            "title": "A restart writes 51 rows two times",
            "chips": ["Commit the offset after each 100 payments", "1,051 rows for 1,000 payments",
                      "Micro-batches make each row wait"],
            "show": BASE,
            "set": {"board": {"rows": BOARD0}, "outbox": {"letters": 0}, "bmA": {"text": "4"}, "bmB": {"text": "5"}},
            "links": {C_W: "hide"},
            "beats": [
                {"say": "In the back office of your coffee shop, Ivy counts the payments of each card from two notebooks.",
                 "mark": ["ivy"], "move": [[A_I, "msg", 0], [B_I, "msg", 500], [I_W, "write", 1200]],
                 "notes": [["top", "the whiteboard: the state of the job", "sand"]]},
                {"say": "She writes a row for each payment, and moves her bookmark after each 100.",
                 "voice": "She writes a row for each payment, and moves her bookmark after each one hundred.",
                 "mark": ["outbox"], "set": {"outbox": {"letters": 2}}, "move": [[I_O, "write", 0], [I_O, "write", 700]],
                 "notes": [["left", "a bookmark: the offset in the log", "sand"]]},
                {"say": "Then Ivy faints after row 950. She starts again at her bookmark, 900, and writes those rows again.",
                 "voice": "Then Ivy faints after row nine hundred fifty. She starts again at her bookmark, nine hundred, and writes those rows again.",
                 "mark": ["outbox"], "set": {"ivy": {"sleep": True}, "outbox": {"letters": 3}},
                 "move": [[I_O, "poison", 600]],
                 "notes": [["top", "1,051 rows for 1,000 payments: 51 twice", "danger"]]},
                {"say": "So she saves the rows of 100 payments and the bookmark in one move.",
                 "voice": "So she saves the rows of one hundred payments and the bookmark in one move.",
                 "mark": ["ivy"], "set": {"ivy": {"sleep": False}}, "move": [[I_O, "write", 0]],
                 "notes": [["top", "micro-batches: 1,000 rows, 0 duplicates", "mint"]]},
                {"say": "In the code, that is a micro-batch, and a row waits 50.5 ms. How does Ivy save the board?",
                 "voice": "In the code, that is a micro-batch, and a row waits fifty point five milliseconds. How does Ivy save the board?",
                 "mark": ["board"],
                 "notes": [["top", "a row waits 50.5 ms on average", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: barriers give a consistent photo with no stop
            "part": 1,
            "title": "Two slips give a photo that agrees",
            "chips": ["Barriers from the sources, then a checkpoint", "Checkpoint 2: offsets [9, 7], 16 records",
                      "An incomplete checkpoint does not count"],
            "show": BASE,
            "set": {"board": {"rows": BOARD0}, "outbox": {"letters": 0}, "bmA": {"text": "4"}, "bmB": {"text": "5"}},
            "beats": [
                {"say": "A photo of the board and both bookmarks lets Ivy start again from one moment, with no stop.",
                 "mark": ["camera"],
                 "notes": [["top", "photo and bookmarks: one moment", "sand"]]},
                {"say": "So Omar puts a coloured slip into each notebook. A slip never passes a line.",
                 "mark": ["omar"],
                 "notes": [["top", "the coloured slip: a barrier", "sand"]]},
                {"say": "Ivy reaches the slip in A and stops reading A. When the slip in B comes, the camera takes the photo.",
                 "mark": ["camera"], "set": {"board": {"rows": BOARD2}, "bmA": {"text": "9"}, "bmB": {"text": "7"},
                                             "camera": {"flash": True}},
                 "move": [[A_I, "ping", 0], [B_I, "ping", 1100], [C_W, "heavy", 2000]],
                 "notes": [["left", "checkpoint 1: offsets [4, 5], 9 records", "plain"],
                           ["right", "checkpoint 2: offsets [9, 7], 16 records", "mint"]]},
                {"say": "In the code, the slip is a barrier, and the photo is a checkpoint.",
                 "mark": ["board"], "set": {"camera": {"flash": False}},
                 "notes": [["top", "9 + 7 offsets = 16 records counted", "mint"]]},
                {"say": "Ivy faints at 160 ms and restarts from photo 2, with 0 duplicates. Then notebook B slows down.",
                 "voice": "Ivy faints at one hundred sixty milliseconds and restarts from photo two, with no duplicates. Then notebook B slows down.",
                 "mark": ["bookB"],
                 "notes": [["top", "checkpoint 3 was not complete at the crash", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: alignment costs a wait; no alignment counts twice; unaligned saves the waiting lines
            "part": 2,
            "title": "Skip the wait, and counts go too high",
            "chips": ["Aligned, no alignment, or unaligned", "Off: 152 of 178 snapshots inconsistent",
                      "Checkpointing is disabled by default"],
            "show": BASE,
            "set": {"board": {"rows": BOARD2}, "outbox": {"letters": 0}, "bmA": {"text": "9"}, "bmB": {"text": "7"},
                    "bookA": {"rows": 8, "fresh": False}},
            "beats": [
                {"say": "Ivy waits for the slip in B, and the lines of A wait. Each run waited 68.5 ms.",
                 "voice": "Ivy waits for the slip in B, and the lines of A wait. Each run waited sixty-eight point five milliseconds.",
                 "mark": ["bookA"], "move": [[B_I, "ping", 0]],
                 "notes": [["left", "aligned: blocked 68.5 ms a run", "plain"]]},
                {"say": "On a busy day, the slip waits minutes behind a pile of lines.",
                 "mark": ["bookB"], "set": {"bookB": {"rows": 12, "fresh": False}},
                 "notes": [["top", "backpressure: a checkpoint can take minutes", "danger"]]},
                {"say": "So Ivy keeps reading A. In the code, that is a checkpoint with no alignment.",
                 "mark": ["ivy"], "move": [[A_I, "msg", 0], [A_I, "msg", 500], [I_W, "write", 1000]],
                 "notes": [["top", "no alignment: the photo has lines after A", "plain"]]},
                {"say": "The photo holds lines after the slip of A, and a restart counts them again. In 23 of 30 runs, counts went too high.",
                 "voice": "The photo holds lines after the slip of A, and a restart counts them again. In twenty-three of thirty runs, counts went too high.",
                 "mark": ["board"], "set": {"board": {"rows": BOARD2, "torn": True}},
                 "notes": [["top", "off: 152 of 178 snapshots inconsistent", "danger"]]},
                {"say": "An unaligned photo lets the slip jump the waiting lines and keeps them. What about the outbox?",
                 "mark": ["camera"], "set": {"board": {"rows": BOARD2, "torn": False}, "camera": {"flash": True}},
                 "move": [[C_W, "heavy", 0]],
                 "notes": [["top", "unaligned: the waiting lines join the state", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: exactly-once stops at the sink
            "part": 3,
            "title": "No photo calls a letter back",
            "chips": ["An idempotent sink or a transactional sink", "Aligned and append: 318 duplicates",
                      "An email inside the job runs again"],
            "callout": ["warn", "Rule", "Write each side effect as an output record, and send it outside the job."],
            "show": ALL,
            "set": {"board": {"rows": BOARD2}, "outbox": {"letters": 2}, "bmA": {"text": "9"}, "bmB": {"text": "7"}},
            "beats": [
                {"say": "Between the photo and the faint, rows already went into the outbox. After the restart, Ivy writes them again.",
                 "mark": ["outbox"], "set": {"outbox": {"letters": 3}}, "move": [[I_O, "poison", 0]],
                 "notes": [["left", "aligned, append: 318 duplicates", "danger"]]},
                {"say": "A sink that writes each row by its card key makes the second write harmless: an idempotent sink.",
                 "mark": ["outbox"],
                 "notes": [["left", "idempotent: one key, the same value", "mint"]]},
                {"say": "A transactional sink commits the rows only when the photo is complete.",
                 "mark": ["camera"], "set": {"camera": {"flash": True}},
                 "notes": [["left", "transactional: 3,000 updates, 0 duplicates", "mint"]]},
                {"say": "Now the letters. Ivy sends one when a count reaches 10, and 90 were due.",
                 "voice": "Now the letters. Ivy sends one when a count reaches ten, and ninety were due.",
                 "mark": ["post"], "set": {"camera": {"flash": False}},
                 "move": [[O_P, "write", 0], [O_P, "poison", 800]],
                 "notes": [["top", "each setup sent 135 or 150 emails", "danger"]]},
                {"say": "So each letter becomes a row, and another program sends it with an idempotency key. How fast does Ivy come back?",
                 "mark": ["outbox"],
                 "notes": [["top", "the email: an output record with a key", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: where the state lives sets the restart; back to the first scene
            "part": 4,
            "title": "Where the board lives sets the restart",
            "chips": ["Local RocksDB, or remote state in Flink 2.0", "1,000 records restored for 10 accounts",
                      "A replay works only while the log holds"],
            "show": ALL,
            "set": {"board": {"rows": BOARD2}, "outbox": {"letters": 1}, "bmA": {"text": "9"}, "bmB": {"text": "7"}},
            "beats": [
                {"say": "A correct restart can still be slow. Kafka Streams replays a changelog: 1,000 records for 10 accounts.",
                 "voice": "A correct restart can still be slow. Kafka Streams replays a changelog: one thousand records for ten accounts.",
                 "mark": ["board"], "set": {"board": {"rows": BOARD0}},
                 "notes": [["right", "a standby keeps a warm copy", "plain"]]},
                {"say": "Flink 1.x copies each photo to the safe at head office. A restart downloads it back.",
                 "voice": "Flink version one copies each photo to the safe at head office. A restart downloads it back.",
                 "mark": ["safe"], "set": {"board": {"rows": BOARD2}}, "move": [[W_S, "heavy", 0], [W_S, "heavy", 1400, "back"]],
                 "notes": [["right", "Flink 1.x: RocksDB, copied at checkpoints", "plain"]]},
                {"say": "Flink 2.0 keeps the main board in the safe. Its authors report recovery up to 49 times faster.",
                 "voice": "Flink two keeps the main board in the safe. Its authors report recovery up to forty-nine times faster.",
                 "mark": ["safe"],
                 "notes": [["right", "their numbers, not runs here", "plain"]]},
                {"say": "Each repair reads the notebooks again, so it needs their lines. A sent letter stays sent.",
                 "mark": ["post"],
                 "notes": [["top", "an email cannot be unsent", "danger"]]},
                {"say": "Next morning, Ivy faints again, and each cardholder gets one letter. Which side effect runs inside your job?",
                 "mark": ["ivy"],
                 "notes": [["top", "which side effect runs inside your job?", "mint"]]},
            ],
        },
    ],
}
