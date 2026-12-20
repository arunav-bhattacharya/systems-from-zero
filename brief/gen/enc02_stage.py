"""The stage of lesson enc-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/enc02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cafe takes catering orders on a paper form with numbered boxes. A blank copy of the form hangs
   on the kitchen wall, and the cooks read each order box by box against it.
2. The people: Mia writes the orders (the producer). Leo is a cook who still has the old blank (an old reader), and
   Ivy is a cook with the new blank (a new reader).
3. The stake: the menu changes while some cooks still have old blanks. One wrong box, and an order goes out wrong
   with no error.
4. The search: one order, box by box: the box number, the kind of answer, the answer.
5. The first fix: drop the box numbers too, and write only the answers in order (Avro). The order gets smaller, and
   a cook with the wrong blank reads 11 as the amount, with no error.
6. The turn: a clerk at a registry desk checks each new blank before it goes on the wall, against each old blank
   (a transitive mode), because the default check looks only at the last blank.
7. The return: the menu changes again next week, and each cook reads each order. In your code: which mode guards
   your topic, and does a change of meaning get a new field?

The picture is the analogy of the lesson (brief/retrofit/enc-02.md), the picture of the video `protobuf-wire`: the
blank form is the schema, and its box numbers are the field numbers. An old cook keeps a new box 6 stapled to the
order (an unknown field), and a box 3 with a new question is the reused number. The picture breaks with Avro, and
the stage says so. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The order is on the centre line, with the blank on the
wall behind it. Mia and Leo are a mirror pair at the back, with links along v = -1 and u = 1. Ivy (right front)
and the registry desk (left front) are a mirror pair, and the tray of old orders is on the centre line at the front.
"""

