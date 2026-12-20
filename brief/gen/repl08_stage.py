"""The stage of lesson repl-08: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop has two tills, eu and us, and each till keeps its own copy of the payments and of the list of
   blocked cards. The tills sync over a line.
2. The people: Anna at the eu till and Ben at the us till.
3. The stake: Ben captures pay-81723 at 10:00:00.002, and Anna voids it at 10:00:00.001. Neither till saw the other
   write, and a rule that keeps one of them loses a write with no error.
4. The search: one change from near: what each till had seen when it wrote, not the clock.
5. The first fix that fails: keep the higher clock reading (last write wins). Riak lost 1,434 of 2,000 confirmed adds,
   and a server 5 s fast wins each clash.
6. The turn: each copy of the list carries one bookmark for each till (a version vector), so a till can tell
   "replaces" from "clashes". A list type that merges in any order (a CRDT, with a tag on each add) keeps each change.
7. The return: back at the tills, both lists agree on card-4417 and card-5310 after any merge order. The limit: a
   balance that must stay at zero or above needs agreement. In your code: which data can merge?

The picture is the analogy of the lesson (brief/retrofit/repl-08.md and the key "analogy"): the two tills of the lesson
on clocks, each with its own copy of the list of blocked cards, and one bookmark for each till on each copy. The sync
line is the same phone line as in the lesson on many leaders. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The sync line is on the centre line at the back. Anna's
till (eu, left) and Ben's till (us, right) are a mirror pair, each with a link to the sync line. Each till's copy of the
list stands on a card at the outer side of its desk, as a second mirror pair.
"""

A_L, B_L = "al", "bl"   # Anna's till to the sync line, Ben's till to the sync line

BASE = ["tel", "anna", "ben", "la", "lb"]


