"""The stage of lesson derive-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of Omar's coffee shops, with the notebook where each sale goes on the next line, and
   the copies that clerks keep from it. Omar watches his balance on his phone.
2. The people: Nina keeps the balances sheet (a view), Ben keeps his cards (an index, later a local table of risk),
   and Omar, the owner, reads and refunds.
3. The stake: each copy must stay in step with the notebook while sales keep coming, and Omar must see his own change.
   A refund that he does not see looks like a save that "did not work".
4. The search: one line from near: its line number goes with each change, from the notebook to each copy and to the
   phone.
5. The first fix that fails: read two copies in one look (federation), and poll the phone every 5 seconds: 400
   requests a second, 88.2% with no change, and still 2.67 seconds behind.
6. The turn: push each change with its line number, and let a read after a write wait until Nina's bookmark passes
   the line of that write.
7. The return: next morning Omar refunds and sees the new total at once. In your code: does each write return its
   offset?

The picture is the analogy of the lesson (brief/retrofit/derive-02.md and the key "analogy"): the coffee shop notebook
of the course, the clerks who keep sheets from it with a bookmark (the red ribbon of the notebook is Nina's
bookmark), and the clerk who tells the owner each change with its line number. It is the same scene as derive-01, so
the notebook, the sheet and the cards mean the same there and here. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). A board (the notebook, the tally, the cards) stands with
its top at its place and reaches down. The notebook is on the centre line at the back, and Omar is on the centre line
at the front. Nina (link along u = -8) and Ben (link along v = 8) are a mirror pair, and so are the balances tally in
front of Nina and Ben's cards beside Ben. Omar is linked to the tally with one bend at [6, -9], and the risk desk to Ben
along u = 1 (it shows only in step 3). The phone drawing has the same order, on smaller lines.
"""

B_N, B_B, N_V, B_C, R_B, V_D = "bn", "bb", "nv", "bc", "rb", "vo"

ALL = ["book", "nina", "ben", "view", "cards", "omar"]
LINES = ["sale", "xfer", "sale", "rfnd", "sale", "sale"]


