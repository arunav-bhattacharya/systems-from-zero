"""The stage of lesson repl-03: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee shop notebook with copies at two branches, r1 and r2. Your payments app reads at a branch.
2. The people: Anna, the head clerk who writes; Mia, a coffee shop owner who refunds a payment; Leo, a support agent
   who keeps a payment page open.
3. The stake: Mia refunds pay-41, her page reloads from r1, the refund is not there, and she taps Refund again.
4. The search: the last line of each branch against the line of your own change (or of the newest thing you saw).
5. The first fix that fails: a small lag, or sticky routing to one branch. Both make the surprise rare, and a sticky
   branch that dies sends the reader back in time.
6. The turn: a bookmark at the line of your change, plus the highest line you saw: read at a branch only at or past it.
   Lines that depend on each other go in one notebook.
7. The return: Mia's page reloads, and her refund is there. In your code: does each read carry a position?

The picture is the analogy of the lesson (brief/retrofit/repl-03.md and the key "analogy"): the café notebook with
copies at two branches, and a bookmark at the line of your last change. The course uses the bookmark for a saved
position (keyset cursor). The bookmark is a new object, site/stage/things-sfz-repl01.js. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's notebook, Anna, the bookmark and the reader (Mia
or Leo) are on the centre line, from the back to the front. The two branch desks are a mirror pair with links from
Anna along u = -4 and v = 4, and from the reader along v = -7 and u = 7. In chapter 4 a second notebook comes in on
v = -7, with a link to r1, and the branch copies step aside.
"""

A_1, A_2, R_1, R_2, L_1, L_2, B_1 = "a1", "a2", "m1", "m2", "l1", "l2", "b1"   # Anna, Mia and Leo to r1 and r2; notebook 2 to r1

