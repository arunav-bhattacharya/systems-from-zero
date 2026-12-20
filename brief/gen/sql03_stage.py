"""The stage of lesson sql-03: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the cloakroom at the party of your card company. The finance team wants lists of who left which coat.
2. The people: Ben, the cloakroom clerk, who makes the lists (the database), and Kofi, a guest who brought no coat
   (customer 11, with no account).
3. The stake: forget the match rule, and each coat pairs with each guest: 296 lines, wrong and large. A guest with two
   coats is on the list two times.
4. The search: one guest from near: which coats does Ben pair with Volt Electronics?
5. The first fix that fails: a check at the end (the June rule in WHERE) drops the four guests with no coat, and NOT IN
   drops Kofi, because of one smudged ticket.
6. The turn: put the rule in the match (ON), and ask "does a match exist?" with NOT EXISTS: Kofi comes back.
7. The return: at the big party, Ben hangs a card for each guest on rails by the last digit, and each coat sends him to
   one rail: the hash join. In your code: which NOT IN reads a column that can be NULL?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the cloakroom
of a party, where guests are the left rows, coats with tickets are the right rows, and a smudged ticket is a NULL. The
rails by the last digit are the hash table (not pigeonholes, which are the mail room of found-04). The list is a
LineSheet (a table and its rows). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The list and Ben are on the centre line. The guests and
the coat rail are a mirror pair at the back, with links to Ben along v = 0 and u = 0. Kofi and the stopwatch are a
mirror pair in front, with links to Ben along u = 0 and v = 0.
"""

