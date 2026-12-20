"""The stage of lesson derive-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of Omar's coffee shops. Each sale goes on the next line of one notebook, and clerks keep
   copies of it: the takings sheet on the wall and Ben's cards.
2. The people: Nina keeps the takings sheet (a derived table), Ben keeps his cards (the search index, later a running
   count), and Omar, the owner, reads the takings.
3. The stake: if the till writes the notebook and each copy in one step, Ben steps out for 3 minutes and 9,000 sales
   fail. And Omar now wants the net takings, so the method of the sheet must change under his eyes.
4. The search: one line from near: its number gives the order, until a second notebook (disputes) has no shared order
   with it, and 76 of 1,000 refunds reach Ben before their decision.
5. The first fix that fails: two clerks and two methods for one number (lambda). The number jumps at each batch run.
6. The turn: one method. Nina takes a fresh sheet and starts again at page one of the notebook (kappa), by the date in
   each line (event time), and Omar moves the readers in shares while sheet v1 still runs.
7. The return: next morning Omar reads the net takings on sheet v2. In your code: which store is the record, and does
   the log keep enough days for a replay?

The picture is the analogy of the lesson (brief/retrofit/derive-01.md and the key "analogy"): the coffee shop notebook
of the course (found-01, msg-02: a log), with the takings sheet on the wall as the derived table and a fresh sheet for
the replay. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). A board (the notebook, a tally, the cards) stands
with its top at its place and reaches down. Each sheet is a paper tally: gross on v1, net on v2. The notebook is on the centre line at the back, and Omar is on the centre
line at the front. Nina (link along u = -8) and Ben (link along v = 8) are a mirror pair, and so are sheet v1 in front
of Nina and Ben's cards beside Ben. Sheet v2 (link along v = -1, from Nina) and the disputes notebook (link along
u = 1, to Ben) are the second mirror pair; each shows only in its own steps. On the phone, the notebook stands higher, sheet v1 stands
in front of Nina along v = 0, and sheet v2 behind her along u = -10.
"""

B_N, B_B, N_1, B_C, N_2, D_B = "bn", "bb", "n1", "bc", "n2", "db"

ALL = ["book", "nina", "ben", "v1", "cards", "omar"]
SALES = ["sale", "sale", "sale", "rfnd", "sale", "sale"]