BASE = ["book", "anna", "r1", "r2", "l1", "l2"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna, the head clerk, stands at the back in front of the open notebook. Two "
           "branch desks, r1 on the left and r2 on the right, face her as a mirror pair. A copy of the notebook lies "
           "behind each desk. A red bookmark on a small board stands in the middle, and a reader stands at the front.",
    "legend": [["a line that Anna sends", "msg"], ["a read", "req"], ["the answer of a branch", "back"]],
    "view": {"wide": [-350, -176, 700, 374], "phone": [-170, -218, 340, 404]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 134]},
        "right": {"wide": [218, -72], "phone": [0, 165]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-9, 9], "name": "Anna's notebook", "tag": "over",
                 "opts": {"rows": 6, "fresh": False}},
        "anna": {"kind": "Person", "at": [-4, 4], "phone": [-6, 6], "name": "Anna, head clerk",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "r1": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-6, -3], "name": "Branch r1",
               "opts": {"sign": "r1", "skin": "deep", "hair": "#1f1a17"}},
        "r2": {"kind": "ServiceDesk", "at": [7, 4], "phone": [3, 6], "name": "Branch r2",
               "opts": {"sign": "r2", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "l1": {"kind": "Ledger", "at": [-6, -11], "phone": None, "opts": {"rows": 5, "fresh": False}},
        "l2": {"kind": "Ledger", "at": [11, 6], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "mark": {"kind": "Bookmark", "at": [3, -3], "phone": [0, 0], "name": "Bookmark",
                 "opts": {"text": "2"}},
        "mia": {"kind": "Person", "at": [7, -7], "phone": [3, -3], "name": "Mia",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "light",
                         "hair": "#a0703c"}},
        "leo": {"kind": "Person", "at": [7, -7], "phone": [3, -3], "name": "Leo",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "laptop", "skin": "mid",
                         "hair": "#3b2a20"}},
        "book2": {"kind": "Ledger", "at": [-8, -7], "phone": [-6, 1], "name": "Notebook 2", "tag": "over",
                  "opts": {"rows": 4, "fresh": False}},
    },
    "links": {
        A_1: ["anna", "r1", {"heads": "end"}],
        A_2: ["anna", "r2", {"heads": "end"}],
        R_1: ["mia", "r1", {"heads": "both"}],
        R_2: ["mia", "r2", {"heads": "both"}],
        L_1: ["leo", "r1", {"heads": "both"}],
        L_2: ["leo", "r2", {"heads": "both"}],
        B_1: ["book2", "r1", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: followers lag, with no limit
            "part": 0,
            "title": "Branch r2 shows pay-15 one second late",
            "chips": ["Asynchronous followers r1 and r2", "At 2,000 ms: leader 20, r1 19, r2 11",
                      "Nothing limits the lag"],
            "show": BASE,
            "links": {R_1: "hide", R_2: "hide", B_1: "hide"},
            "beats": [
                {"say": "Anna writes a payment every 100 ms. Branch r1 copies 20 ms behind her, and branch r2 900 ms behind.",
                 "voice": "Anna writes a payment every one hundred milliseconds. Branch R one copies twenty milliseconds behind her, and branch R two nine hundred milliseconds behind.",
                 "mark": ["r1", "r2"], "move": [[A_1, "msg", 0], [A_2, "msg", 0], [A_1, "msg", 900], [A_2, "msg", 900]],
                 "notes": [["left", "r1: 20 ms behind", "plain"], ["right", "r2: 900 ms behind", "plain"]]},
                {"say": "At 2,000 ms, Anna is at line 20, r1 at 19, and r2 at 11.",
                 "voice": "At two thousand milliseconds, Anna is at line twenty, R one at nineteen, and R two at eleven.",
                 "mark": ["r2"], "set": {"book": {"rows": 9}, "l1": {"rows": 8}, "l2": {"rows": 4}},
                 "notes": [["left", "r1: line 19", "plain"], ["right", "r2: line 11", "danger"]]},
                {"say": "Branch r2 shows `pay-15` at 2,500 ms, one second after Anna wrote it.",
                 "voice": "Branch R two shows pay fifteen at two thousand five hundred milliseconds, one second after Anna wrote it.",
                 "mark": ["r2"], "move": [[A_2, "msg", 0]],
                 "notes": [["right", "pay-15: written 1,500 ms, seen 2,500", "danger"]]},
                {"say": "When the writes stop, both reach line 20. That is eventual consistency.",
                 "voice": "When the writes stop, both reach line twenty. That is eventual consistency.",
                 "mark": ["r1", "r2"], "set": {"l1": {"rows": 9}, "l2": {"rows": 9}},
                 "notes": [["left", "r1: line 20", "mint"], ["right", "r2: line 20", "mint"]]},
                {"say": "An old sales total surprises nobody. But what if the reader knows of something newer?",
                 "mark": ["book"],
                 "notes": [["top", "stale is fine, until you know better", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: read your own writes, with a bookmark
            "part": 1,
            "title": "Mia's bookmark keeps her refund in view",
            "chips": ["`pg_last_wal_replay_lsn() >= token`", "Replayed to 0/4000000, below 0/4004030",
                      "The token must follow the user"],
            "callout": ["insight", "Rule", "Carry the position, and refuse a copy below it."],
            "show": BASE + ["mia"],
            "set": {"book": {"rows": 9}, "l1": {"rows": 7}, "l2": {"rows": 6}},
            "links": {R_2: "hide", B_1: "hide"},
            "beats": [
                {"say": "Mia refunds `pay-41` at 1,000 ms. Her page reloads from r1, 300 ms behind.",
                 "voice": "Mia refunds pay forty-one at one thousand milliseconds. Her page reloads from R one, three hundred milliseconds behind.",
                 "mark": ["mia"], "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]],
                 "notes": [["top", "refund of pay-41: committed", "sand"]]},
                {"say": "The list is empty, so Mia taps Refund again. An idempotency key stops the second one.",
                 "mark": ["r1"],
                 "notes": [["left", "r1: no refund yet", "danger"]]},
                {"say": "So Mia keeps a bookmark at the line of her change: a log position in her session.",
                 "mark": ["mark"], "add": ["mark"],
                 "notes": [["top", "the token: pg_current_wal_lsn()", "sand"]]},
                {"say": "Before a read, the router compares the branch with the bookmark. A standby replayed to `0/4000000`, below `0/4004030`: false.",
                 "voice": "Before a read, the router compares the branch with the bookmark. A standby had not replayed her write yet: false.",
                 "mark": ["r1"], "set": {"mark": {"bad": True}},
                 "notes": [["left", "has_my_write: f", "danger"]]},
                {"say": "After the replay resumed, the next read showed it. But can a page move back on its own?",
                 "mark": ["mark"], "set": {"mark": {"bad": False, "fresh": True}}, "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]],
                 "notes": [["left", "r1: refund 7 is there", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: monotonic reads
            "part": 2,
            "title": "Leo watches pay-9 go back in time",
            "chips": ["Sticky routing, or the highest position", "6 reloads went back in time 3 times",
                      "A sticky branch dies, and time goes back"],
            "show": BASE + ["leo", "mark"],
            "set": {"book": {"rows": 9}, "l1": {"rows": 7}, "l2": {"rows": 5}, "mark": {"text": "2"}},
            "links": {B_1: "hide"},
            "beats": [
                {"say": "Leo, a support agent, reloads `pay-9` every 50 ms. Branches r1 and r2 answer in turn.",
                 "voice": "Leo, a support agent, reloads pay nine every fifty milliseconds. Branches R one and R two answer in turn.",
                 "mark": ["leo"], "move": [[L_1, "req", 0], [L_1, "back", 700, "back"], [L_2, "req", 1100], [L_2, "back", 1800, "back"]]},
                {"say": "At 1,100 ms, r1 says captured. At 1,150 ms, r2 says authorized.",
                 "voice": "At one thousand one hundred milliseconds, R one says captured. At one thousand one hundred fifty milliseconds, R two says authorized.",
                 "mark": ["r1", "r2"],
                 "notes": [["left", "r1, line 2: captured", "plain"], ["right", "r2, line 1: authorized", "danger"]]},
                {"say": "Six reloads went back in time 3 times. Leo can capture the payment a second time.",
                 "voice": "Six reloads went back in time three times. Leo can capture the payment a second time.",
                 "mark": ["leo"],
                 "notes": [["top", "went back 3 times", "danger"]]},
                {"say": "Sticky routing helps until its branch dies. So the bookmark also keeps the highest line that Leo saw.",
                 "mark": ["mark"], "set": {"mark": {"text": "2"}},
                 "notes": [["top", "never below the highest position seen", "sand"]]},
                {"say": "No branch below it answers him: 0 steps back. That is monotonic reads.",
                 "voice": "No branch below it answers him: zero steps back. That is monotonic reads.",
                 "mark": ["r1"], "set": {"mark": {"fresh": True}}, "links": {L_2: "dashed"},
                 "move": [[L_1, "req", 0], [L_1, "back", 700, "back"]],
                 "notes": [["top", "went back 0 times", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: consistent prefix; back to the first scene
            "part": 3,
            "title": "A capture shows before its authorization",
            "chips": ["Split the shards by payment id", "700 captures with no authorization",
                      "Two logs copied apart"],
            "show": ["book", "anna", "r1", "r2", "l2", "leo", "book2"],
            "set": {"book": {"rows": 9}, "l1": {"rows": 5}, "l2": {"rows": 5}},
            "links": {A_1: "hide"},
            "beats": [
                {"say": "Now captures go to a second notebook. Branch r1 copies it 20 ms behind; r2 copies Anna, 400 ms.",
                 "voice": "Now captures go to a second notebook. Branch R one copies it twenty milliseconds behind; R two copies Anna, four hundred.",
                 "mark": ["book2"], "move": [[B_1, "msg", 0], [A_2, "msg", 0]],
                 "notes": [["left", "r1: captures, 20 ms behind", "plain"], ["right", "r2: authorizations, 400 ms", "plain"]]},
                {"say": "Leo's fraud dashboard reads both. At 100 ms, it shows `pay-1` captured, not authorized.",
                 "voice": "Leo's fraud dashboard reads both. At one hundred milliseconds, it shows pay one captured, not authorized.",
                 "mark": ["leo"], "move": [[L_1, "req", 0], [L_2, "req", 0], [L_1, "back", 700, "back"], [L_2, "back", 700, "back"]],
                 "notes": [["top", "pay-1: captured, not authorized", "danger"]]},
                {"say": "In 201 refreshes, it saw 700 captures with no authorization. Split by payment id, it saw 0.",
                 "voice": "In two hundred one refreshes, it saw seven hundred captures with no authorization. Split by payment id, it saw zero.",
                 "mark": ["book2", "book"],
                 "notes": [["top", "by event: 700; by payment id: 0", "plain"]]},
                {"say": "So keep each payment in one notebook. In Kafka, the payment id is the key.",
                 "mark": ["book"], "remove": ["book2"], "add": ["l1"], "links": {A_1: "solid", B_1: "hide"},
                 "notes": [["top", "one payment, one log, one order", "mint"]]},
                {"say": "Back at the first reload, Mia sees her refund. Does each read in your code carry a position?",
                 "mark": ["mia"], "add": ["mia", "mark"], "remove": ["leo"], "set": {"mark": {"text": "2", "fresh": True}},
                 "links": {R_2: "hide"}, "move": [[R_1, "req", 0], [R_1, "back", 700, "back"]],
                 "notes": [["top", "the read carries a position", "mint"], ["left", "r1: refund 7 is there", "mint"]]},
            ],
        },
    ],
}
