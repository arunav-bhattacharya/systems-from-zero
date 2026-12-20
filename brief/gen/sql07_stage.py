"""The stage of lesson sql-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the finance office of your payment company. Anna reads bank statements with a ruler under the
   current line and a sheet of paper over the lines that she does not want.
2. The people: Anna; Elena and Jonas, two customers in the login data.
3. The stake: the company statement shows -350000 on its first line, where -100000 belongs, and a check of the last
   balance never finds it. Later, a count of failures would lock Jonas out for a run that never happened.
4. The search: one line at a time, with the ruler: which lines does the sheet leave in view? That set is the frame.
5. The first fix that fails: trust the default frame. It takes in each peer, and it ends at the current line, so
   last_value returns the line itself. GROUP BY counts Jonas's 4 failures as if they were one run.
6. The turn: a unique tiebreak, a frame measured in days, the full frame for last_value; number twice and subtract
   for the islands; a mark at each long gap and a running sum for the sessions.
7. The return: the four 09:00 lines show their own balances, Elena's run is one island and Jonas keeps his account.
   In your code: where does the frame of each window end?

The picture is the analogy of the lesson (brief/retrofit/sql-07.md): the bank statement of the lesson on window
functions again, with a ruler under one line and a sheet of paper that covers the lines outside the frame. A run of
declined lines is an island. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The statement stands at the back on the centre line.
Anna and the stopwatch of the time gap are a mirror pair; Anna has a link to the statement along u = -9. The
summary page of GROUP BY stands at the front on the centre line.
"""

A_S = "as"      # Anna-statement

