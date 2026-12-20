"""The stage of lesson batch-09: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee counter, where your shop app orders totals all day. Until now, the app carried all of Spark
   inside it: 213 jars.
2. The people: Ivy, your app (the Spark Connect client), and Leo, the barista behind the counter (the Spark server).
3. The stake: the app carries a whole kitchen, and then one night a bad amount in the settlement file disappears with no
   word, and 25 million euros wraps to a negative number.
4. The search: one order slip, from near: what Ivy writes, and when Leo checks it.
5. The first fix: turn ANSI off so that the job runs again. That only brings the sealed envelopes (NULL) back. A fixed
   form for the webhooks drops each new field, and a family recipe (a lambda) on a slip is a step that Leo cannot read.
6. The turn: say per column what a bad value means (try_cast, a wider type); pack each webhook in a labelled moving
   box (VARIANT); write the filter in plain words (column expressions or SQL) so Leo moves it to the file reader.
7. The return: the next morning, Ivy writes her slips in plain words. In your code: find each lambda in a filter.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with an order slip
is the course picture for a work queue and its plan (the order list of the lesson on the Spark execution model), the
sealed envelope is the picture of the lesson on NULL, and the moving box with a label on each item is the picture of
the lesson on encoding. The recipe card is the class files of a lambda. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The stopwatch (back), Leo (middle) and the sealed
envelope (front) are on the centre line. Ivy and the moving box are a mirror pair with links to Leo (u = -4, v = 4).
The order slip (back left) and the recipe card (back right) stand beside the stopwatch.
"""

IL, LB = "il", "lb"   # Ivy to Leo, Leo to the moving box

