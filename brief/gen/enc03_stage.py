"""The stage of lesson enc-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/enc03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your town crosses the river on one old bridge, and traffic runs all day. The bridge must be replaced
   with no day of closed roads.
2. The people: Nina, the engineer, plans the change (you, with your migration). Ben drives with the old map (a v1
   instance), and Ivy drives with the new map (a v2 instance).
3. The stake: during the change both maps are on the road. One wrong step strands a driver, or quietly writes a
   wrong amount.
4. The search: one crossing at a time during the change: who drives with which map, and what each one writes.
5. The first fix: change the bridge in place in one night (a rename, or a type change in place). Ben's old map gets
   an error, or his 40 euros become 40 cents with no error. Knight Capital gave an old flag a new meaning.
6. The turn: build the new bridge beside the old one, move the traffic lane by lane, copy the values when the last
   old map is gone, and take the old bridge down last (expand and contract). Close the bridge only with a time limit.
7. The return: the new bridge carries all the traffic, and the old one is gone. In your code: which ALTER runs with
   no lock timeout?

The picture is the analogy of the lesson (brief/retrofit/enc-03.md), the picture of the video `expand-contract`:
the old bridge is the column `amount`, the new bridge is `amount_minor`, and the drivers are the instances. The
picture breaks on the values: a bridge keeps no cars, so a truck must copy the values across (the backfill). Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The two bridges run along U, side by side about the
centre line: the old one in front, the new one behind it. Ben comes to the old bridge from the left through the
barrier of the crew, and Ivy comes from the right front. The backfill truck stands at the right end of the new
bridge, Nina stands at the back on the centre line, and the hourglass is on the centre line at the front.
"""

