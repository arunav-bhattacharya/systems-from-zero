"""The stage of lesson enc-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/enc05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: a shop with shifts. Each order has an instruction sheet (charge, reserve, ship) and a notebook.
2. The people: Mia works the first shift (worker-1), and Ben takes the desk after her (worker-2). The bank, the
   warehouse and the courier are outside the shop.
3. The stake: order 42 goes to three systems. If a shift ends between two steps, the card is charged and the book
   never leaves, or the card is charged two times.
4. The search: one order across one change of shift: which steps are done, and who knows it.
5. The first fix: start again from the top, or keep a status column. Restart charged 247 cards two times, and the
   status column still charged 50 cards two times.
6. The turn: Mia writes each finished step in the notebook. Ben reads the sheet from the top with the notebook open,
   skips each step that has an entry, and does real work only at the first step with none. Each step still has a
   key, because a step done and not written leaves no trace.
7. The return: Ben finishes order 42 on the old path of a new sheet, and the parcel leaves. In your code: which
   change of a workflow has no version check?

The picture is the analogy of the lesson (brief/retrofit/enc-05.md): the sheet is the workflow code, the notebook is
the event history, and each line is an event. It breaks between the work and the note, and step 4 says so. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. The worker (Mia, later Ben) stands near the centre, at the back. The sheet is at the left,
the notebook at the front left, and the clock at the front. The three outside systems stand in a column at the
right: the bank at the back, the warehouse shelf in the middle, the courier truck at the front.
"""

