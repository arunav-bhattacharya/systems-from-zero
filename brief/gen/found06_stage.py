"""The stage of lesson found-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the on-call corner of your payments app at night. The app promises that 99.9% of payment requests
   succeed over 30 days.
2. The people: Maya, the engineer on call, and Theo, who runs the tools and ships the changes.
3. The stake: one wrong input to a command removes many servers (S3, 28 February 2017), and the alarm that rings for
   each blip gets its battery taken out, so a real fire comes with no alarm.
4. The search: watch the tool, the alarm and the error budget, from near.
5. The first fix: a warning in a document, and an alarm on the error rate of the last 10 minutes: the smoke alarm that
   rings for toast.
6. The turn: put the guardrail in the tool, page on the burn rate of the error budget, keep one shared check against
   repeats, make each change of data in steps with an undo, and do the arithmetic before you rent or own.
7. The return: the next night, the toast makes no page, and a fire pages Maya in minute 0. In your code: which alarm
   rings for toast?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7). The smoke alarm that rings for toast is
the analogy of the lesson (brief/retrofit/found-06.md) and the first picture of an alert in the course; it stands for
the alert only. The other parts use the daily work of a backend engineer: a rack of payment services, a gauge for the error budget, one shared check (a gate), a table of the database, and coins for the bill.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The smoke alarm stands at the back on the centre line,
with the toaster beside it. Maya and Theo are a mirror pair; the alarm pages Maya along u = -7, and Theo reaches the
services along u = 3. The services stand in front on the centre line. The front place on the centre line holds the
budget gauge in the second chapter and the coins in the last. The gate and the table are a
mirror pair in front of the services, with links along u = 3 and v = -3.
"""

