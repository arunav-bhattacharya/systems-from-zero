"""The stage of lesson repl-06: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your dispute console, told as a restaurant. Each support agent is a waiter with a pad, and the server is
   the kitchen. Anna opens the dispute DSP-311.
2. The people: Anna and Ben, two waiters (agents a and b) who serve the same dispute. The kitchen (the server) has
   no name.
3. The stake: each click walks to the kitchen and shows after 150 ms. From 2 s to 12 s the line is down, and three
   clicks spin for 5 s and then fail. Anna types them again.
4. The search: one line on the pad, from near: who decides its place in the order.
5. The first fix that fails: the pad first and the kitchen later works for one value that wins (the rejected note
   comes off at 110 ms). For one shared note it fails: Anna replays Ben's edit as sent and gets pay $4!0.
6. The turn: move the position of a late edit (OT), or give each letter a serial number and send "after this
   number" (a text CRDT). Both pads read pay $40!, in any order and with no kitchen.
7. The return: back at the table, each click shows in 16 ms, the kitchen orders the choices, and the note merges.
   The limit: 17.0 bytes for each letter. In your code: which data needs one winner, and which needs a merge?

The picture is the analogy of the lesson (brief/retrofit/repl-06.md and the key "analogy"): a waiter's pad at the
table and the kitchen; a serial number under each letter for a text CRDT. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The kitchen rail (the order of the server) is on the
centre line at the back. Anna (left) and Ben (right) are a mirror pair, each with a link to
the rail and a link to the guests' table on the centre line at the front. Each waiter's pad stands beside the waiter,
on the outer side, as a second mirror pair.
"""

A_K, B_K, A_T, B_T = "ak", "bk", "at", "bt"   # Anna to the kitchen, Ben to the kitchen, Anna and Ben to the table


def pad(*rows):
    return {"title": "DSP-311", "rows": list(rows)}