M_O, O_L, O_I = "mo", "ol", "oi"   # Mia to the order, the order to Leo, the order to Ivy

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cafe kitchen. A blank form with numbered boxes hangs at the back. An order form stands in "
           "the middle. Mia, who writes the orders, stands at the back left, and Leo, a cook, stands at the back "
           "right. Ivy, a second cook, stands at the right front. A registry desk with a clerk and a stamp stands "
           "at the left front, and a tray of old orders stands at the front.",
    "legend": [["Mia writes an order", "write"], ["a cook reads the order", "msg"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "bottom": {"wide": [0, 160], "phone": [0, -168]},
    },
    "things": {
        "blank": {"kind": "NoteCard", "at": [-8, 8], "phone": [-11, 11], "name": "Blank",
                  "opts": {"title": "blank v1", "rows": ["1 id", "2 shop", "3 amount"]}},
        "order": {"kind": "TickForm", "at": [1, -1], "phone": [-1, 1], "name": "The order",
                  "opts": {"ticks": [1, 1, 1, 1, 1], "note": "order"}},
        "mia": {"kind": "Waiter", "at": [-13, -1], "phone": [-10, 2], "name": "Mia",
                "opts": {"face": "right", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "leo": {"kind": "Cook", "at": [1, 13], "phone": [-2, 10], "name": "Leo",
                "opts": {"station": "board", "state": "work", "skin": "deep", "hair": "#1f1a17"}},
        "ivy": {"kind": "Cook", "at": [11, -1], "phone": [7, 1], "name": "Ivy",
                "opts": {"station": "board", "state": "idle", "skin": "mid", "hair": "#2b211c"}},
        "desk": {"kind": "StampDesk", "at": [1, -11], "phone": [-1, -7], "name": "Registry desk",
                 "opts": {"skin": "light", "hair": "#a0703c"}},
        "tray": {"kind": "LetterTray", "at": [8, -8], "phone": [6, -6], "name": "Old orders", "tag": "over",
                 "opts": {"letters": 3}},
    },
    "links": {
        M_O: ["mia", "order", {"heads": "end"}],
        O_L: ["order", "leo", {"heads": "end"}],
        O_I: ["order", "ivy", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: numbers in place of names
            "part": 0,
            "title": "Each box has a number, so the order needs no names: 42 bytes",
            "chips": ["A `.proto` file: `= 1` is the field number", "Key = number times 8, plus a wire type",
                      "The declared type sets the size"],
            "show": ["blank", "order", "mia", "leo", "ivy", "desk"],
            "links": {O_I: "hide"},
            "beats": [
                {"say": "Your cafe takes catering orders on a form with numbered boxes. A blank copy hangs on the wall.",
                 "mark": ["blank"],
                 "notes": [["top", "the blank on the wall is the schema", "sand"]]},
                {"say": "Mia writes only box numbers and answers. Leo reads each box against the blank.",
                 "mark": ["mia"], "move": [[M_O, "write", 0], [O_L, "msg", 1400]]},
                {"say": "In the code, the blank is a `.proto` file, and a box number is a field number. The payment takes 42 bytes.",
                 "voice": "In the code, the blank is a proto file, and a box number is a field number. The payment takes forty-two bytes.",
                 "mark": ["order"],
                 "notes": [["top", "Protobuf: 42 bytes", "plain"]]},
                {"say": "Each box starts with a key: the number times 8, plus a wire type. The amount takes two bytes: `a0 1f`.",
                 "voice": "Each box starts with a key: the number times eight, plus a wire type. The amount takes two bytes.",
                 "mark": ["order"],
                 "notes": [["top", "key 18 = field 3, wire type 0", "plain"]]},
                {"say": "Then the fraud team wants a new box 6. What does Leo do with it?",
                 "voice": "Then the fraud team wants a new box six. What does Leo do with it?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 2, part 2: unknown fields, and a reused number
            "part": 1,
            "title": "Leo keeps the unknown box 6, but a reused box 3 lies",
            "chips": ["proto3 parser, new field 6", "Old code keeps `[6]` and writes it back",
                      "A reused number 3 gives 150 as the amount"],
            "callout": ["warn", "Rule", "Never reuse the number of a field. Write `reserved 3;`."],
            "show": ["blank", "order", "mia", "leo", "ivy", "desk"],
            "set": {"order": {"ticks": [1, 1, 1, 1, 1, 1]}},
            "beats": [
                {"say": "Mia now fills box 6: a risk score of 87. Leo's old blank ends at box 5.",
                 "voice": "Mia now fills box six: a risk score of eighty-seven. Leo's old blank ends at box five.",
                 "mark": ["order"], "move": [[M_O, "write", 0]],
                 "notes": [["top", "v2 wrote 44 bytes, ending in 30 57", "plain"]]},
                {"say": "The key tells Leo where the answer ends. So he staples box 6 to the order.",
                 "voice": "The key tells Leo where the answer ends. So he staples box six to the order.",
                 "mark": ["leo"], "move": [[O_L, "msg", 0]],
                 "notes": [["top", "v1 sees unknown fields: [6]", "sand"]]},
                {"say": "Leo changes the amount to 4500 and passes it on. Ivy, with the new blank, still reads 87.",
                 "voice": "Leo changes the amount to four thousand five hundred and passes it on. Ivy, with the new blank, still reads eighty-seven.",
                 "mark": ["ivy"], "move": [[O_I, "msg", 0]],
                 "notes": [["top", "after the v1 update: risk_score = 87", "mint"]]},
                {"say": "A cook who throws the stapled box away gives Ivy 0, and nothing fails.",
                 "voice": "A cook who throws the stapled box away gives Ivy zero, and nothing fails.",
                 "mark": ["ivy"],
                 "notes": [["top", "a parser that drops it: risk_score = 0", "danger"]]},
                {"say": "Then a new blank gives box 3 to a fee of 150. Leo reads that fee as the amount.",
                 "voice": "Then a new blank gives box three to a fee of one hundred fifty. Leo reads that fee as the amount.",
                 "mark": ["leo"], "move": [[O_L, "msg", 0]],
                 "notes": [["top", "reused 3: amount_minor = 150", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: Avro, no numbers at all
            "part": 2,
            "title": "With no box numbers, the wrong blank reads 11 as the amount",
            "chips": ["Avro: the writer's and the reader's schema", "38 bytes: the values in order",
                      "A wrong schema gives 11, with no error"],
            "show": ["blank", "order", "mia", "leo", "ivy", "desk"],
            "set": {"order": {"ticks": [1, 1, 1, 1, 1], "note": "38 B"}},
            "beats": [
                {"say": "So Mia drops the box numbers, and writes only the answers in order. That is Avro: 38 bytes.",
                 "voice": "So Mia drops the box numbers, and writes only the answers in order. That is Avro: thirty-eight bytes.",
                 "mark": ["order"], "move": [[M_O, "write", 0]],
                 "notes": [["top", "Avro: 38 bytes, values only", "plain"]]},
                {"say": "No mark says where an answer starts. Ivy takes the wrong blank and reads an amount of 11.",
                 "voice": "No mark says where an answer starts. Ivy takes the wrong blank and reads an amount of eleven.",
                 "mark": ["ivy"], "move": [[O_I, "msg", 0]], "set": {"order": {"bad": True}},
                 "notes": [["top", "amountMinor: 11, and no error", "danger"]]},
                {"say": "The 11 is the length of \"Fern Bakery\". So the reader needs the exact blank of the writer.",
                 "voice": "The eleven is the length of the merchant name. So the reader needs the exact blank of the writer.",
                 "mark": ["blank"], "set": {"order": {"bad": False}}},
                {"say": "With both blanks, Ivy matches answers by name. A new field `channel` gets its default, \"card\".",
                 "voice": "With both blanks, Ivy matches answers by name. A new field, channel, gets its default: card.",
                 "mark": ["ivy"],
                 "notes": [["top", "a field with no default: the read fails", "plain"]]},
                {"say": "But where does the writer's blank come from? A schema registry keeps each blank under a short id.",
                 "mark": ["desk"],
                 "notes": [["top", "a short schema id finds the schema", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: the registry and its mode; back to the first scene
            "part": 3,
            "title": "Each step passes, and the newest blank still fails on old orders",
            "chips": ["A registry in mode BACKWARD (the default)", "v2 reads v1, v3 reads v2, v3 fails on v1",
                      "The default checks only the latest version"],
            "callout": ["insight", "Rule", "Keep old data readable with a transitive mode. A new meaning needs a new field."],
            "show": ["blank", "order", "mia", "leo", "ivy", "desk", "tray"],
            "beats": [
                {"say": "Leo reads blank 1, and Ivy reads blank 2. A year of old orders waits in the tray.",
                 "voice": "Leo reads blank one, and Ivy reads blank two. A year of old orders waits in the tray.",
                 "mark": ["tray"],
                 "notes": [["top", "each reader must cope with each writer", "plain"]]},
                {"say": "Blank 2 removes the amount, and blank 3 adds it back as text. The clerk says yes to each.",
                 "voice": "Blank two removes the amount, and blank three adds it back as text. The clerk says yes to each.",
                 "mark": ["desk"], "set": {"desk": {"down": True}},
                 "notes": [["top", "v2 reads v1: yes, v3 reads v2: yes", "mint"]]},
                {"say": "But blank 3 cannot read the old orders. The default mode compares only with the last blank.",
                 "voice": "But blank three cannot read the old orders. The default mode compares only with the last blank.",
                 "mark": ["tray"],
                 "notes": [["top", "STRING not compatible with INT", "danger"]]},
                {"say": "So the clerk uses the transitive mode, and refuses blank 3. The clerk checks shapes, not meaning.",
                 "voice": "So the clerk uses the transitive mode, and refuses blank three. The clerk checks shapes, not meaning.",
                 "mark": ["desk"],
                 "notes": [["top", "BACKWARD_TRANSITIVE refuses v3", "mint"]]},
                {"say": "The menu changes again, and each cook reads each order. Which mode guards the topic in your code?",
                 "mark": ["order"], "move": [[M_O, "write", 0], [O_L, "msg", 1400], [O_I, "msg", 1600]],
                 "notes": [["top", "which mode guards your topic?", "mint"]]},
            ],
        },
    ],
}
