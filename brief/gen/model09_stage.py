"""The stage of lesson model-09: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back room of your payment service, where Ivy keeps a card index of companies and shops. Ivy wants to
   know who controls the shop M-0042.
2. The people: Ivy, the clerk, and Leo, who builds the phone app that asks Ivy for data.
3. The stake: a careless pass reads each card again and again: 2,626,999 derivations for a chain of 200 companies,
   and later 401 calls for one page of 200 payments.
4. The search: one card from near: three boxes, and a blank that two cards share.
5. The first fix: read each card on each pass, and fetch each record one at a time. Both repeat work that the answer
   does not need.
6. The turn: read only the new cards of the last pass, and stop at a pass with none (semi-naive). Collect the keys of a
   level, and walk to the drawer one time (a batch loader). The limit: an engine skips work only when its code does.
7. The return: back in the card room, a page of 200 payments costs 3 calls. In your code: which test counts the calls
   of each query?

The picture is the analogy of the lesson (brief/retrofit/model-09.md): the clerk of a card index, a card with three
boxes as a triple, a rule on the wall, the cards of the last pass as the delta, and one trip with all the numbers as
the loader. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ivy's desk is in the middle of a cross. Two fact cards
are a mirror pair at the back, with links along v = 0 and u = 0. The drawers of the three services and Leo are a mirror
pair at the front, with links along u = 0 and v = 0. The rule card stands behind card A, with its name
below it, and the tray of new cards stands at the front.
"""

