"""The stage of lesson repl-01: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop notebook, now with a copy at two other branches. Payment pay-77 gets two changes.
2. The people: Anna, the head clerk, who alone writes and numbers the lines. Ben (f1) and Nina (f2) keep the two
   branch copies.
3. The stake: with no head clerk, Ben ends with refunded and Nina with captured, and nobody knows. Later the head shop
   burns down, and 4 customers who heard "noted" have lines on no branch.
4. The search: one numbered line at a time: which branch has which line at the moment Anna says "noted".
5. The first fix that fails: "noted" after one branch phones back (semi-sync). On a bad day MySQL waits 10 seconds once,
   then stops waiting, with no error, and a crash loses 149 noted payments.
6. The turn: a gap in the numbers tells a branch what it missed; the branch with the most lines takes over; and the old
   head shop gets a fence before the new one starts.
7. The return: the next crash, with a wait for Ben and a fence, Ben has each noted line. In your code: what does your
   leader wait for?

The picture is the analogy of the lesson (brief/retrofit/repl-01.md and the key "analogy"): the café notebook of
found-01 and store-06, copied at two branches; the head clerk numbers each line; "noted" when the ink is dry or after a
branch phones back; the branch with the most lines takes over and reuses line 247. The sticky note by the till is the
cache, the course picture of found-01. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's notebook and Anna are on the centre line at the
back. The two branch desks are a mirror pair with links along u = -4 and v = 4, and each branch copy lies behind its
desk. The two clients are a mirror pair in front (links along v = -7 and u = 7), and the sticky note is on the centre
line at the front.
"""

A_B, A_N, C_A, C_B = "ab", "an", "ca", "cb"   # Anna to Ben, Anna to Nina, client A to Ben, client B to Nina