ACCT900 = lambda v: [["entry 2", v[0]], ["entry 4", v[1]], ["entry 6", v[2]], ["entry 8", v[3]]]
MARCH = lambda v: [["12 March", ""], ["15 March", ""], ["25 March", ""], ["31 March", v]]
METRO = lambda v: [["ride 5.50", v[0]], ["ride 2.75", v[1]], ["ride 2.75", v[2]], ["ride 2.75", v[3]]]
ELENA = [["ok", "1-1=0"], ["ok", "2-2=0"], ["fail", "3-1=2"], ["fail", "8-6=2"], ["ok", "9-3=6"]]
SESS = lambda last: [["20 Jan", "1"], ["19:40", "2"], ["19:52 fail", "3"], ["19:58 ok", last]]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. A printed bank statement stands at the back in the middle. A ruler can lie under one "
           "line, and a grey sheet of paper can cover lines. Anna stands on the left. A stopwatch for the time gap "
           "stands on the right. A summary page of GROUP BY stands at the front.",
    "legend": [["Anna reads a line", "req"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -218, 340, 500]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-222, 120], "phone": [0, 230]},
        "right": {"wide": [222, 120], "phone": [0, 260]},
    },
    "things": {
        "stmt": {"kind": "BankStatement", "at": [-9, 9], "phone": [-9, 9], "name": "Statement",
                 "opts": {"title": "acct 900", "rows": ACCT900(["-350000"] * 4)}},
        "anna": {"kind": "Person", "at": [-9, -2], "phone": [-9, 0], "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "watch": {"kind": "Stopwatch", "at": [2, 9], "phone": [0, 9], "name": "Time gap",
                  "opts": {"value": .3}},
        "page": {"kind": "NoteCard", "at": [8, -8], "phone": [7, -7], "name": "Summary page",
                 "opts": {"title": "GROUP BY", "rows": ["Jonas", "fail: 4", ""]}},
    },
    "links": {
        A_S: ["anna", "stmt", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the default frame takes in ties
            "part": 0,
            "title": "Four 09:00 entries tie, so each line shows the sum of all four",
            "chips": ["`sum(...) OVER (ORDER BY created_at)`", "The default frame ends at the last peer",
                      "Only the last line of a batch is correct"],
            "show": ["stmt", "anna", "watch"],
            "beats": [
                {"say": "Anna checks the company account 900. Its statement starts with four entries at 09:00.",
                 "voice": "Anna checks the company account, nine hundred. Its statement starts with four entries at nine o'clock.",
                 "mark": ["stmt"], "dim": ["watch"],
                 "notes": [["top", "account 900: four entries at 09:00", "sand"]]},
                {"say": "The first line must show -100000. It shows -350000.",
                 "voice": "The first line must show minus one hundred thousand. It shows minus three hundred fifty thousand.",
                 "mark": ["stmt"], "dim": ["watch"], "set": {"stmt": {"red": [0]}},
                 "notes": [["left", "line 1: -350000, not -100000", "danger"]]},
                {"say": "Anna lays the ruler under the first line. The three peers below it stay in view.",
                 "mark": ["anna"], "dim": ["watch"], "set": {"stmt": {"ruler": 0}}, "move": [[A_S, "req", 0]],
                 "notes": [["right", "rows_seen: 4", "danger"]]},
                {"say": "In the code, the default frame ends at the last peer. So Anna adds `entry_id` to the order.",
                 "voice": "In the code, the default frame ends at the last peer. So Anna adds the entry id to the order.",
                 "mark": ["stmt"], "dim": ["watch"], "set": {"stmt": {"cover": [1, 2, 3], "rows": ACCT900(["-100000", "", "", ""]), "red": []}},
                 "notes": [["right", "ORDER BY created_at, entry_id", "mint"]]},
                {"say": "Now the first line reads -100000. But what if the frame counts days?",
                 "voice": "Now the first line reads minus one hundred thousand. But what if the frame counts days?",
                 "mark": ["stmt"], "dim": ["watch"], "set": {"stmt": {"cover": [], "ruler": None,
                                                   "rows": ACCT900(["-100000", "-180000", "-210000", "-350000"])}},
                 "notes": [["left", "-100000, -180000, -210000, -350000", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: ROWS, RANGE and GROUPS
            "part": 1,
            "title": "Six rows back reaches 1 March; six days back reaches 25 March",
            "chips": ["`RANGE BETWEEN interval '6 days' PRECEDING`", "ROWS counts lines, RANGE measures days",
                      "WHERE before the window cuts February"],
            "show": ["stmt", "anna", "watch"],
            "set": {"stmt": {"title": "March", "rows": MARCH(""), "ruler": 3}, "watch": {"value": .2}},
            "beats": [
                {"say": "The company wants a 7-day sales line for March: each day, plus the six days before it.",
                 "voice": "The company wants a seven-day sales line for March: each day, plus the six days before it.",
                 "mark": ["anna"],
                 "notes": [["top", "a 7-day sales line for March", "sand"]]},
                {"say": "Anna counts six lines back from 31 March. She reaches 1 March: the full month.",
                 "voice": "Anna counts six lines back from the thirty-first of March. She reaches the first of March: the full month.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": MARCH("211132"), "red": [3]}},
                 "move": [[A_S, "req", 0]],
                 "notes": [["left", "ROWS 6 PRECEDING: 211132", "danger"]]},
                {"say": "Six lines back is not six days back. So Anna covers each line more than six days earlier.",
                 "mark": ["watch"], "set": {"stmt": {"cover": [0, 1], "rows": MARCH("53325"), "red": []}},
                 "notes": [["right", "6 days back: 25 and 31 March", "plain"]]},
                {"say": "Now the line shows 53325. In the code, ROWS counts lines, and RANGE measures the sort value.",
                 "voice": "Now the line shows fifty-three thousand three hundred twenty-five. In the code, rows counts lines, and range measures the sort value.",
                 "mark": ["stmt"],
                 "notes": [["left", "RANGE interval '6 days': 53325", "mint"]]},
                {"say": "So Anna turns to a harder column: the smallest payment of each shop.",
                 "mark": ["anna"], "set": {"stmt": {"cover": []}}},
            ],
        },
        {   # chapter 3, part 3: last_value and where the frame ends
            "part": 2,
            "title": "With the default frame, last_value returns the line itself",
            "chips": ["`last_value(amount_minor) OVER w`", "The frame ends at the current line",
                      "It looks correct for the wrong reason"],
            "callout": ["warn", "Rule", "Give last_value the full frame, or use min with no ORDER BY."],
            "show": ["stmt", "anna", "watch"],
            "set": {"stmt": {"title": "Metro", "rows": METRO(["", "", "", ""])}},
            "beats": [
                {"say": "The fraud team wants each payment next to the smallest of its shop. Anna sorts each shop from the largest down.",
                 "mark": ["anna"],
                 "notes": [["top", "largest first, so last_value = smallest?", "plain"]]},
                {"say": "At Metro Transit, the ride of 5.50 shows 550: its own amount.",
                 "voice": "At Metro Transit, the ride of five point five zero shows its own amount.",
                 "mark": ["stmt"], "set": {"stmt": {"ruler": 0, "cover": [1, 2, 3], "rows": METRO(["550", "", "", ""]), "red": [0]}},
                 "move": [[A_S, "req", 0]],
                 "notes": [["left", "last_value on the 5.50 ride: 550", "danger"]]},
                {"say": "The sheet covers each line under the ruler. The frame ends at the current line, so its last line is itself.",
                 "mark": ["stmt"],
                 "notes": [["right", "the default frame ends at the current row", "danger"]]},
                {"say": "Anna lifts the sheet: the full frame. Now each ride shows 275, the true smallest.",
                 "voice": "Anna lifts the sheet: the full frame. Now each ride shows two hundred seventy-five, the true smallest.",
                 "mark": ["stmt"], "set": {"stmt": {"cover": [], "ruler": None, "rows": METRO(["275"] * 4), "red": []}},
                 "notes": [["right", "the full frame: 275 on each ride", "mint"]]},
                {"say": "In the code, that is ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING. Then security brings the logins.",
                 "voice": "In the code, that is rows between unbounded preceding and unbounded following. Then security brings the logins.",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: gaps and islands, number twice and subtract
            "part": 3,
            "title": "GROUP BY counts Jonas's 4 failures; the islands are runs of 2",
            "chips": ["Two `row_number()` calls, then subtract", "Inside a run, the difference stays",
                      "GROUP BY joins runs that a success splits"],
            "show": ["stmt", "anna", "watch"],
            "set": {"stmt": {"title": "Elena", "rows": ELENA, "red": [2, 3]}},
            "beats": [
                {"say": "Security wants to lock an account after three failed logins in a row.",
                 "mark": ["stmt"],
                 "notes": [["top", "lock after 3 failures in a row", "sand"]]},
                {"say": "GROUP BY counts 4 failures for Jonas, so a rule of 3 locks him out. But his failures came in pairs.",
                 "voice": "Group by counts four failures for Jonas, so a rule of three locks him out. But his failures came in pairs.",
                 "mark": ["page"], "add": ["page"],
                 "notes": [["left", "GROUP BY: Jonas has 4 failures", "danger"]]},
                {"say": "So Anna numbers the logins two times: all of them, then each outcome alone. Then she subtracts.",
                 "mark": ["anna"], "move": [[A_S, "req", 0]]},
                {"say": "Inside a run, the two numbers go up together. Elena's six failures all get 2, so they are one island.",
                 "voice": "Inside a run, the two numbers go up together. Elena's six failures all get two, so they are one island.",
                 "mark": ["stmt"], "set": {"stmt": {"hot": [2, 3]}},
                 "notes": [["right", "Elena: one island of 6 failures", "mint"]]},
                {"say": "Jonas gets two islands of 2 and keeps his account. But a session has only a gap in time.",
                 "voice": "Jonas gets two islands of two and keeps his account. But a session has only a gap in time.",
                 "mark": ["page"], "set": {"page": {"rows": ["Jonas", "island: 2", "island: 2"]}},
                 "notes": [["left", "islands: Jonas 2 and 2", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: sessions; back to the first scene
            "part": 4,
            "title": "A mark at each long gap, then a running sum, numbers sessions",
            "chips": ["`lag(occurred_at)`, then a running `sum`", "A gap of more than 10 minutes starts one",
                      "A window inside a window is an error"],
            "callout": ["insight", "Rule", "Mark the start of each island first. Then number the islands with a running sum."],
            "show": ["stmt", "anna", "watch", "page"],
            "set": {"stmt": {"title": "Elena", "rows": SESS("")}, "page": {"rows": ["Jonas", "island: 2", "island: 2"]},
                    "watch": {"value": .5}},
            "beats": [
                {"say": "A session is a burst of logins less than 10 minutes apart. The counters cannot see that gap.",
                 "voice": "A session is a burst of logins less than ten minutes apart. The counters cannot see that gap.",
                 "mark": ["watch"],
                 "notes": [["top", "a session: gaps under 10 minutes", "sand"]]},
                {"say": "So Anna marks each login more than 10 minutes after the one before, with `lag()`.",
                 "voice": "So Anna marks each login more than ten minutes after the one before, with lag.",
                 "mark": ["stmt"], "set": {"stmt": {"hot": [0, 1, 2]}}, "move": [[A_S, "req", 0]],
                 "notes": [["left", "starts_session: 1 after a long gap", "plain"]]},
                {"say": "A running sum of the marks numbers the sessions. Elena's success at 19:58 joins her third session.",
                 "voice": "A running sum of the marks numbers the sessions. Elena's success at nineteen fifty-eight joins her third session.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": SESS("3"), "hot": [3]}},
                 "notes": [["right", "sessions 1, 2, 3", "mint"]]},
                {"say": "With a 2-minute rule, that success starts a fourth. One window cannot read another, so the query has two levels.",
                 "voice": "With a two-minute rule, that success starts a fourth. One window cannot read another, so the query has two levels.",
                 "mark": ["watch"], "set": {"stmt": {"rows": SESS("4")}, "watch": {"value": .1}},
                 "notes": [["right", "2 minutes: 19:58 starts session 4", "plain"]]},
                {"say": "Back at account 900, each line shows its own balance. Where do the frames in your code end?",
                 "voice": "Back at account nine hundred, each line shows its own balance. Where do the frames in your code end?",
                 "mark": ["stmt"], "set": {"stmt": {"title": "acct 900", "rows": ACCT900(["-100000", "-180000", "-210000", "-350000"]),
                                                   "hot": []}, "watch": {"value": .3}},
                 "notes": [["top", "where does each frame end in your code?", "mint"],
                           ["left", "-100000, -180000, -210000, -350000", "mint"], ["right", "Jonas keeps his account", "mint"]]},
            ],
        },
    ],
}
