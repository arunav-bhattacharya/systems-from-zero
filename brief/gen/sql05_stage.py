"""The stage of lesson sql-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your order service, the evening before the fraud team wants a report: which payments are larger
   than usual?
2. The people: Omar runs the order service (the main query). Nina runs the pricing service (the subquery). Ben is
   a worker on the job queue of the same service (the last part).
3. The stake: the report must be ready in the morning, and a question that passes on test data fails on the day a
   customer gets a second amex card.
4. The search: one cart, from near: count the calls from Omar to Nina (30 calls, 1,110 rows read for 6 averages).
5. The first fix that fails: one call for each cart line (the correlated subquery). It is correct, and on the large
   data it takes about 12 hours.
6. The turn: one batch call. Nina computes the 2,500 averages in one pass and sends back a map, and Omar reads each
   line one time: 259 to 284 ms. Then the plan gets names (WITH), a stored copy is the slow way to use a name, and
   one statement with one snapshot moves the done jobs without a loss.
7. The return: the next morning the report is ready and job 2 waits for the next run. In your code: which call runs
   one time for each row?

The picture is the analogy of the lesson (brief/retrofit/sql-05.md): the N+1 calls of an order service to a pricing
service, against one batch call that returns a map. The cart lines are the payments, a call is one run of the
subquery, and the map is the hash table of the join. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar is on the centre line, the cart and Nina's
desk are a mirror pair with links along u = -4 and v = 4, and the map stands at the front on the centre line, with
links to the cart (v = -7) and to Nina (u = 7). Omar's plan card stands behind the cart, and the stored copy behind
Nina, as a mirror pair. In the last part the jobs table takes the place of the cart, the archive the place of
Nina, and Ben the place of the map.
"""

