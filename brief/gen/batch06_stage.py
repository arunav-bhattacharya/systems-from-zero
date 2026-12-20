"""The stage of lesson batch-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee chain at closing time. Omar, the manager, wants the total of each shop from 400,000
   payments, and the baristas work from order slips on a rail.
2. The people: Omar, the manager (the driver), and Anna and Ben, two baristas (two task slots).
3. The stake: the nightly report takes two times as long as it must, and no error says why: a count() for a log line
   runs the full plan a second time.
4. The search: one slip, from near: who takes it, when it waits, and where its receipts go.
5. The first fix: run the failed slip again. That works for a dropped slip (lineage), but not when Ben goes home with
   his trays: the retry needs the shuffle files, and they are gone.
6. The turn: Omar sends the lost slips of stage 1 back to work first, then the one failed slip of stage 2. On a
   cluster only the slips of the dead executor run again; a shuffle service keeps the trays apart (off by default).
7. The return: the next night, the report has one action at the end. In your code: count the actions of each job, and
   read a stage attempt 1 as a lost executor.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with slips on a rail
is the course picture for a work queue, and the labelled trays are the picture of the lesson on GROUP BY for a group.
Omar's order list is the plan, and it is also the lineage: the recorded steps that make a slip again. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar (back), the rail (middle) and the trays (front) are
on the centre line. Anna and Ben are a mirror pair, each with a link from the rail (u = -4, v = 4) and a link to the
trays (v = -7, u = 7). The stopwatch (back left) and the order list (back right) stand beside Omar.
"""

RA, RB, AT, BT = "ra", "rb", "at", "bt"   # rail to Anna, rail to Ben, Anna to the trays, Ben to the trays

