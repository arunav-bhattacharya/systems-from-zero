"""The stage of lesson batch-13: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch13.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee counter at the breakfast rush, with order slips on a rail. The sandwich needs its toast
   first (in the code: the report needs the nightly import).
2. The people: Leo, the expediter (the orchestrator), and two baristas: Anna makes the toast (the import) and Ben makes
   the sandwich and the latte (the load and the report).
3. The stake: a kitchen timer starts the sandwich at a fixed time. On 2 of 30 nights the report comes from half an
   import, and no run fails.
4. The search: one order from near: who calls each step, and what happens when a barista goes away after the work and
   before "done"?
5. The first fix: call the latte again (a plain retry). A barista who adds a cup leaves two lattes: `INSERT INTO`
   doubles the day, and each run is green.
6. The turn: the barista replaces the cup at the place of the slip number (overwrite the partition of the logical
   date), so a second run is harmless. The limits: a copy of a slow order does not help a huge order (skew), and a
   counter cannot make last month's orders again, while a pipeline can only if each day's input is still stored.
7. The return: the next morning, each slip gives one latte. In your code: is there a task with retries that runs
   `INSERT INTO`?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with order slips on a
rail is the course picture for a work queue, and the slip number is the course picture for an idempotency key. The
one huge order under one name is the course picture for a hot key (skew). Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail and Leo are on the centre line. Anna (left,
link along u = -3) and Ben (right, link along v = 3) are a mirror pair. The timer (front left, link to Anna along
v = -7) and the latte tray (front right, link from Ben along u = 7) are a mirror pair.
"""