I_A, I_B, I_D, I_L = "ia", "ib", "id", "il"     # Ivy to card A, to card B, to the drawers, to Leo

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back room. Ivy, the clerk, sits at a desk in the middle. Two cards with three boxes stand at "
           "the back, and a card with a rule hangs between them. A cabinet with three drawers stands at the front "
           "left, and Leo, with a phone, stands at the front right. A tray of new cards is at the front.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a trip to a card or a drawer", "msg"],
               ["one trip with all the keys", "heavy"]],
    "view": {"wide": [-350, -162, 700, 354], "phone": [-170, -200, 340, 470]},
    "slots": {
        "top": {"wide": [0, -140], "phone": [0, -180]},
        "left": {"wide": [-236, -110], "phone": [0, 200]},
        "right": {"wide": [236, -110], "phone": [0, 231]},
    },
    "things": {
        "ivy": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Ivy, clerk",
                "opts": {"sign": "cards", "skin": "light", "hair": "#a0703c", "bun": True}},
        "ca": {"kind": "NoteCard", "at": [-9, 0], "phone": [-8, 0], "name": "Card", "tag": "over",
               "opts": {"title": "fact", "rows": ["C-7", "owns", "M-0042"]}},
        "cb": {"kind": "NoteCard", "at": [0, 9], "phone": [0, 8], "name": "Card", "tag": "over",
               "opts": {"title": "fact", "rows": ["C-2", "owns", "C-7"]}},
        "rule": {"kind": "NoteCard", "at": [-10, 5], "phone": [-9, 4], "name": "Rule",
                 "opts": {"title": "rule", "rows": ["X owns Y", "Y owns Z", "X ctrl Z"]}},
        "dr": {"kind": "DrawerWall", "at": [0, -7], "phone": [0, -7], "name": "Service drawers",
               "opts": {"words": ["pays", "accts", "custs"]}},
        "leo": {"kind": "Person", "at": [7, 0], "phone": [7, 0], "name": "Leo, phone app",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17"}},
        "tray": {"kind": "LetterTray", "at": [5, -5], "phone": [5, -5], "name": "New cards", "opts": {"letters": 0}},
    },
    "links": {
        I_A: ["ivy", "ca", {"heads": "end"}],
        I_B: ["ivy", "cb", {"heads": "end"}],
        I_D: ["ivy", "dr", {"heads": "end"}],
        I_L: ["ivy", "leo", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a card with three boxes, and a blank that joins
            "part": 0,
            "title": "A fact is a card with three boxes, and a blank joins two cards",
            "chips": ["Subject, predicate, object; a SPARQL pattern", "1 row: C-2, LU",
                      "Each pattern is one more self join"],
            "show": ["ivy", "ca", "cb", "rule", "dr", "leo", "tray"],
            "beats": [
                {"say": "Ivy keeps a card index in a back room. Each card has three boxes: who, what, and to whom.",
                 "mark": ["ca", "cb"],
                 "notes": [["top", "who controls the shop M-0042?", "sand"]]},
                {"say": "One card says `C-7` owns `M-0042`. Another card says `C-2` owns `C-7`.",
                 "voice": "One card says C seven owns the shop. Another card says C two owns C seven.",
                 "mark": ["ca", "cb"], "move": [[I_A, "msg", 0], [I_B, "msg", 300]]},
                {"say": "In the code, each card is a triple: subject, predicate, object.",
                 "voice": "In the code, each card is a triple: subject, predicate, object.",
                 "mark": ["ca"],
                 "notes": [["left", "ex:C-7 ex:owns ex:M-0042", "plain"]]},
                {"say": "To find the owner of the owner, Ivy lays down cards with blanks. One blank in two cards holds one value.",
                 "mark": ["ivy"], "move": [[I_A, "msg", 0], [I_B, "msg", 0]],
                 "notes": [["right", "?mid joins the two patterns", "plain"]]},
                {"say": "The query answers C-2, in LU. But who controls the shop at any depth?",
                 "voice": "The query answers C two, in L U. But who controls the shop at any depth?",
                 "mark": ["cb"],
                 "notes": [["top", "1 row: C-2, LU", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the rule on the wall, and the cards of the last pass
            "part": 1,
            "title": "The careful clerk joins only the new cards of the last pass",
            "chips": ["Two Datalog rules, one recursive", "Rounds of 4, 3, 1, then 0 new facts",
                      "Naive: 2,626,999 derivations for 19,900 facts"],
            "callout": ["insight", "Rule", "A new fact needs a new part. Join only the delta."],
            "show": ["ivy", "ca", "cb", "rule", "dr", "leo", "tray"],
            "beats": [
                {"say": "The rule on the wall is Datalog: when X owns Y and Y owns Z, X controls Z.",
                 "mark": ["rule"],
                 "notes": [["top", "controls(X, Z) :- controls(X, Y), owns(Y, Z)", "plain"]]},
                {"say": "A careless clerk rereads all cards each pass. A chain of 200 companies takes 2,626,999 derivations.",
                 "voice": "A careless clerk rereads all cards each pass. A chain of two hundred companies takes two million six hundred twenty-six thousand nine hundred ninety-nine derivations.",
                 "mark": ["ivy"], "move": [[I_A, "msg", 0], [I_B, "msg", 0], [I_A, "msg", 600], [I_B, "msg", 600]],
                 "notes": [["top", "naive: 2,626,999 derivations", "danger"]]},
                {"say": "A careful clerk reads only the new cards of the last pass.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}},
                 "notes": [["top", "semi-naive: join only the delta", "mint"]]},
                {"say": "On four facts, the passes write 4, 3, 1, then 0 new. Ivy stops at 8 facts.",
                 "voice": "On four facts, the passes write four, three, one, then zero new. Ivy stops at eight facts.",
                 "mark": ["tray"], "set": {"tray": {"letters": 0}},
                 "notes": [["top", "4, 3, 1, 0 new; 8 facts", "mint"]]},
                {"say": "A recursive CTE works the same way. Then Leo calls from a phone app.",
                 "voice": "A recursive S Q L query works the same way. Then Leo calls from a phone app.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 3, part 3: a query for an API
            "part": 2,
            "title": "A phone app names the fields, and Ivy answers in that shape",
            "chips": ["A GraphQL query and its schema", "One resolver for each field of each object",
                      "50 payments cost 100 backend calls"],
            "show": ["ivy", "ca", "cb", "rule", "dr", "leo", "tray"],
            "beats": [
                {"say": "Leo sends one query that names each field of the screen.",
                 "mark": ["leo"], "move": [[I_L, "req", 0, "back"]]},
                {"say": "GraphQL is a query language for an API, not a database. The answer has the shape of the query.",
                 "voice": "Graph Q L is a query language for an A P I, not a database. The answer has the shape of the query.",
                 "mark": ["ivy"], "move": [[I_L, "back", 0]]},
                {"say": "A schema lists what an app can ask. It has no walk to any depth.",
                 "mark": ["ivy"],
                 "notes": [["top", "type Payment { id: ID! account: Account }", "plain"]]},
                {"say": "For each field of each object, the server calls a resolver. Ivy walks to a drawer for each one.",
                 "mark": ["dr"], "move": [[I_D, "msg", 0], [I_D, "msg", 500], [I_D, "msg", 1000]]},
                {"say": "One query for 50 payments makes 100 backend calls. What does a page of 200 cost?",
                 "voice": "One query for fifty payments makes one hundred backend calls. What does a page of two hundred cost?",
                 "mark": ["dr"],
                 "notes": [["top", "1 + 50 + 49 = 100 calls", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: one trip per level; back to the first scene
            "part": 3,
            "title": "Field by field, 200 payments cost 401 calls; batched, 3",
            "chips": ["A batch loader, or `@BatchMapping`", "21, 101, 401 calls; batched: 3",
                      "A new nested field multiplies the calls"],
            "callout": ["warn", "Rule", "Keep a test that counts the calls of each query."],
            "show": ["ivy", "ca", "cb", "rule", "dr", "leo", "tray"],
            "beats": [
                {"say": "A careless clerk walks to the drawer for each payment. That is 1 + N + N calls.",
                 "voice": "A careless clerk walks to the drawer for each payment. That is one plus N plus N calls.",
                 "mark": ["dr"], "move": [[I_D, "msg", 0], [I_D, "msg", 400], [I_D, "msg", 800], [I_D, "msg", 1200]]},
                {"say": "Each call sleeps 2 ms. A page of 200 payments makes 401 calls.",
                 "voice": "Each call sleeps two milliseconds. A page of two hundred payments makes four hundred one calls.",
                 "mark": ["dr"],
                 "notes": [["top", "401 calls: 994 to 1003 ms", "danger"]]},
                {"say": "A careful clerk reads the list first, notes each account number, and walks one time.",
                 "mark": ["ivy"], "move": [[I_D, "heavy", 0]]},
                {"say": "A loader collects the keys of one level and makes one call. A query then costs 3 calls.",
                 "voice": "A loader collects the keys of one level and makes one call. A query then costs three calls.",
                 "mark": ["dr"], "move": [[I_D, "heavy", 0]],
                 "notes": [["top", "batched: 3 calls, one per level", "mint"]]},
                {"say": "Back in the card room, the page of 200 costs 3 calls. Which test in your code counts the calls?",
                 "voice": "Back in the card room, the page of two hundred costs three calls. Which test in your code counts the calls?",
                 "mark": ["ivy"],
                 "notes": [["top", "a test that counts the calls", "mint"]]},
            ],
        },
    ],
}