BG, BC, BK, BW = "bg", "bc", "bk", "bw"     # Ben and the guests, the coats, Kofi, the stopwatch

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. Ben stands behind a counter in the middle, with the coat list on a board behind him. "
           "A group of guests stands at the back left, and a coat rail with tickets on the coats stands at the back "
           "right. Kofi stands alone on the front left, and a stopwatch stands on the front right.",
    "legend": [["a guest or a coat that Ben checks", "back"], ["a pair that Ben writes down", "write"],
               ["a check of many pairs", "heavy"]],
    "view": {"wide": [-350, -258, 700, 472], "phone": [-170, -215, 340, 480]},
    "slots": {
        "top": {"wide": [0, -236], "phone": [0, 247]},
        "left": {"wide": [-215, -150], "phone": [0, 185]},
        "right": {"wide": [215, -150], "phone": [0, 216]},
    },
    "things": {
        "list": {"kind": "LineSheet", "at": [-13, 13], "phone": [-11, 11], "name": "Coat list", "tag": "over",
                 "opts": {"title": "list", "lines": ["free", "free", "free", "free"]}},
        "ben": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Ben",
                "opts": {"sign": "cloaks", "skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "green"}},
        "guests": {"kind": "Crowd", "at": [-14, 0], "phone": [-8, 0], "name": "Guests", "tag": "over",
                   "opts": {"people": 4, "face": "right"}},
        "coats": {"kind": "CoatRail", "at": [0, 14], "phone": [0, 8], "name": "Coat rail", "tag": "over",
                  "opts": {"coats": ["navy", "red", "camel", "green"]}},
        "kofi": {"kind": "Person", "at": [0, -10], "phone": [0, -8], "name": "Kofi",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
        "watch": {"kind": "Stopwatch", "at": [10, 0], "phone": [8, 0], "name": "Stopwatch", "opts": {"value": .9}},
    },
    "links": {
        BG: ["ben", "guests", {"heads": "both"}],
        BC: ["ben", "coats", {"heads": "both"}],
        BK: ["ben", "kofi", {"heads": "both"}],
        BW: ["ben", "watch", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a join pairs rows that match (the stake)
            "part": 0,
            "title": "Each coat pairs with its owner, so Volt is on the list twice",
            "chips": ["`payments JOIN merchants ON ...`", "37 rows, and Volt Electronics two times",
                      "No `ON`: 296 rows, wrong and large"],
            "show": ["list", "ben", "guests", "coats", "kofi", "watch"],
            "links": {BK: "hide", BW: "hide"},
            "set": {"watch": {"value": 0}},
            "beats": [
                {"say": "Ben runs the cloakroom at the party of your card company. Guests are merchants, and coats are "
                        "payments.",
                 "mark": ["ben"],
                 "notes": [["left", "8 merchants", "sand"], ["right", "37 payments", "sand"]]},
                {"say": "For each guest, Ben checks each coat and writes down each pair that matches.",
                 "mark": ["guests", "coats"], "move": [[BG, "back", 0, "back"], [BC, "back", 600, "back"]]},
                {"say": "Volt Electronics left two coats, payments 17 and 18, so Volt is on the list two times.",
                 "voice": "Volt Electronics left two coats, payments seventeen and eighteen, so Volt is on the list two "
                          "times.",
                 "mark": ["list"], "set": {"list": {"lines": ["line", ["new", True], ["new", True], "free"]},
                                           "coats": {"coats": ["navy", ["red", "mark"], ["camel", "mark"], "green"]}},
                 "notes": [["top", "Volt Electronics: two rows", "plain"]]},
                {"say": "In the code, that list is an inner join. The 37 payments give 37 lines.",
                 "voice": "In the code, that list is an inner join. The thirty-seven payments give thirty-seven lines.",
                 "mark": ["list"], "set": {"list": {"lines": ["line", "line", "line", "line"]},
                                           "coats": {"coats": ["navy", "red", "camel", "green"]}},
                 "notes": [["top", "JOIN ... ON: 37 rows", "mint"]]},
                {"say": "Forget the match rule, and each coat pairs with each guest: 296 lines. Then finance wants every "
                        "merchant, coat or not.",
                 "voice": "Forget the match rule, and each coat pairs with each guest: two hundred ninety-six lines. "
                          "Then finance wants every merchant, coat or not.",
                 "mark": ["list"], "set": {"list": {"lines": ["clash", "clash", "clash", "clash"]}},
                 "notes": [["top", "CROSS JOIN: 296 rows", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: outer joins keep the rows with no partner
            "part": 1,
            "title": "The June rule in WHERE drops the four guests with no coat",
            "chips": ["`LEFT JOIN ... ON` with June in `ON`", "8 rows, then 4 with June in `WHERE`",
                      "`WHERE` turns the outer join back"],
            "show": ["list", "ben", "guests", "coats", "kofi", "watch"],
            "links": {BK: "hide", BW: "hide"},
            "set": {"watch": {"value": 0}},
            "beats": [
                {"say": "Finance wants each merchant with its June payments. Four merchants left no coat in June.",
                 "mark": ["guests"], "move": [[BG, "back", 0, "back"]],
                 "notes": [["left", "merchants 4, 6, 7 and 8: no June coat", "plain"]]},
                {"say": "Ben lists those four guests too, with a blank coat. That is a `LEFT JOIN`: 8 lines.",
                 "voice": "Ben lists those four guests too, with a blank coat. That is a left join: eight lines.",
                 "mark": ["list"], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}},
                 "move": [[BG, "write", 0]],
                 "notes": [["top", "LEFT JOIN, June in ON: 8 rows", "mint"]]},
                {"say": "Then Ben moves the June rule into a check at the end. The list drops to 4 lines.",
                 "voice": "Then Ben moves the June rule into a check at the end. The list drops to four lines.",
                 "mark": ["list"], "set": {"list": {"lines": ["line", "line", "torn", "torn"]}},
                 "notes": [["top", "June in WHERE: 4 rows, no error", "danger"]]},
                {"say": "That check runs last. For a blank coat, the June test is unknown, and WHERE keeps only true.",
                 "voice": "That check runs last. For a blank coat, the June test is unknown, and the filter keeps only "
                          "true.",
                 "mark": ["ben"],
                 "notes": [["top", "NULL >= June: unknown", "plain"]]},
                {"say": "So the June rule belongs in `ON`. Which guests brought no coat at all?",
                 "voice": "So the June rule belongs in the on clause. Which guests brought no coat at all?",
                 "mark": ["kofi"], "links": {BK: "solid"}},
            ],
        },
        {   # chapter 3, part 3: EXISTS and NOT EXISTS, and the NULL in NOT IN
            "part": 2,
            "title": "A smudged ticket makes NOT IN drop Kofi",
            "chips": ["`WHERE NOT EXISTS (SELECT 1 ...)`", "`NOT IN` returns 0 rows",
                      "One NULL in the list empties the result"],
            "callout": ["warn", "Rule", "Ask for no match with `NOT EXISTS`, not with `NOT IN` over a column that can be NULL."],
            "show": ["list", "ben", "guests", "coats", "kofi", "watch"],
            "links": {BW: "hide"},
            "set": {"list": {"lines": ["line", "line", "line", "free"]}, "watch": {"value": 0}},
            "beats": [
                {"say": "Now the guests are customers, and the coats are accounts. Kofi, customer 11, has no account.",
                 "voice": "Now the guests are customers, and the coats are accounts. Kofi, customer eleven, has no account.",
                 "mark": ["kofi"],
                 "notes": [["left", "Kofi Mensah, customer 11", "sand"]]},
                {"say": "Who brought no coat? `NOT EXISTS`, an anti join, returns Kofi.",
                 "voice": "Who brought no coat? Not exists, an anti join, returns Kofi.",
                 "mark": ["kofi"], "move": [[BK, "back", 0, "back"]],
                 "notes": [["top", "NOT EXISTS: Kofi, customer 11", "mint"]]},
                {"say": "`NOT IN` returns 0 rows. 9 of the 23 accounts have no customer, like smudged tickets.",
                 "voice": "Not in returns zero rows. Nine of the twenty-three accounts have no customer, like smudged "
                          "tickets.",
                 "mark": ["coats"],
                 "set": {"coats": {"coats": ["navy", ["red", "smudge"], "camel", ["green", "smudge"]]}},
                 "notes": [["right", "9 accounts: customer_id is NULL", "danger"]]},
                {"say": "For a smudged ticket, the test not Kofi's coat is unknown, so `NOT IN` drops Kofi.",
                 "voice": "For a smudged ticket, the test not Kofi's coat is unknown, so not in drops Kofi.",
                 "mark": ["kofi"], "dim": ["kofi"],
                 "notes": [["top", "11 <> NULL: unknown, so 0 rows", "danger"]]},
                {"say": "A clerk knows a smudged ticket is not the coat of Kofi, and `NOT IN` does not. Then the party "
                        "grows.",
                 "voice": "A clerk knows a smudged ticket is not the coat of Kofi, and not in does not. Then the party "
                          "grows.",
                 "mark": ["coats"]},
            ],
        },
        {   # chapter 4, part 4: how PostgreSQL finds the pairs; back to the first scene
            "part": 3,
            "title": "Rails by digit: the hash join takes under 0.2 s, not 17 s",
            "chips": ["`Hash Join` in `EXPLAIN`", "16.5 to 17.3 s, then 110.4 to 111.1 ms",
                      "The hash table must fit in `work_mem`"],
            "show": ["list", "ben", "guests", "coats", "kofi", "watch"],
            "links": {BK: "hide"},
            "set": {"list": {"lines": ["line", "line", "line", "line"]}, "watch": {"value": 0}},
            "beats": [
                {"say": "The big party has 1,000,478 coats and 2,500 guests. The plain loop takes 16.5 to 17.3 s.",
                 "voice": "The big party has about one million coats and two thousand five hundred guests. The plain "
                          "loop takes about seventeen seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .95}}, "move": [[BC, "heavy", 0, "back"]],
                 "notes": [["right", "plain loop: 16.5 to 17.3 s", "danger"]]},
                {"say": "With an index and a small cache, Ben takes 168.9 to 173.3 ms.",
                 "voice": "With an index and a small cache, Ben takes about one hundred seventy milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .3}},
                 "notes": [["right", "index and Memoize: 168.9 to 173.3 ms", "plain"]]},
                {"say": "Then Ben hangs a card for each guest on rails, by the last digit of the id.",
                 "mark": ["coats"], "set": {"coats": {"signs": ["0", "1", "2"]}}, "move": [[BG, "back", 0, "back"]],
                 "notes": [["top", "the hash table: 130 kB", "plain"]]},
                {"say": "Then each coat sends him to one rail. That hash join takes 110.4 to 111.1 ms.",
                 "voice": "Then each coat sends him to one rail. That hash join takes about one hundred ten "
                          "milliseconds.",
                 "mark": ["coats"], "set": {"watch": {"value": .2}}, "move": [[BC, "back", 0, "back"]],
                 "notes": [["right", "Hash Join: 110.4 to 111.1 ms", "mint"]]},
                {"say": "Next party, the lists are right and fast. Which `NOT IN` in your code reads a column that can "
                        "be NULL?",
                 "voice": "Next party, the lists are right and fast. Which not in, in your code, reads a column that can "
                          "be null?",
                 "mark": ["list"],
                 "notes": [["top", "which NOT IN reads a NULL column?", "mint"]]},
            ],
        },
    ],
}