M_B, M_S, M_T, M_L = "mb", "ms", "mt", "ml"      # Mia to the bank, the shelf, the truck, the notebook
B_B, B_S, B_T, B_L = "bb", "bs", "bt", "bl"      # Ben to the same four

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop with shifts. A worker stands near the centre. An instruction sheet stands at the left, "
           "and an open notebook lies at the front left. An alarm clock is at the front. At the right stand a bank "
           "safe, a warehouse shelf with boxes and a courier truck.",
    "legend": [["a call to an outside system", "req"], ["a line in the notebook", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
    },
    "things": {
        "mia": {"kind": "Person", "at": [-5, 3], "phone": [-6, 5], "name": "Mia, shift 1",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [-5, 3], "phone": [-6, 5], "name": "Ben, shift 2",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "sheet": {"kind": "NoteCard", "at": [4, -4], "phone": [1, -2], "name": "Sheet: workflow",
                  "opts": {"title": "order 42", "rows": ["1 charge", "2 reserve", "3 ship"]}},
        "book": {"kind": "Ledger", "at": [-5, -7], "phone": [-5, -2], "name": "Notebook",
                 "opts": {"rows": 0}},
        "clock": {"kind": "AlarmClock", "at": [2, 12], "phone": [-4, 13], "name": "24 h"},
        "bank": {"kind": "Vault", "at": [-5, 13], "phone": [-6, 12], "name": "Bank"},
        "shelf": {"kind": "ShoeStore", "at": [7, 3], "phone": [2, 5], "name": "Warehouse",
                  "opts": {"boxes": 3}},
        "truck": {"kind": "LoadTruck", "at": [-11, 3], "phone": [-11, 5], "name": "Courier", "tag": "over",
                  "opts": {"load": "box", "fill": 0}},
    },
    "links": {
        M_B: ["mia", "bank", {"heads": "end"}],
        M_S: ["mia", "shelf", {"heads": "end"}],
        M_T: ["mia", "truck", {"heads": "end"}],
        M_L: ["mia", "book", {"heads": "end"}],
        B_B: ["ben", "bank", {"heads": "end"}],
        B_S: ["ben", "shelf", {"heads": "end"}],
        B_T: ["ben", "truck", {"heads": "end"}],
        B_L: ["ben", "book", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a crash between two calls
            "part": 0,
            "title": "Mia charges the card, and her shift ends before the next step",
            "chips": ["Three calls to three systems", "A restart forgets how far it got",
                      "A status column still leaves a gap"],
            "show": ["mia", "sheet", "bank", "shelf", "truck"],
            "beats": [
                {"say": "At a shop with shifts, Mia works on order 42. The sheet says: charge, reserve, ship.",
                 "voice": "At a shop with shifts, Mia works on order forty-two. The sheet says: charge, reserve, ship.",
                 "mark": ["sheet", "mia"]},
                {"say": "Mia charges the card. Then a deploy restarts the program, and its memory is gone.",
                 "mark": ["bank"], "move": [[M_B, "req", 0]],
                 "notes": [["top", "charged, and not reserved", "danger"]]},
                {"say": "A restart from the top charges again. Of 10,000 orders, 247 cards paid two times.",
                 "voice": "A restart from the top charges again. Of ten thousand orders, two hundred forty-seven cards paid two times.",
                 "mark": ["bank"], "dim": ["mia"], "move": [[M_B, "req", 0], [M_B, "req", 500]]},
                {"say": "A status column helps, but 50 cards were still charged two times. The crash came after the charge.",
                 "voice": "A status column helps, but fifty cards were still charged two times. The crash came after the charge.",
                 "mark": ["bank"],
                 "notes": [["top", "status column: 50 charged two times", "danger"]]},
                {"say": "Only a key on the charge closes that gap. With the status column and keys, there were 0 problems.",
                 "voice": "Only a key on the charge closes that gap. With the status column and keys, there were zero problems.",
                 "mark": ["bank"],
                 "notes": [["top", "key: order-42/charge", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: sagas
            "part": 1,
            "title": "The book is out of stock, so Mia refunds the card",
            "chips": ["A refusal is not a crash", "A refund cancels the effect of the charge",
                      "A saga has no isolation"],
            "show": ["mia", "sheet", "bank", "shelf", "truck"],
            "beats": [
                {"say": "Mia charges the card, and then the warehouse says that the book is out of stock.",
                 "mark": ["shelf"], "set": {"shelf": {"boxes": 0}}, "move": [[M_B, "req", 0], [M_S, "req", 500]]},
                {"say": "The money moved, and the customer can see it. Mia cannot roll it back.",
                 "mark": ["bank"], "set": {"shelf": {"boxes": 0}}},
                {"say": "So she runs a new step that cancels the effect: a refund. A paper of 1987 called this a saga.",
                 "voice": "So she runs a new step that cancels the effect: a refund. A paper of nineteen eighty-seven called this a saga.",
                 "mark": ["bank"], "set": {"shelf": {"boxes": 0}}, "move": [[M_B, "req", 0]],
                 "notes": [["top", "reserve fails: refund", "mint"]]},
                {"say": "The statement still shows a charge and a refund. A compensation is a second action, not an undo.",
                 "mark": ["bank"], "set": {"shelf": {"boxes": 0}}},
                {"say": "So the step that is hardest to undo goes last. No program brings back a parcel from the truck.",
                 "mark": ["truck"], "set": {"shelf": {"boxes": 0}},
                 "notes": [["top", "ship goes last", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: durable execution and replay
            "part": 2,
            "title": "Ben reads the notebook and skips each step that it holds",
            "chips": ["Activities touch the world, the workflow decides", "The server adds each event at the end",
                      "A new worker replays from the first line"],
            "show": ["mia", "sheet", "book", "bank", "shelf", "truck"],
            "beats": [
                {"say": "Now Mia writes each finished step in the notebook. In Temporal, it is the event history.",
                 "mark": ["book"], "set": {"book": {"rows": 2}}, "move": [[M_B, "req", 0], [M_L, "write", 500]]},
                {"say": "She reserves the book, then waits 24 hours. The wait is a timer in the history, and no thread waits.",
                 "voice": "She reserves the book, then waits twenty-four hours. The wait is a timer in the history, and no thread waits.",
                 "mark": ["clock"], "add": ["clock"], "set": {"book": {"rows": 4}},
                 "move": [[M_S, "req", 0], [M_L, "write", 500]]},
                {"say": "During the wait, Mia's worker is killed. Ben takes the desk, and he never saw the order.",
                 "mark": ["ben"], "remove": ["mia"], "add": ["ben"], "set": {"book": {"rows": 5}}},
                {"say": "Ben reads the sheet from the top with the notebook open. He finds charge and reserve, and skips them.",
                 "mark": ["book"], "set": {"book": {"rows": 5}}, "move": [[B_L, "write", 0, "back"]],
                 "notes": [["top", "charge 0 times, reserve 0 times", "mint"]]},
                {"say": "Ship has no entry, so Ben does it. One card was charged, and the history had 28 events.",
                 "voice": "Ship has no entry, so Ben does it. One card was charged, and the history had twenty-eight events.",
                 "mark": ["truck"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "move": [[B_T, "req", 0]],
                 "notes": [["top", "ship 1 time, 28 events", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: at least once
            "part": 3,
            "title": "Ben charges again, because Mia charged and wrote nothing",
            "chips": ["Activities run at least once", "The charge and the event are two writes",
                      "A random key changes on replay"],
            "callout": ["warn", "Rule", "Make each activity idempotent with a key from the workflow id."],
            "show": ["ben", "sheet", "book", "clock", "bank", "shelf", "truck"],
            "beats": [
                {"say": "Here the picture breaks. Mia charged the card and died before she wrote the line.",
                 "mark": ["bank"], "set": {"book": {"rows": 1}}, "move": [[B_B, "req", 0]]},
                {"say": "The notebook shows no trace. So the server schedules one more attempt, and Ben charges again.",
                 "mark": ["book"], "set": {"book": {"rows": 1}}, "move": [[B_L, "write", 0, "back"], [B_B, "req", 600]]},
                {"say": "Temporal retries an activity first after 1 second, then with a backoff of 2.0, and with no limit.",
                 "voice": "Temporal retries an activity first after one second, then with a backoff of two, and with no limit.",
                 "mark": ["bank"], "set": {"book": {"rows": 1}}},
                {"say": "So Ben sends a key from the workflow id. The charge ran 2 times, and a bank that honours keys charged 1 time.",
                 "voice": "So Ben sends a key from the workflow id. The charge ran two times, and a bank that honours keys charged one time.",
                 "mark": ["bank"], "set": {"book": {"rows": 2}}, "move": [[B_B, "req", 0]],
                 "notes": [["top", "key: \"$workflowId/charge\"", "mint"]]},
                {"say": "A random key changes on each replay. And the code must replay the same way after a deploy.",
                 "mark": ["sheet"], "set": {"book": {"rows": 2}},
                 "notes": [["top", "never UUID.randomUUID() in a workflow", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: versioning; back to the first scene
            "part": 4,
            "title": "A new sheet must still take the old path for an old notebook",
            "chips": ["Workflow code must be deterministic", "A new first step breaks old histories",
                      "getVersion keeps one path for each kind"],
            "callout": ["insight", "Rule", "Put each change of workflow code behind a version check."],
            "show": ["ben", "sheet", "book", "clock", "bank", "shelf", "truck"],
            "beats": [
                {"say": "Order 42 still waits. Meanwhile, version 2 of the sheet adds a fraud check first.",
                 "voice": "Order forty-two still waits. Meanwhile, version two of the sheet adds a fraud check first.",
                 "mark": ["sheet"], "set": {"book": {"rows": 5},
                                            "sheet": {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}}},
                {"say": "The order wakes, and Ben replays it on the new sheet. Its first step is the fraud check, but the notebook says charge.",
                 "mark": ["book"], "set": {"book": {"rows": 5},
                                           "sheet": {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}},
                 "move": [[B_L, "write", 0, "back"]]},
                {"say": "The naive version failed at event 5 with NonDeterministicException.",
                 "voice": "The naive version failed at event five: the code and the history do not agree.",
                 "mark": ["ben"], "set": {"book": {"rows": 5},
                                          "sheet": {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}},
                 "notes": [["top", "event 5: expected CheckFraud, got Charge", "danger"]]},
                {"say": "With getVersion, an old notebook has no marker, so it takes the old path. The other version replayed cleanly.",
                 "voice": "With get version, an old notebook has no marker, so it takes the old path. That version replayed cleanly.",
                 "mark": ["sheet"], "set": {"book": {"rows": 5},
                                            "sheet": {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}},
                 "notes": [["top", "Workflow.getVersion(\"fraud-check\", ...)", "mint"]]},
                {"say": "Ben ships order 42, and the parcel leaves. In your workflows, which change has no version check?",
                 "voice": "Ben ships order forty-two, and the parcel leaves. In your workflows, which change has no version check?",
                 "mark": ["truck"], "set": {"book": {"rows": 6}, "truck": {"fill": 1},
                                            "sheet": {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}},
                 "move": [[B_T, "req", 0]],
                 "notes": [["top", "which change has no version check?", "mint"]]},
            ],
        },
    ],
}
