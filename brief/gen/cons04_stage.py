"""The stage of lesson cons-04: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop keeps its payment log, the coffee shop notebook, at five branches, n1 to n5. Mia pays
   for a coffee by card, and her payment pay-5 must not be lost.
2. The people: Mia, a customer at the card reader. The head clerk is the branch that leads this shift (n5, then n2
   and n1 on another day).
3. The stake: two branches are down. Is Mia's payment saved, and does she get a true balance? Two head clerks in one
   shift, or an old balance from a cut-off branch, cost real money.
4. The search: one numbered line, from near: which branch holds it, who phoned whom, and in which shift.
5. The first fix that fails: equal timers (330 elections in 10,000 ms, no head clerk); then a read from the head clerk
   with no check (the cut-off n2 answers with no pay-3); then two changes of the branch list from one list.
6. The turn: random timers and one vote in each shift; a line counts on 3 of 5; a voter refuses a less up-to-date log;
   ReadIndex phones a majority before a read; one change at a time, after a line of the new head clerk's own term.
7. The return: back at the five branches, each paid line sits on 3 of 5. In your code: in how many places are your
   servers, and which read does your client use?

The picture is the analogy of the lesson (brief/retrofit/cons-04.md and the key "analogy"): the coffee shop notebook of
repl-01, now copied at five branches, a head clerk who numbers each line and phones it to each branch, a shift number
for the term, and the phone that breaks (a branch cannot tell a fainted head clerk from a bad line). Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). n5 is in the middle of the floor, with a straight link to
each other branch. n1 and n3 are a mirror pair at the back (links along v = 0 and u = 0), n4 and n2 a mirror pair at the
front. The links n1-n3, n1-n4 and n3-n2 bend once, outside the ring. Mia stands on the centre line at the front, with
one link to n2. In the last step the branches take the names S1 to S5 of the counter-example, and then take back their
names.
"""

N1, N2, N3, N4, N5 = "n1", "n2", "n3", "n4", "n5"
L51, L52, L53, L54, L13, L14, L32, LM = "51", "52", "53", "54", "13", "14", "32", "m2"
ALL_LINKS = (L51, L52, L53, L54, L13, L14, L32, LM)
BASE = [N1, N2, N3, N4, N5, "mia"]

LOOKS = {
    N1: {"skin": "light", "hair": "#6b4a2e", "bun": True},
    N2: {"skin": "deep", "hair": "#1f1a17", "glasses": True},
    N3: {"skin": "medium", "hair": "#2b211c"},
    N4: {"skin": "mid", "hair": "#3b2a20"},
    N5: {"skin": "light", "hair": "#a0703c", "glasses": True},
}


def d(k, sign="", down=False, bad=False, sleep=False):
    """The options of one branch desk: its sign, and a desk with nobody behind it when the branch is down."""
    o = dict(LOOKS[k], sign=sign, bad=bad or down, sleep=sleep, clerk=not down)
    return o


def desks(**signs):
    """set for each branch desk: n1="pay-5", or a tuple (sign, {options})."""
    out = {}
    for k in (N1, N2, N3, N4, N5):
        v = signs.get(k, "")
        out[k] = d(k, v[0], **v[1]) if isinstance(v, tuple) else d(k, v)
    return out


def links(solid=(), dashed=()):
    """The links of a step: the named ones solid or dashed, each other link hidden."""
    return {l: ("solid" if l in solid else "dashed" if l in dashed else "hide") for l in ALL_LINKS}


def names(*nm):
    return {k: {"name": n} for k, n in zip((N1, N2, N3, N4, N5), nm)}