LIST = {"title": "Totals", "rows": ["read", "where", "groupBy"]}
SLIPS = ["3", "4", "5", "6", "7", "8"]
FULL = [{"n": 3}, {"n": 2}, {"n": 3}, {"n": 2}]
EMPTY = [{"n": 0}, {"n": 0}, {"n": 0}, {"n": 0}]
ALL = ["omar", "card", "watch", "rail", "anna", "ben", "trays"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter at closing time. Omar, the manager, stands at the back between a stopwatch and "
           "his order list. A rail of order slips is in the middle. Anna and Ben, two baristas, stand at their counters "
           "as a mirror pair, and a rack of labelled trays is at the front.",
    "legend": [["a slip: one task", "req"], ["partial sums into a tray", "write"], ["a tray that a barista fetches", "back"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "omar": {"kind": "Waiter", "at": [-11, 11], "phone": [-13, 13], "name": "Omar, manager", "tag": "over",
                 "opts": {"manager": True, "skin": "medium", "hair": "#2b211c"}},
        "watch": {"kind": "Stopwatch", "at": [-11, 4], "phone": [-15, 9], "name": "Time", "tag": "over",
                  "opts": {"value": .3}},
        "card": {"kind": "NoteCard", "at": [-4, 11], "phone": [-9, 15], "name": "Order list", "tag": "over",
                 "opts": LIST},
        "rail": {"kind": "Rail", "at": [-4, 4], "phone": [-7, 7], "name": "Slip rail",
                 "opts": {"orders": SLIPS, "slots": 6}},
        "anna": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-7, -1], "name": "Anna, barista",
                 "opts": {"sign": "slip 1", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "ben": {"kind": "ServiceDesk", "at": [7, 4], "phone": [1, 7], "name": "Ben, barista",
                "opts": {"sign": "slip 2", "skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "green"}},
        "trays": {"kind": "Trays", "at": [7, -7], "phone": [1, -1], "name": "Labelled trays",
                  "opts": {"bins": EMPTY}},
    },
    "links": {
        RA: ["rail", "anna", {"heads": "end"}],
        RB: ["rail", "ben", {"heads": "end"}],
        AT: ["anna", "trays", {"heads": "end"}],
        BT: ["ben", "trays", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: nothing runs until the action
            "part": 0,
            "title": "Nothing runs until Omar asks for totals",
            "chips": ["`where`, `groupBy`, then `collect()`", "Spark runs the full plan at the action",
                      "A second action runs it all again"],
            "show": ALL,
            "links": {AT: "hide", BT: "hide"},
            "beats": [
                {"say": "Closing time comes at your coffee chain. Omar wants the total of each shop from 400,000 payments.",
                 "voice": "Closing time comes at your coffee chain. Omar wants the total of each shop from four hundred thousand payments.",
                 "mark": ["omar"],
                 "notes": [["top", "400,000 payments in 4 files", "sand"]]},
                {"say": "He writes four steps on his order list. Each step takes 18 to 90 ms, and no barista moves.",
                 "voice": "He writes four steps on his order list. Each step takes eighteen to ninety milliseconds, and no barista moves.",
                 "mark": ["card"]},
                {"say": "Then he asks for the totals with `collect()`, and the full list runs. That takes about 1.5 s.",
                 "voice": "Then he asks for the totals with collect, and the full list runs. That takes about one point five seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .9}},
                 "move": [[RA, "req", 0], [RB, "req", 300]],
                 "notes": [["top", "collect(): 1,317 to 1,818 ms", "plain"]]},
                {"say": "In the code, the list is the plan, and `collect()` is the action.",
                 "voice": "In the code, the list is the plan, and collect is the action.",
                 "mark": ["card"],
                 "notes": [["top", "the order list is the plan", "sand"]]},
                {"say": "But a `count()` for a log line runs the full list a second time. Who does all that work?",
                 "voice": "But a count for a log line runs the full list a second time. Who does all that work?",
                 "mark": ["omar"],
                 "notes": [["top", "two actions: the plan runs two times", "danger"]]},
            ],
        },
        {   # chapter 2, part 1: one task per partition, in waves
            "part": 1,
            "title": "Two baristas take 8 slips in 4 waves",
            "chips": ["`local[2]` or `local[4]`", "One task for each partition, one slot for each core",
                      "Too few partitions leave cores idle"],
            "show": ALL,
            "links": {AT: "hide", BT: "hide"},
            "beats": [
                {"say": "Omar cuts the work into slips, one for each partition. Anna and Ben take one slip each.",
                 "mark": ["anna", "ben"], "move": [[RA, "req", 0], [RB, "req", 300]],
                 "notes": [["left", "Anna: one slot", "sand"], ["right", "Ben: one slot", "sand"]]},
                {"say": "In the code, Omar is the driver, each barista is a slot, and each slip is a task.",
                 "mark": ["omar"],
                 "notes": [["top", "driver, slots, tasks", "sand"]]},
                {"say": "Each slip takes 300 ms. Eight slips on two baristas run in 4 waves.",
                 "voice": "Each slip takes three hundred milliseconds. Eight slips on two baristas run in four waves.",
                 "mark": ["rail"], "set": {"watch": {"value": .8}},
                 "move": [[RA, "req", 0], [RB, "req", 200]],
                 "notes": [["top", "local[2]: 4 waves, 1,294 to 1,337 ms", "plain"]]},
                {"say": "With 4 baristas, the same slips run in 2 waves, in half the time.",
                 "voice": "With four baristas, the same slips run in two waves, in half the time.",
                 "mark": ["watch"], "set": {"watch": {"value": .4}},
                 "notes": [["top", "local[4]: 2 waves, 655 to 664 ms", "mint"]]},
                {"say": "A ninth slip makes a third wave, and three baristas wait. And one shop total needs receipts from each slip.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["9"]}},
                 "notes": [["top", "9 tasks on local[4]: 3 waves, 969 ms", "danger"]]},
            ],
        },
        {   # chapter 3, part 2: a shuffle ends a stage
            "part": 2,
            "title": "The trays cut the work into two stages",
            "chips": ["`groupBy` makes an `Exchange`", "1 job, 2 stages, 8 tasks with AQE off",
                      "No stage 2 task starts before stage 1 ends"],
            "show": ALL,
            "set": {"rail": {"orders": SLIPS[:2]}},
            "beats": [
                {"say": "Anna filters her receipts and sums each shop in one pass.",
                 "mark": ["anna"], "move": [[RA, "req", 0]],
                 "notes": [["left", "narrow steps: one slip, one pass", "plain"]]},
                {"say": "But shop 42 needs receipts from each slip. So each barista sorts the partial sums into labelled trays.",
                 "voice": "But shop forty-two needs receipts from each slip. So each barista sorts the partial sums into labelled trays.",
                 "mark": ["trays"], "set": {"trays": {"bins": FULL}},
                 "move": [[AT, "write", 0], [BT, "write", 300]]},
                {"say": "In the code, that move is the shuffle, an `Exchange` in the plan. Nobody reads a tray before each slip is done.",
                 "voice": "In the code, that move is the shuffle, an exchange in the plan. Nobody reads a tray before each slip is done.",
                 "mark": ["trays"],
                 "notes": [["top", "the trays are the shuffle: Exchange", "sand"]]},
                {"say": "Then each barista adds up one tray. With AQE off: 1 job, 2 stages, 8 tasks.",
                 "voice": "Then each barista adds up one tray. With A Q E off: one job, two stages, eight tasks.",
                 "mark": ["anna", "ben"],
                 "move": [[AT, "back", 0, "back"], [BT, "back", 300, "back"]],
                 "notes": [["top", "AQE off: 1 job, 2 stages, 8 tasks", "plain"]]},
                {"say": "With AQE on, Spark merged the four small trays into one. Then one night, a slip falls.",
                 "voice": "With A Q E on, Spark merged the four small trays into one. Then one night, a slip falls.",
                 "mark": ["trays"],
                 "notes": [["top", "AQE on: 2 jobs, 2 stages, 5 tasks", "mint"]]},
            ],
        },
        {   # chapter 4, part 3: a failed task reruns from lineage
            "part": 3,
            "title": "A dropped slip is made again, alone",
            "chips": ["`local[2,4]`: 2 slots, 4 attempts", "Partition 2 runs two times, the others one time",
                      "A task that writes outside writes two times"],
            "show": ALL,
            "set": {"rail": {"orders": []}},
            "links": {AT: "hide", BT: "hide"},
            "beats": [
                {"say": "Ben drops slip 2 on its first try. Only that slip goes back on the rail.",
                 "voice": "Ben drops slip two on its first try. Only that slip goes back on the rail.",
                 "mark": ["rail"], "set": {"rail": {"orders": [{"n": "2", "kind": "late"}]}, "ben": {"bad": True}},
                 "notes": [["right", "partition 2: the first attempt fails", "danger"]]},
                {"say": "Ben makes it again from the same order, and the other seven slips stay done.",
                 "mark": ["ben"], "set": {"rail": {"orders": []}, "ben": {"bad": False}},
                 "move": [[RB, "req", 0]],
                 "notes": [["right", "partition 2 ran two times", "plain"]]},
                {"say": "In the code, the order list is the lineage. The result is exact: 8,000 for each key.",
                 "voice": "In the code, the order list is the lineage. The result is exact: eight thousand for each key.",
                 "mark": ["card"],
                 "notes": [["top", "the order list is the lineage", "sand"]]},
                {"say": "Spark gives each task 4 attempts. With plain `local[2]`, the job stops at the first failure.",
                 "voice": "Spark gives each task four attempts. With plain local two, the job stops at the first failure.",
                 "mark": ["omar"],
                 "notes": [["top", "failed 1 times; aborting job", "danger"]]},
                {"say": "A retry is safe only if the slip makes the same drink. But what if Ben goes home with his trays?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 5, part 4: a lost executor reruns stage 1; back to the first scene
            "part": 4,
            "title": "Ben goes home, and stage 1 runs again",
            "chips": ["A `FetchFailed` in stage 2", "Stage 1 runs again, then one stage 2 task",
                      "One copy of the shuffle files, on one executor"],
            "callout": ["warn", "Rule", "A retry needs its input. The shuffle files live on the executor that wrote them."],
            "show": ALL,
            "set": {"trays": {"bins": FULL}},
            "beats": [
                {"say": "Ben goes home after stage 1, and his trays go with him. Spark keeps one copy of the shuffle files.",
                 "voice": "Ben goes home after stage one, and his trays go with him. Spark keeps one copy of the shuffle files.",
                 "mark": ["trays"], "set": {"ben": {"clerk": False}, "trays": {"bins": EMPTY}},
                 "links": {RB: "hide", BT: "hide"},
                 "notes": [["right", "the executor and its files are gone", "danger"]]},
                {"say": "Anna cannot fetch her tray and reports a fetch failure. A retry of her slip alone cannot help.",
                 "mark": ["anna"], "set": {"anna": {"bad": True}},
                 "notes": [["left", "FetchFailed", "danger"]]},
                {"say": "So Omar sends the slips of stage 1 back to work. Then only the failed slip of Anna runs again.",
                 "voice": "So Omar sends the slips of stage one back to work. Then only the failed slip of Anna runs again.",
                 "mark": ["omar"], "set": {"rail": {"orders": ["1", "2", "3", "4"]}, "anna": {"bad": False}, "trays": {"bins": FULL}},
                 "move": [[RA, "req", 0], [AT, "write", 900], [AT, "back", 1800, "back"]],
                 "notes": [["top", "stage 1 again, then one stage 2 task", "mint"],
                           ["left", "Anna's slip runs again", "mint"], ["right", "Ben's trays made again", "mint"]]},
                {"say": "A shuffle service keeps the trays apart, but it is off by default.",
                 "mark": ["trays"],
                 "notes": [["top", "external shuffle service: off by default", "plain"]]},
                {"say": "The next night, Omar asks for the totals one time. In your code, count the actions of each job.",
                 "mark": ["omar"],
                 "notes": [["top", "one action; attempt 1 means lost files", "mint"]]},
            ],
        },
    ],
}
