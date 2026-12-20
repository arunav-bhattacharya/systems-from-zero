"""The stage of lesson dist-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your group chat. Anna asks a question, and Ben answers it (the payment pay-81723: node A approves,
   node B captures).
2. The people: Anna and Ben, two phones in the chat (nodes A and B), and Nina, a friend outside the chat (the server
   of the shop).
3. The stake: Anna's phone runs 40 seconds ahead, so the chat shows Ben's answer above her question. In the code, the
   capture sorts 35 ms before its approval, and with 50 ms of skew 657 of 1,950 messages go backwards.
4. The search: one message, from near: which stamp the send gets, and which stamp the receive gets.
5. The first fix: count instead of reading a clock (Lamport). The answer now sorts after the question, but a smaller
   number does not mean earlier, and the number says nothing about the time. The clock comes back with a count (HLC),
   and ids sort only by the clock of the phone that made them.
6. The turn: news that goes by a phone call carries no number. The hold on M-0042 gets (1000,0) and the payout (950,0).
   Carry the number across the call, or take each number from one counter.
7. The return: the chat again, where each answer sorts after its question. In your code: which path carries no stamp?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the group chat of the `analogy` of the
lesson, the same chat as the video `logical-clocks`. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The chat (a board) stands on the centre line at the back,
and Nina on the centre line at the front. Anna and Ben are a mirror pair, with links to the chat (u = -5, v = 5), and
Anna's phone call to Nina (v = -6) and Nina's request to Ben (u = 6) close the square. One counter (left) and the id
maker (right) are a mirror pair at the front, beside Nina.
"""

AC, BC, AN, NB = "ac", "bc", "an", "nb"   # Anna and Ben to the chat; Anna's call to Nina; Nina to Ben

