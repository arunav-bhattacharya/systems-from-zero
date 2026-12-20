"""The stage of lesson model-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop wants the full chain of friends that Ben brought in, and you find it the way a school
   passes news: a phone tree, from your desk.
2. The people: you at the desk, and Asha, Ben and Farid on the phone. The other customers are numbers (4, 8, 13).
3. The stake: two fixed rounds of calls give `4 | 8 | 13`; when number 13 invites a friend, the list is one person
   short, and no error comes.
4. The search: one round from near. Each round calls only the names of the round before, and you stop when a round
   names nobody (4 rounds, 13 rows).
5. The first fix: call round after round with no guard. It works on a tree, until one edit records Asha as invited
   by Farid: the calls go round until a timeout of 3 s (and UNION with a depth column loops again).
6. The turn: each call carries its chain (the path): it sorts the tree (depth-first) and lets each call see a repeat
   (CYCLE: 6 rows, Asha marked). The limit: the standard graph pattern (SQL/PGQ) does the same work, and PostgreSQL
   18.7 rejects it.
7. The return: back at the phone tree, the friend of 13 is on the list and Asha comes once. In your data: where can
   a chain loop back?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the phone tree is the analogy of the
lesson and the picture of its video ("round after round of phone calls"), a common scene from daily life. The list of
people to call in the next round is the working table, a round of calls is one run of the recursive term, and the
hourglass is the statement timeout. The board with arrows is the graph pattern. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The call list and your desk are on the centre line.
Asha (left) and Ben (right) are a mirror pair with links to your desk; Farid (behind Asha, on the same line) and
number 13 (behind Ben) are the next mirror pair. The hourglass and the pattern board are a mirror pair at the back.
"""

YA, YB, AF, BT = "ya", "yb", "af", "bt"   # you to Asha, you to Ben, Asha to Farid, Ben to number 13

ALL = ["list", "you", "asha", "ben", "farid", "n13", "glass", "pattern"]