SLIP = {"title": "Slip", "rows": ["where", "groupBy", "count"]}
ALL = ["slip", "watch", "recipe", "leo", "ivy", "box", "env"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. A stopwatch is at the back, between an order slip on a stand and a recipe card. "
           "Leo, the barista, stands behind his counter in the middle. Ivy, the customer, stands in front on the left, "
           "a labelled moving box is on the right, and a sealed envelope is at the front.",
    "legend": [["the order slip: a plan", "msg"], ["rows back in batches", "back"], ["a webhook into the box", "write"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "slip": {"kind": "NoteCard", "at": [-11, 4], "phone": [-15, 9], "name": "Order slip", "tag": "over",
                 "opts": SLIP},
        "watch": {"kind": "Stopwatch", "at": [-11, 11], "phone": [-13, 13], "name": "Time", "tag": "over",
                  "opts": {"value": .3}},
        "recipe": {"kind": "Form", "at": [-4, 11], "phone": [-9, 15], "name": "Recipe card", "tag": "over",
                   "opts": {"rows": [{}, {}, {}, {}]}},
        "leo": {"kind": "ServiceDesk", "at": [-4, 4], "phone": [-7, 7], "name": "Leo, barista",
                "opts": {"sign": "server", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "ivy": {"kind": "Person", "at": [-4, -7], "phone": [-7, -1], "name": "Ivy, your app",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "box": {"kind": "BigBox", "at": [7, 4], "phone": [0, 7], "name": "Moving box",
                "opts": {"label": 12, "tag": "risk"}},
        "env": {"kind": "MapEnvelope", "at": [7, -7], "phone": [1, -1], "name": "Sealed envelope",
                "opts": {"maps": 0, "label": ""}},
    },
    "links": {
        IL: ["ivy", "leo", {"heads": "both"}],
        LB: ["leo", "box", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 0: Spark Connect sends a plan to a server
            "part": 0,
            "title": "Ivy hands Leo a slip, not a kitchen",
            "chips": ["`SparkSession` with an `sc://` address", "The server checks the names at the action",
                      "A lambda fails until the client uploads its classes"],
            "show": ALL,
            "links": {LB: "hide"},
            "beats": [
                {"say": "Your shop app asks Spark for totals all day, and it carries all of Spark inside: 213 jars.",
                 "voice": "Your shop app asks Spark for totals all day, and it carries all of Spark inside: two hundred thirteen jars.",
                 "mark": ["ivy"],
                 "notes": [["top", "213 jars in the service, and its heap", "danger"]]},
                {"say": "So Ivy, the app, writes a slip and hands it to Leo, the barista.",
                 "mark": ["slip"], "move": [[IL, "msg", 0]],
                 "notes": [["left", "the plan: 1,527 bytes", "plain"]]},
                {"say": "In the code, the slip is a plan, and Leo is a Spark Connect server.",
                 "voice": "In the code, the slip is a plan, and Leo is a Spark Connect server.",
                 "mark": ["leo"],
                 "notes": [["top", "the slip is the unresolved plan", "sand"], ["left", "the client: 57 jars, no driver", "plain"]]},
                {"say": "A misspelled name fails only when Leo reads the slip. A family recipe fails until Ivy sends the recipe card.",
                 "mark": ["recipe"],
                 "notes": [["top", "a lambda needs its class files", "danger"]]},
                {"say": "Leo sends the rows back in batches. Then one night, the settlement file has a bad line.",
                 "mark": ["ivy"], "move": [[IL, "back", 0, "back"]]},
            ],
        },
        {   # chapter 2, part 1: ANSI mode stops on bad data
            "part": 1,
            "title": "A sealed envelope hides a bad amount",
            "chips": ["`CAST('12,50' AS INT)`", "Spark 4 stops with an error that names the value",
                      "ANSI off brings back silent NULL and wrapped numbers"],
            "callout": ["warn", "Rule", "Read the error first. Then decide per column what a bad value means."],
            "show": ALL,
            "links": {LB: "hide"},
            "beats": [
                {"say": "One line of the card file has the amount `12,50`.",
                 "voice": "One line of the card file has the amount twelve comma fifty.",
                 "mark": ["env"], "set": {"env": {"label": "12,50"}}, "move": [[IL, "msg", 0]]},
                {"say": "Spark 3 put a sealed envelope there, NULL, and the total skipped it. And 25 million euros wrapped to a negative number.",
                 "voice": "Spark three put a sealed envelope there, null, and the total skipped it. And twenty-five million euros wrapped to a negative number.",
                 "mark": ["env"], "set": {"env": {"label": "NULL"}},
                 "notes": [["left", "ANSI off: NULL", "danger"], ["right", "ANSI off: -1794967296", "danger"]]},
                {"say": "In the code, Spark 4 has ANSI mode on. Leo stops and names the bad value.",
                 "voice": "In the code, Spark four has A N S I mode on. Leo stops and names the bad value.",
                 "mark": ["leo"], "set": {"leo": {"bad": True}},
                 "notes": [["top", "ANSI on: CAST_INVALID_INPUT", "mint"]]},
                {"say": "Turning ANSI off only brings the envelopes back. Use `try_cast` for bad input, and a wider type for big amounts.",
                 "voice": "Turning A N S I off only brings the envelopes back. Use try cast for bad input, and a wider type for big amounts.",
                 "mark": ["env"], "set": {"leo": {"bad": False}, "env": {"label": "NULL"}},
                 "notes": [["left", "try_cast: NULL, counted and sent on", "mint"],
                           ["right", "BIGINT: 2500000000", "mint"]]},
                {"say": "Then the fraud webhooks change shape again.",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 3, part 2: VARIANT stores JSON with its types
            "part": 2,
            "title": "A labelled box keeps each webhook field",
            "chips": ["`parse_json(body)`, `variant_get`", "The variant file is 41% of the text file",
                      "`variant_get` stops on a value that does not convert"],
            "show": ALL,
            "beats": [
                {"say": "Each month, a webhook gets a new field. A fixed form drops it.",
                 "mark": ["recipe"], "move": [[IL, "msg", 0]],
                 "notes": [["top", "STRUCT: a new field is dropped", "danger"]]},
                {"say": "Plain text keeps it, but each query parses each line again.",
                 "mark": ["leo"],
                 "notes": [["top", "STRING: parse each row in each query", "danger"]]},
                {"say": "So Leo packs each webhook in a moving box with a label on each item. In the code, that box is VARIANT.",
                 "voice": "So Leo packs each webhook in a moving box with a label on each item. In the code, that box is a variant.",
                 "mark": ["box"], "move": [[LB, "write", 0]],
                 "notes": [["top", "the labelled box is VARIANT", "sand"]]},
                {"say": "On disk, the variant file is 41% of the text file. The count took 185 to 193 ms, not 303 to 417.",
                 "voice": "On disk, the variant file is forty-one percent of the text file. The count took one hundred eighty-five to one hundred ninety-three milliseconds, not three hundred three to four hundred seventeen.",
                 "mark": ["watch"], "set": {"watch": {"value": .2}},
                 "move": [[LB, "back", 0, "back"]],
                 "notes": [["top", "variant 185 to 193 ms, text 303 to 417", "mint"]]},
                {"say": "Then one slip of Ivy holds a family recipe.",
                 "mark": ["recipe"]},
            ],
        },
        {   # chapter 4, part 3: Kotlin that Catalyst can read; back to the first scene
            "part": 3,
            "title": "Leo cannot read a family recipe",
            "chips": ["`where(col(\"status\").equalTo(...))` or a lambda", "Same total; only the expression is pushed",
                      "A lambda reads each row and builds a bean"],
            "show": ALL,
            "links": {LB: "hide"},
            "beats": [
                {"say": "Ivy can write the filter as a column expression, or as SQL. Leo reads it and moves it to the file reader.",
                 "mark": ["slip"], "move": [[IL, "msg", 0]],
                 "notes": [["top", "PushedFilters: status = 'CAPTURED'", "mint"]]},
                {"say": "Or she writes a family recipe: a Kotlin lambda. Leo gets the same total, 24,095,043, by a longer route.",
                 "voice": "Or she writes a family recipe: a Kotlin lambda. Leo gets the same total, twenty-four million ninety-five thousand forty-three, by a longer route.",
                 "mark": ["recipe"]},
                {"say": "He cannot read it, so he reads each row and calls the recipe. In the code, `PushedFilters` is empty.",
                 "voice": "He cannot read it, so he reads each row and calls the recipe. In the code, the pushed filters list is empty.",
                 "mark": ["leo"], "set": {"watch": {"value": .8}},
                 "notes": [["top", "PushedFilters: []", "danger"]]},
                {"say": "Next morning, Ivy writes each filter as an expression. In your code, find each lambda in a filter.",
                 "mark": ["ivy"], "set": {"watch": {"value": .3}}, "move": [[IL, "back", 0, "back"]],
                 "notes": [["top", "an expression on each slip", "mint"]]},
            ],
        },
    ],
}