BASE = ["rail", "anna", "ben", "pa", "pb", "table"]
ANNA = {"skin": "light", "hair": "#6b4a2e", "bun": True, "face": "right"}
BEN = {"skin": "deep", "hair": "#1f1a17", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric restaurant floor. A kitchen rail with order tickets stands at the back. "
           "Anna, a waiter, stands on the left, and Ben stands on the right. Each one has an order pad on a stand at "
           "the outer side. A guests' table stands at the front. Lines join each waiter to the rail and to the table.",
    "legend": [["a change sent to the kitchen", "req"], ["the order of the kitchen", "back"],
               ["an edit across the table", "msg"]],
    "view": {"wide": [-350, -168, 700, 372], "phone": [-170, -212, 340, 482]},
    "slots": {
        "top": {"wide": [0, -146], "phone": [0, -190]},
        "left": {"wide": [-228, 168], "phone": [0, 214]},
        "right": {"wide": [228, 168], "phone": [0, 242]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [-6, 6], "phone": [-8, 8], "name": "Kitchen", "tag": "over",
                 "opts": {"orders": [], "slots": 4}},
        "anna": {"kind": "Waiter", "at": [-6, -3], "phone": [-8, 0], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Waiter", "at": [3, 6], "phone": [0, 8], "name": "Ben", "opts": BEN},
        "pa": {"kind": "NoteCard", "at": [-6, -8], "phone": [2, -10], "opts": pad("pay 40")},
        "pb": {"kind": "NoteCard", "at": [8, 6], "phone": [10, -2], "opts": pad("pay 40")},
        "table": {"kind": "DinnerTable", "at": [3, -3], "phone": [0, 0], "name": "Guests' table",
                  "opts": {"plates": ["empty", "empty"]}},
    },
    "links": {
        A_K: ["anna", "rail", {"heads": "both"}],
        B_K: ["ben", "rail", {"heads": "both"}],
        A_T: ["anna", "table", {"heads": "both"}],
        B_T: ["ben", "table", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a copy on the device
            "part": 0,
            "title": "The pad shows each click in 16 ms",
            "chips": ["A local copy: SQLite or IndexedDB", "Queued clicks confirmed at 12,150 ms",
                      "Two devices can change one dispute"],
            "show": BASE,
            "set": {"pa": pad("pay 40"), "pb": pad("pay 40"), "rail": {"orders": []}},
            "links": {A_T: "hide", B_T: "hide"},
            "beats": [
                {"say": "Anna opens dispute DSP-311. Each click walks to the kitchen and shows after 150 ms.",
                 "voice": "Anna opens a dispute, number three one one. Each click walks to the kitchen and shows after one hundred fifty milliseconds.",
                 "mark": ["anna"], "move": [[A_K, "req", 0], [A_K, "back", 900, "back"]],
                 "notes": [["top", "each click waits 150 ms for the server", "plain"]]},
                {"say": "From 2 to 12 s the line is down, and three clicks spin for 5 s, then fail.",
                 "voice": "From two to twelve seconds the line is down, and three clicks spin for five seconds, then fail.",
                 "mark": ["rail"], "links": {A_K: "dashed"},
                 "notes": [["top", "3 clicks: a spinner for 5 s, then an error", "danger"]]},
                {"say": "So Anna writes on her pad, a local copy, and each click shows after 16 ms.",
                 "voice": "So Anna writes on her pad, a local copy, and each click shows after sixteen milliseconds.",
                 "mark": ["pa"], "links": {A_K: "dashed"}, "set": {"pa": pad("pay 40", "+ 3 clicks")},
                 "notes": [["left", "the pad: SQLite or IndexedDB", "sand"]]},
                {"say": "The clicks wait on the pad. The kitchen confirms them at 12,150 ms.",
                 "voice": "The clicks wait on the pad. The kitchen confirms them at twelve thousand one hundred fifty milliseconds.",
                 "mark": ["rail"], "set": {"pa": pad("pay 40", "+ 3 clicks")},
                 "move": [[A_K, "req", 0], [A_K, "back", 900, "back"]],
                 "notes": [["top", "line back at 12,000 ms, confirmed at 12,150", "mint"]]},
                {"say": "In the code, each device is now a leader. Who orders writes that miss each other?",
                 "mark": ["pa", "pb"], "set": {"pa": pad("pay 40", "+ 3 clicks")}},
            ],
        },
        {   # chapter 2, part 2: server reconciliation and the rebase
            "part": 1,
            "title": "The kitchen orders, and the pad rebases",
            "chips": ["A mutation such as `addNote(dispute, text)`", "Close 42, note rejected, reason 43",
                      "A change is a guess until the server sees it"],
            "callout": ["insight", "Rule", "Let one place order the writes, and run each check there."],
            "show": BASE,
            "set": {"pa": pad("pay 40"), "pb": pad("pay 40"), "rail": {"orders": []}},
            "links": {A_T: "hide", B_T: "hide"},
            "beats": [
                {"say": "Ben closes the dispute at 12 ms. Anna has not heard, and adds a note at 10 ms and a reason at 20 ms.",
                 "voice": "Ben closes the dispute at twelve milliseconds. Anna has not heard, and adds a note at ten milliseconds and a reason at twenty.",
                 "mark": ["anna", "ben"], "set": {"pa": pad("pay 40", "+ note", "+ reason"), "pb": pad("pay 40", "closed")},
                 "move": [[A_K, "req", 0], [B_K, "req", 200], [A_K, "req", 700]]},
                {"say": "The kitchen takes the close first and pins it as ticket 42.",
                 "voice": "The kitchen takes the close first and pins it as ticket forty-two.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["42"]}, "pa": pad("pay 40", "+ note", "+ reason"), "pb": pad("pay 40", "closed")},
                 "notes": [["top", "sync id 42: the close", "plain"]]},
                {"say": "A closed dispute takes no note, so the kitchen says no. The reason becomes ticket 43.",
                 "voice": "A closed dispute takes no note, so the kitchen says no. The reason becomes ticket forty-three.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["42", {"kind": "stop"}, "43"]},
                                           "pa": pad("pay 40", "+ note", "+ reason"), "pb": pad("pay 40", "closed")},
                 "notes": [["top", "the note: rejected; the reason: 43", "danger"]]},
                {"say": "At 110 ms, Anna's pad strikes the note and tells her why. In the code, that is a rebase.",
                 "voice": "At one hundred ten milliseconds, Anna's pad strikes the note and tells her why. In the code, that is a rebase.",
                 "mark": ["pa"], "set": {"rail": {"orders": ["42", {"kind": "stop"}, "43"]},
                                         "pa": pad("pay 40", "closed", "+ reason"), "pb": pad("pay 40", "closed")},
                 "move": [[A_K, "back", 0, "back"], [B_K, "back", 0, "back"]],
                 "notes": [["left", "the note comes off at 110 ms", "mint"]]},
                {"say": "That suits a status, where one value wins. But now Anna and Ben type into one note.",
                 "mark": ["anna", "ben"], "set": {"rail": {"orders": ["42", {"kind": "stop"}, "43"]},
                                                  "pa": pad("pay 40", "closed", "+ reason"), "pb": pad("pay 40", "closed", "+ reason")}},
            ],
        },
        {   # chapter 3, part 3: operational transformation
            "part": 2,
            "title": "Replayed as sent, the dollar lands wrong",
            "chips": ["`insert '!' at 6`, moved to 7", "Site a: `pay $4!0`, then `pay $40!`",
                      "After a long split, one merge took 1 hour"],
            "show": BASE,
            "set": {"pa": pad("pay 40"), "pb": pad("pay 40"), "rail": {"orders": []}},
            "links": {A_K: "hide", B_K: "hide"},
            "beats": [
                {"say": "The note says `pay 40`. Anna types `$` at 4, and Ben types `!` at 6.",
                 "voice": "The note says pay forty. Anna types a dollar sign at four, and Ben an exclamation mark at six.",
                 "mark": ["pa", "pb"], "set": {"pa": pad("pay $40"), "pb": pad("pay 40!")},
                 "move": [[A_T, "msg", 0], [B_T, "msg", 0]],
                 "notes": [["left", "insert '$' at 4", "plain"], ["right", "insert '!' at 6", "plain"]]},
                {"say": "Ben's pad reads `pay $40!`. Anna replays Ben's edit as sent, and gets `pay $4!0`.",
                 "voice": "Ben's pad is correct. Anna replays Ben's edit as sent, and the mark lands between four and zero.",
                 "mark": ["pa"], "set": {"pa": pad("pay $4!0"), "pb": pad("pay $40!")},
                 "notes": [["left", "pay $4!0", "danger"], ["right", "pay $40!", "mint"]]},
                {"say": "Position 6 meant after the 0, but one character came in front of it on Anna's pad.",
                 "voice": "Position six meant after the zero, but one character came in front of it on Anna's pad.",
                 "mark": ["pa"], "set": {"pa": pad("pay $4!0"), "pb": pad("pay $40!")}},
                {"say": "So Anna moves Ben's edit from 6 to 7, and both pads read `pay $40!`. That is operational transformation.",
                 "voice": "So Anna moves Ben's edit from six to seven, and both pads agree. That is operational transformation.",
                 "mark": ["pa", "pb"], "set": {"pa": pad("pay $40!"), "pb": pad("pay $40!")},
                 "notes": [["left", "OT: '!' moves from 6 to 7", "mint"], ["right", "pay $40!", "mint"]]},
                {"say": "One merge after a long split took 1 hour. Can the pads merge with no kitchen?",
                 "voice": "One merge after a long split took one hour. Can the pads merge with no kitchen?",
                 "mark": ["table"], "set": {"pa": pad("pay $40!"), "pb": pad("pay $40!")},
                 "notes": [["top", "a long split: one merge took 1 hour", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a text CRDT; back to the first scene
            "part": 3,
            "title": "A serial number under each letter",
            "chips": ["RGA: insert `7a` after `4a`", "Both sites read `pay $40!`, in any order",
                      "10,000 edits: 17.0 bytes for each letter"],
            "show": BASE,
            "set": {"pa": pad("pay 40", "1a to 6a"), "pb": pad("pay 40", "1a to 6a"), "rail": {"orders": []}},
            "links": {A_K: "hide", B_K: "hide"},
            "beats": [
                {"say": "Each typed letter gets a serial number: `1a` to `6a`.",
                 "voice": "Each typed letter gets a serial number: one A to six A.",
                 "mark": ["pa"],
                 "notes": [["top", "an id: a counter and a site name", "sand"]]},
                {"say": "Anna sends `$` as `7a` after `4a`. Ben sends `!` as `7b` after `6a`.",
                 "voice": "Anna sends the dollar as seven A after four A. Ben sends the mark as seven B after six A.",
                 "mark": ["anna", "ben"], "move": [[A_T, "msg", 0], [B_T, "msg", 0], [B_T, "msg", 1000, "back"], [A_T, "msg", 1000, "back"]],
                 "notes": [["left", "7a after 4a", "plain"], ["right", "7b after 6a", "plain"]]},
                {"say": "No edit names a position, and both pads read `pay $40!`. In the code, that is a text CRDT.",
                 "voice": "No edit names a position, and both pads agree. In the code, that is a text C R D T.",
                 "mark": ["pa", "pb"], "set": {"pa": pad("pay $40!", "1a to 7b"), "pb": pad("pay $40!", "1a to 7b")},
                 "notes": [["top", "pay $40! on each site, with no server", "mint"]]},
                {"say": "Deletes leave tombstones: 10,000 edits kept 6,068 nodes for 2,136 letters.",
                 "voice": "Deletes leave tombstones: ten thousand edits kept six thousand sixty-eight nodes for two thousand one hundred thirty-six letters.",
                 "mark": ["pb"], "set": {"pa": pad("pay $40!", "1a to 7b"), "pb": pad("pay $40!", "1a to 7b")},
                 "notes": [["top", "17.0 bytes for each visible letter", "danger"]]},
                {"say": "Back at the table, each click shows in 16 ms. Where does your app need a merge?",
                 "voice": "Back at the table, each click shows in sixteen milliseconds. Where does your app need a merge?",
                 "mark": ["table"], "set": {"pa": pad("pay $40!", "1a to 7b"), "pb": pad("pay $40!", "1a to 7b")},
                 "links": {A_K: "solid", B_K: "solid"},
                 "notes": [["top", "one winner: the kitchen; a note: a merge", "mint"]]},
            ],
        },
    ],
}