DOWN = {"down": True}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor with five branch desks. Branch n5 stands in the middle, n1 and n3 at the back, "
           "and n4 and n2 at the front. Phone lines join the branch that leads to the others. Mia, a customer, stands "
           "at the front with her card.",
    "legend": [["a call: a new line, a vote request or a check", "msg"], ["an answer: written, or a yes vote", "back"],
               ["a payment or a read from the card reader", "req"], ["a call that does not come through", "empty"]],
    "view": {"wide": [-350, -164, 700, 354], "phone": [-170, -150, 340, 330]},
    "slots": {
        "top": {"wide": [0, -146], "phone": [0, -134]},
        "left": {"wide": [-236, -120], "phone": [0, 150]},
        "right": {"wide": [236, -120], "phone": [0, 181]},
    },
    "things": {
        N5: {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "n5", "tag": "over", "opts": d(N5)},
        N1: {"kind": "ServiceDesk", "at": [-9, 0], "phone": [-6, 0], "name": "n1", "tag": "over", "opts": d(N1)},
        N3: {"kind": "ServiceDesk", "at": [0, 9], "phone": [0, 6], "name": "n3", "tag": "over", "opts": d(N3)},
        N4: {"kind": "ServiceDesk", "at": [0, -9], "phone": [0, -6], "name": "n4", "opts": d(N4)},
        N2: {"kind": "ServiceDesk", "at": [9, 0], "phone": [6, 0], "name": "n2", "opts": d(N2)},
        "mia": {"kind": "Person", "at": [8, -8], "phone": [6, -6], "name": "Mia",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "medium",
                         "hair": "#2b211c"}},
    },
    "links": {
        L51: [N5, N1, {"heads": "both"}],
        L52: [N5, N2, {"heads": "both"}],
        L53: [N5, N3, {"heads": "both"}],
        L54: [N5, N4, {"heads": "both"}],
        L13: [N1, N3, {"heads": "both", "prefer": "V"}],
        L14: [N1, N4, {"heads": "both", "prefer": "V"}],
        L32: [N3, N2, {"heads": "both"}],
        LM: ["mia", N2, {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a line counts on 3 of 5
            "part": 0,
            "title": "Three of five branches hold pay-5",
            "chips": ["`n1` to `n5` keep one log", "`pay-5` at index 6 on `n1`, `n4`, `n5`",
                      "A line on 2 of 5 is not saved"],
            "show": BASE,
            "set": desks(n5="head t1", n1="pay-4", n4="pay-4", n2=("down", DOWN), n3=("down", DOWN)),
            "links": links(solid=(L51, L54), dashed=(L52, L53)),
            "beats": [
                {"say": "Your coffee shop keeps its payment log at five branches. Today `n2` and `n3` are down.",
                 "voice": "Your coffee shop keeps its payment log at five branches. Today N two and N three are down.",
                 "mark": [N2],
                 "notes": [["top", "the coffee shop notebook, at five branches", "sand"]]},
                {"say": "Mia pays by card. The head clerk, `n5`, writes `pay-5` at index 6 and phones each branch.",
                 "voice": "Mia pays by card. The head clerk, N five, writes pay five at index six and phones each branch.",
                 "mark": [N5],
                 "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "empty", 300], [L53, "empty", 450]]},
                {"say": "`n1` and `n4` write it down. Now 3 of 5 hold it, so it is committed.",
                 "voice": "N one and N four write it down. Now three of five hold it, so it is committed.",
                 "mark": [N1], "set": desks(n5="head t1", n1="pay-5", n4="pay-5", n2=("down", DOWN), n3=("down", DOWN)),
                 "move": [[L51, "back", 0, "back"], [L54, "back", 150, "back"]],
                 "notes": [["top", "index 6 on 3 of 5: committed", "mint"]]},
                {"say": "Why 3? Any two groups of 3 out of 5 share a branch, in all 256 pairs.",
                 "voice": "Why three? Any two groups of three out of five share a branch, in all two hundred fifty-six pairs.",
                 "mark": [N4],
                 "notes": [["top", "all 256 pairs of majorities share a server", "plain"]]},
                {"say": "In the code, this is Raft. But who leads when `n5` goes quiet?",
                 "voice": "In the code, this is Raft. But who leads when N five goes quiet?",
                 "mark": [N5]},
            ],
        },
        {   # chapter 2, part 2: terms, votes and random timers
            "part": 1,
            "title": "The first branch to ask wins the shift",
            "chips": ["`RequestVote` with a term", "`n5` times out at 191 ms, wins at 204 ms",
                      "Equal timers: 330 elections, no leader"],
            "show": BASE,
            "set": desks(),
            "links": links(solid=(L51, L52, L53, L54, L32)),
            "beats": [
                {"say": "A branch that hears no call from a head clerk asks the others for votes.",
                 "mark": [N1],
                 "notes": [["top", "a timeout starts an election", "plain"]]},
                {"say": "With equal timers, all ask at once and the votes split: 330 elections, no winner.",
                 "voice": "With equal timers, all ask at once and the votes split: three hundred thirty elections, no winner.",
                 "mark": [N3], "set": desks(n1="asks", n2="asks", n3="asks", n4="asks", n5="asks"),
                 "notes": [["top", "equal timers: 330 elections, no leader", "danger"]]},
                {"say": "So each timer is random. `n5` times out first, at 191 ms, and `n3` right after.",
                 "voice": "So each timer is random. N five times out first, at one hundred ninety-one milliseconds, and N three right after.",
                 "mark": [N5], "set": desks(n5="asks t1", n3="asks t1"),
                 "move": [[L51, "msg", 0], [L54, "msg", 100], [L53, "msg", 200], [L52, "msg", 300], [L32, "msg", 400]],
                 "notes": [["top", "a random timeout: n5 at 191 ms", "mint"]]},
                {"say": "One vote in each shift: `n1` and `n4` vote for `n5`, and `n2` for `n3`.",
                 "voice": "One vote in each shift: N one and N four vote for N five, and N two for N three.",
                 "mark": [N5], "set": desks(n5="asks t1", n3="asks t1", n1="yes n5", n4="yes n5", n2="yes n3"),
                 "move": [[L51, "back", 0, "back"], [L54, "back", 150, "back"], [L32, "back", 300, "back"]]},
                {"say": "With 3 votes, `n5` leads shift 1. In the code, the shift is a term.",
                 "voice": "With three votes, N five leads shift one. In the code, the shift is a term.",
                 "mark": [N5], "set": desks(n5="head t1"),
                 "notes": [["top", "3 of 5 votes: n5 leads term 1", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: AppendEntries and the commit index
            "part": 2,
            "title": "pay-4 commits with n1 and n2 down",
            "chips": ["`AppendEntries` with `prevLogIndex`", "`pay-4` commits in 18 ms on 3 of 5",
                      "16 of 152 messages lost"],
            "show": BASE,
            "set": desks(n5="head t1", n1=("down", DOWN), n2=("down", DOWN), n3="pay-3", n4="pay-3"),
            "links": links(solid=(L53, L54), dashed=(L51, L52)),
            "beats": [
                {"say": "Now `n5` takes the payments, and `n1` and `n2` crash. Mia pays again: `pay-4`.",
                 "voice": "Now N five takes the payments, and N one and N two crash. Mia pays again: pay four.",
                 "mark": ["mia"],
                 "notes": [["top", "pay-4 at index 5, n1 and n2 down", "plain"]]},
                {"say": "Each call names the line before the new one. A branch writes only if its log has that line.",
                 "mark": [N5], "move": [[L53, "msg", 0], [L54, "msg", 150]],
                 "notes": [["top", "prevLogIndex and prevLogTerm must match", "plain"]]},
                {"say": "`n3` and `n4` write it, so `pay-4` commits in 18 ms.",
                 "voice": "N three and N four write it, so pay four commits in eighteen milliseconds.",
                 "mark": [N3], "set": desks(n5="head t1", n1=("down", DOWN), n2=("down", DOWN), n3="pay-4", n4="pay-4"),
                 "move": [[L53, "back", 0, "back"], [L54, "back", 150, "back"]],
                 "notes": [["top", "pay-4 on 3 of 5: committed in 18 ms", "mint"]]},
                {"say": "Then `n3` crashes too. `pay-5` waits 326 ms, until `n1` restarts.",
                 "voice": "Then N three crashes too. Pay five waits three hundred twenty-six milliseconds, until N one restarts.",
                 "mark": [N1], "set": desks(n5="head t1", n1="pay-5", n2=("down", DOWN), n3=("down", DOWN), n4="pay-5"),
                 "links": {L51: "solid", L53: "dashed"},
                 "move": [[L51, "msg", 0], [L51, "back", 1300, "back"]],
                 "notes": [["top", "pay-5 waits 326 ms for a third copy", "danger"]]},
                {"say": "In the code, each call is AppendEntries. But what if the head clerk is cut off?",
                 "voice": "In the code, each call is append entries. But what if the head clerk is cut off?",
                 "mark": [N5]},
            ],
        },
        {   # chapter 4, part 4: why a new leader has each commit
            "part": 3,
            "title": "The cut-off head clerk drops pay-2",
            "chips": ["`RequestVote` with the last index and term", "`n1` wins term 2, `n2` drops `pay-2`",
                      "The reader of `pay-2` gets no answer"],
            "callout": ["insight", "Rule", "A voter refuses a candidate whose log is less up to date than its own."],
            "show": BASE,
            "set": desks(n2="head t1", n1="pay-1", n3="pay-1", n4="pay-1", n5="pay-1"),
            "links": links(solid=(LM,), dashed=(L52, L32)),
            "beats": [
                {"say": "On another day, `n2` leads shift 1. At 292 ms, its lines are cut.",
                 "voice": "On another day, N two leads shift one. At two hundred ninety-two milliseconds, its lines are cut.",
                 "mark": [N2],
                 "notes": [["top", "n2 is cut off at 292 ms", "danger"]]},
                {"say": "Mia pays at `n2`, which writes `pay-2` at index 3. No other branch hears it.",
                 "voice": "Mia pays at N two, which writes pay two at index three. No other branch hears it.",
                 "mark": ["mia"], "set": {N2: d(N2, "pay-2")},
                 "move": [[LM, "req", 0], [L52, "empty", 1000], [L32, "empty", 1100]],
                 "notes": [["top", "pay-2 on 1 of 5: not committed", "danger"]]},
                {"say": "The other four elect `n1` for shift 2. A voter refuses a log less up to date.",
                 "voice": "The other four elect N one for shift two. A voter refuses a log less up to date.",
                 "mark": [N1], "set": {N1: d(N1, "head t2")},
                 "links": {L13: "solid", L14: "solid", L51: "solid"},
                 "move": [[L13, "msg", 0], [L14, "msg", 150], [L13, "back", 1200, "back"], [L14, "back", 1350, "back"]]},
                {"say": "`n1` commits `pay-3` on `n3`, `n4` and `n5`. Then the lines to `n2` come back.",
                 "voice": "N one commits pay three on N three, N four and N five. Then the lines to N two come back.",
                 "mark": [N1], "set": {N3: d(N3, "pay-3"), N4: d(N4, "pay-3"), N5: d(N5, "pay-3")},
                 "links": {L52: "solid", L32: "solid"},
                 "move": [[L13, "msg", 0], [L14, "msg", 150], [L51, "msg", 300]],
                 "notes": [["top", "pay-3 in term 2; the heal at 573 ms", "mint"]]},
                {"say": "`n2` sees shift 2 and drops `pay-2`. What did it tell Mia before?",
                 "voice": "N two sees shift two and drops pay two. What did it tell Mia before?",
                 "mark": [N2], "set": {N2: d(N2, "pay-3")},
                 "move": [[L52, "msg", 0]],
                 "notes": [["top", "n2 drops pay-2: it never committed", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: safe reads, ReadIndex or a lease
            "part": 4,
            "title": "A head clerk checks before it answers",
            "chips": ["ReadIndex: one heartbeat round", "3 of 5 answer, then the read",
                      "A lease read trusts each clock"],
            "show": BASE,
            "set": desks(n2="head t1", n1="head t2", n3="pay-3", n4="pay-3", n5="pay-3"),
            "links": links(solid=(LM, L13, L14, L51), dashed=(L52, L32)),
            "beats": [
                {"say": "Before the heal, Mia asks `n2` for her balance. It still prints leader term 1, commit 2.",
                 "voice": "Before the heal, Mia asks N two for her balance. It still prints leader term one, commit two.",
                 "mark": ["mia"],
                 "move": [[LM, "req", 0], [LM, "back", 1300, "back"]]},
                {"say": "It answers with no `pay-3`, which `n1` committed. That is a stale read.",
                 "voice": "It answers with no pay three, which N one committed. That is a stale read.",
                 "mark": [N2], "set": {N2: d(N2, "head t1", bad=True)},
                 "notes": [["top", "a stale read: no pay-3", "danger"]]},
                {"say": "So a head clerk first phones a majority. In the code, that check is ReadIndex.",
                 "voice": "So a head clerk first phones a majority. In the code, that check is read index.",
                 "mark": [N1], "set": {N2: d(N2, "head t1")}, "move": [[L13, "msg", 0], [L14, "msg", 150]],
                 "notes": [["top", "ReadIndex: a heartbeat round, no disk write", "mint"]]},
                {"say": "`n3` and `n4` answer, so `n1` replies. Cut off, `n2` hears nobody, and its read times out.",
                 "voice": "N three and N four answer, so N one replies. Cut off, N two hears nobody, and its read times out.",
                 "mark": [N1],
                 "move": [[L13, "back", 0, "back"], [L14, "back", 150, "back"], [L52, "empty", 400], [L32, "empty", 500]],
                 "notes": [["top", "3 of 5 follow n1 in term 2", "mint"]]},
                {"say": "A lease read skips the calls, but it trusts each clock. Then the shop changes its branches.",
                 "mark": [N1],
                 "notes": [["top", "a lease read is safe only if clocks agree", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: change members one at a time; back to the first scene
            "part": 5,
            "title": "One branch at a time, after a no-op",
            "chips": ["One server per change, after a `no-op`", "`S1` overwrites a committed change",
                      "Two changes from one list: 3 of 64 pairs"],
            "callout": ["warn", "Rule", "Change one server at a time, and only after an entry of your own term commits."],
            "show": BASE,
            "set": desks(n1="head t1", n4=("new", {"sleep": True})),
            "links": links(solid=(L14,)),
            "beats": [
                {"say": "Now the branches are `S1` to `S5`. `S1` adds `S5`, tells only `S5`, then goes offline.",
                 "voice": "Now the branches are S one to S five. S one adds S five, tells only S five, then goes offline.",
                 "mark": [N1], "set": names("S1", "S3", "S4", "S5", "S2"),
                 "move": [[L14, "msg", 0]]},
                {"say": "`S2` wins term 2 and removes `S1`. The change commits on `S2` and `S3`.",
                 "voice": "S two wins term two and removes S one. The change commits on S two and S three.",
                 "mark": [N5], "set": {N1: d(N1, "head t1", sleep=True), N5: d(N5, "head t2"), N2: d(N2, "no S1")},
                 "links": {L52: "solid", L53: "solid"},
                 "move": [[L52, "msg", 0], [L53, "msg", 150], [L52, "back", 1200, "back"]]},
                {"say": "`S1` returns and wins term 3 with `S4` and `S5`. Its line overwrites the committed change.",
                 "voice": "S one returns and wins term three with S four and S five. Its line overwrites the committed change.",
                 "mark": [N1], "set": {N1: d(N1, "head t3"), N2: d(N2, "no S1", bad=True)},
                 "links": {L13: "solid", L51: "solid"},
                 "move": [[L13, "msg", 0], [L14, "msg", 150], [L51, "msg", 1200]],
                 "notes": [["top", "3 of 64 pairs of majorities never meet", "danger"]]},
                {"say": "The fix: no change before a line of your own term commits.",
                 "mark": [N1],
                 "notes": [["top", "first a no-op of the new term, then a change", "mint"]]},
                {"say": "Back at the coffee shop, each paid line is on 3 of 5 branches. Where do your servers stand?",
                 "voice": "Back at the coffee shop, each paid line is on three of five branches. Where do your servers stand?",
                 "mark": [N5],
                 "set": dict(names("n1", "n2", "n3", "n4", "n5"),
                             **{N1: dict(d(N1, "pay-5"), name="n1"), N2: dict(d(N2, "down", down=True), name="n2"),
                                N3: dict(d(N3, "down", down=True), name="n3"), N4: dict(d(N4, "pay-5"), name="n4"),
                                N5: dict(d(N5, "head t1"), name="n5")}),
                 "links": {L13: "hide", L14: "solid", L51: "solid", L52: "dashed", L53: "dashed"},
                 "notes": [["top", "servers in three places: one lost place OK", "mint"]]},
            ],
        },
    ],
}
