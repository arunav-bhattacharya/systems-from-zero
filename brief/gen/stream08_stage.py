"""The stage of lesson stream-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the fraud desk of your coffee-shop app. A whiteboard counts the card payments of merchant 7, with one
   column for each 5 minutes (the state store).
2. The people: Nina, the clerk who takes the receipts from the café notebook one page at a time (the micro-batch
   engine), and Omar, who reads the counts for the fraud check and for the table of the analysts (the sink).
3. The stake: the till was down from 10:10 to 10:20. Counted by arrival, the 10:20 column shows 45, and the rule
   "more than 30 in 5 minutes" fires on a good merchant.
4. The search: one late receipt, from near: which column takes it, and when is a column finished?
5. The first fix: count by the time that Nina reads a receipt. The backlog makes a false spike.
6. The turn: count by the printed time, and wipe a column only when a receipt printed 10 minutes past its end comes
   in (the watermark). Send the counts in the mode that the reader needs, write each page in the checkpoint book
   before the work, and give Omar a table that ignores a page that it already has (Iceberg). The limits: a quiet
   afternoon leaves the last columns on the board, and real-time mode sends before it ticks the book, so a replay
   repeats alerts.
7. The return: the till goes down again, each column shows 15, and no alarm fires. In your code: does your sink
   ignore a batch that it already has?

The picture is the analogy of the lesson (brief/retrofit/stream-08.md): the café whiteboard of store-12 and
stream-05, here with one column for each 5 minutes, the café notebook read one page at a time, and the bin for a
receipt whose column is gone. The checkpoint book is a card with the open page and its tick. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Nina stands in the centre. The board (back right) and
the notebook page (back left) are a mirror pair, each with a link to her. The checkpoint card is on the centre line
at the back, with a link to the page. Omar (front left) and the bin (front right) are a second mirror pair,
each with a link to Nina. The wall clock stands on the centre line at the front.
"""

P_N, N_B, N_O, N_X, P_C = "pn", "nb", "no", "nx", "pc"   # page to Nina, Nina to board, to Omar, to the bin, page to card

BASE = ["nina", "board", "page", "omar", "bin", "clock"]
ARRIVAL = [":10 0", ":15 0", "!:20 45"]
EVENT = [":10 15", ":15 15", "!:20 15"]
CARD = {"title": "Batches", "rows": ["offsets 3", "commits 3", "state/"]}


