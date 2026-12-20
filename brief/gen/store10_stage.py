"""The stage of lesson store-10: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your team's nightly report, which counts the chargebacks at shops in Amsterdam. PostgreSQL plans it as a
   map app picks a route to dinner, without driving any road.
2. The people: Ivy, who owns the report.
3. The stake: tonight the report touches 16 times more pages than it needs (103,172 buffers, not 6,542).
4. The search: the traffic guess at the bottom of the plan: 10 shops guessed, 1,000 real.
5. The first fix: fresh statistics (ANALYZE). One condition gets a good guess, but three conditions still multiply to
   10, because the planner treats the columns as unrelated.
6. The turn: CREATE STATISTICS tells the app that the roads fill together (degree 1), and the guess becomes 1,000. The
   limit: Amsterdam with JP is still guessed at 1,000 and returns 0.
7. The return: the next night the report reads payments one time in a hash join, 16 times fewer buffers. In your code:
   read EXPLAIN ANALYZE from the bottom up and fix the first guess that is 10 times off.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the map app
(the cost model and the statistics), the summary of past days (the statistics) and one stadium crowd that fills both
roads (correlated columns). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The map app is on the centre line at the back, and Ivy
on the centre line in front. The card of past days and the stadium crowd are a mirror pair, with links to the map app
along u = -4 and v = 4. The coins (the cost) stand on the front right.
"""