def book(new=None, mark=None):
    ls = [dict(t=t) for t in LINES]
    if new is not None:
        ls[new]["k"] = "new"
    o = {"lines": ls}
    if mark is not None:
        o["mark"] = mark
    return o


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. An open notebook of sales stands upright at the back, with a red bookmark "
           "ribbon. Nina stands in front of it on the left with the balances tally, and Ben stands on the right with "
           "his cards. Omar, the owner, stands at the front, and he holds his phone. A telephone to the "
           "risk desk comes in one step.",
    "legend": [["a line copied from the notebook", "msg"], ["a line written on a copy", "write"],
               ["a request", "req"], ["an answer", "back"], ["a pushed change", "ping"]],
    "view": {"wide": [-350, -200, 700, 384], "phone": [-170, -224, 340, 474]},
    "slots": {
        "top": {"wide": [0, -182], "phone": [0, -206]},
        "left": {"wide": [-222, 160], "phone": [0, 196]},
        "right": {"wide": [222, 160], "phone": [0, 226]},
    },
    "things": {
        "book": {"kind": "ReadPage", "at": [-8, 8], "phone": [-10, 10], "name": "The notebook", "tag": "over",
                 "opts": book(mark=6)},
        "nina": {"kind": "Person", "at": [-8, -1], "phone": [-10, 0], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [1, 8], "phone": [0, 10], "name": "Ben",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "view": {"kind": "Tally", "at": [-8, -9], "phone": [-5, 0], "name": "Balances",
                 "opts": {"total": "", "marks": 4}},
        "cards": {"kind": "IndexBook", "at": [9, 8], "phone": [0, 5], "name": "Ben's cards",
                  "opts": {"rows": ["m-cafe", "m-deli", "m-bar"]}},
        "risk": {"kind": "Telephone", "at": [1, 15], "phone": [-4, 10], "name": "Risk desk", "tag": "over",
                 "opts": {"state": "down"}},
        "omar": {"kind": "Person", "at": [6, -6], "phone": [2, -4], "name": "Omar, owner",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "phone", "skin": "medium",
                          "hair": "#2b211c"}},
    },
    "links": {
        B_N: ["book", "nina", {"heads": "end"}],
        B_B: ["book", "ben", {"heads": "end"}],
        N_V: ["nina", "view", {"heads": "end"}],
        B_C: ["ben", "cards", {"heads": "end"}],
        R_B: ["ben", "risk", {"heads": "both"}],
        V_D: ["view", "omar", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: an index is a copy: copy, catch up, keep up
            "part": 0,
            "title": "The index copies, catches up, keeps up",
            "chips": ["`CREATE INDEX CONCURRENTLY`", "Copy, catch up, keep up",
                      "131 to 136 rows came in mid-build"],
            "show": ALL,
            "links": {R_B: "hide"},
            "beats": [
                {"say": "Each sale goes on the next line of the notebook. "
                        "Now Ben must build a card index with no stop.",
                 "mark": ["book"], "set": {"book": book(new=5, mark=6)},
                 "notes": [["top", "sales do not stop for the build", "sand"]]},
                {"say": "First, Ben copies the notebook as it is now: 3,000,021 lines.",
                 "voice": "First, Ben copies the notebook as it is now: about three million lines.",
                 "mark": ["ben"], "move": [[B_B, "msg", 0], [B_C, "write", 600], [B_B, "msg", 900], [B_C, "write", 1500]],
                 "notes": [["right", "1: copy a snapshot", "plain"]]},
                {"say": "Meanwhile, 131 sales come in, so Ben adds each line that his copy missed.",
                 "voice": "Meanwhile, one hundred thirty-one sales come in, so Ben adds each line that his copy missed.",
                 "mark": ["cards"], "move": [[B_B, "msg", 0], [B_C, "write", 700]],
                 "notes": [["right", "2: catch up with the new lines", "plain"]]},
                {"say": "Then he keeps up with each new line, and both counts agree: 2,350.",
                 "voice": "Then he keeps up with each new line, and both counts agree: two thousand three hundred fifty.",
                 "mark": ["cards"],
                 "notes": [["right", "3: keep up; both counts give 2,350", "mint"]]},
                {"say": "In the code, that is `CREATE INDEX CONCURRENTLY`: copy, catch up, keep up. "
                        "Can clerks outside the database do this?",
                 "voice": "In the code, that is create index concurrently: copy, catch up, keep up. "
                          "Can clerks outside the database do this?",
                 "mark": ["ben"],
                 "notes": [["top", "an index is a copy that the database keeps", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: unbundling and federation
            "part": 1,
            "title": "The log keeps copies in step, not a join",
            "chips": ["A log, CDC and a consumer per store", "Trino reads two stores in one query",
                      "Five systems to learn and run"],
            "show": ALL,
            "links": {R_B: "hide"},
            "beats": [
                {"say": "Each write goes to the notebook first, and each clerk keeps a copy from it. "
                        "That design is an unbundled database.",
                 "mark": ["book"], "move": [[B_N, "msg", 0], [B_B, "msg", 300], [N_V, "write", 1000], [B_C, "write", 1300]],
                 "notes": [["top", "unbundling: one log, many copies", "plain"]]},
                {"say": "Omar tries a second way: one look at Nina's sheet and Ben's cards. "
                        "That is federation.",
                 "mark": ["omar"],
                 "notes": [["top", "federation: one read across two stores", "plain"]]},
                {"say": "If Ben's cards miss 40 payments, Omar sees two versions. "
                        "Federation joins reads, and it keeps nothing in agreement.",
                 "voice": "If Ben's cards miss forty payments, Omar sees two versions. "
                          "Federation joins reads, and it keeps nothing in agreement.",
                 "mark": ["view", "cards"],
                 "notes": [["left", "Nina: each payment", "plain"], ["right", "Ben: 40 payments missing", "danger"]]},
                {"say": "In the code, the notebook is Kafka, fed by CDC. "
                        "No transaction spans products of different teams.",
                 "voice": "In the code, the notebook is Kafka, fed by change data capture. "
                          "No transaction spans products of different teams.",
                 "mark": ["book"],
                 "notes": [["top", "the notebook is a Kafka topic", "sand"]]},
                {"say": "The price is five systems to run. So what code does each clerk run?",
                 "mark": ["nina", "ben"],
                 "notes": [["top", "five systems to learn and watch", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the derivation function, and a local table in place of a call
            "part": 2,
            "title": "One transfer turns into two diffs",
            "chips": ["`Balances.apply`", "-4,500 on the payer, +4,500 on the payee",
                      "The local table is as old as the lag"],
            "show": ALL,
            "links": {R_B: "hide"},
            "beats": [
                {"say": "Nina's rule for one line is plain code: a transfer of 45.00 gives two changes.",
                 "voice": "Nina's rule for one line is plain code: a transfer of forty-five gives two changes.",
                 "mark": ["nina"], "set": {"book": book(new=1, mark=1)},
                 "move": [[B_N, "msg", 0], [N_V, "write", 800], [N_V, "write", 1200]]},
                {"say": "The payer goes down by 4,500 cents, and the payee goes up by 4,500. "
                        "Each change keeps the line number.",
                 "voice": "The payer goes down by four thousand five hundred cents, and the payee goes up by the same. "
                          "Each change keeps the line number.",
                 "mark": ["view"], "set": {"view": {"total": "45.00"}},
                 "notes": [["left", "-4,500 and +4,500, with the offset", "mint"]]},
                {"say": "In the code, that function is `Balances.apply`.",
                 "voice": "In the code, that function is balances dot apply.",
                 "mark": ["nina"],
                 "notes": [["top", "a derivation: one change in, diffs out", "sand"]]},
                {"say": "Ben scores each payment, and he calls the risk desk each time. "
                        "When the desk is down, scoring fails.",
                 "mark": ["risk"], "add": ["risk"], "links": {R_B: "solid"},
                 "move": [[R_B, "req", 0, "back"]],
                 "notes": [["right", "a call for each payment", "danger"]]},
                {"say": "So Ben copies each shop's risk onto his cards, as fresh as his lag. "
                        "How fresh is Omar's phone?",
                 "mark": ["cards"], "remove": ["risk"], "links": {R_B: "hide"},
                 "move": [[B_B, "msg", 0], [B_C, "write", 700]],
                 "notes": [["right", "a stream-table join: risk on the cards", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: push diffs to the phone, each with its line number
            "part": 3,
            "title": "Push each change, with its line number",
            "chips": ["A diff with the offset of its cause", "Push: 50 a second, 0.15 s behind",
                      "A diff applied two times"],
            "callout": ["insight", "Rule", "Send each change with its offset, and apply each offset one time."],
            "show": ALL,
            "set": {"view": {"total": "45.00"}},
            "links": {R_B: "hide"},
            "beats": [
                {"say": "Omar watches his balance on his phone. First, the phone asks every 5 seconds.",
                 "voice": "Omar watches his balance on his phone. First, the phone asks every five seconds.",
                 "mark": ["omar"], "move": [[V_D, "req", 0, "back"], [V_D, "back", 900]],
                 "notes": [["left", "a poll every 5 seconds", "plain"]]},
                {"say": "For 2,000 shops, that is 400 requests a second. "
                        "88.2% of the answers did not change.",
                 "voice": "For two thousand shops, that is four hundred requests a second. "
                          "Eighty-eight point two percent of the answers did not change.",
                 "mark": ["omar"], "move": [[V_D, "req", 0, "back"], [V_D, "back", 600], [V_D, "req", 1200, "back"]],
                 "notes": [["left", "400 a second, 2.67 s behind", "danger"]]},
                {"say": "So Nina pushes each change to the phone: 50 a second, 0.15 seconds behind.",
                 "voice": "So Nina pushes each change to the phone: fifty a second, zero point one five seconds behind.",
                 "mark": ["view"], "move": [[V_D, "ping", 0], [V_D, "ping", 700]],
                 "notes": [["left", "push: 50 a second, 0.15 s behind", "mint"]]},
                {"say": "Each change carries its line number. "
                        "After a gap, the phone asks for each change after its last number.",
                 "mark": ["omar"], "move": [[V_D, "req", 0, "back"], [V_D, "ping", 700]],
                 "notes": [["top", "each diff carries its offset", "plain"]]},
                {"say": "A repeated change has an old number, so the phone ignores it. "
                        "But what about Omar's own refund?",
                 "mark": ["omar"], "move": [[V_D, "ping", 0]],
                 "notes": [["top", "an old offset: applied once, ignored once", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: a streaming view, and a read after the own write; back to the first scene
            "part": 4,
            "title": "Wait for your own line, then read",
            "chips": ["The write returns its offset", "331 of 1,000 reads were stale",
                      "A slow view stays slow"],
            "callout": ["next", "Rule", "Return the offset of each write, and read after it."],
            "show": ALL,
            "set": {"view": {"total": "45.00"}},
            "links": {R_B: "hide"},
            "beats": [
                {"say": "Nina's sheet can be a streaming database view, and it is still a copy. "
                        "Omar refunds and looks at once.",
                 "mark": ["omar"], "set": {"book": book(new=3, mark=3)},
                 "notes": [["top", "a streaming view is a derived copy", "sand"]]},
                {"say": "His total is old: with a poll every 50 ms, 331 of 1,000 reads were stale.",
                 "voice": "His total is old: with a poll every fifty milliseconds, three hundred thirty-one of one thousand reads were stale.",
                 "mark": ["book"], "move": [[V_D, "back", 0]],
                 "notes": [["left", "331 of 1,000 reads: the old total", "danger"]]},
                {"say": "So the write returns its line number, and Nina answers when her bookmark passes it. "
                        "Then 0 reads are stale.",
                 "voice": "So the write returns its line number, and Nina answers when her bookmark passes it. "
                          "Then zero reads are stale.",
                 "mark": ["book"], "set": {"book": book(new=3, mark=4)},
                 "move": [[B_N, "msg", 0], [N_V, "write", 600], [V_D, "back", 1200]],
                 "notes": [["left", "read after my offset: 0 stale", "mint"]]},
                {"say": "Most reads wait 0 ms, and a slow view stays slow.",
                 "voice": "Most reads wait zero milliseconds, and a slow view stays slow.",
                 "mark": ["view"],
                 "notes": [["top", "99 of 100 reads wait 37 ms or less", "plain"]]},
                {"say": "Next morning, Omar refunds and sees the new total. "
                        "In your code, does each write return its offset?",
                 "mark": ["omar"], "move": [[V_D, "back", 0]],
                 "notes": [["top", "does your write return its offset?", "mint"]]},
            ],
        },
    ],
}