A_M, T_S, S_G, S_T = "am", "ts", "sg", "st"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric on-call corner. A smoke alarm on a white panel stands at the back, with a toaster on a small "
           "counter beside it. Maya, the engineer on call, stands on the left, and Theo stands on the right. A rack of "
           "payment services stands in front. A budget gauge, a gate, a database table and coins appear "
           "in front when the story needs them.",
    "legend": [["a command or a change", "req"], ["a page to the person on call", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -220, 340, 424]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -206]},
        "left": {"wide": [-218, -96], "phone": [0, 160]},
        "right": {"wide": [218, -96], "phone": [0, 189]},
    },
    "things": {
        "alarm": {"kind": "SmokeAlarm", "at": [-7, 7], "phone": [-8, 8], "name": "The alarm", "tag": "over",
                  "opts": {"word": "10 min"}},
        "toaster": {"kind": "Toaster", "at": [-11, 5], "phone": [-12, 7], "opts": {"toast": True}},
        "maya": {"kind": "Person", "at": [-7, -3], "phone": [-8, 0], "name": "Maya",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "phone", "skin": "medium",
                          "hair": "#2b211c", "bun": True}},
        "theo": {"kind": "Person", "at": [3, 7], "phone": [0, 8], "name": "Theo",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "laptop", "skin": "light",
                          "hair": "#a0703c"}},
        "servers": {"kind": "Server", "at": [3, -3], "phone": [0, 0], "name": "Payment services",
                    "opts": {"units": 3, "a": 30}},
        "gauge": {"kind": "Gauge", "at": [7, -7], "phone": [5, -5], "name": "Error budget", "opts": {"value": 0.2}},
        "coins": {"kind": "Coins", "at": [7, -7], "phone": [5, -5], "name": "S3 bill", "opts": {"stacks": [4, 8]}},
        "gate": {"kind": "Gate", "at": [3, -9], "phone": [0, -6], "name": "One shared check",
                 "opts": {"state": "closed"}},
        "table": {"kind": "Table", "at": [9, -3], "phone": [6, 0], "name": "payments table",
                  "opts": {"rows": 4, "cols": 3}},
    },
    "links": {
        A_M: ["alarm", "maya", {"heads": "end"}],
        T_S: ["theo", "servers", {"heads": "end"}],
        S_G: ["servers", "gate", {"heads": "end"}],
        S_T: ["servers", "table", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: operability; the tool, not the document
            "part": 0,
            "title": "One wrong input removed many servers, so the tool now refuses",
            "chips": ["A guardrail inside the tool", "S3 down from 9:37 AM to 1:54 PM",
                      "A warning in a document stops no typo"],
            "show": ["alarm", "maya", "theo", "servers"],
            "links": {S_G: "hide", S_T: "hide"},
            "beats": [
                {"say": "Maya is on call for your payments app tonight. Theo runs a command to remove a few servers.",
                 "mark": ["theo"], "move": [[T_S, "req", 0]]},
                {"say": "One input is wrong, and many more servers go. AWS saw this in S3 in February 2017.",
                 "voice": "One input is wrong, and many more servers go. A W S saw this in S three in February twenty seventeen.",
                 "mark": ["servers"], "set": {"servers": {"units": 1, "a": 30, "leds": ["#e5534b"]}, "alarm": {"ringing": True}},
                 "move": [[A_M, "ping", 300]],
                 "notes": [["top", "one wrong input: many servers gone", "danger"]]},
                {"say": "The command ran at 9:37 AM, and S3 was normal again at 1:54 PM.",
                 "voice": "The command ran at nine thirty-seven in the morning, and S three was normal again at one fifty-four.",
                 "mark": ["servers"],
                 "notes": [["top", "9:37 AM to 1:54 PM", "danger"]]},
                {"say": "In the code, AWS fixed the tool: it now refuses to go below the minimum.",
                 "voice": "In the code, A W S fixed the tool: it now refuses to go below the minimum.",
                 "mark": ["servers"], "set": {"servers": {"units": 3, "a": 30, "leds": None}, "alarm": {"ringing": False}},
                 "notes": [["top", "the guardrail is in the tool", "mint"]]},
                {"say": "Maya also gets a five-line runbook for the alarm. But when must it ring?",
                 "mark": ["maya"],
                 "notes": [["left", "a runbook: five lines for one alarm", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the smoke alarm, the error budget and the burn rate
            "part": 1,
            "title": "The alarm rings for toast, so it learns to watch the budget",
            "chips": ["Page on the burn rate, not the rate", "Fast-burn page at minute 43, outage in minute 0",
                      "A 10-minute alarm pages for each blip"],
            "callout": ["insight", "Rule", "Page a person when the error budget burns fast."],
            "show": ["alarm", "toaster", "maya", "theo", "servers", "gauge"],
            "links": {S_G: "hide", S_T: "hide"},
            "beats": [
                {"say": "The app promises 99.9% success over 30 days. The other 0.1% is the error budget.",
                 "voice": "The app promises ninety-nine point nine percent success over thirty days. The other zero point one percent is the error budget.",
                 "mark": ["gauge"],
                 "notes": [["right", "the error budget: 43.2 minutes", "sand"]]},
                {"say": "Most teams start with a smoke alarm: page if the last 10 minutes miss the target.",
                 "voice": "Most teams start with a smoke alarm: page if the last ten minutes miss the target.",
                 "mark": ["alarm"],
                 "notes": [["top", "the naive alarm: the last 10 minutes", "plain"]]},
                {"say": "A small blip rings it, like toast, and spends only 0.14% of the budget.",
                 "voice": "A small blip rings it, like toast, and spends only zero point one four percent of the budget.",
                 "mark": ["toaster", "alarm"], "set": {"toaster": {"smoke": True}, "alarm": {"ringing": True}},
                 "move": [[A_M, "ping", 400]],
                 "notes": [["top", "a blip: 0.14% of the budget", "danger"]]},
                {"say": "After five false alarms, somebody takes out the battery. Then a real fire starts.",
                 "mark": ["alarm"], "set": {"alarm": {"ringing": False, "battery": False}, "toaster": {"fire": True, "smoke": False}},
                 "notes": [["top", "no battery, no page, a real fire", "danger"]]},
                {"say": "So the alarm watches how fast the budget burns: an outage pages in minute 0. Why so many failures?",
                 "voice": "So the alarm watches how fast the budget burns: an outage pages in minute zero. Why so many failures?",
                 "mark": ["alarm"], "set": {"alarm": {"battery": True, "ringing": True, "word": "burn"}, "toaster": {"fire": False}, "gauge": {"value": 0.7}},
                 "move": [[A_M, "ping", 400]],
                 "notes": [["top", "burn rate: page at minute 43, not 0", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: simplicity; one shared check, and abstractions that leak
            "part": 2,
            "title": "Three home-made checks against repeats become one shared check",
            "chips": ["Idempotency in one shared place", "Essential and accidental complexity",
                      "Each abstraction leaks somewhere"],
            "show": ["alarm", "maya", "theo", "servers", "gate"],
            "set": {"alarm": {"word": "burn"}},
            "links": {S_T: "hide", S_G: "solid"},
            "beats": [
                {"say": "Theo reads the page. Three payment services each guard against a repeated request in their own way.",
                 "mark": ["servers"], "move": [[T_S, "req", 0]],
                 "notes": [["top", "three own checks against repeats", "danger"]]},
                {"say": "A network can deliver one request two times, so the guard is essential. Three versions of it are accidental.",
                 "mark": ["servers"],
                 "notes": [["top", "one guard: essential; three: accidental", "plain"]]},
                {"say": "So Theo keeps one shared check. In the code, that property is idempotency.",
                 "mark": ["gate"], "move": [[S_G, "req", 0], [S_G, "req", 900]],
                 "notes": [["top", "one shared check: idempotency", "mint"]]},
                {"say": "A good abstraction hides much work. A transaction changes five rows completely, or not at all.",
                 "mark": ["gate"]},
                {"say": "But abstractions leak: after a timeout, you cannot tell if the payment went through. Then Theo must change a table.",
                 "mark": ["servers"],
                 "notes": [["top", "a timeout: did the payment go through?", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: evolvability; expand and contract, and the undo
            "part": 3,
            "title": "Theo changes the table in five steps, and only one has no undo",
            "chips": ["Expand and contract", "Steps 1 to 4 each have an undo", "Step 5 drops the old data for good"],
            "show": ["alarm", "maya", "theo", "servers", "table"],
            "set": {"alarm": {"word": "burn"}},
            "links": {S_G: "hide", S_T: "solid"},
            "beats": [
                {"say": "Theo must move a column. In the code, a migration that drops a column cannot roll back.",
                 "mark": ["table"],
                 "notes": [["top", "a dropped column has no undo", "danger"]]},
                {"say": "So he adds the new column and writes to both. Then he fills the old rows: a backfill.",
                 "mark": ["table"], "set": {"table": {"cols": 4, "hl": [1, 2]}},
                 "move": [[T_S, "req", 0], [S_T, "req", 700]],
                 "notes": [["right", "expand: add, write both, backfill", "plain"]]},
                {"say": "He switches the reads and drops the old column last. Steps 1 to 4 each have an undo.",
                 "voice": "He switches the reads and drops the old column last. Steps one to four each have an undo.",
                 "mark": ["table"], "set": {"table": {"cols": 3, "hl": None}},
                 "notes": [["right", "contract: switch reads, then drop", "mint"]]},
                {"say": "Code needs the same care. In June 2025, blank fields sent new Google Cloud code into a crash loop.",
                 "voice": "Code needs the same care. In June twenty twenty-five, blank fields sent new Google Cloud code into a crash loop.",
                 "mark": ["servers"], "set": {"servers": {"leds": ["#e5534b", "#e5534b", "#e5534b"]}, "alarm": {"ringing": True}},
                 "move": [[A_M, "ping", 400]],
                 "notes": [["top", "no feature flag: no quick undo", "danger"]]},
                {"say": "No feature flag protected it, so no quick undo existed. Whose machines run all this?",
                 "mark": ["servers"], "set": {"servers": {"leds": None}, "alarm": {"ringing": False}}},
            ],
        },
        {   # chapter 5, part 5: rent or own; back to the first scene
            "part": 4,
            "title": "For a steady load, owning the storage costs less than S3",
            "chips": ["Rent for a spiky load, own for a steady one", "$7.5 million of S3, $3.5 million to own",
                      "The price leaves out what you give up"],
            "show": ["alarm", "toaster", "maya", "theo", "servers", "coins"],
            "set": {"alarm": {"word": "burn"}},
            "links": {S_G: "hide", S_T: "hide"},
            "beats": [
                {"say": "37signals paid S3 just under $1.5 million a year. That is about $7.5 million in five years.",
                 "voice": "Thirty-seven signals paid S three just under one point five million dollars a year. That is about seven point five million in five years.",
                 "mark": ["coins"],
                 "notes": [["right", "S3: about $7.5 million in five years", "plain"]]},
                {"say": "Owning cost about $2.5 million, with the hardware and the support.",
                 "voice": "Owning cost about two point five million dollars, with the hardware and the support.",
                 "mark": ["servers"],
                 "notes": [["left", "own: about $2.5 million", "mint"]]},
                {"say": "Add one engineer, and owning costs $3.5 million. For a steady load, it still wins.",
                 "voice": "Add one engineer, and owning costs three point five million. For a steady load, it still wins.",
                 "mark": ["servers"],
                 "notes": [["left", "plus one engineer: $3.5 million", "mint"]]},
                {"say": "A spiky load with no hardware team gets the other answer.",
                 "mark": ["coins"], "set": {"coins": {"stacks": [6, 10]}}},
                {"say": "Next night, toast makes no page, and a fire pages Maya in minute 0. Which alarm in your code rings for toast?",
                 "voice": "Next night, toast makes no page, and a fire pages Maya in minute zero. Which alarm in your code rings for toast?",
                 "mark": ["alarm"], "set": {"toaster": {"smoke": True}, "alarm": {"ringing": False}},
                 "notes": [["top", "which alarm in your code rings for toast?", "mint"]]},
            ],
        },
    ],
}