SP, CP = "sp", "cp"     # the summary of past days to the app, the crowd to the app

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. A large phone with a map app stands in the middle at the back: two roads, A and B, "
           "round a stadium. A card with a summary of past days stands on the left, and a stadium crowd stands on the "
           "right. Ivy stands in front, and stacks of coins stand on the front right.",
    "legend": [["the summary of past days", "back"], ["the real traffic", "heavy"]],
    "view": {"wide": [-350, -170, 700, 365], "phone": [-170, -180, 340, 450]},
    "slots": {
        "top": {"wide": [0, -150], "phone": [0, 240]},
        "left": {"wide": [-236, 135], "phone": [0, 182]},
        "right": {"wide": [236, -90], "phone": [0, 211]},
    },
    "things": {
        "app": {"kind": "MapPhone", "at": [-4, 4], "phone": [-5, 5], "name": "Map app: the planner", "tag": "over",
                "opts": {}},
        "ivy": {"kind": "Person", "at": [6, -6], "phone": [3, -5], "name": "Ivy",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "past": {"kind": "NoteCard", "at": [-4, -9], "phone": [-5, -3], "name": "Past days", "tag": "over",
                 "opts": {"title": "summary", "rows": ["buckets", "common", "nulls"]}},
        "crowd": {"kind": "Crowd", "at": [9, 4], "phone": [3, 5], "name": "Stadium crowd", "tag": "over",
                  "opts": {"people": 6, "face": "left"}},
        "coins": {"kind": "Coins", "at": [14, -4], "phone": [6, -2], "name": "Cost", "opts": {"stacks": [3, 6]}},
    },
    "links": {
        SP: ["past", "app", {"heads": "end"}],
        CP: ["crowd", "app", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: each plan gets a price (the stake)
            "part": 0,
            "title": "Each route gets a price before it runs",
            "chips": ["`EXPLAIN` and its `cost=`", "6,370 pages and 1,000,000 rows: 16,370",
                      "A wrong row guess gives a wrong price"],
            "show": ["app", "ivy", "past", "crowd", "coins"],
            "links": {SP: "hide", CP: "hide"},
            "set": {"app": {"route": "", "jam": "", "crowd": False}, "coins": {"stacks": [3, 6]}},
            "beats": [
                {"say": "Ivy's nightly report counts chargebacks at shops in Amsterdam. Tonight it touches 16 times more pages than it needs.",
                 "voice": "Ivy's nightly report counts chargebacks at shops in Amsterdam. Tonight it touches sixteen times more pages than it needs.",
                 "mark": ["ivy"],
                 "notes": [["top", "the same count, 16 times the pages", "danger"]]},
                {"say": "PostgreSQL plans it the way a map app picks a route to dinner. It prices 72 plans and drives none.",
                 "voice": "Postgres plans it the way a map app picks a route to dinner. It prices seventy-two plans and drives none.",
                 "mark": ["app"],
                 "notes": [["top", "72 plans, each with a price", "sand"]]},
                {"say": "The length of a road is pages and rows. The full scan of `payments` costs 16,370.",
                 "voice": "The length of a road is pages and rows. The full scan of payments costs sixteen thousand three hundred seventy.",
                 "mark": ["coins"],
                 "notes": [["left", "cost=0.00..16370.00", "plain"]]},
                {"say": "The rows that come out of a filter are a guess. In the code, that guess is the cardinality estimate.",
                 "mark": ["app"], "set": {"app": {"jam": "both"}},
                 "notes": [["top", "the traffic guess: the row estimate", "sand"]]},
                {"say": "So where does the app get its traffic guess?",
                 "mark": ["past"], "links": {SP: "solid"}},
            ],
        },
        {   # chapter 2, part 2: the guess comes from a summary of past days
            "part": 1,
            "title": "A summary of past days gives the guess",
            "chips": ["`ANALYZE` and the view `pg_stats`", "30,000 rows in the sample",
                      "An even spread: 20 times too low"],
            "show": ["app", "ivy", "past", "crowd", "coins"],
            "links": {CP: "hide"},
            "set": {"app": {"route": "", "jam": "", "crowd": False}, "coins": {"stacks": [3, 6]}},
            "beats": [
                {"say": "The app guesses traffic from a summary of past days. `ANALYZE` makes that summary from 30,000 rows.",
                 "voice": "The app guesses traffic from a summary of past days. Analyze makes that summary from thirty thousand rows.",
                 "mark": ["past"], "move": [[SP, "back", 0], [SP, "back", 600]],
                 "notes": [["left", "a sample of 30,000 rows", "plain"]]},
                {"say": "With only the smallest and the largest amount, the guess for payments under 10.00 is 10,000. The real count is about 20 times higher.",
                 "voice": "With only the smallest and the largest amount, the guess for payments under ten is ten thousand. The real count is about twenty times higher.",
                 "mark": ["app"], "set": {"app": {"jam": "a"}},
                 "notes": [["top", "an even spread: 10,000, real 215,410", "danger"]]},
                {"say": "So the summary keeps 100 buckets, each with 1% of the rows. Now the guess comes close to the real count.",
                 "voice": "So the summary keeps one hundred buckets, each with one percent of the rows. Now the guess comes close to the real count.",
                 "mark": ["past"], "set": {"app": {"jam": ""}},
                 "notes": [["top", "a histogram: 217,016 against 215,410", "mint"]]},
                {"say": "For an equal sign, Amsterdam has a share of 0.1. The guess is 1,000, and the run returned 1,000.",
                 "voice": "For an equal sign, Amsterdam has a share of zero point one. The guess is one thousand, and the run returned one thousand.",
                 "mark": ["past"],
                 "notes": [["left", "MCV list: Amsterdam has 0.1", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: correlated columns, the first fix that fails, and CREATE STATISTICS
            "part": 2,
            "title": "Three conditions: guessed 10, real 1,000",
            "chips": ["`CREATE STATISTICS ... (dependencies)`", "Guesses 1,000, 100, 10; each real 1,000",
                      "Amsterdam with JP: guessed 1,000, got 0"],
            "callout": ["warn", "Rule", "Fix the guess before you force a plan."],
            "show": ["app", "ivy", "past", "crowd", "coins"],
            "set": {"app": {"route": "", "jam": "", "crowd": False}, "coins": {"stacks": [3, 6]}},
            "beats": [
                {"say": "The screen sends Amsterdam, NL and EUR. PostgreSQL multiplies 0.1 three times and expects 10 shops.",
                 "voice": "The screen sends Amsterdam, N L and E U R. Postgres multiplies zero point one three times and expects ten shops.",
                 "mark": ["app"],
                 "notes": [["top", "0.1 x 0.1 x 0.1: 10 shops", "danger"]]},
                {"say": "But each Amsterdam shop is in NL and takes EUR. Like one crowd on two roads, the three go together.",
                 "voice": "But each Amsterdam shop is in N L and takes E U R. Like one crowd on two roads, the three go together.",
                 "mark": ["crowd"], "set": {"app": {"crowd": True, "jam": "both"}},
                 "move": [[CP, "heavy", 0], [CP, "heavy", 500]],
                 "notes": [["right", "correlated columns", "sand"]]},
                {"say": "Fresh statistics do not help. One condition guessed 1,000, three guessed 10.",
                 "voice": "Fresh statistics do not help. One condition guessed one thousand, three guessed ten.",
                 "mark": ["past"], "set": {"app": {"crowd": True, "jam": "both"}},
                 "notes": [["left", "1, 2, 3 conditions: 1,000, 100, 10", "danger"]]},
                {"say": "`CREATE STATISTICS` measures which columns go together. Each degree was 1.000000, so the guess became 1,000.",
                 "voice": "Create statistics measures which columns go together. Each degree was one, so the guess became one thousand.",
                 "mark": ["past"], "set": {"app": {"crowd": True, "jam": ""}}, "move": [[SP, "back", 0]],
                 "notes": [["left", "dependencies: the guess is 1,000", "mint"]]},
                {"say": "It trusts the pair. Amsterdam with JP was guessed at 1,000 and got 0.",
                 "voice": "It trusts the pair. Amsterdam with J P was guessed at one thousand and got zero.",
                 "mark": ["past"],
                 "notes": [["top", "Amsterdam AND JP: 1,000 guessed, 0 real", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the join order is the best plan for the guesses; back to the first scene
            "part": 3,
            "title": "Right guess, right route: 16 times fewer",
            "chips": ["Dynamic programming over join orders", "103,172 buffers, then 6,542",
                      "A slow plan: check the guesses first"],
            "callout": ["insight", "Rule", "Read EXPLAIN ANALYZE from the bottom up, and fix the first guess that is 10 times off."],
            "show": ["app", "ivy", "past", "crowd", "coins"],
            "links": {CP: "hide"},
            "set": {"app": {"route": "", "jam": "", "crowd": False}, "coins": {"stacks": [3, 6]}},
            "beats": [
                {"say": "With 10 shops guessed, the app picks the short road: a nested loop with 1,000 index scans.",
                 "voice": "With ten shops guessed, the app picks the short road: a nested loop with one thousand index scans.",
                 "mark": ["app"], "set": {"app": {"route": "a"}},
                 "notes": [["top", "the best plan for the wrong numbers", "danger"]]},
                {"say": "It touched 103,172 buffers. In the code, the search finds the best plan for each group of tables.",
                 "voice": "It touched one hundred three thousand one hundred seventy-two buffers. In the code, the search finds the best plan for each group of tables.",
                 "mark": ["coins"], "set": {"app": {"route": "a"}, "coins": {"stacks": [10, 10]}},
                 "notes": [["left", "103,172 buffers", "danger"]]},
                {"say": "With the statistics, it expects 1,000 shops. It reads `payments` one time in a hash join: 6,542 buffers.",
                 "voice": "With the statistics, it expects one thousand shops. It reads payments one time in a hash join: six thousand five hundred forty-two buffers.",
                 "mark": ["app"], "set": {"app": {"route": "b"}, "coins": {"stacks": [1, 1]}},
                 "move": [[SP, "back", 0]],
                 "notes": [["left", "6,542 buffers, 16 times fewer", "mint"]]},
                {"say": "The next night, Ivy's report reads 16 times fewer pages. Where is the first wrong guess in your slow plan?",
                 "voice": "The next night, Ivy's report reads sixteen times fewer pages. Where is the first wrong guess in your slow plan?",
                 "mark": ["ivy"], "set": {"app": {"route": "b"}, "coins": {"stacks": [1, 1]}},
                 "notes": [["top", "rows= against actual rows=", "mint"]]},
            ],
        },
    ],
}