ALL = ["chat", "anna", "ben"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. A board at the back shows the group chat, with its messages in sorted order. Anna stands "
           "at the left and Ben at the right, each with a phone. Nina stands at the front. Later, a paper counter and an "
           "id machine stand behind the board.",
    "legend": [["a chat message with its stamp", "msg"], ["news outside the chat: a call, a request", "req"]],
    "view": {"wide": [-350, -190, 700, 380], "phone": [-170, -240, 340, 494]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -218]},
        "left": {"wide": [-228, -60], "phone": [0, 196]},
        "right": {"wide": [228, -60], "phone": [0, 226]},
    },
    "things": {
        "chat": {"kind": "WallBoard", "at": [-5, 5], "phone": [-8, 8], "name": "Chat",
                 "opts": {"rows": ["", "", "", ""]}},
        "anna": {"kind": "Person", "at": [-5, -6], "phone": [-8, -3], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [6, 5], "phone": [3, 8], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17"}},
        "nina": {"kind": "Person", "at": [6, -6], "phone": [3, -3], "name": "Nina",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#3b2a20"}},
        "counter": {"kind": "Tally", "at": [2, -9], "phone": [2, -9], "name": "One counter",
                    "opts": {"marks": 3, "total": "0"}},
        "maker": {"kind": "LabelMachine", "at": [9, -2], "phone": [9, -2], "name": "Id maker",
                  "opts": {"label": "id"}},
    },
    "links": {
        AC: ["anna", "chat", {"heads": "both"}],
        BC: ["ben", "chat", {"heads": "both"}],
        AN: ["anna", "nina", {"heads": "end"}],
        NB: ["nina", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: wall clocks put the effect first
            "part": 0,
            "title": "Ben's answer shows above the question",
            "chips": ["Sort by the wall clock stamps", "The capture sorts 35 ms before approval",
                      "At 50 ms skew, 657 of 1,950 go back"],
            "show": ALL,
            "links": {AN: "hide", NB: "hide"},
            "beats": [
                {"say": "Anna asks a question in your group chat, and Ben answers. Each phone stamps with its own clock.",
                 "mark": ["chat"], "move": [[AC, "msg", 0], [BC, "msg", 900, "back"], [BC, "msg", 1800]],
                 "set": {"chat": {"rows": ["ask", "", "", ""]}},
                 "notes": [["top", "each phone stamps with its own clock", "sand"]]},
                {"say": "Anna's phone runs 40 seconds ahead. So the chat shows Ben's answer above her question.",
                 "voice": "Anna's phone runs forty seconds ahead. So the chat shows Ben's answer above her question.",
                 "mark": ["anna"], "set": {"chat": {"rows": ["answer", "ask", "", ""]}},
                 "notes": [["left", "40 seconds ahead", "danger"]]},
                {"say": "In the code, node A runs 40 ms ahead. The capture sorts 35 ms before its approval.",
                 "voice": "In the code, node A runs forty milliseconds ahead. The capture sorts thirty-five milliseconds before its approval.",
                 "mark": ["chat"], "set": {"chat": {"rows": ["answer", "ask", "", ""]}},
                 "notes": [["top", "capture 35 ms before its approval", "danger"]]},
                {"say": "With 50 ms of skew, 657 of 1,950 messages arrived before they left.",
                 "voice": "With fifty milliseconds of skew, six hundred fifty-seven of one thousand nine hundred fifty messages arrived before they left.",
                 "mark": ["chat"], "set": {"chat": {"rows": ["answer", "ask", "", ""]}},
                 "notes": [["top", "657 of 1,950 messages go backwards", "danger"]]},
                {"say": "So a stamp must grow along each message. What if each person counts instead?",
                 "mark": ["anna", "ben"], "set": {"chat": {"rows": ["answer", "ask", "", ""]}}},
            ],
        },
        {   # chapter 2, part 2: Lamport timestamps
            "part": 1,
            "title": "A reply always counts past its question",
            "chips": ["Lamport: add 1, send it, jump past it", "The receive (4,1) sorts after the send (3,0)",
                      "A smaller stamp does not mean earlier"],
            "show": ALL,
            "links": {AN: "hide", NB: "hide"},
            "beats": [
                {"say": "So each person writes a number: one more than the highest number that they read.",
                 "mark": ["anna"],
                 "notes": [["top", "one more than the highest you read", "sand"]]},
                {"say": "Anna sends her question with 3. Ben jumps past it and stamps his read with 4.",
                 "voice": "Anna sends her question with three. Ben jumps past it and stamps his read with four.",
                 "mark": ["ben"], "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
                 "move": [[AC, "msg", 0], [BC, "msg", 900, "back"]],
                 "notes": [["left", "send: 3", "plain"], ["right", "receive: 4", "mint"]]},
                {"say": "In the code, that is a Lamport stamp. The receive of row 6 gets (4,1), above the (3,0) of its send.",
                 "voice": "In the code, that is a Lamport stamp. The receive of row six gets four on node one, above three on node zero.",
                 "mark": ["chat"], "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
                 "notes": [["top", "(4,1) sorts after (3,0)", "mint"]]},
                {"say": "No clock takes part, so no skew breaks it. But the box also ordered 20 concurrent pairs.",
                 "voice": "No clock takes part, so no skew breaks it. But the box also ordered twenty concurrent pairs.",
                 "mark": ["chat"], "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
                 "notes": [["top", "20 concurrent pairs, each one ordered", "danger"]]},
                {"say": "And a number says nothing about the time. Can a stamp carry the clock too?",
                 "mark": ["anna", "ben"], "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}}},
            ],
        },
        {   # chapter 3, part 3: hybrid logical clocks
            "part": 2,
            "title": "The clock comes back, with a count",
            "chips": ["HLC: the pair (l, c)", "At 1 to 9 ms skew, c was 0 for about 90%",
                      "At 100 ms skew, l was 88 ms ahead"],
            "show": ALL,
            "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
            "links": {AN: "hide", NB: "hide"},
            "beats": [
                {"say": "So each person writes the latest clock time that they saw, and a small count.",
                 "mark": ["anna"], "move": [[AC, "msg", 0]],
                 "notes": [["top", "the latest time seen, and a count", "sand"]]},
                {"say": "Ben's clock is behind Anna's stamp, so he keeps her time and adds 1 to the count.",
                 "voice": "Ben's clock is behind Anna's stamp, so he keeps her time and adds one to the count.",
                 "mark": ["ben"], "move": [[BC, "msg", 0, "back"]],
                 "notes": [["right", "her time, count plus 1", "plain"]]},
                {"say": "In the code, that is a hybrid logical clock. With 1 to 9 ms of skew, the count was 0 for about 90%.",
                 "voice": "In the code, that is a hybrid logical clock. With one to nine milliseconds of skew, the count was zero for about ninety percent.",
                 "mark": ["chat"],
                 "notes": [["top", "c = 0 for about 90% of events", "mint"]]},
                {"say": "With 100 ms of skew, the count reached 19, and the time ran 88 ms ahead.",
                 "voice": "With one hundred milliseconds of skew, the count reached nineteen, and the time ran eighty-eight milliseconds ahead.",
                 "mark": ["chat"],
                 "notes": [["top", "100 ms skew: c up to 19, l 88 ms ahead", "danger"]]},
                {"say": "The chat now sorts by cause, near real time. What order does a message id promise?",
                 "mark": ["anna", "ben"]},
            ],
        },
        {   # chapter 4, part 4: ids and the order they promise
            "part": 3,
            "title": "An id sorts by the clock that made it",
            "chips": ["UUIDv4, UUIDv7 or Snowflake", "A time-first id sorts by its own clock",
                      "A clock step back: 3 distinct ids of 6"],
            "show": ALL + ["counter", "maker"],
            "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
            "links": {AN: "hide", NB: "hide"},
            "beats": [
                {"say": "Each message needs an id. One counter gives the strongest order, but each id costs a trip.",
                 "mark": ["counter"],
                 "notes": [["top", "one counter: a trip for each id", "plain"]]},
                {"say": "A random id promises no order. A time-first id sorts by the clock of its machine.",
                 "mark": ["maker"],
                 "notes": [["right", "time first, then the rest", "plain"]]},
                {"say": "In the code, that is UUIDv7 or Snowflake. A capture made 40 ms behind got a smaller id than its approval.",
                 "voice": "In the code, that is U U I D version seven, or Snowflake. A capture made forty milliseconds behind got a smaller id than its approval.",
                 "mark": ["maker"],
                 "notes": [["right", "capture id < approval id", "danger"]]},
                {"say": "Then the maker's clock steps back one second. The plain one made 3 distinct ids of 6.",
                 "voice": "Then the maker's clock steps back one second. The plain one made three distinct ids of six.",
                 "mark": ["maker"], "set": {"maker": {"label": "copy"}},
                 "notes": [["right", "3 distinct of 6", "danger"]]},
                {"say": "The fixed one gives 6 of 6. What about news that no message carries?",
                 "voice": "The fixed one gives six of six. What about news that no message carries?",
                 "mark": ["maker"], "set": {"maker": {"label": "id"}},
                 "notes": [["right", "6 distinct of 6, increasing", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: no message links two events
            "part": 4,
            "title": "News by phone carries no number",
            "chips": ["A hold on `M-0042`, then a payout", "Hold (1000,0), payout (950,0)",
                      "The payout is paid despite the hold"],
            "callout": ["insight", "Rule", "Carry the stamp across each path, or take each stamp from one counter."],
            "show": ALL + ["counter", "maker", "nina"],
            "set": {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}},
            "links": {AN: "dashed"},
            "beats": [
                {"say": "Anna writes a hold on shop `M-0042`, then phones Nina about it.",
                 "voice": "Anna writes a hold on shop M zero zero four two, then phones Nina about it.",
                 "mark": ["anna"], "move": [[AC, "msg", 0], [AN, "req", 900]],
                 "notes": [["left", "the hold on M-0042", "plain"]]},
                {"say": "Nina asks Ben for a payout 30 ms later. The call carried no number.",
                 "voice": "Nina asks Ben for a payout thirty milliseconds later. The call carried no number.",
                 "mark": ["nina"], "move": [[NB, "req", 0]],
                 "notes": [["right", "the payout request", "plain"]]},
                {"say": "In the code, the hold gets HLC (1000,0), and the payout gets (950,0). So the payout is paid.",
                 "voice": "In the code, the hold gets a stamp of one thousand, and the payout gets nine hundred fifty. So the payout is paid.",
                 "mark": ["ben"],
                 "notes": [["top", "hold (1000,0), payout (950,0)", "danger"]]},
                {"say": "So Nina says Anna's stamp in the call, or one counter gives the hold 1 and the payout 2.",
                 "voice": "So Nina says Anna's stamp in the call, or one counter gives the hold one and the payout two.",
                 "mark": ["counter"], "set": {"counter": {"total": "2"}},
                 "notes": [["top", "carry the stamp, or use one counter", "mint"]]},
                {"say": "Back in the chat, each answer sorts after its question. In your code, which path carries no stamp?",
                 "mark": ["chat"], "set": {"counter": {"total": "2"}, "chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}}},
            ],
        },
    ],
}