B_O, I_O, T_N = "bo", "io", "tn"   # Ben to the old bridge, Ivy to the old bridge, the truck to the new bridge

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric river with two bridges side by side. The old bridge is in front, and the new bridge is "
           "behind it. Ben's car comes to the old bridge from the left, through a barrier with a guard house. Ivy's "
           "car comes from the right. A truck stands at the right end of the new bridge. Nina, the engineer, stands "
           "at the back, and an hourglass stands at the front.",
    "legend": [["a car that writes or reads a row", "req"], ["the backfill copies values", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
    },
    "things": {
        "oldb": {"kind": "Bridge", "at": [0, -2], "phone": [1, 1], "name": "Old bridge: amount"},
        "newb": {"kind": "Bridge", "at": [0, 6], "phone": [-7, 9], "name": "New bridge: amount_minor", "tag": "over"},
        "ben": {"kind": "Car", "at": [-12, -2], "phone": [-8, 1], "name": "Ben, v1",
                "opts": {"mat": "blue", "dir": 1}},
        "ivy": {"kind": "Car", "at": [12, -2], "phone": [9, 1], "name": "Ivy, v2",
                "opts": {"mat": "orange", "dir": -1}},
        "bar": {"kind": "BorderBar", "at": [-8, -2], "phone": [-5, 1], "name": "The crew",
                "opts": {"sign": "crew", "open": True}},
        "truck": {"kind": "LoadTruck", "at": [-11, 6], "phone": [-13, 9], "name": "Backfill",
                  "opts": {"load": "box", "fill": 3}},
        "nina": {"kind": "Person", "at": [8, 8], "phone": None, "name": "Nina",
                 "opts": {"role": "engineer", "face": "right", "hold": "none", "skin": "mid", "hair": "#2b211c"}},
        "glass": {"kind": "Hourglass", "at": [6, -8], "phone": [6, -4], "name": "8 s"},
    },
    "links": {
        B_O: ["ben", "oldb", {"heads": "end"}],
        I_O: ["ivy", "oldb", {"heads": "end"}],
        T_N: ["truck", "newb", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: two versions on one bridge
            "part": 0,
            "title": "Ben has the old map and Ivy the new one, on one bridge",
            "chips": ["A rolling upgrade runs v1 and v2 together", "v2 writes a row, and v1 reads it",
                      "A volatile default rewrites the table"],
            "show": ["oldb", "ben", "ivy", "bar", "nina"],
            "beats": [
                {"say": "Your town has one old bridge. Nina must replace it, and the traffic never stops.",
                 "mark": ["oldb"],
                 "notes": [["top", "the old bridge: the column amount", "sand"]]},
                {"say": "Ben drives with the old map, and Ivy with the new one. In the code, they are v1 and v2.",
                 "voice": "Ben drives with the old map, and Ivy with the new one. In the code, they are version one and version two.",
                 "mark": ["ben", "ivy"], "move": [[B_O, "req", 0], [I_O, "req", 400]]},
                {"say": "Ivy writes a row, and Ben reads it one second later. Each row keeps the shape that wrote it.",
                 "mark": ["oldb"], "move": [[I_O, "req", 0], [B_O, "req", 1000]],
                 "notes": [["top", "old rows stay in the shape that wrote them", "plain"]]},
                {"say": "A constant default took 0.4 to 0.6 ms. A volatile default rewrote the table: a new file of 65 MB.",
                 "voice": "A constant default took less than one millisecond. A volatile default rewrote the table into a new file.",
                 "mark": ["oldb"],
                 "notes": [["top", "525 to 534 ms for 1,000,000 rows", "danger"]]},
                {"say": "No default changes what a value means. And what does Ben do with an unknown field?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 2, part 2: old code saves the record back
            "part": 1,
            "title": "Ben saves the settings back and drops the new language",
            "chips": ["A v1 data class: read, copy, write back", "At 90% v2, 41.2% of languages are lost",
                      "Nothing logs the loss"],
            "show": ["oldb", "ben", "ivy", "bar", "nina"],
            "beats": [
                {"say": "Ivy sets the language of a shop on the new screen. Then Ben changes the status of that shop.",
                 "mark": ["ivy"], "move": [[I_O, "req", 0], [B_O, "req", 1200]]},
                {"say": "Ben reads the settings into his old class, which has no language. He writes the record back without it.",
                 "mark": ["ben"],
                 "notes": [["top", "preferredLanguage: gone, and no log", "danger"]]},
                {"say": "Each shop gets 5 status updates. With 90% on v2, 41.2% of languages were lost.",
                 "voice": "Each shop gets five status updates. With ninety percent on version two, forty-one point two percent of languages were lost.",
                 "mark": ["oldb"],
                 "notes": [["top", "lost at 90% v2: 41.2%", "danger"]]},
                {"say": "So Ben changes only the status and keeps the rest. The tree code lost nothing.",
                 "mark": ["ben"],
                 "notes": [["top", "tree code: 0.0% lost", "mint"]]},
                {"say": "But a field can also get a new meaning while old code still reads it.",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: Knight Capital, and a type change in place
            "part": 2,
            "title": "One server kept the old map, and a reused flag cost $460 million",
            "chips": ["A flag reused for new code", "Seven servers ran RLP, one ran Power Peg",
                      "In place: 40 euros now read as 40 cents"],
            "show": ["oldb", "ben", "ivy", "bar", "nina"],
            "beats": [
                {"say": "In 2012, Knight Capital reused a flag that once switched on old code, Power Peg.",
                 "voice": "In twenty twelve, Knight Capital reused a flag that once switched on old code, Power Peg.",
                 "mark": ["ivy"]},
                {"say": "A technician missed one of eight servers. Like Ben, it still had the old map.",
                 "mark": ["ben"]},
                {"say": "Seven servers ran the new code, and the eighth sent orders without end. Knight lost more than $460 million in about 45 minutes.",
                 "voice": "Seven servers ran the new code, and the eighth sent orders without end. Knight lost over four hundred sixty million dollars in about forty-five minutes.",
                 "mark": ["ben"], "move": [[B_O, "req", 0], [B_O, "req", 500], [B_O, "req", 1000]],
                 "notes": [["top", "one server of eight on old code", "danger"]]},
                {"say": "A table has the same trap. Ben inserted 40.00 into a column that now holds cents.",
                 "voice": "A table has the same trap. Ben inserted forty euros into a column that now holds cents.",
                 "mark": ["oldb"], "move": [[B_O, "req", 0]]},
                {"say": "The table stored 40, now 40 cents, and nothing failed. How can Nina change a bridge safely?",
                 "voice": "The table stored forty, now forty cents, and nothing failed. How can Nina change a bridge safely?",
                 "mark": ["oldb"],
                 "notes": [["top", "refund 2: 40, now 40 cents", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: expand, migrate, contract
            "part": 3,
            "title": "Nina builds the new bridge beside the old, then removes the old",
            "chips": ["Expand, migrate, contract", "v2 writes both columns, v3 reads the new one",
                      "An early backfill leaves stale rows"],
            "callout": ["insight", "Rule", "Make each step work with the version before it and the version after it."],
            "show": ["oldb", "ben", "ivy", "bar", "nina"],
            "beats": [
                {"say": "A rename in one night breaks the old map: the v1 insert failed with SQLSTATE 42703.",
                 "voice": "A rename in one night breaks the old map: the version one insert failed.",
                 "mark": ["ben"], "move": [[B_O, "req", 0]],
                 "notes": [["top", "column \"amount\" ... does not exist", "danger"]]},
                {"say": "So Nina builds a new bridge beside the old one: the column `amount_minor`. Ivy writes to both.",
                 "voice": "So Nina builds a new bridge beside the old one: the column amount minor. Ivy writes to both.",
                 "mark": ["newb"], "add": ["newb"],
                 "notes": [["top", "expand: ADD COLUMN amount_minor bigint", "mint"]]},
                {"say": "After the last v1 instance stops, a truck copies the values across in batches. That is the backfill.",
                 "voice": "After the last old instance stops, a truck copies the values across in batches. That is the backfill.",
                 "mark": ["truck"], "add": ["truck"], "dim": ["ben"], "move": [[T_N, "write", 0], [T_N, "write", 700]]},
                {"say": "v3 reads the new bridge and still checks the old one. That shadow read counts each difference.",
                 "voice": "Version three reads the new bridge and still checks the old one. That shadow read counts each difference.",
                 "mark": ["newb"], "dim": ["ben"]},
                {"say": "When no version names `amount`, Nina drops it. But even a new lane closes the bridge.",
                 "voice": "When no version names the old column, Nina drops it. But even a new lane closes the bridge.",
                 "mark": ["oldb"], "dim": ["ben"],
                 "notes": [["top", "contract: DROP the old column last", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the lock queue; back to the first scene
            "part": 4,
            "title": "A slow truck holds the bridge, and the closed bar stops each car",
            "chips": ["`ALTER TABLE` waits for its lock", "A plain `SELECT` waits behind the `ALTER`",
                      "With no `lock_timeout`, each read stops"],
            "callout": ["warn", "Rule", "Set lock_timeout before each ALTER TABLE on a busy table."],
            "show": ["oldb", "newb", "ben", "ivy", "bar", "nina"],
            "beats": [
                {"say": "The crew needs the bridge alone for less than 1 ms. In the code, `ALTER TABLE` takes an `ACCESS EXCLUSIVE` lock.",
                 "voice": "The crew needs the bridge alone for less than one millisecond. In the code, alter table takes the strongest lock.",
                 "mark": ["bar"], "set": {"bar": {"open": False}}},
                {"say": "But a slow truck stays on the bridge for 8 seconds, so the crew waits.",
                 "voice": "But a slow truck stays on the bridge for eight seconds, so the crew waits.",
                 "mark": ["glass"], "add": ["glass"], "set": {"bar": {"open": False}},
                 "notes": [["top", "session A holds the table for 8 s", "plain"]]},
                {"say": "Ben only wants to read, and he waits behind the crew. His read took 6.01 to 6.06 seconds.",
                 "voice": "Ben only wants to read, and he waits behind the crew. His read took about six seconds.",
                 "mark": ["ben"], "set": {"bar": {"open": False}},
                 "notes": [["top", "ALTER 7.00 to 7.02 s, SELECT 6.01 to 6.06 s", "danger"]]},
                {"say": "So the crew sets a limit of 2 seconds, then steps back. The reads behind it go on.",
                 "voice": "So the crew sets a limit of two seconds, then steps back. The reads behind it go on.",
                 "mark": ["bar"], "remove": ["glass"], "move": [[B_O, "req", 0]],
                 "notes": [["top", "lock_timeout = '2s': it fails after 2.00 s", "mint"]]},
                {"say": "Later, the new bridge carries all the traffic. In your migrations, which `ALTER` runs with no lock timeout?",
                 "voice": "Later, the new bridge carries all the traffic. In your migrations, which alter runs with no lock timeout?",
                 "mark": ["newb"], "dim": ["oldb"],
                 "notes": [["top", "which ALTER has no lock_timeout?", "mint"]]},
            ],
        },
    ],
}
