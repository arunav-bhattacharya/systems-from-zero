"""The stage of lesson stream-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the counter of your coffee-shop app, where each card payment gives two slips (a hold and a charge) and
   each order needs the tier of its regular.
2. The people: Anna, the clerk who joins the slips and the receipts (one task), Ben, who opens a second counter (a
   second task), and Mira, a regular whose tier changes at 10:00.
3. The stake: a slip that waits forever fills the tray, and a late receipt of Mira gets the wrong cashback; a rerun
   gives another answer.
4. The search: one late receipt from near: o-1, stamped 09:30, read after the upgrade.
5. The first fix: read the whiteboard, the tier as it is now. It gives gold for an order of 09:30.
6. The turn: read the notebook by the door, with a dated line for each change (a versioned table), keep a window for
   the slips, give both counters the same rule for the regulars, and keep one small note for each card. The limits:
   7 days of history, 40 updates for 40 cards, a rule that Kafka cannot check.
7. The return: the next morning each hold has its line, and Mira's receipt gets silver in each rerun. In your code:
   which join reads a table as it is now?

The picture is the analogy of the lesson (brief/retrofit/stream-06.md): the café whiteboard (the plain table, as in
stream-05 and store-12), the notebook by the door with a dated line for each change (the versioned table), and the
receipt (the order). The tray of slips is the store of a stream join. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna stands in the centre. The whiteboard (right back)
and the notebook (left back) are a mirror pair, each with a link to her: the plain table against the versioned table.
The order till (right front) and the slip tray (left front) are a second mirror pair with links to her. The view board is
on the centre line at the back, with a link from the whiteboard. Ben comes in at the front corner, with links from
the till and the slip tray. The sticky note of the card check takes the place of Ben in the last chapter, when Ben is not there.
"""

T_A, A_P, A_N, A_B, B_V, T_B = "ta", "ap", "an", "ab", "bv", "tb"

BASE = ["anna", "board", "page", "till", "pin"]