def book(n=6, new=None):
    ls = [dict(t=t) for t in SALES[:n]]
    if new is not None:
        ls[new]["k"] = "new"
    return {"lines": ls}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. An open notebook of sales stands upright at the back. Nina stands in front of it "
           "on the left with the takings sheet v1, and Ben stands on the right with his cards. Omar, the owner, stands "
           "at the front. A fresh sheet v2 and a second notebook for disputes come in later steps.",
    "legend": [["a line copied from a notebook", "msg"], ["a line written on a copy", "write"],
               ["a late line", "slow"]],
    "view": {"wide": [-350, -200, 700, 384], "phone": [-170, -224, 340, 474]},
    "slots": {
        "top": {"wide": [0, -182], "phone": [0, -206]},
        "left": {"wide": [-222, 160], "phone": [0, 196]},
        "right": {"wide": [222, 160], "phone": [0, 226]},
    },
    "things": {
        "book": {"kind": "ReadPage", "at": [-8, 8], "phone": [-10, 10], "name": "The notebook", "tag": "over", "opts": book()},
        "nina": {"kind": "Person", "at": [-8, -1], "phone": [-10, 0], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [1, 8], "phone": [0, 10], "name": "Ben",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "v1": {"kind": "Tally", "at": [-8, -9], "phone": [-5, 0], "name": "Sheet v1",
               "opts": {"total": "gross", "marks": 4}},
        "cards": {"kind": "IndexBook", "at": [9, 8], "phone": [0, 5], "name": "Ben's cards",
                  "opts": {"rows": ["m-cafe", "m-deli", "m-bar"]}},
        "v2": {"kind": "Tally", "at": [-15, -1], "phone": [-10, 4], "name": "Sheet v2", "tag": "over",
               "opts": {"total": "net", "marks": 0}},
        "disp": {"kind": "Ledger", "at": [1, 15], "phone": [-4, 10], "name": "Disputes", "tag": "over",
                 "opts": {"rows": 3, "fresh": False}},
        "omar": {"kind": "Person", "at": [6, -6], "phone": [7, -7], "name": "Omar, owner",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
    },
    "links": {
        B_N: ["book", "nina", {"heads": "end"}],
        B_B: ["book", "ben", {"heads": "end"}],
        N_1: ["nina", "v1", {"heads": "end"}],
        B_C: ["ben", "cards", {"heads": "end"}],
        N_2: ["nina", "v2", {"heads": "end"}],
        D_B: ["disp", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one record, many copies; the dual write fails, the log keeps each sale
            "part": 0,
            "title": "Copy from the notebook: no sale fails",
            "chips": ["CDC reads the write-ahead log", "Search is down for 3 minutes",
                      "One write to all five: 9,000 fail"],
            "callout": ["insight", "Rule", "Write each fact one time, to one system of record."],
            "show": ALL,
            "links": {N_2: "hide", D_B: "hide"},
            "beats": [
                {"say": "Omar owns coffee shops, and each sale goes on the next line of one notebook.",
                 "mark": ["book"], "set": {"book": book(6, new=5)},
                 "notes": [["top", "the notebook: the system of record", "sand"]]},
                {"say": "Nina copies the takings sheet from it, and Ben copies the search cards.",
                 "mark": ["nina", "ben"],
                 "move": [[B_N, "msg", 0], [B_B, "msg", 300], [N_1, "write", 1300], [B_C, "write", 1600]],
                 "notes": [["left", "sheet v1: a derived table", "sand"], ["right", "Ben's cards: a derived copy", "sand"]]},
                {"say": "First idea: the till writes all the copies in one step. "
                        "Ben steps out for 3 minutes, and 9,000 sales fail.",
                 "voice": "First idea: the till writes all the copies in one step. "
                          "Ben steps out for three minutes, and nine thousand sales fail.",
                 "mark": ["ben"],
                 "notes": [["top", "one write to all five: 9,000 sales fail", "danger"]]},
                {"say": "So the till writes only the notebook, and no sale fails. "
                        "Ben falls 9,000 lines behind, then catches up.",
                 "voice": "So the till writes only the notebook, and no sale fails. "
                          "Ben falls nine thousand lines behind, then catches up.",
                 "mark": ["ben"], "move": [[B_B, "msg", 0], [B_B, "msg", 400], [B_B, "msg", 800]],
                 "notes": [["top", "the log first: 30,000 sales, 0 fail", "mint"], ["right", "9,000 lines behind, then caught up", "plain"]]},
                {"say": "In the code, CDC copies the write-ahead log into Kafka. "
                        "In which order do the lines arrive?",
                 "voice": "In the code, change data capture copies the write-ahead log into Kafka. "
                          "In which order do the lines arrive?",
                 "mark": ["book"],
                 "notes": [["top", "the notebook is PostgreSQL, read by CDC", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: one log gives one order; a second notebook has none
            "part": 1,
            "title": "A refund overtakes its dispute decision",
            "chips": ["Two logs: disputes and payments", "76 of 1,000 refunds arrive first",
                      "1,140.00 of wrong fees"],
            "show": ALL + ["disp"],
            "links": {N_2: "hide"},
            "beats": [
                {"say": "One notebook gives each line one number, so a refund never comes before its sale.",
                 "mark": ["book"], "set": {"book": book(6, new=3)}, "move": [[B_N, "msg", 0], [B_B, "msg", 300]],
                 "notes": [["top", "one notebook: one order", "plain"]]},
                {"say": "But disputes have their own notebook, and Ben reads both to tell each shop about refunds.",
                 "mark": ["disp"], "move": [[D_B, "msg", 0], [B_B, "msg", 600]],
                 "notes": [["right", "two notebooks, no shared order", "danger"]]},
                {"say": "A refund with no decision costs the shop 15.00. "
                        "The decision comes up to 2.5 seconds late.",
                 "voice": "A refund with no decision costs the shop fifteen. "
                          "The decision comes up to two point five seconds late.",
                 "mark": ["disp"], "move": [[D_B, "slow", 0], [B_B, "msg", 300]]},
                {"say": "76 of 1,000 refunds beat their decision. "
                        "The shops pay 1,140.00 of wrong fees.",
                 "voice": "Seventy-six of one thousand refunds beat their decision. "
                          "The shops pay one thousand one hundred forty of wrong fees.",
                 "mark": ["ben"],
                 "notes": [["top", "76 early refunds, 1,140.00 of fees", "danger"]]},
                {"say": "In the code, the refund carries the offset of its decision, and 0 come early. "
                        "Now Omar wants fresher numbers.",
                 "voice": "In the code, the refund carries the offset of its decision, and zero come early. "
                          "Now Omar wants fresher numbers.",
                 "mark": ["ben"], "move": [[D_B, "slow", 0], [B_B, "msg", 900]],
                 "notes": [["top", "0 early, a wait of 1,255 ms at most", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: lambda, two methods for one number
            "part": 2,
            "title": "Two methods give one number two answers",
            "chips": ["A batch layer and a speed layer", "The number jumps at each batch run",
                      "Each fix happens two times"],
            "show": ALL,
            "links": {N_2: "hide", D_B: "hide"},
            "beats": [
                {"say": "Nina recounts the full notebook in each batch run, so her number is hours old.",
                 "mark": ["nina"], "move": [[B_N, "msg", 0], [N_1, "write", 900]],
                 "notes": [["left", "batch layer: hours old", "plain"]]},
                {"say": "So Ben keeps a running count of the last hours. "
                        "Omar adds the two numbers when he reads.",
                 "mark": ["omar"], "move": [[B_B, "msg", 0], [B_C, "write", 700]],
                 "notes": [["right", "speed layer: the last hours", "plain"]]},
                {"say": "But Nina counts refunds, and Ben skips them. "
                        "Nina uses the rates of yesterday, and Ben uses live rates.",
                 "mark": ["nina", "ben"],
                 "notes": [["left", "refunds in, rates of yesterday", "danger"], ["right", "refunds out, live rates", "danger"]]},
                {"say": "At each batch run, the number jumps wherever the two disagree. "
                        "No customer caused it.",
                 "mark": ["omar"],
                 "notes": [["top", "the number jumps at each batch run", "danger"]]},
                {"say": "In the code, this is the Lambda Architecture: two codebases for one answer. "
                        "Can one method do it all?",
                 "voice": "In the code, this is the lambda architecture: two codebases for one answer. "
                          "Can one method do it all?",
                 "mark": ["nina", "ben"],
                 "notes": [["top", "each fix happens two times", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: kappa, replay the notebook into a fresh sheet
            "part": 3,
            "title": "Replay the notebook into a fresh sheet",
            "chips": ["A second job from offset 0", "v2 catches up in 16 minutes",
                      "Processing time puts a month on day 30"],
            "show": ALL + ["v2"],
            "links": {D_B: "hide"},
            "beats": [
                {"say": "Omar now wants net takings. Nina keeps one method, and she starts a fresh sheet at page one.",
                 "mark": ["v2"], "move": [[B_N, "msg", 0], [N_2, "write", 800]],
                 "notes": [["left", "sheet v2: a second job from offset 0", "sand"]]},
                {"say": "Kafka keeps 7 days by default, so Nina sets 30 days.",
                 "voice": "Kafka keeps seven days by default, so Nina sets thirty days.",
                 "mark": ["book"],
                 "notes": [["top", "retention.ms: 7 days by default", "plain"]]},
                {"say": "First try: she files each sale by her own clock. "
                        "The whole month lands on day 30.",
                 "voice": "First try: she files each sale by her own clock. "
                          "The whole month lands on day thirty.",
                 "mark": ["v2"], "set": {"v2": {"total": "0.00", "marks": 1}},
                 "notes": [["top", "processing time: 554,322.25 on day 30", "danger"]]},
                {"say": "So she uses the date in each line: the event time. "
                        "The first day gets 19,684.20.",
                 "voice": "So she uses the date in each line: the event time. "
                          "The first day gets about nineteen thousand seven hundred.",
                 "mark": ["v2"], "set": {"v2": {"total": "net", "marks": 3}},
                 "notes": [["top", "event time: each sale on its own day", "mint"]]},
                {"say": "She gains 395 lines a minute, so 6,000 old lines take 16 minutes. "
                        "When can Omar move?",
                 "voice": "She gains three hundred ninety-five lines a minute, so six thousand old lines take sixteen minutes. "
                          "When can Omar move?",
                 "mark": ["nina"], "set": {"v2": {"total": "net", "marks": 5}},
                 "move": [[B_N, "msg", 0], [N_2, "write", 300], [B_N, "msg", 600], [N_2, "write", 900]],
                 "notes": [["left", "reads 400 a minute, 5 new arrive", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: cut over with a way back; back to the first scene
            "part": 4,
            "title": "Move the readers, and keep v1 to the end",
            "chips": ["A stable share: 5%, 25%, 100%", "A rollback is one assignment",
                      "A replay repeats side effects"],
            "callout": ["warn", "Rule", "Keep sheet v1 running until the last step."],
            "show": ALL + ["v2"],
            "set": {"v2": {"total": "net", "marks": 5}},
            "links": {D_B: "hide"},
            "beats": [
                {"say": "Nobody moves while sheet v2 is behind. A half built sheet misses the recent days.",
                 "voice": "Nobody moves while the new sheet is behind. A half built sheet misses the recent days.",
                 "mark": ["v2"],
                 "notes": [["left", "lag above 0: move nobody", "plain"]]},
                {"say": "At lag 0, Omar moves 5% of the shops, then 25%, then 100%.",
                 "voice": "At lag zero, Omar moves five percent of the shops, then twenty-five percent, then all.",
                 "mark": ["omar"],
                 "notes": [["top", "5%, then 25%, then 100%", "mint"], ["right", "a hash keeps each shop on one sheet", "plain"]]},
                {"say": "Until then, a rollback is one move back to sheet v1, which never stopped.",
                 "voice": "Until then, a rollback is one move back to the old sheet, which never stopped.",
                 "mark": ["v1"], "move": [[N_1, "write", 0]],
                 "notes": [["left", "a way back until the last step", "mint"]]},
                {"say": "At 100%, Nina bins sheet v1, with no way back. "
                        "A replay must not send emails again.",
                 "voice": "At one hundred percent, Nina bins the old sheet, with no way back. "
                          "A replay must not send emails again.",
                 "mark": ["v1"], "dim": ["v1"],
                 "notes": [["top", "a replay repeats side effects", "danger"]]},
                {"say": "Next morning, Omar reads the net takings. "
                        "In your code, which store is the record, and does its log keep enough days?",
                 "mark": ["book"], "dim": ["v1"], "links": {N_1: "hide"},
                 "notes": [["top", "which store is your system of record?", "mint"]]},
            ],
        },
    ],
}