L_A, L_B, T_A, B_T = "la", "lb", "ta", "bt"     # Leo to Anna, Leo to Ben, the timer to Anna, Ben to the tray


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["rail", "leo", "anna", "ben", "timer", "tray"]
SLIPS = ["11", "12", "13", "14"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. A rail with order slips stands at the back, and Leo, the expediter, stands in "
           "front of it. Anna at a cutting board on the left and Ben at a hot plate on the right each have a line to "
           "Leo. A kitchen timer at the front left has a line to Anna. Ben has a line to the coffee machine with the "
           "tray of lattes at the front right.",
    "legend": [["a call: start this step", "msg"], ["done", "back"], ["the timer rings", "ping"],
               ["a write to the tray", "write"], ["a worker that dies", "kill"]],
    "view": {"wide": [-350, -212, 700, 390], "phone": [-170, -262, 340, 498]},
    "slots": {
        "top": {"wide": [0, -192], "phone": [0, -242]},
        "left": {"wide": [-240, -75], "phone": [0, 174]},
        "right": {"wide": [240, -75], "phone": [0, 202]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [-9, 9], "phone": [-12, 12], "name": "slip rail", "tag": "over",
                 "opts": {"orders": SLIPS, "slots": 6}},
        "leo": {"kind": "Person", "at": [-3, 3], "phone": [-6, 6], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none"}},
        "anna": {"kind": "Cook", "at": [-3, -7], "phone": [-6, -3], "name": "Anna",
                 "opts": {"station": "board", "state": "idle", "shirt": "violet", "face": "right"}},
        "ben": {"kind": "Cook", "at": [7, 3], "phone": [3, 6], "name": "Ben",
                "opts": {"station": "stove", "state": "idle", "face": "left"}},
        "timer": {"kind": "AlarmClock", "at": [2, -7], "phone": [0, -3], "name": "kitchen timer"},
        "tray": {"kind": "CoffeeMachine", "at": [7, -2], "phone": [3, 0], "name": "latte tray",
                 "opts": {"on": True, "cups": 0}},
    },
    "links": {
        L_A: ["leo", "anna", {"heads": "both"}],
        L_B: ["leo", "ben", {"heads": "both"}],
        T_A: ["timer", "anna", {"heads": "end"}],
        B_T: ["ben", "tray", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: cron guesses, a DAG waits
            "part": 0,
            "title": "The timer guesses; the expediter waits",
            "chips": ["cron at 00:30 and 02:00, or a DAG", "Cron: 2 of 30 reports from a partial import",
                      "No run fails, so nobody sees it"],
            "show": ALL,
            "links": {L_A: "dashed", L_B: "dashed"},
            "set": {"tray": {"cups": 0}, "anna": {"state": "idle"}, "ben": {"state": "idle"}},
            "beats": [
                B("At breakfast, the sandwich needs its toast first. In the code, the toast is the import, and the sandwich is the report.",
                  mark=["anna", "ben"],
                  notes=[["top", "toast before sandwich: import before report", "sand"]]),
                B("The plain plan is a timer: toast at 00:30, sandwich at 02:00. Some nights, it is late.",
                  "The plain plan is a timer: toast at twelve thirty, sandwich at two. Some nights, it is late.",
                  mark=["timer"], set={"anna": {"state": "work"}}, move=[[T_A, "ping", 0]]),
                B("Over 30 nights, the timer built 2 reports from half a toast.",
                  "Over thirty nights, the timer built two reports from half a toast.",
                  mark=["timer"], set={"timer": {"ringing": True}},
                  notes=[["left", "cron: 2 of 30 reports wrong", "danger"]]),
                B("So Leo, the expediter, calls each step when its inputs are ready. That plan, a DAG, was wrong on 0 of 30 nights.",
                  "So Leo, the expediter, calls each step when its inputs are ready. That plan, a DAG, was wrong on zero of thirty nights.",
                  mark=["leo"], set={"timer": {"ringing": False}, "anna": {"state": "idle"}, "ben": {"state": "work"}},
                  links={L_A: "solid", L_B: "solid"},
                  move=[[L_A, "back", 0, "back"], [L_B, "msg", 1100]],
                  notes=[["right", "the DAG: 0 of 30 wrong", "mint"]]),
                B("Each run keeps its logical date. Then Ben is called away too soon.",
                  mark=["rail"],
                  notes=[["top", "each slip carries its logical date", "plain"]]),
            ],
        },
        {   # chapter 2, part 1: a retry needs a task that is safe to run twice
            "part": 1,
            "title": "A second try adds a second latte",
            "chips": ["`INSERT INTO`, or overwrite the day's partition", "Append: 2 rows; overwrite: 1 row",
                      "Retries on an append inflate totals, all green"],
            "callout": ["insight", "Rule", "Read your own logical date, and replace your own day."],
            "show": ALL,
            "set": {"tray": {"cups": 0}, "anna": {"state": "idle"}, "ben": {"state": "idle"}},
            "beats": [
                B("On 6 November, Ben puts the latte on the tray. Then he is called away before he says done.",
                  "On the sixth of November, Ben puts the latte on the tray. Then he is called away before he says done.",
                  mark=["ben"], set={"tray": {"cups": 1}, "ben": {"state": "work"}},
                  move=[[B_T, "write", 0], [L_B, "kill", 1300, "back"]]),
                B("Leo sees a failed attempt, and calls the latte again.",
                  mark=["leo"], move=[[L_B, "msg", 0]]),
                B("A barista who adds a cup leaves two lattes. In the code, `INSERT INTO` gave 2 rows, and the report doubled.",
                  "A barista who adds a cup leaves two lattes. In the code, insert into gave two rows, and the report doubled.",
                  mark=["tray"], set={"tray": {"cups": 2}}, move=[[B_T, "write", 0]],
                  notes=[["right", "append: 2 rows, 11,949,314", "danger"]]),
                B("A barista who replaces the cup at the slip number leaves one: the true total.",
                  mark=["tray"], set={"tray": {"cups": 1}},
                  notes=[["right", "overwrite: 1 row, 5,974,657", "mint"]]),
                B("Over 90 nights, the appending pipeline ended 28.0% too high, and each run was green. So who reruns what?",
                  "Over ninety nights, the appending pipeline ended twenty-eight point zero percent too high, and each run was green. So who reruns what?",
                  mark=["leo"],
                  notes=[["top", "append: 28.0% too high, all green", "danger"]]),
            ],
        },
        {   # chapter 3, part 2: three layers, three kinds of retry
            "part": 2,
            "title": "Three layers each rerun their own work",
            "chips": ["Airflow `retries`, `spark.task.maxFailures`, a lost pod", "Spark tries a task 4 times; Airflow sees none",
                      "A preempted batch task writes again"],
            "show": ALL,
            "set": {"tray": {"cups": 1}, "anna": {"state": "idle"}, "ben": {"state": "idle"}},
            "beats": [
                B("Three layers rerun work. Leo reruns a whole step: in the code, Airflow retries a failed task.",
                  mark=["leo"], move=[[L_B, "msg", 0]],
                  notes=[["top", "orchestrator: a failed task", "plain"]]),
                B("Inside one order, Ben remakes a bad shot himself. Spark gives one task 4 attempts, and Leo never sees them.",
                  "Inside one order, Ben remakes a bad shot himself. Spark gives one task four attempts, and Leo never sees them.",
                  mark=["ben"], set={"ben": {"state": "work"}},
                  notes=[["right", "engine: a failed Spark task", "plain"]]),
                B("The shop manager moves baristas away. Kubernetes can take back cores, and a batch task dies.",
                  mark=["anna"], set={"ben": {"state": "idle"}}, move=[[L_A, "kill", 0, "back"]],
                  notes=[["left", "resource manager: a lost container", "plain"]]),
                B("So a write can happen twice in more than one way. The task, not the layer, decides what a second run does.",
                  mark=["tray"]),
                B("Find the layer first. Then, one morning, Anna falls behind.",
                  mark=["anna"]),
            ],
        },
        {   # chapter 4, part 3: speculation, a slow machine or skew
            "part": 3,
            "title": "A copy rescues a slow grinder, not skew",
            "chips": ["`spark.speculation`, off by default", "Slow machine: 120 s, and 48 s with copies",
                      "Skew: 144 s with or without a copy"],
            "show": ALL,
            "set": {"tray": {"cups": 1}, "anna": {"state": "idle"}, "ben": {"state": "idle"}},
            "beats": [
                B("One stage has 200 orders on 20 places. A healthy stage takes 40 seconds.",
                  "One stage has two hundred orders on twenty places. A healthy stage takes forty seconds.",
                  mark=["rail"], set={"rail": {"orders": ["11", "12", "13", "14", "15", "16"]}},
                  notes=[["top", "200 tasks on 20 slots: 40 s", "plain"]]),
                B("Anna's grinder runs 30 times slower, and the stage takes 120 seconds.",
                  "Anna's grinder runs thirty times slower, and the stage takes one hundred twenty seconds.",
                  mark=["anna"], set={"anna": {"state": "work"}},
                  notes=[["left", "a slow machine: 120 s", "danger"]]),
                B("So Leo gives a copy of her order to Ben, and the first cup wins. In the code, that is speculative execution: 48 seconds.",
                  "So Leo gives a copy of her order to Ben, and the first cup wins. In the code, that is speculative execution: forty-eight seconds.",
                  mark=["ben"], set={"ben": {"state": "work"}}, move=[[L_B, "msg", 0], [L_B, "back", 1200, "back"]],
                  notes=[["right", "a copy wins: 48 s", "mint"]]),
                B("Then an office orders many coffees under one name. A copy makes the same big order: 144 seconds.",
                  "Then an office orders many coffees under one name. A copy makes the same big order: one hundred forty-four seconds.",
                  mark=["anna", "ben"],
                  notes=[["top", "skew: 144 s with or without a copy", "danger"]]),
                B("That is skew: split the key. Then a fee bug comes to light.",
                  mark=["rail"]),
            ],
        },
        {   # chapter 5, part 4: backfills, and back to the breakfast rush
            "part": 4,
            "title": "A backfill replays 90 days in waves",
            "chips": ["`airflow backfill create ... --max-active-runs 8`", "365 runs, 16 at once: 23 waves, 7.7 hours",
                      "An appending task doubles each day"],
            "show": ALL,
            "set": {"tray": {"cups": 1}, "anna": {"state": "idle"}, "ben": {"state": "idle"},
                    "rail": {"orders": ["11", "12", "13", "14", "15", "16"]}},
            "beats": [
                B("The fee bug was live for 90 days. A counter cannot remake old orders, but a pipeline can.",
                  "The fee bug was live for ninety days. A counter cannot remake old orders, but a pipeline can.",
                  mark=["rail"],
                  notes=[["top", "90 past days need a new run each", "sand"]]),
                B("In the code, Airflow 3 runs a backfill, if the input of each day is still stored.",
                  "In the code, Airflow three runs a backfill, if the input of each day is still stored.",
                  mark=["leo"], move=[[L_A, "msg", 0], [L_B, "msg", 300]]),
                B("For 365 daily runs, 16 at once took 23 waves, 7.7 hours. One at a time took 121.7 hours.",
                  "For three hundred sixty-five daily runs, sixteen at once took twenty-three waves, seven point seven hours. One at a time took one hundred twenty-one point seven hours.",
                  mark=["rail"],
                  notes=[["left", "16 at once: 7.7 h; 1 at once: 121.7 h", "plain"]]),
                B("Run twice, the appending load doubled each day. The overwriting load stayed exact.",
                  mark=["tray"], set={"tray": {"cups": 2}},
                  notes=[["right", "append 2.00, overwrite 1.00", "danger"]]),
                B("Next morning, each slip gives one latte. Do your retried tasks run `INSERT INTO`?",
                  "Next morning, each slip gives one latte. Do your retried tasks run insert into?",
                  mark=["tray"], set={"tray": {"cups": 1}},
                  notes=[["top", "retries on INSERT INTO in your DAGs?", "mint"]]),
            ],
        },
    ],
}