ANNA = {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17"}

MIRA = {"lines": [{"t": "silver"}, {"t": "gold"}], "nums": False, "title": "Mira"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "Anna stands in the centre of an isometric coffee-shop counter. A whiteboard with the tier of each regular "
           "stands behind her on the right. The notebook by the door, with a dated line for each change, stands on the "
           "left. An order till stands at the front right and a tray of paper slips at the front left. Later, a "
           "view board stands at the back, and Ben opens a second counter at the front. In the end, a sticky note "
           "stands in his place.",
    "legend": [["a receipt or a slip", "req"], ["a read of a tier", "back"], ["a change of the view", "write"]],
    "view": {"wide": [-350, -242, 700, 490], "phone": [-170, -250, 340, 520]},
    "slots": {
        "top": {"wide": [0, -218], "phone": [0, -226]},
        "left": {"wide": [-236, 200], "phone": [0, 222]},
        "right": {"wide": [236, 200], "phone": [0, 250]},
    },
    "things": {
        "anna": {"kind": "Person", "at": [-2, 2], "phone": [-1, 1], "name": "Anna", "opts": ANNA},
        "board": {"kind": "WallBoard", "at": [-2, 10], "phone": [-1, 9], "name": "Whiteboard: now", "tag": "over",
                  "opts": {"rows": ["Mira", "silver"]}},
        "page": {"kind": "ReadPage", "at": [-10, 2], "phone": [-9, 1], "name": "Notebook: dated", "tag": "over",
                 "opts": MIRA},
        "view": {"kind": "WallBoard", "at": [-10, 10], "phone": [-9, 9], "name": "View: card to tier", "tag": "over",
                 "opts": {"rows": ["card-1", "card-2"]}},
        "till": {"kind": "Receipt", "at": [10, 2], "phone": [8, 1], "name": "Order till"},
        "pin": {"kind": "LetterTray", "at": [-2, -10], "phone": [-1, -8], "name": "Slip tray",
                "opts": {"letters": 2}},
        "ben": {"kind": "Person", "at": [10, -10], "phone": [8, -8], "name": "Ben", "opts": BEN},
        "note": {"kind": "StickyNote", "at": [10, -10], "phone": [8, -8], "name": "card-1", "opts": {"total": "0"}},
    },
    "links": {
        T_A: ["till", "anna", {"heads": "end"}],
        A_P: ["anna", "pin", {"heads": "both"}],
        A_N: ["anna", "page", {"heads": "end"}],
        A_B: ["anna", "board", {"heads": "end"}],
        B_V: ["board", "view", {"heads": "end"}],
        T_B: ["till", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a stream join keeps a window
            "part": 0,
            "title": "Each slip waits 10 minutes for its pair",
            "chips": ["`JoinWindows.ofTimeDifferenceAndGrace`", "`p-3` waits; `p-2` comes out at arrival 6",
                      "A left result waits for a later record"],
            "show": BASE,
            "set": {"pin": {"letters": 2}},
            "links": {B_V: "hide", T_B: "hide"},
            "beats": [
                {"say": "At your coffee-shop counter, each card payment gives two slips: a hold, and later a charge.",
                 "mark": ["till"], "move": [[T_A, "req", 0], [T_A, "req", 900]],
                 "notes": [["top", "hold: authorization; charge: capture", "sand"]]},
                {"say": "Anna wants one line for each payment: charged, or never charged. A slip kept forever fills the tray.",
                 "mark": ["pin"], "move": [[A_P, "req", 0]],
                 "notes": [["left", "the tray: the store of the join", "sand"]]},
                {"say": "So a slip waits 10 minutes for its pair. The charge of `p-3` came first, and it waited.",
                 "voice": "So a slip waits ten minutes for its pair. The charge of P three came first, and it waited.",
                 "mark": ["pin"], "set": {"pin": {"letters": 2}},
                 "notes": [["left", "p-3: auth@10:03 captured @10:05", "mint"]]},
                {"say": "The hold of `p-2` has no charge. It comes out as `NOT CAPTURED` only when a later hold arrives.",
                 "voice": "The hold of P two has no charge. It comes out as not captured only when a later hold arrives.",
                 "mark": ["pin"], "set": {"pin": {"letters": 2}},
                 "notes": [["left", "p-2: auth@10:01 NOT CAPTURED", "danger"]]},
                {"say": "In the code, that is a left join with a window. Then each order needs a tier.",
                 "mark": ["anna"],
                 "notes": [["top", "a stream join keeps a window of each side", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: join with the table as it was
            "part": 1,
            "title": "A late receipt gets the tier of its time",
            "chips": ["`Stores.persistentVersionedKeyValueStore`", "A2: plain gives gold, versioned gives silver",
                      "An order older than 7 days gets `null`"],
            "callout": ["insight", "Rule", "Join each order with the tier of its own time, not the newest tier."],
            "show": BASE,
            "set": {"pin": {"letters": 0}, "board": {"rows": ["Mira", "silver"]}, "page": MIRA},
            "links": {B_V: "hide", T_B: "hide"},
            "beats": [
                {"say": "Mira is a regular, and her tier sets her cashback. The whiteboard has one line for her.",
                 "mark": ["board"],
                 "notes": [["right", "the whiteboard: a plain table", "sand"]]},
                {"say": "She is silver from 09:00 and gold from 10:00. Her order `o-1` is stamped 09:30.",
                 "voice": "She is silver from nine and gold from ten. Her order O one is stamped nine thirty.",
                 "mark": ["till"], "move": [[T_A, "req", 0]],
                 "notes": [["top", "o-1, stamped 09:30", "plain"]]},
                {"say": "So `o-1` must get silver. It arrives after the upgrade, and the board says gold.",
                 "voice": "So O one must get silver. It arrives after the upgrade, and the board says gold.",
                 "mark": ["board"], "set": {"board": {"rows": ["Mira", "!gold"]}},
                 "move": [[A_B, "back", 0, "back"]],
                 "notes": [["right", "plain table: o-1=gold", "danger"]]},
                {"say": "Anna reads the notebook by the door, with a dated line for each change. Its line for 09:30 says silver.",
                 "voice": "Anna reads the notebook by the door, with a dated line for each change. Its line for nine thirty says silver.",
                 "mark": ["page"], "set": {"board": {"rows": ["Mira", "gold"]}},
                 "move": [[A_N, "back", 0, "back"]],
                 "notes": [["left", "versioned table: o-1=silver", "mint"]]},
                {"say": "In the code, the notebook is a versioned table. What does a card check need from two tables?",
                 "mark": ["page"],
                 "notes": [["left", "older than 7 days: null", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: two tables join into a live view
            "part": 2,
            "title": "One tier change updates each card",
            "chips": ["A foreign-key join of two tables", "`acct-1` becomes gold: 2 rows change",
                      "40 cards give 40 updates"],
            "show": BASE + ["view"],
            "set": {"pin": {"letters": 0}, "board": {"rows": ["acct-1", "silver"]},
                    "view": {"rows": ["card-1", "card-2"]}},
            "links": {T_B: "hide"},
            "beats": [
                {"say": "A card check wants one lookup: from the card to the tier of its account.",
                 "mark": ["view"],
                 "notes": [["top", "card to account, then account to tier", "plain"]]},
                {"say": "A change on either side corrects the view at once. No full recount runs on a schedule.",
                 "mark": ["board", "view"], "move": [[B_V, "write", 0]],
                 "notes": [["top", "the view keeps itself up to date", "mint"]]},
                {"say": "Then `acct-1` becomes gold, and two rows of the view change: `card-1` and `card-2`.",
                 "voice": "Then account one becomes gold, and two rows of the view change: card one and card two.",
                 "mark": ["view"], "set": {"board": {"rows": ["acct-1", "!gold"]}, "view": {"rows": ["!card-1", "!card-2"]}},
                 "move": [[B_V, "write", 0], [B_V, "write", 500]],
                 "notes": [["top", "card-1 -> acct-1 gold, card-2 -> acct-1 gold", "plain"]]},
                {"say": "That spread is the cost. An account with 40 cards gives 40 updates.",
                 "voice": "That spread is the cost. An account with forty cards gives forty updates.",
                 "mark": ["view"], "set": {"board": {"rows": ["acct-1", "gold"]}, "view": {"rows": ["card-1", "card-2"]}},
                 "notes": [["top", "40 cards: 40 updates", "danger"]]},
                {"say": "In the code, that is a foreign-key join. Then the shop gets busy, and Ben opens a second counter.",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: same partition, or no match
            "part": 3,
            "title": "A till with another rule misses 66.9%",
            "chips": ["The same partition count and partitioner", "3 and 2 partitions: 67.1% on another number",
                      "librdkafka default: 66.9% miss, no error"],
            "callout": ["warn", "Rule", "Kafka Streams checks the partition count. It cannot check the partitioner."],
            "show": BASE + ["ben"],
            "set": {"pin": {"letters": 0}, "board": {"rows": ["Mira", "silver"]}, "page": MIRA},
            "links": {B_V: "hide"},
            "beats": [
                {"say": "Ben sees only the receipts and tiers of his own partition number.",
                 "mark": ["ben"], "move": [[T_B, "req", 0]],
                 "notes": [["right", "Ben: a second task", "sand"]]},
                {"say": "An order meets its tier only on the same number. With 3 and 2 partitions, 67.1% land apart.",
                 "voice": "An order meets its tier only on the same number. With three and two partitions, sixty-seven point one percent land apart.",
                 "mark": ["till"],
                 "notes": [["top", "3 and 2 partitions: 67.1%", "danger"]]},
                {"say": "Kafka Streams sees the different counts, and it stops at start.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "different counts: an error at start", "mint"]]},
                {"say": "Now the till of another maker uses another rule. The counts agree, and 66.9% still miss.",
                 "voice": "Now the till of another maker uses another rule. The counts agree, and sixty-six point nine percent still miss.",
                 "mark": ["till"], "move": [[T_B, "req", 0], [T_A, "req", 400]],
                 "notes": [["right", "librdkafka default: 66.9%, no error", "danger"]]},
                {"say": "So set `murmur2_random` in each Go or Python producer. Then a stolen card comes in.",
                 "voice": "So set murmur two random in each Go or Python producer. Then a stolen card comes in.",
                 "mark": ["till"],
                 "notes": [["right", "murmur2_random: Java compatible", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: store the pattern, stream the events; back to the first scene
            "part": 4,
            "title": "Three declines and an approval: a match",
            "chips": ["A state machine for each card", "`card-1`: `MATCH`; `card-4`: no match",
                      "A longer window costs memory and delay"],
            "show": BASE + ["note"],
            "set": {"pin": {"letters": 0}, "board": {"rows": ["Mira", "gold"]}, "page": MIRA, "note": {"total": "0"}},
            "links": {B_V: "hide", T_B: "hide"},
            "beats": [
                {"say": "A fraudster tries payments with a stolen card until one is approved. Anna wants an alarm.",
                 "mark": ["till"], "move": [[T_A, "req", 0]],
                 "notes": [["top", "3 declines, then an approval, in 2 minutes", "plain"]]},
                {"say": "She keeps one sticky note for each card. Each decline adds one.",
                 "mark": ["note"], "set": {"note": {"total": "1"}, "pin": {"letters": 1}},
                 "move": [[A_P, "req", 0]],
                 "notes": [["right", "the note: the state of one card", "sand"]]},
                {"say": "`card-1` gets three declines, then an approval at 10:00:50. That is a match.",
                 "voice": "Card one gets three declines, then an approval at fifty seconds past ten. That is a match.",
                 "mark": ["note"], "set": {"note": {"total": "3", "fresh": True},
                                           "pin": {"letters": 3}},
                 "notes": [["right", "MATCH card-1", "mint"]]},
                {"say": "`card-4` gets its approval after more than 2 minutes. Its old declines are gone, so no alarm.",
                 "voice": "Card four gets its approval after more than two minutes. Its old declines are gone, so no alarm.",
                 "mark": ["note"], "set": {"note": {"total": "0"}, "pin": {"letters": 0}},
                 "notes": [["right", "card-4: no match", "plain"]]},
                {"say": "Next morning, each hold has its line, and Mira gets silver in each rerun. Which join in your code reads a table as it is now?",
                 "mark": ["page"], "move": [[A_N, "back", 0, "back"]],
                 "notes": [["top", "which join reads the table as it is now?", "mint"]]},
            ],
        },
    ],
}