BASE = ["book", "anna", "ben", "nina", "lb", "ln"]

ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium", "hair": "#2b211c"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna, the head clerk, stands at the back in front of the open notebook. Two "
           "branch desks face her as a mirror pair, Ben on the left and Nina on the right. A copy of the "
           "notebook lies behind each desk. Two clients stand in front, and a sticky note by the till stands at the front "
           "in the middle.",
    "legend": [["a line that Anna sends", "msg"], ["a call back: we have it", "back"],
               ["a change from a client", "req"], ["Ben asks for missed lines", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-10, 10], "name": "Anna's notebook", "tag": "over",
                 "opts": {"rows": 3, "fresh": False}},
        "anna": {"kind": "Person", "at": [-4, 4], "phone": [-7, 7], "name": "Anna, head clerk", "opts": ANNA},
        "ben": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-7, -2], "name": "Ben, f1",
                "opts": {"sign": "f1", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [2, 7], "name": "Nina, f2",
                 "opts": {"sign": "f2", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "lb": {"kind": "Ledger", "at": [-6, -11], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "ln": {"kind": "Ledger", "at": [11, 6], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "ca": {"kind": "Person", "at": [2, -7], "phone": [-1, -2], "name": "Client A",
               "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "light",
                        "hair": "#a0703c"}},
        "cb": {"kind": "Person", "at": [7, -2], "phone": [2, 1], "name": "Client B",
               "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "mid",
                        "hair": "#3b2a20"}},
        "sticky": {"kind": "StickyNote", "at": [4, -4], "phone": [0, 0], "name": "Sticky note (cache)",
                   "opts": {"total": "247"}},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "both"}],
        A_N: ["anna", "nina", {"heads": "both"}],
        C_A: ["ca", "ben", {"heads": "end"}],
        C_B: ["cb", "nina", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: no leader, two orders; one head clerk numbers the lines
            "part": 0,
            "title": "Two branches, two orders, two answers",
            "chips": ["Each client writes to both copies", "X says refunded, Y says captured",
                      "No copy knows that it is wrong"],
            "show": BASE + ["ca", "cb"],
            "links": {A_B: "hide", A_N: "hide"},
            "beats": [
                {"say": "Your coffee shop notebook now has a copy at two branches, with Ben and Nina.",
                 "mark": ["ben", "nina"],
                 "notes": [["top", "one payment: pay-77", "sand"]]},
                {"say": "Client A sends `captured` for `pay-77` at 0 ms, and client B sends `refunded` at 1 ms.",
                 "voice": "Client A sends captured for pay seventy-seven at zero milliseconds, and client B sends refunded at one millisecond.",
                 "mark": ["ca", "cb"], "move": [[C_A, "req", 0], [C_B, "req", 300]]},
                {"say": "Each branch applies the changes as they arrive. Ben ends with refunded, and Nina with captured.",
                 "mark": ["ben", "nina"], "set": {"lb": {"rows": 5}, "ln": {"rows": 5}},
                 "notes": [["left", "Ben (copy X): refunded", "danger"], ["right", "Nina (copy Y): captured", "danger"]]},
                {"say": "So only Anna, the head clerk, writes. She numbers each line, and both branches copy in number order.",
                 "mark": ["anna"], "remove": ["ca", "cb"], "links": {A_B: "solid", A_N: "solid", C_A: "hide", C_B: "hide"},
                 "set": {"book": {"rows": 5, "fresh": True}},
                 "move": [[A_B, "msg", 0], [A_N, "msg", 300]],
                 "notes": [["top", "line 1: captured, line 2: refunded", "sand"]]},
                {"say": "Now both say refunded: Anna is the leader, and a line number is a position. But when may she say noted?",
                 "mark": ["book"],
                 "notes": [["left", "Ben: refunded", "mint"], ["right", "Nina: refunded", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: when the leader says OK
            "part": 1,
            "title": "Noted at once loses 4 paid customers",
            "chips": ["Async, wait for one, or wait for both", "Each OK waits 0, 40 or 100 ms",
                      "Async lost 4 acknowledged payments"],
            "show": BASE,
            "set": {"book": {"rows": 8, "fresh": False}, "lb": {"rows": 7}, "ln": {"rows": 6}},
            "beats": [
                {"say": "Anna says noted when her ink is dry, or after a branch phones back.",
                 "mark": ["anna"],
                 "notes": [["top", "noted: the OK that the client counts", "sand"]]},
                {"say": "A call back from Ben costs 40 ms, and from both 100 ms.",
                 "voice": "A call back from Ben costs forty milliseconds, and from both, one hundred.",
                 "mark": ["ben", "nina"], "move": [[A_B, "msg", 0], [A_B, "back", 700, "back"], [A_N, "msg", 0],
                                                   [A_N, "back", 1600, "back"]],
                 "notes": [["left", "wait for one: 40 ms", "plain"], ["right", "wait for both: 100 ms", "plain"]]},
                {"say": "At 1,001 ms the head shop burns down. Anna said noted 250 times, and Ben has up to line 246.",
                 "voice": "At one thousand one milliseconds the head shop burns down. Anna said noted two hundred fifty times, and Ben has up to line two hundred forty-six.",
                 "mark": ["ben"], "dim": ["anna", "book"],
                 "notes": [["left", "Ben: line 246", "plain"], ["right", "Nina: line 238", "plain"]]},
                {"say": "With noted at once, 4 noted payments are on no branch. With a wait for Ben, none is lost.",
                 "voice": "With noted at once, four noted payments are on no branch. With a wait for Ben, none is lost.",
                 "mark": ["ben"], "dim": ["anna", "book"],
                 "notes": [["top", "async: 4 lost; wait for one: 0 lost", "danger"]]},
                {"say": "In the code, these are async and semi-sync. But what if Ben never phones back?",
                 "voice": "In the code, these are asynchronous and semi-synchronous. But what if Ben never phones back?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: semi-sync gives up after its timeout
            "part": 2,
            "title": "Semi-sync stops waiting and tells nobody",
            "chips": ["Semi-sync with a timeout of 10000 ms", "First INSERT 10.011 s, the next 4.5 ms",
                      "The status turns OFF, with no error"],
            "callout": ["warn", "Rule", "Watch the status, not the setting."],
            "show": BASE,
            "set": {"book": {"rows": 8, "fresh": False}, "lb": {"rows": 7}, "ln": {"rows": 6}},
            "links": {A_B: "dashed", A_N: "dashed"},
            "beats": [
                {"say": "One bad day, no branch phones back. MySQL waits for one call back, up to 10,000 ms.",
                 "voice": "One bad day, no branch phones back. My S Q L waits for one call back, up to ten thousand milliseconds.",
                 "mark": ["anna"], "dim": ["ben", "nina"], "move": [[A_B, "msg", 0], [A_N, "msg", 300]],
                 "notes": [["top", "wait for one, timeout 10000 ms", "plain"]]},
                {"say": "The first payment waits 10 seconds and gets OK. The next payment returns in 4.5 ms.",
                 "voice": "The first payment waits ten seconds and gets OK. The next payment returns in four point five milliseconds.",
                 "mark": ["anna"], "dim": ["ben", "nina"],
                 "notes": [["top", "10.011 s, then 4.5 ms", "danger"]]},
                {"say": "The status turns OFF, with no error. Anna is back to noted at once.",
                 "voice": "The status turns off, with no error. Anna is back to noted at once.",
                 "mark": ["book"], "dim": ["ben", "nina"],
                 "notes": [["top", "Rpl_semi_sync_source_status: OFF", "danger"]]},
                {"say": "In the lab, a crash then lost 149 noted payments. PostgreSQL stops the payments instead.",
                 "voice": "In the lab, a crash then lost one hundred forty-nine noted payments. Postgres stops the payments instead.",
                 "mark": ["anna"], "dim": ["ben", "nina"],
                 "notes": [["left", "MySQL: lost 149", "danger"], ["right", "PostgreSQL: commits wait", "plain"]]},
                {"say": "So watch the status, not the setting. And how does a branch that was away catch up?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 4, part 4: a gap tells the follower what it missed; a snapshot when the lines are gone
            "part": 3,
            "title": "A gap tells Ben which lines he missed",
            "chips": ["A snapshot, then each entry after it", "f1 sees a gap after 20, then is at 53",
                      "Lines gone: f1 needs a new snapshot"],
            "show": BASE,
            "set": {"book": {"rows": 6, "fresh": False}, "lb": {"rows": 3}, "ln": {"rows": 6}},
            "beats": [
                {"say": "Ben's line goes dead from 200 ms to 500 ms, and Ben stays at line 20.",
                 "voice": "Ben's line goes dead from two hundred to five hundred milliseconds, and Ben stays at line twenty.",
                 "mark": ["ben"], "links": {A_B: "dashed"}, "set": {"book": {"rows": 9}},
                 "notes": [["left", "Ben: line 20", "plain"]]},
                {"say": "At 515 ms, line 52 arrives. Ben sees a gap after 20 and does not copy it.",
                 "voice": "At five hundred fifteen milliseconds, line fifty-two arrives. Ben sees a gap after twenty and does not copy it.",
                 "mark": ["ben"], "links": {A_B: "solid"}, "move": [[A_B, "msg", 0]],
                 "notes": [["left", "line 52: a gap after 20", "danger"]]},
                {"say": "Ben asks Anna for each line after 20. At 525 ms, lines 21 to 53 arrive.",
                 "voice": "Ben asks Anna for each line after twenty. At five hundred twenty-five milliseconds, lines twenty-one to fifty-three arrive.",
                 "mark": ["ben"], "set": {"lb": {"rows": 9}},
                 "move": [[A_B, "ping", 0, "back"], [A_B, "msg", 900], [A_B, "msg", 1100], [A_B, "msg", 1300]],
                 "notes": [["left", "Ben: line 53", "mint"]]},
                {"say": "That works only while Anna keeps the lines. If she keeps only her last 20, Ben needs a fresh snapshot.",
                 "voice": "That works only while Anna keeps the lines. If she keeps only her last twenty, Ben needs a fresh snapshot.",
                 "mark": ["book"],
                 "notes": [["top", "oldest kept 81: a snapshot at 100", "danger"]]},
                {"say": "In PostgreSQL, a replication slot keeps them for Ben. But what if Anna goes silent?",
                 "voice": "In Postgres, a replication slot keeps them for Ben. But what if Anna goes silent?",
                 "mark": ["anna"],
                 "notes": [["top", "a slot: the note of how far Ben got", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: failover, notice, choose, redirect
            "part": 4,
            "title": "The branch with most lines takes over",
            "chips": ["Notice, choose, redirect", "f1 at 246, f2 at 238: promote f1",
                      "A short timeout replaces a slow leader"],
            "show": BASE,
            "set": {"book": {"rows": 8, "fresh": False}, "lb": {"rows": 7}, "ln": {"rows": 6}},
            "links": {A_B: "dashed", A_N: "dashed"},
            "beats": [
                {"say": "At 1,001 ms the head shop goes silent. Ben only hears that the lines stop.",
                 "voice": "At one thousand one milliseconds the head shop goes silent. Ben only hears that the lines stop.",
                 "mark": ["ben"], "dim": ["anna", "book"]},
                {"say": "So each branch waits for a timeout: MongoDB waits 10 seconds by default.",
                 "voice": "So each branch waits for a timeout: Mongo D B waits ten seconds by default.",
                 "mark": ["ben", "nina"], "dim": ["anna", "book"],
                 "notes": [["top", "no heartbeat for 10 s: the leader is gone", "plain"]]},
                {"say": "Ben is at line 246, and Nina at 238. Ben loses the least, so Ben takes over.",
                 "voice": "Ben is at line two hundred forty-six, and Nina at two hundred thirty-eight. Ben loses the least, so Ben takes over.",
                 "mark": ["ben"], "dim": ["anna", "book"],
                 "notes": [["left", "Ben: line 246, the new leader", "mint"], ["right", "Nina: line 238", "plain"]]},
                {"say": "The clients now send to Ben. In the code, this is failover: notice, choose, redirect.",
                 "mark": ["ben"], "dim": ["anna", "book"],
                 "notes": [["top", "redirect: the clients now reach Ben", "mint"]]},
                {"say": "Ben's next line is 247. But 4 clients already heard noted for a line 247.",
                 "voice": "Ben's next line is two hundred forty-seven. But four clients already heard noted for a line two hundred forty-seven.",
                 "mark": ["ben"], "dim": ["anna", "book"]},
            ],
        },
        {   # chapter 6, part 6: reused ids and split brain; fence first; back to the first scene
            "part": 5,
            "title": "Line 247 now means two things",
            "chips": ["Fence the old leader, then promote", "Ids 247 to 250 come back as refunds",
                      "Two leaders give out the same ids"],
            "callout": ["warn", "Rule", "Fence the old leader before you promote a new one."],
            "show": BASE + ["sticky"],
            "set": {"book": {"rows": 8, "fresh": False}, "lb": {"rows": 7}, "ln": {"rows": 6},
                    "sticky": {"total": "247", "bad": False}},
            "links": {A_B: "dashed", A_N: "dashed"},
            "beats": [
                {"say": "Ben writes 4 refunds as lines 247 to 250. The sticky note says line 247 is a payment.",
                 "voice": "Ben writes four refunds as lines two hundred forty-seven to two hundred fifty. The sticky note says line two hundred forty-seven is a payment.",
                 "mark": ["sticky"], "dim": ["anna", "book"], "set": {"lb": {"rows": 9, "fresh": True}},
                 "notes": [["left", "Ben: 247 = refund-1", "plain"], ["right", "cache: 247 = pay-247", "danger"]]},
                {"say": "So the cache and the database disagree on 247. GitHub had this in 2012.",
                 "voice": "So the cache and the database disagree on two hundred forty-seven. GitHub had this in twenty twelve.",
                 "mark": ["sticky"], "dim": ["anna", "book"], "set": {"sticky": {"bad": True}},
                 "notes": [["top", "one id, two meanings", "danger"]]},
                {"say": "If Anna is only cut off, she still takes payments: two leaders, one number, split brain.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "split brain: two leaders take writes", "danger"]]},
                {"say": "So fence Anna first: turn her off, cut her line, or end her lease.",
                 "mark": ["anna"], "dim": ["book"], "links": {A_B: "hide", A_N: "hide"},
                 "notes": [["top", "fencing: the old leader cannot write", "mint"]]},
                {"say": "Next crash, with a wait for Ben and a fence, nothing is lost. What does your leader wait for?",
                 "mark": ["ben"], "dim": ["anna", "book"], "set": {"sticky": {"total": "241", "bad": False, "fresh": True}},
                 "notes": [["top", "wait for one + fence: 0 lost, no reuse", "mint"],
                           ["left", "Ben: each of the 241 noted lines", "mint"], ["right", "cache: last id 241", "mint"]]},
            ],
        },
    ],
}