C_O, O_N, N_M, C_M = "co", "on", "nm", "cm"      # cart-Omar, Omar-Nina, Nina-map, cart-map
J_O, O_A, B_J = "jo", "oa", "bj"                  # jobs-Omar, Omar-archive, Ben-jobs
MAIN = [C_O, O_N, N_M, C_M]
JOBS = [J_O, O_A, B_J]
hide = lambda ids: {k: "hide" for k in ids}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Omar of the order service stands in the middle. On the left lies the cart, a table "
           "of payments. On the right, Nina sits at the pricing desk. At the front, between the cart and Nina, stands a "
           "sorting rack: the price map of a batch call. A card with Omar's plan stands behind the cart, and a "
           "filing cabinet with a stored copy stands behind Nina.",
    "legend": [["a call to the pricing desk", "msg"], ["an answer", "back"], ["a job row that moves", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 470]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 206]},
        "right": {"wide": [218, -72], "phone": [0, 236]},
    },
    "things": {
        "omar": {"kind": "Person", "at": [-4, 4], "phone": [-6, 6], "name": "Omar, orders",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "cart": {"kind": "Table", "at": [-4, -7], "phone": [-6, -1], "name": "Cart",
                 "opts": {"rows": 3, "cols": 2}},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [1, 6], "name": "Nina, pricing",
                 "opts": {"sign": "pricing", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "map": {"kind": "Trays", "at": [7, -7], "phone": [1, -1], "name": "Price map",
                "opts": {"bins": [{"n": 2}, {"n": 3}, {"n": 1}, {"n": 2}, {"n": 3}, {"n": 2}]}},
        "plan": {"kind": "NoteCard", "at": [-12, -6], "phone": [3, -8], "name": "Omar's plan",
                 "opts": {"title": "WITH", "rows": ["volume", "total", "share"]}},
        "copy": {"kind": "Cabinet", "at": [6, 12], "phone": [8, -3], "name": "Stored copy"},
        "jobs": {"kind": "Table", "at": [-4, -7], "phone": [-6, -1], "name": "jobs",
                 "opts": {"rows": 4, "cols": 2, "status": ["ok", "", "", "ok"]}},
        "arch": {"kind": "Table", "at": [7, 4], "phone": [1, 6], "name": "jobs_archive",
                 "opts": {"rows": 4, "cols": 2, "status": ["", "", "", ""]}},
        "ben": {"kind": "Person", "at": [7, -7], "phone": [1, -1], "name": "Ben, worker",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
    },
    "links": {
        C_O: ["cart", "omar", {"heads": "both"}],
        O_N: ["omar", "nina", {"heads": "both"}],
        N_M: ["nina", "map", {"heads": "end"}],
        C_M: ["cart", "map", {"heads": "both"}],
        J_O: ["jobs", "omar", {"heads": "both"}],
        O_A: ["omar", "arch", {"heads": "end"}],
        B_J: ["ben", "jobs", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one question before the loop, and the shape of its answer
            "part": 0,
            "title": "One question before the loop, with an answer of the right shape",
            "chips": ["`amount_minor > (SELECT avg(...))`", "It runs one time: an InitPlan",
                      "Two rows where one value goes fail"],
            "show": ["omar", "cart", "nina"],
            "links": hide([N_M, C_M] + JOBS),
            "beats": [
                {"say": "It is the evening before the fraud report. The team wants payments that are larger than usual.",
                 "mark": ["omar"],
                 "notes": [["top", "which payments are larger than usual?", "sand"]]},
                {"say": "Omar asks Nina one question first: the average payment. Nina answers 24015.17, and 9 payments are above it.",
                 "voice": "Omar asks Nina one question first: the average payment. Nina answers about twenty-four thousand, and nine payments are above it.",
                 "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1500, "back"]],
                 "notes": [["right", "one value: 24015.17", "plain"], ["left", "9 payments above it", "plain"]]},
                {"say": "In the code, that question is a subquery. It names no column of the cart, so it runs one time.",
                 "mark": ["cart"],
                 "notes": [["top", "InitPlan: one run, before the rows", "mint"]]},
                {"say": "Then Omar asks for the one amex card, and Nina finds two. The run fails.",
                 "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1400, "back"]],
                 "notes": [["right", "two rows where one value goes: error", "danger"]]},
                {"say": "The team wants more: is each payment larger than its own merchant's average?",
                 "mark": ["omar"],
                 "notes": [["top", "next: the average of its own merchant", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: one call for each cart line, then one batch call
            "part": 1,
            "title": "A call for each line takes 12 hours; one batch call does not",
            "chips": ["`p2.merchant_id = p.merchant_id`", "One run for each outer row",
                      "About 12 hours on 930,826 rows"],
            "callout": ["insight", "Rule", "Compute the answer one time for each key, and join."],
            "show": ["omar", "cart", "nina"],
            "links": hide([N_M, C_M] + JOBS),
            "beats": [
                {"say": "Now each line needs its own merchant average, so Omar calls Nina for each line.",
                 "mark": ["cart"],
                 "move": [[C_O, "req", 0], [O_N, "msg", 300], [O_N, "msg", 900], [O_N, "msg", 1500]]},
                {"say": "On the small data, Omar makes 30 calls and Nina reads 1,110 rows.",
                 "voice": "On the small data, Omar makes thirty calls and Nina reads one thousand one hundred ten rows.",
                 "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 700, "back"], [O_N, "msg", 1400]],
                 "notes": [["right", "30 calls, 1,110 rows read", "plain"]]},
                {"say": "In the code, this is a correlated subquery. On the large data, it takes about 12 hours.",
                 "voice": "In the code, this is a correlated subquery. On the large data, it takes about twelve hours.",
                 "mark": ["omar"],
                 "notes": [["top", "930,826 calls: about 12 hours", "danger"]]},
                {"say": "So Omar sends one batch call. Nina computes all 2,500 averages in one pass, as a map.",
                 "voice": "So Omar sends one batch call. Nina computes all two thousand five hundred averages in one pass, as a map.",
                 "mark": ["map"], "add": ["map"], "links": {N_M: "solid"},
                 "move": [[O_N, "msg", 0], [N_M, "back", 900]],
                 "notes": [["right", "one pass: a hash table of averages", "mint"]]},
                {"say": "Each line meets the map one time: 259 to 284 ms. But the text is long.",
                 "voice": "Each line meets the map one time: two hundred fifty-nine to two hundred eighty-four milliseconds. But the text is long.",
                 "mark": ["map"], "links": {N_M: "solid", C_M: "solid"},
                 "move": [[C_M, "req", 0], [C_M, "req", 500]],
                 "notes": [["top", "the join: 259 to 284 ms", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: name each step with WITH
            "part": 2,
            "title": "Named steps read from the top, and the filter is written once",
            "chips": ["`WITH volume AS (...), total AS (...)`", "`total` reads from `volume`",
                      "Nested, a change goes in two places"],
            "show": ["omar", "cart", "nina", "map"],
            "links": hide(JOBS),
            "beats": [
                {"say": "The next question is the share of each merchant in the succeeded money.",
                 "mark": ["omar"],
                 "notes": [["top", "the share of each merchant", "sand"]]},
                {"say": "Nested, the query reads from the middle out, and it sums the succeeded payments two times.",
                 "mark": ["cart"],
                 "notes": [["left", "the same sum, written two times", "danger"]]},
                {"say": "So Omar writes his plan as named steps on one card: `volume`, then `total`. In the code, each named step is a CTE.",
                 "voice": "So Omar writes his plan as named steps on one card: volume, then total. In the code, each named step is a C T E.",
                 "mark": ["plan"], "add": ["plan", "copy"], "dim": ["copy"],
                 "notes": [["top", "WITH: a name for each step", "mint"]]},
                {"say": "`total` reads from `volume`, so the filter is in one place. Both forms return the same 6 rows.",
                 "voice": "Total reads from volume, so the filter is in one place. Both forms return the same six rows.",
                 "mark": ["plan"], "dim": ["copy"],
                 "notes": [["left", "the same 6 rows", "plain"]]},
                {"say": "Volt has 47.2% of the money. Does a name cost extra work?",
                 "voice": "Volt has forty-seven point two percent of the money. Does a name cost extra work?",
                 "mark": ["nina"], "dim": ["copy"],
                 "notes": [["right", "Volt 47.2%, Harbor Hotel 46.6%", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: inlined or materialized
            "part": 3,
            "title": "A stored copy first makes one lookup take 194 to 215 ms",
            "chips": ["`MATERIALIZED`, `NOT MATERIALIZED`", "A CTE used one time is pasted in",
                      "A stored copy hides the condition"],
            "callout": ["warn", "Rule", "Write neither keyword by default. Read the plan first."],
            "show": ["omar", "cart", "nina", "map", "plan", "copy"],
            "links": hide(JOBS),
            "beats": [
                {"say": "Omar asks for one payment through a named step. PostgreSQL pastes that step into the main query.",
                 "voice": "Omar asks for one payment through a named step. Postgres pastes that step into the main query.",
                 "mark": ["plan"], "dim": ["copy"],
                 "notes": [["top", "inlined: the step is pasted in", "plain"]]},
                {"say": "Nina goes straight to the row through the index, in 0.2 ms at most.",
                 "voice": "Nina goes straight to the row through the index, in zero point two milliseconds at most.",
                 "mark": ["nina"], "dim": ["copy"], "move": [[O_N, "msg", 0], [O_N, "back", 900, "back"]],
                 "notes": [["right", "one index scan: 0.016 to 0.2 ms", "mint"]]},
                {"say": "With `MATERIALIZED`, Nina first copies 930,826 rows to disk. Then the lookup takes 194 to 215 ms.",
                 "voice": "With materialized, Nina first copies about nine hundred thirty thousand rows to disk. Then the lookup takes one hundred ninety-four to two hundred fifteen milliseconds.",
                 "mark": ["copy"],
                 "notes": [["right", "30,904 kB on disk: 194 to 215 ms", "danger"]]},
                {"say": "A step that the query uses two times gets a stored copy by default.",
                 "mark": ["copy"],
                 "notes": [["top", "NOT MATERIALIZED: 0.036 to 0.052 ms", "plain"]]},
                {"say": "Omar reads the plan, and the report is ready. One job is left: the nightly cleanup.",
                 "mark": ["omar"], "dim": ["copy"]},
            ],
        },
        {   # chapter 5, part 5: a data-modifying WITH; back to the first scene
            "part": 4,
            "title": "Two statements lose job 2; one statement keeps it",
            "chips": ["`WITH moved AS (DELETE ... RETURNING *)`", "One statement, one snapshot",
                      "Two statements lose a row, with no error"],
            "show": ["omar", "jobs", "arch", "ben"],
            "links": hide(MAIN),
            "beats": [
                {"say": "Each night, Omar moves the done jobs to the archive. Jobs 1 and 4 are done.",
                 "voice": "Each night, Omar moves the done jobs to the archive. Jobs one and four are done.",
                 "mark": ["jobs"],
                 "notes": [["left", "jobs 1 and 4: done", "plain"]]},
                {"say": "He copies them, then deletes them. Between the two statements, Ben marks job 2 done.",
                 "voice": "He copies them, then deletes them. Between the two statements, Ben marks job two done.",
                 "mark": ["ben"], "set": {"jobs": {"status": ["ok", "ok", "", "ok"]}},
                 "move": [[J_O, "write", 0, "back"], [O_A, "write", 600], [B_J, "req", 1500]]},
                {"say": "The copy moved 2 rows, and the delete removed 3. Job 2 is in neither table.",
                 "voice": "The copy moved two rows, and the delete removed three. Job two is in neither table.",
                 "mark": ["arch"], "set": {"jobs": {"status": ["", "", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
                 "notes": [["right", "INSERT 0 2, DELETE 3: job 2 is gone", "danger"]]},
                {"say": "In the code, the fix is one statement: `DELETE` with `RETURNING`, inside `WITH`. It has one snapshot, so job 2 stays.",
                 "voice": "In the code, the fix is one statement: a delete with returning, inside with. It has one snapshot, so job two stays.",
                 "mark": ["jobs"], "set": {"jobs": {"status": ["", "ok", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
                 "move": [[J_O, "write", 0, "back"], [O_A, "write", 600]],
                 "notes": [["left", "job 2 stays: done", "mint"]]},
                {"say": "In the morning, the report is ready, and no job is lost. Which of your calls runs once for each row?",
                 "mark": ["omar"], "remove": ["jobs", "arch", "ben"], "add": ["cart", "nina", "map"],
                 "links": {J_O: "hide", O_A: "hide", B_J: "hide", C_O: "solid", O_N: "solid", N_M: "solid", C_M: "solid"},
                 "notes": [["top", "which of your calls runs once for each row?", "mint"],
                           ["left", "job 2 waits for the next run", "mint"], ["right", "the report: 259 to 284 ms", "mint"]]},
            ],
        },
    ],
}