def page(lines, **kw):
    o = {"lines": lines, "from": 0}
    o.update(kw)
    return o


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. Nina stands in the centre. Behind her on the right, a whiteboard has one column "
           "for each five minutes. One page of the shop notebook stands on the left. A card for the checkpoint stands "
           "at the back. Omar stands at the front left, a waste bin stands at the front "
           "right, and a wall clock stands at the front.",
    "legend": [["a receipt that Nina reads", "req"], ["a count on the board", "write"], ["counts to Omar", "msg"],
               ["a receipt that is dropped", "empty"], ["a page in the checkpoint", "ping"]],
    "view": {"wide": [-350, -214, 700, 436], "phone": [-170, -234, 340, 492]},
    "slots": {
        "top": {"wide": [0, -190], "phone": [0, -210]},
        "left": {"wide": [-215, 200], "phone": [0, 200]},
        "right": {"wide": [215, 200], "phone": [0, 228]},
    },
    "things": {
        "nina": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "board": {"kind": "WallBoard", "at": [0, 9], "phone": [0, 8], "name": "Whiteboard", "tag": "over",
                  "opts": {"rows": [":00 15", ":05 15"]}},
        "page": {"kind": "ReadPage", "at": [-9, 0], "phone": [-8, 0], "name": "Notebook", "tag": "over",
                 "opts": page(["10:01", "10:02", "10:06"])},
        "card": {"kind": "NoteCard", "at": [-9, 9], "phone": [-8, 8], "name": "Checkpoint", "tag": "over",
                 "opts": dict(CARD)},
        "omar": {"kind": "Person", "at": [0, -11], "phone": [0, -10], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
        "bin": {"kind": "Bin", "at": [11, 0], "phone": [10, 0], "name": "Bin"},
        "clock": {"kind": "AlarmClock", "at": [7, -7], "phone": [6, -6], "name": "Wall clock"},
    },
    "links": {
        P_N: ["page", "nina", {"heads": "end"}],
        N_B: ["nina", "board", {"heads": "end"}],
        N_O: ["nina", "omar", {"heads": "end"}],
        N_X: ["nina", "bin", {"heads": "end"}],
        P_C: ["page", "card", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: micro-batches, and arrival time against event time
            "part": 0,
            "title": "The outage makes a false spike of 45",
            "chips": ["`groupBy(window(col(\"event_time\"), \"5 minutes\"), ...)`",
                      "Each trigger reads only the new offsets", "By arrival time, 10:20 shows 45"],
            "show": BASE,
            "set": {"board": {"rows": [":00 15", ":05 15"]}, "page": page(["10:01", "10:02", "10:06"])},
            "beats": [
                {"say": "Your coffee-shop app counts the payments of merchant 7 on a whiteboard, one column for each 5 minutes.",
                 "voice": "Your coffee-shop app counts the payments of merchant seven on a whiteboard, one column for each five minutes.",
                 "mark": ["board"],
                 "notes": [["top", "one column for each 5 minutes", "sand"]]},
                {"say": "Nina reads the notebook one page at a time. In the code, a page is a micro-batch.",
                 "mark": ["page"], "move": [[P_N, "req", 0], [N_B, "write", 900]],
                 "notes": [["top", "one page: one micro-batch", "sand"]]},
                {"say": "The till was down from 10:10 to 10:20. Nina counts the backlog by the time that she reads it.",
                 "voice": "The till was down from ten ten to ten twenty. Nina counts the backlog by the time that she reads it.",
                 "mark": ["board"], "set": {"board": {"rows": ARRIVAL}}, "move": [[N_B, "write", 0], [N_B, "write", 400]],
                 "notes": [["top", "by arrival_time: 0, 0, then 45", "danger"]]},
                {"say": "The 10:20 column shows 45, so the fraud rule of Omar fires on a good merchant.",
                 "voice": "The ten twenty column shows forty-five, so the fraud rule of Omar fires on a good merchant.",
                 "mark": ["omar"], "set": {"board": {"rows": ARRIVAL}},
                 "notes": [["left", "more than 30 in 5 minutes: fires", "danger"]]},
                {"say": "By the printed time, each column shows 15. But when is a column finished?",
                 "voice": "By the printed time, each column shows fifteen. But when is a column finished?",
                 "mark": ["board"], "set": {"board": {"rows": EVENT}},
                 "notes": [["top", "by event_time: 15 in each window", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the watermark closes a column
            "part": 1,
            "title": "A column closes 10 minutes behind",
            "chips": ["`withWatermark(\"event_time\", \"10 minutes\")`", "Batch 4 closes 10:00 = 3 and 10:05 = 1",
                      "10:04 and 10:08 come late and drop"],
            "callout": ["insight", "Rule", "Choose the delay from the measured gap between arrival and event time."],
            "show": BASE,
            "set": {"board": {"rows": [":00 2", ":05 1"]}, "page": page(["10:01", "10:02", "10:06"])},
            "beats": [
                {"say": "Nina keeps a column until a receipt printed 10 minutes past its end comes in: the watermark.",
                 "voice": "Nina keeps a column until a receipt printed ten minutes past its end comes in: the watermark.",
                 "mark": ["nina"],
                 "notes": [["top", "watermark: newest event time - 10 minutes", "sand"]]},
                {"say": "A receipt of 10:14 moves the watermark to 10:04. A late 10:03 still counts: its column ends at 10:05.",
                 "voice": "A receipt of ten fourteen moves the watermark to ten zero four. A late ten zero three still counts: its column ends at ten zero five.",
                 "mark": ["board"], "set": {"page": page(["10:14", "10:03"], mark=2),
                                            "board": {"rows": ["!:00 3", ":05 1", ":10 1"]}},
                 "move": [[P_N, "req", 0], [N_B, "write", 900]],
                 "notes": [["top", "watermark 09:56 -> 10:04; 10:03 counts", "mint"]]},
                {"say": "Then 10:21 moves it to 10:11, and Nina wipes 10:00 and 10:05.",
                 "voice": "Then ten twenty-one moves it to ten eleven, and Nina wipes ten o'clock and ten zero five.",
                 "mark": ["board"], "set": {"page": page(["10:14", "10:03", "10:21"], mark=3),
                                            "board": {"rows": [":10 1", "!:20 1"]}},
                 "move": [[P_N, "req", 0]],
                 "notes": [["top", "[10:00, 10:05) = 3, [10:05, 10:10) = 1", "plain"]]},
                {"say": "Next, 10:04 and 10:08 come, and both go in the bin.",
                 "voice": "Next, ten zero four and ten zero eight come, and both go in the bin.",
                 "mark": ["bin"], "set": {"page": page(["10:14", "10:03", "10:21", "10:04", "10:08"], mark=5)},
                 "move": [[N_X, "empty", 0], [N_X, "empty", 500]],
                 "notes": [["right", "late for a closed window: dropped", "danger"]]},
                {"say": "Nina never reads the clock, so quiet columns stay. Who gets each count?",
                 "mark": ["clock"],
                 "notes": [["top", "no new payments: the watermark stops", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the output mode
            "part": 2,
            "title": "Append sends 10:00 once; update, twice",
            "chips": ["`outputMode`: append, update or complete", "10:00 went out 1, 2 and 4 times",
                      "Complete never removes a window"],
            "show": BASE,
            "set": {"board": {"rows": [":00 2", ":05 1", ":10 1"]}, "page": page(["10:01", "10:06", "10:02", "10:14"])},
            "beats": [
                {"say": "Omar wants the counts. In the code, the output mode says which columns Nina sends.",
                 "mark": ["omar"],
                 "notes": [["left", "the sink gets what the mode says", "plain"]]},
                {"say": "With append, she sends a column once, when she wipes it.",
                 "mark": ["board"], "move": [[N_O, "msg", 0]],
                 "notes": [["left", "append: 10:00 out 1 time", "plain"]]},
                {"say": "With update, she sends each column that changed. The 10:00 column went out two times.",
                 "voice": "With update, she sends each column that changed. The ten o'clock column went out two times.",
                 "mark": ["omar"], "move": [[N_O, "msg", 0], [N_O, "msg", 700]],
                 "notes": [["left", "update: 10:00 out 2 times", "plain"]]},
                {"say": "With complete, she sends the full board each time: four times for 10:00. She never wipes, so a late 10:04 made it 3.",
                 "voice": "With complete, she sends the full board each time: four times for ten o'clock. She never wipes, so a late ten zero four made it three.",
                 "mark": ["board"], "set": {"board": {"rows": ["!:00 3", ":05 1", ":10 1", ":20 2"]}},
                 "move": [[N_O, "msg", 0], [N_O, "msg", 400], [N_O, "msg", 800]],
                 "notes": [["left", "complete: 10:00 out 4 times", "danger"]]},
                {"say": "So fraud takes update, and the analysts take append. What if Nina stops in the middle of a page?",
                 "mark": ["omar"],
                 "notes": [["left", "update for fraud, append into Iceberg", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the checkpoint folder and an idempotent sink
            "part": 3,
            "title": "Iceberg keeps 2 rows; Parquet gets 4",
            "chips": ["`offsets/3`, `commits/3` and `state/`", "Batch 3 runs again with the same offsets",
                      "A plain append writes the batch twice"],
            "callout": ["warn", "Rule", "Make the sink ignore a batch id that it already has."],
            "show": BASE + ["card"],
            "set": {"board": {"rows": [":00 3", ":05 1"]}, "page": page(["10:01", "10:02", "10:06"])},
            "beats": [
                {"say": "Before each page, Nina notes its lines on the checkpoint card. When Omar has the rows, she ticks it.",
                 "mark": ["card"], "set": {"card": {"mark": "ok"}},
                 "move": [[P_C, "ping", 0], [N_O, "msg", 900]],
                 "notes": [["top", "offsets/<batch id>, then commits/<batch id>", "sand"]]},
                {"say": "In the code, the card is the checkpoint folder. The demo deletes `commits/3`, like a crash before the tick.",
                 "voice": "In the code, the card is the checkpoint folder. The demo deletes commits three, like a crash before the tick.",
                 "mark": ["card"], "set": {"card": {"mark": "bad"}},
                 "notes": [["top", "deleted commits/3 in both checkpoints", "danger"]]},
                {"say": "Nina finds page 3 with no tick, and does it again with the same lines.",
                 "voice": "Nina finds page three with no tick, and does it again with the same lines.",
                 "mark": ["page"], "move": [[P_N, "req", 0], [N_O, "msg", 900]],
                 "notes": [["top", "Spark ran batch 3 again", "plain"]]},
                {"say": "The Iceberg table of Omar still has 2 rows. A plain Parquet folder now has 4.",
                 "voice": "The Iceberg table of Omar still has two rows. A plain Parquet folder now has four.",
                 "mark": ["omar"],
                 "notes": [["left", "Iceberg 2 rows, Parquet 4 rows", "danger"]]},
                {"say": "Iceberg keeps the batch id and ignores a page it has. Can Nina skip the wait for a page?",
                 "mark": ["omar"],
                 "notes": [["left", "Iceberg snapshots by epoch: 3:+2", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: real-time mode; back to the first scene
            "part": 4,
            "title": "Real-time mode is fast, and can repeat",
            "chips": ["`Trigger.RealTime(\"5 minutes\")`", "A few ms, not the ~100 ms floor",
                      "The Kafka sink is at-least-once"],
            "show": BASE + ["card"],
            "set": {"board": {"rows": [":00 3", ":05 1"]}, "card": {"mark": "ok"}},
            "beats": [
                {"say": "In real-time mode, Nina takes each receipt as it comes and tells Omar at once.",
                 "mark": ["nina"], "move": [[P_N, "req", 0], [N_O, "msg", 700], [P_N, "req", 1200], [N_O, "msg", 1900]],
                 "notes": [["top", "real-time mode: long-running tasks", "sand"]]},
                {"say": "The wait drops from about 100 ms to a few milliseconds. But she ticks the card only each 5 minutes.",
                 "voice": "The wait drops from about one hundred milliseconds to a few milliseconds. But she ticks the card only each five minutes.",
                 "mark": ["card"],
                 "notes": [["top", "a batch of 5 minutes, at least 5 seconds", "plain"]]},
                {"say": "After a failure, she does the batch again from the last tick, so Omar gets some alerts two times.",
                 "mark": ["omar"], "move": [[N_O, "msg", 0], [N_O, "msg", 500]],
                 "notes": [["left", "the Kafka sink is at-least-once", "danger"]]},
                {"say": "So Omar drops repeats by merchant and window.",
                 "mark": ["omar"],
                 "notes": [["left", "the reader drops repeats", "mint"]]},
                {"say": "The till goes down again, and no alarm fires. Does your sink ignore a batch that it already has?",
                 "mark": ["board"], "set": {"board": {"rows": EVENT}},
                 "notes": [["top", "does your sink ignore a batch it has?", "mint"]]},
            ],
        },
    ],
}