def L(r1, r2="", r3=""):
    return {"title": "to call", "rows": [r1, r2, r3], "color": "#f5c95c"}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. A call list on a stand is at the back, in the middle. Your desk with a telephone is "
           "at the front. Asha stands on the left and Ben on the right, each with a phone. Farid stands behind Asha, "
           "and customer number 13 behind Ben. An hourglass and a board with a pattern of arrows stand at the back.",
    "legend": [["a call", "ping"], ["the names that come back", "back"], ["a call that goes round again", "kill"]],
    "view": {"wide": [-350, -236, 700, 450], "phone": [-170, -258, 340, 586]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -238]},
        "left": {"wide": [-215, 186], "phone": [0, 282]},
        "right": {"wide": [215, 186], "phone": [0, 310]},
    },
    "things": {
        "list": {"kind": "NoteCard", "at": [-9, 9], "phone": [-12, 12], "name": "Call list", "tag": "over",
                 "opts": L("1 2 7 9 11")},
        "you": {"kind": "CallDesk", "at": [7, -7], "phone": [2, -2], "name": "Your desk",
                "opts": {"talk": True, "skin": "medium", "hair": "#2b211c", "shirt": "purple"}},
        "asha": {"kind": "Person", "at": [-4, -7], "phone": [-3, -2], "name": "Asha",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "deep",
                          "hair": "#1f1a17", "bun": True}},
        "ben": {"kind": "Person", "at": [7, 4], "phone": [2, 3], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "light",
                         "hair": "#a0703c"}},
        "farid": {"kind": "Person", "at": [-12, -7], "phone": [-8, -2], "name": "Farid",
                  "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "phone", "skin": "medium",
                           "hair": "#2b211c", "glasses": True}},
        "n13": {"kind": "Person", "at": [7, 12], "phone": [2, 8], "name": "No. 13",
                "opts": {"role": "person", "shirt": "purple", "face": "left", "hold": "phone", "skin": "light",
                         "hair": "#6b4a2e"}},
        "glass": {"kind": "Hourglass", "at": [-15, 2], "phone": [8, -14], "name": "Timeout", "tag": "over"},
        "pattern": {"kind": "WallBoard", "at": [-2, 15], "phone": [14, -8], "name": "Pattern", "tag": "over",
                    "opts": {"rows": ["(a:acc)", "-[t]->", "{1,6}", "(b:acc)"]}},
    },
    "links": {
        YA: ["you", "asha", {"heads": "both"}],
        YB: ["you", "ben", {"heads": "both"}],
        AF: ["asha", "farid", {"heads": "both"}],
        BT: ["ben", "n13", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one join for each level misses a new level
            "part": 0,
            "title": "Two fixed rounds of calls miss a fourth level, with no error",
            "chips": ["One self join for each level", "Two joins under Ben return `4 | 8 | 13`",
                      "A new level is missed, and no error comes"],
            "show": ALL,
            "set": {"list": L("Ben: 4", "", "")},
            "links": {YA: "hide", AF: "hide"},
            "beats": [
                {"say": "You want the full chain of friends that Ben brought to your shop. Picture a phone tree.",
                 "mark": ["you"],
                 "notes": [["top", "the chain of friends under Ben", "sand"]]},
                {"say": "You call Ben and ask whom he invited. He names number 4, and you call number 4.",
                 "voice": "You call Ben and ask whom he invited. He names number four, and you call number four.",
                 "mark": ["ben"], "move": [[YB, "ping", 0], [YB, "back", 900, "back"]]},
                {"say": "Number 4 names number 8, and number 8 names number 13. Your list reads 4, 8, 13.",
                 "voice": "Number four names number eight, and number eight names number thirteen. Your list reads four, eight, thirteen.",
                 "mark": ["n13"], "set": {"list": L("Ben: 4", "8", "13")},
                 "move": [[BT, "ping", 0], [BT, "back", 900, "back"]],
                 "notes": [["right", "under Ben: 4 | 8 | 13", "mint"]]},
                {"say": "In the code, each round is one more self join, and the depth is fixed.",
                 "mark": ["list"]},
                {"say": "When number 13 invites a friend, your two rounds miss that friend, with no error. How do you call until nobody is left?",
                 "voice": "When number thirteen invites a friend, your two rounds miss that friend, with no error. How do you call until nobody is left?",
                 "mark": ["n13"],
                 "notes": [["right", "a fourth level: missed, no error", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: WITH RECURSIVE, the loop as one query
            "part": 1,
            "title": "Each round calls only the names of the last round, until none",
            "chips": ["`WITH RECURSIVE`: an anchor, then a recursive term", "Rounds find 4, 3 and 1 people, then nobody: 13 rows",
                      "`count(*)` in the recursive term is refused"],
            "callout": ["insight", "Rule", "A round sees only the rows of the last round. Count after the loop."],
            "show": ALL,
            "set": {"list": L("round 0", "1 2 7 9 11", "")},
            "beats": [
                {"say": "So you keep one list: the people to call in the next round. It starts with the five people that nobody invited.",
                 "mark": ["list"],
                 "notes": [["top", "the anchor: roots 1, 2, 7, 9 and 11", "sand"]]},
                {"say": "Round 1 finds 3, 4, 5 and 12. Round 2 finds 6, 8 and 10.",
                 "voice": "Round one finds three, four, five and twelve. Round two finds six, eight and ten.",
                 "mark": ["asha", "ben"], "set": {"list": L("round 2", "6 8 10", "")},
                 "move": [[YA, "ping", 0], [YB, "ping", 0], [YA, "back", 800, "back"], [YB, "back", 800, "back"]]},
                {"say": "Round 3 finds 13, and round 4 finds nobody. You stop with 13 people and never needed the depth.",
                 "voice": "Round three finds thirteen, and round four finds nobody. You stop with thirteen people and never needed the depth.",
                 "mark": ["list"], "set": {"list": L("round 4", "nobody", "")},
                 "move": [[AF, "ping", 0], [BT, "ping", 0]],
                 "notes": [["top", "loops=4, then 13 rows", "mint"]]},
                {"say": "In the code, this is `WITH RECURSIVE`, and the list is the working table.",
                 "voice": "In the code, this is with recursive, and the list is the working table.",
                 "mark": ["list"]},
                {"say": "Each round sees only the list, so it cannot count. And in what order do the names come back?",
                 "mark": ["list"],
                 "notes": [["left", "count(*) in a round: refused", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the path down the walk, and the tree in order
            "part": 2,
            "title": "Sorted by its path, each person comes right after their inviter",
            "chips": ["`d.path || c.customer_id`, then `ORDER BY path`", "Rounds: 1, 3, 5; by path: 1, 3, 6, then 5",
                      "The rows of a recursive CTE have no order to trust"],
            "show": ALL,
            "set": {"list": L("1", "3 5", "6 10")},
            "links": {YB: "hide", BT: "hide"},
            "beats": [
                {"say": "From Asha, the names come back round by round: 1, then 3 and 5, then 6 and 10.",
                 "voice": "From Asha, the names come back round by round: one, then three and five, then six and ten.",
                 "mark": ["list"],
                 "notes": [["left", "round order: 1, 3, 5, 6, 10", "plain"]]},
                {"say": "A printed tree needs one branch at a time, so each person hears the chain above.",
                 "mark": ["asha"], "move": [[YA, "ping", 0], [AF, "ping", 700]]},
                {"say": "Farid hears 1 and 3, and adds his own number, 6. Sort by that chain, and Farid follows his inviter.",
                 "voice": "Farid hears one and three, and adds his own number, six. Sort by that chain, and Farid follows his inviter.",
                 "mark": ["farid"], "set": {"list": L("1, 3, 6", "5, 10", "")},
                 "notes": [["top", "Farid's path: {1,3,6}", "sand"], ["right", "path order: 1, 3, 6, then 5, 10", "mint"]]},
                {"say": "In the code, the chain is an array column, and `ORDER BY path` gives depth-first order.",
                 "voice": "In the code, the chain is an array column, and order by path gives depth first order.",
                 "mark": ["list"]},
                {"say": "The same loop walks up from 13 to Ben. What if a chain comes back to its start?",
                 "voice": "The same loop walks up from thirteen to Ben. What if a chain comes back to its start?",
                 "mark": ["n13"]},
            ],
        },
        {   # chapter 4, part 4: a loop in the data, and three ways to stop the walk
            "part": 3,
            "title": "Farid names Asha, and the calls go round until a 3 s timeout",
            "chips": ["`CYCLE customer_id SET is_cycle USING path`", "Plain walk canceled after 3 s; with CYCLE, 6 rows",
                      "UNION with a depth column loops again"],
            "callout": ["warn", "Rule", "Guard each walk over data that people edit, with CYCLE or a path check."],
            "show": ALL,
            "set": {"list": L("1, 3, 6", "1, 3, 6", "")},
            "links": {YB: "hide", BT: "hide"},
            "beats": [
                {"say": "One edit records Asha as invited by Farid. Now the calls go Asha, 3, Farid, Asha, 3, Farid.",
                 "voice": "One edit records Asha as invited by Farid. Now the calls go Asha, three, Farid, Asha, three, Farid.",
                 "mark": ["asha", "farid"],
                 "move": [[AF, "kill", 0], [AF, "kill", 700, "back"], [AF, "kill", 1400], [AF, "kill", 2100, "back"]],
                 "notes": [["top", "a loop: 1, 3, 6, 1, 3, 6", "danger"]]},
                {"say": "A person notices the repeat. PostgreSQL does not, and after 3 seconds the timeout cancels the walk.",
                 "voice": "A person notices the repeat. Postgres does not, and after three seconds the timeout cancels the walk.",
                 "mark": ["glass"],
                 "notes": [["left", "canceled after 3 s", "danger"]]},
                {"say": "`UNION` drops a repeated row, but a depth column makes each row new. With a cap of 20 levels, you get 35 rows.",
                 "voice": "Union drops a repeated row, but a depth column makes each row new. With a cap of twenty levels, you get thirty-five rows.",
                 "mark": ["list"],
                 "notes": [["left", "UNION with depth, cap 20: 35 rows", "danger"]]},
                {"say": "In the code, the `CYCLE` clause checks each chain, marks Asha at depth 3, and stops there.",
                 "voice": "In the code, the cycle clause checks each chain, marks Asha at depth three, and stops there.",
                 "mark": ["asha"], "move": [[AF, "back", 0, "back"]],
                 "notes": [["right", "CYCLE: 6 rows, is_cycle at Asha", "mint"]]},
                {"say": "Can standard SQL draw this walk as a picture?",
                 "voice": "Can standard S Q L draw this walk as a picture?",
                 "mark": ["pattern"]},
            ],
        },
        {   # chapter 5, part 5: SQL/PGQ, and who runs it; back to the first scene
            "part": 4,
            "title": "SQL/PGQ draws the walk as a pattern; PostgreSQL 18 refuses it",
            "chips": ["`GRAPH_TABLE (... MATCH ...)`", "Oracle 23ai runs it; PostgreSQL 18.7 gives a syntax error",
                      "The pattern query was not run here"],
            "show": ALL,
            "set": {"list": L("1, 3, 6", "5, 10", "")},
            "links": {YB: "hide", BT: "hide"},
            "beats": [
                {"say": "The SQL standard of 2023 draws your phone tree as a map with arrows.",
                 "voice": "The S Q L standard of twenty twenty-three draws your phone tree as a map with arrows.",
                 "mark": ["pattern"],
                 "notes": [["top", "MATCH (a)-[t]->{1,6}(b)", "plain"]]},
                {"say": "The arrow can repeat 1 to 6 times, and `ANY SHORTEST` keeps one route to each person.",
                 "voice": "The arrow can repeat one to six times, and any shortest keeps one route to each person.",
                 "mark": ["pattern"]},
                {"say": "Oracle 23ai runs the map. PostgreSQL 18.7 rejects it with a syntax error.",
                 "voice": "Oracle twenty-three A I runs the map. Postgres eighteen point seven rejects it with a syntax error.",
                 "mark": ["pattern"],
                 "notes": [["left", "PostgreSQL 18.7: syntax error at MATCH", "danger"], ["right", "Oracle 23ai: runs it", "plain"]]},
                {"say": "So on PostgreSQL, you write the walk with an anchor, a recursive term and a cycle check.",
                 "voice": "So on Postgres, you write the walk with an anchor, a recursive term and a cycle check.",
                 "mark": ["list"]},
                {"say": "Back at the phone tree, the friend of 13 is now on the list. Where can your data loop back?",
                 "voice": "Back at the phone tree, the friend of thirteen is now on the list. Where can your data loop back?",
                 "mark": ["you"], "links": {YB: "solid", BT: "solid"},
                 "move": [[YA, "ping", 0], [YB, "ping", 0], [AF, "ping", 700], [BT, "ping", 700]],
                 "notes": [["top", "where can your data loop back?", "mint"]]},
            ],
        },
    ],
}