def card(title, *rows, mark=None):
    d = {"title": title, "rows": list(rows), "mark": mark}
    return d


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. A telephone stands at the back on the centre line: the sync line. Anna's till, "
           "signed eu, stands on the left, and Ben's till, signed us, stands on the right. Each till has a card on a "
           "stand at its outer side with its own copy of the data. A line joins each till to the telephone.",
    "legend": [["a copy sent to the other till", "msg"], ["a write at a till", "write"]],
    "view": {"wide": [-350, -158, 700, 372], "phone": [-170, -206, 340, 494]},
    "slots": {
        "top": {"wide": [0, -136], "phone": [0, -184]},
        "left": {"wide": [-228, 166], "phone": [0, 232]},
        "right": {"wide": [228, 166], "phone": [0, 260]},
    },
    "things": {
        "tel": {"kind": "Telephone", "at": [-4, 4], "phone": [-5, 5], "name": "Sync line", "tag": "over"},
        "anna": {"kind": "ServiceDesk", "at": [-4, -5], "phone": [-5, -2], "name": "Anna, eu",
                 "opts": {"sign": "eu till", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [5, 4], "phone": [2, 5], "name": "Ben, us",
                "opts": {"sign": "us till", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "la": {"kind": "NoteCard", "at": [-7, -10], "phone": [3, -10], "opts": card("pay-81723", "authorized")},
        "lb": {"kind": "NoteCard", "at": [10, 7], "phone": [10, -3], "opts": card("pay-81723", "authorized")},
    },
    "links": {
        A_L: ["anna", "tel", {"heads": "both"}],
        B_L: ["ben", "tel", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: concurrent means that neither knew the other
            "part": 0,
            "title": "The clock does not say who knew whom",
            "chips": ["A happens before B: B's writer knew A", "Capture and void: concurrent, 1 ms apart",
                      "Keep one of two concurrent writes, lose one"],
            "show": BASE,
            "set": {"la": card("pay-81723", "authorized"), "lb": card("pay-81723", "authorized")},
            "beats": [
                {"say": "Your shop has two tills, and each keeps its own copy of payment pay-81723.",
                 "voice": "Your shop has two tills, and each keeps its own copy of payment pay eight one seven two three.",
                 "mark": ["la", "lb"],
                 "notes": [["top", "one payment, a copy at each till", "sand"]]},
                {"say": "Ben's till hears of the authorization, then captures the payment at 10:00:00.002.",
                 "voice": "Ben's till hears of the authorization, then captures the payment at two milliseconds past ten.",
                 "mark": ["ben"], "set": {"lb": card("pay-81723", "captured")}, "move": [[B_L, "write", 0]],
                 "notes": [["right", "capture: built on the authorization", "plain"]]},
                {"say": "Anna's till heard of neither, and voids the payment at 10:00:00.001.",
                 "voice": "Anna's till heard of neither, and voids the payment at one millisecond past ten.",
                 "mark": ["anna"], "set": {"lb": card("pay-81723", "captured"), "la": card("pay-81723", "voided")},
                 "move": [[A_L, "write", 0]],
                 "notes": [["left", "void: saw neither write", "plain"]]},
                {"say": "By the clock, the void comes first. By what each till knew, neither saw the other: the writes are concurrent.",
                 "mark": ["la", "lb"], "set": {"lb": card("pay-81723", "captured"), "la": card("pay-81723", "voided")},
                 "notes": [["top", "concurrent: neither knew the other", "danger"]]},
                {"say": "In the code, that is happened before, from Lamport in 1978. So what does a store do with two concurrent writes?",
                 "voice": "In the code, that is happened before, from Lamport in nineteen seventy-eight. So what does a store do with two concurrent writes?",
                 "mark": ["tel"], "set": {"lb": card("pay-81723", "captured"), "la": card("pay-81723", "voided")},
                 "move": [[A_L, "msg", 0], [B_L, "msg", 0]]},
            ],
        },
        {   # chapter 2, part 2: last write wins drops confirmed writes
            "part": 1,
            "title": "The higher clock wins; the void is gone",
            "chips": ["LWW: keep the highest timestamp", "Riak, healthy: 1,434 of 2,000 lost (71.7%)",
                      "A clock 5 s fast wins each clash"],
            "show": BASE,
            "set": {"lb": card("pay-81723", "captured"), "la": card("pay-81723", "voided")},
            "beats": [
                {"say": "The easy rule keeps the line with the higher clock reading. Both tills then agree, and one write is gone.",
                 "mark": ["tel"], "move": [[A_L, "msg", 0], [B_L, "msg", 0]],
                 "notes": [["top", "last write wins", "plain"]]},
                {"say": "In 2013, Riak with last write wins lost 1,434 of 2,000 confirmed adds.",
                 "voice": "In twenty thirteen, Riak with last write wins lost one thousand four hundred thirty-four of two thousand confirmed adds.",
                 "mark": ["la", "lb"],
                 "notes": [["top", "LWW, healthy: 1,434 of 2,000 lost (71.7%)", "danger"]]},
                {"say": "With siblings merged as a set, it lost none.",
                 "mark": ["la", "lb"],
                 "notes": [["top", "siblings, merged as a set: 0 lost", "mint"]]},
                {"say": "A skewed clock makes it worse. Ben's server runs 5 s fast, so his capture beats Anna's later void.",
                 "voice": "A skewed clock makes it worse. Ben's server runs five seconds fast, so his capture beats Anna's later void.",
                 "mark": ["ben"], "move": [[B_L, "msg", 0], [A_L, "msg", 700, "back"]],
                 "notes": [["right", "5 seconds fast: wins each clash", "danger"]]},
                {"say": "Cassandra keeps CAPTURED, and both statements return no error. So how can a till tell a clash?",
                 "voice": "Cassandra keeps captured, and both statements return no error. So how can a till tell a clash?",
                 "mark": ["la"], "set": {"la": card("pay-81723", "captured", mark="no"), "lb": card("pay-81723", "captured")},
                 "notes": [["left", "the void is gone, with no error", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: version vectors notice the clash
            "part": 2,
            "title": "One bookmark per till spots the clash",
            "chips": ["`[(eu, 7), (us, 3)]`, entry by entry", "D3 and D4 clash, D5 replaces both",
                      "A union brings a removed card back"],
            "callout": ["insight", "Rule", "Compare what each copy saw, not the clocks."],
            "show": BASE,
            "set": {"la": card("blocked", "card-4417", "eu 7, us 3"), "lb": card("blocked", "card-5310")},
            "beats": [
                {"say": "Each till numbers its own changes. Each copy of the list keeps one bookmark for each till.",
                 "mark": ["la", "lb"],
                 "notes": [["top", "a bookmark: how far a copy has read", "sand"]]},
                {"say": "So eu 7 means that this copy saw the first 7 changes of eu.",
                 "voice": "So E U seven means that this copy saw the first seven changes of E U.",
                 "mark": ["la"],
                 "notes": [["left", "[(eu, 7), (us, 3)]", "plain"]]},
                {"say": "A copy that is ahead on each bookmark can replace the other. Two copies that are each ahead on one bookmark clash.",
                 "mark": ["la", "lb"], "move": [[A_L, "msg", 0], [B_L, "msg", 0]],
                 "notes": [["top", "each copy ahead on one bookmark: a clash", "danger"]]},
                {"say": "In the code, that is a version vector, and the client merges clashing siblings.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "D3 and D4 clash; D5 replaces both", "mint"]]},
                {"say": "But a union of two lists brings back a card that one till removed. Can a list merge itself?",
                 "mark": ["lb"], "set": {"la": card("blocked", "card-4417", "card-5310"), "lb": card("blocked", "card-4417", "card-5310")},
                 "notes": [["top", "deleted items can resurface", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: CRDTs; back to the first scene
            "part": 3,
            "title": "A list that merges in any order",
            "chips": ["G-Counter, PN-Counter, OR-Set with tags", "Six merge orders: 9 payouts, same cards",
                      "A balance rule needs agreement"],
            "show": BASE,
            "set": {"la": card("payouts", "eu slot", "us slot"), "lb": card("payouts", "eu slot", "us slot")},
            "beats": [
                {"say": "A plain total for each till counts twice after a merge.",
                 "mark": ["tel"], "move": [[A_L, "msg", 0], [B_L, "msg", 0]],
                 "notes": [["top", "add the totals: counted twice", "danger"]]},
                {"say": "So each till adds only to its own slot, and a merge keeps the bigger number.",
                 "mark": ["la", "lb"],
                 "notes": [["top", "G-Counter: the maximum of each slot", "mint"]]},
                {"say": "Each blocked card gets a tag, such as `us:1`, and a remove takes only the tags it saw.",
                 "voice": "Each blocked card gets a tag, such as U S one, and a remove takes only the tags it saw.",
                 "mark": ["lb"], "set": {"la": card("blocked", "card-4417", "card-5310"), "lb": card("blocked", "card-4417", "tag us:1", "card-5310")},
                 "notes": [["right", "OR-Set: card-4417 keeps us:1", "plain"]]},
                {"say": "All six merge orders gave 9 payouts and the cards card-4417 and card-5310. In the code, that is a CRDT.",
                 "voice": "All six merge orders gave nine payouts and the same two blocked cards. In the code, that is a C R D T.",
                 "mark": ["la", "lb"], "move": [[A_L, "msg", 0], [B_L, "msg", 0], [A_L, "msg", 900, "back"], [B_L, "msg", 900, "back"]],
                 "set": {"la": card("blocked", "card-4417", "card-5310", mark="ok"), "lb": card("blocked", "card-4417", "card-5310", mark="ok")},
                 "notes": [["top", "5 + 3 - 2 + 4 - 1 = 9 in each order", "mint"]]},
                {"say": "Back at the tills, both lists agree. Which data in your code can merge, and which needs agreement?",
                 "mark": ["anna", "ben"],
                 "set": {"la": card("blocked", "card-4417", "card-5310", mark="ok"), "lb": card("blocked", "card-4417", "card-5310", mark="ok")},
                 "notes": [["top", "600 + 600 from 1,000: needs agreement", "danger"]]},
            ],
        },
    ],
}
