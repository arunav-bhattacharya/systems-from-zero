"""The stage of lesson txn-08: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the office of the lesson on two-phase commit (txn-07), now on a busy day. Many payments leave the family
   account `A-1001` (100.00) for the bike shop `A-2002` and the grocer `A-3003`.
2. The people: Omar and Kim, two of the many clerks like Omar (the coordinators), and Nina and Ben at the wallets and
   payouts desks (the storage nodes), as in txn-07.
3. The stake: two payments want `A-1001` at the same moment. One must lose, nobody may stand in a queue, and a clerk
   who faints must not leave the rows held, as Omar did in txn-07.
4. The search: one busy row, from near: what does Nina do when a second payment wants a row that she holds?
5. The first fix: the notebook of txn-07 stays with one clerk, so when he faints, the rows wait for him.
6. The turn: the desk says no at once, and the notebook goes into a shared cabinet, so any clerk can finish. Other
   offices use other rules: photocopies and the first writer wins (MongoDB), a vote of the desks (a Cassandra
   lightweight transaction), one sealed sheet (Accord).
7. The return: the office at closing time, the total of the three accounts is still 15000. Often the smallest tool
   wins: one item, one conditional write, or a saga. In your code: which is the smallest tool that keeps your rule?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the office of txn-07 again, with its
people and its look, and the notebook is the decision log, "the database's notebook on disk". Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar (at the back) and Kim (at the front) are on the
centre line, and the two desks are a mirror pair, so each clerk has a link to each desk along an axis. The shared
cabinet and the photocopier are a mirror pair at the back. The tally of `A-1001` stands behind Nina, and the tally
of the bike shop `A-2002` behind Ben (the grocer has no tally in the drawing).
"""

O_N, O_B, K_N, K_B = "on", "ob", "kn", "kb"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Omar stands at the back and Kim at the front, on the centre line. Two desks "
           "face them as a mirror pair: Nina keeps the wallets on the left, and Ben keeps the payouts on the right. "
           "A shared filing cabinet stands at the back left and a photocopier at the back right. Paper tallies with "
           "the balances stand behind the desks.",
    "legend": [["a call: prepare or commit", "msg"], ["a yes", "back"], ["a no at once", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -160], "phone": [0, -196]},
        "left": {"wide": [-218, 152], "phone": [0, 104]},
        "right": {"wide": [218, 152], "phone": [0, 128]},
    },
    "things": {
        "cab": {"kind": "Cabinet", "at": [-13, 2], "phone": [-12, 8], "name": "Shared cabinet", "tag": "over"},
        "copier": {"kind": "CopyMachine", "at": [-2, 13], "phone": None, "name": "Photocopier", "tag": "over",
                   "opts": {"sheets": 0}},
        "omar": {"kind": "Person", "at": [-4, 4], "phone": [-7, 7], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "kim": {"kind": "Person", "at": [6, -6], "phone": [0, 0], "name": "Kim",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#a0703c", "bun": True}},
        "nina": {"kind": "ServiceDesk", "at": [-4, -6], "phone": [-7, 0], "name": "Nina, wallets",
                 "opts": {"sign": "wallets", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [6, 4], "phone": [0, 7], "name": "Ben, payouts",
                "opts": {"sign": "payouts", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "tw": {"kind": "Tally", "at": [-6, -10], "phone": None, "name": "A-1001", "opts": {"total": "10000", "marks": 5}},
        "tb": {"kind": "Tally", "at": [10, 6], "phone": None, "name": "A-2002", "opts": {"total": "5000", "marks": 3}},
    },
    "links": {
        O_N: ["omar", "nina", {"heads": "both"}],
        O_B: ["omar", "ben", {"heads": "both"}],
        K_N: ["kim", "nina", {"heads": "both"}],
        K_B: ["kim", "ben", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: DynamoDB: a busy item says no at once
            "part": 0,
            "title": "Nina holds A-1001 for T1, so she says no to T2 at once",
            "chips": ["Two `TransactWriteItems` on one account", "T2 gets `TransactionConflict`, and nothing is written",
                      "The SDK does not retry: your code does"],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "beats": [
                {"say": "Omar's office has a busy day, with many clerks like Omar. Kim is one of them.",
                 "mark": ["omar", "kim"],
                 "notes": [["top", "many coordinators, as clerks", "sand"]]},
                {"say": "Omar runs T1, 30.00 from `A-1001` to the bike shop. Kim runs T2, 50.00 to the grocer.",
                 "voice": "Omar runs T one, thirty from the family account to the bike shop. Kim runs T two, fifty to the grocer.",
                 "mark": ["tw"],
                 "notes": [["top", "A-1001 holds 100.00", "sand"]]},
                {"say": "In DynamoDB, Nina accepts the prepare of T1. When T2 asks for the same row, she says no.",
                 "voice": "In Dynamo DB, Nina accepts the prepare of T one. When T two asks for the same row, she says no.",
                 "mark": ["nina"],
                 "move": [[O_N, "msg", 0], [O_N, "back", 900, "back"], [K_B, "msg", 1500], [K_N, "msg", 2300],
                          [K_N, "kill", 3300, "back"]],
                 "notes": [["left", "REJECTED: T1 is in flight", "danger"]]},
                {"say": "Kim cancels his prepare at Ben, and his code gets `TransactionConflict`.",
                 "voice": "Kim cancels his prepare at Ben, and his code gets a transaction conflict.",
                 "mark": ["kim"], "move": [[K_B, "msg", 0]],
                 "notes": [["right", "T2: cancelled, nothing written", "danger"]]},
                {"say": "Kim waits 10 ms and sends T2 again. But what if a clerk faints?",
                 "voice": "Kim waits ten milliseconds and sends T two again. But what if a clerk faints?",
                 "mark": ["kim"], "set": {"tw": {"total": "2000"}, "tb": {"total": "8000"}},
                 "move": [[K_N, "msg", 0], [K_B, "msg", 300]],
                 "notes": [["right", "your code retries after a short wait", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: DynamoDB: the decision in a shared ledger, so any coordinator finishes
            "part": 1,
            "title": "The decision sits in a shared cabinet, so any clerk can finish",
            "chips": ["A ledger table and recovery managers", "T3 is decided, then its coordinator dies",
                      "100 items and 4 MB at most"],
            "callout": ["insight", "Rule", "Keep the decision where any coordinator can read it."],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "set": {"tw": {"total": "2000"}, "tb": {"total": "8000"}},
            "beats": [
                {"say": "Omar runs T3, 20.00 from the bike shop to `A-1001`. Both desks accept, and he writes COMMITTING in the cabinet.",
                 "voice": "Omar runs T three, twenty from the bike shop to the family account. Both desks accept, and he writes committing in the cabinet.",
                 "mark": ["cab"], "set": {"cab": {"open": 2}},
                 "move": [[O_N, "msg", 0], [O_B, "msg", 300], [O_N, "back", 1100, "back"], [O_B, "back", 1400, "back"]],
                 "notes": [["top", "the ledger: T3 COMMITTING", "plain"]]},
                {"say": "Then Omar faints, and both rows stay held. Kim's T4 wants `A-1001`, and Nina says no.",
                 "voice": "Then Omar faints, and both rows stay held. Kim's T four wants the family account, and Nina says no.",
                 "mark": ["nina"], "dim": ["omar"],
                 "move": [[K_N, "msg", 0], [K_N, "kill", 1000, "back"]],
                 "notes": [["left", "T4: REJECTED, T3 is in flight", "danger"]]},
                {"say": "Here, the notebook is a DynamoDB table that any clerk can read.",
                 "voice": "Here, the notebook is a Dynamo DB table that any clerk can read.",
                 "mark": ["cab"], "dim": ["omar"]},
                {"say": "A recovery manager finds T3 in the ledger, and Kim commits it. Then T4 commits on retry.",
                 "voice": "A recovery manager finds T three in the ledger, and Kim commits it. Then T four commits on retry.",
                 "mark": ["kim"], "dim": ["omar"],
                 "set": {"tw": {"total": "3000"}, "tb": {"total": "6000"}},
                 "move": [[K_N, "msg", 0], [K_B, "msg", 300], [K_N, "msg", 1600]],
                 "notes": [["right", "total still 15000", "mint"]]},
                {"say": "No row waits for one clerk. But what if your code must read before it decides?",
                 "mark": ["nina", "ben"],
                 "notes": [["top", "100 items and 4 MB in one transaction", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: MongoDB: photocopies, and the first writer wins
            "part": 2,
            "title": "Each clerk reads a photocopy, and the first writer wins",
            "chips": ["A MongoDB transaction on a replica set", "tx2 gets `WriteConflict` at once",
                      "Run the whole transaction again"],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "set": {"tw": {"total": "10000"}, "tb": {"total": "5000"}},
            "beats": [
                {"say": "MongoDB lets your code read first, from a photocopy made when the payment starts.",
                 "voice": "Mongo DB lets your code read first, from a photocopy made when the payment starts.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 2}},
                                  "notes": [["top", "a snapshot: the data at the start", "sand"]]},
                {"say": "Omar and Kim both read `A-1001` as 10000. Omar debits 3000, then Kim tries 8000.",
                 "voice": "Omar and Kim both read the family account as ten thousand. Omar debits three thousand, then Kim tries eight thousand.",
                 "mark": ["omar", "kim"], "set": {"copier": {"sheets": 2}},
                 "move": [[O_N, "msg", 0], [K_N, "msg", 900]]},
                {"say": "Kim fails at once with `WriteConflict`. In the code, its label says: run the whole transaction again.",
                 "voice": "Kim fails at once with a write conflict. In the code, its label says: run the whole transaction again.",
                 "mark": ["kim"], "set": {"copier": {"sheets": 2}}, "move": [[K_N, "kill", 0, "back"]],
                 "notes": [["left", "WriteConflict: the first writer wins", "danger"]]},
                {"say": "Kim takes a new photocopy and reads 7000. His guarded debit of 8000 changes nothing.",
                 "voice": "Kim takes a new photocopy and reads seven thousand. His guarded debit of eight thousand changes nothing.",
                 "mark": ["tw"], "set": {"tw": {"total": "7000"}, "copier": {"sheets": 1}},
                 "notes": [["right", "the retry reads 7000, debits 0", "mint"]]},
                {"say": "After 60 seconds, a transaction is gone at commit. Who keeps order when no desk is the boss?",
                 "voice": "After sixty seconds, a transaction is gone at commit. Who keeps order when no desk is the boss?",
                 "mark": ["nina", "ben"], "set": {"copier": {"sheets": 1}},
                 "notes": [["top", "past 60 s: NoSuchTransaction", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: Cassandra: a lightweight transaction is Paxos on one partition
            "part": 3,
            "title": "With no boss desk, a clerk first wins a vote of the desks",
            "chips": ["`INSERT ... IF NOT EXISTS`", "Four Paxos rounds: 5.6 to 6.5 ms",
                      "Clashes can last until 1000 ms"],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "set": {"tw": {"total": "10000"}, "tb": {"total": "5000"}},
            "beats": [
                {"say": "In Cassandra, no desk is the boss, so two clerks can both write a claim. One is lost, with no error.",
                 "mark": ["nina", "ben"],
                 "notes": [["top", "last write wins: one claim lost", "danger"]]},
                {"say": "So Kim claims the key with `IF NOT EXISTS`. First, the desks promise his ballot.",
                 "voice": "So Kim claims the key with if not exists. First, the desks promise his ballot.",
                 "mark": ["kim"],
                 "move": [[K_N, "msg", 0], [K_B, "msg", 0], [K_N, "back", 1000, "back"], [K_B, "back", 1000, "back"]],
                 "notes": [["left", "1: promise the ballot", "plain"]]},
                {"say": "Then he reads the row, the desks accept, and he commits. In the code, that is Paxos.",
                 "mark": ["kim"],
                 "move": [[K_N, "msg", 0], [K_B, "msg", 0], [K_N, "msg", 1000], [K_B, "msg", 1000],
                          [K_N, "msg", 2000], [K_B, "msg", 2000]],
                 "notes": [["left", "2 read, 3 accept, 4 commit", "plain"]]},
                {"say": "Omar sends the same key again, and gets `[applied] = False` with the row that won.",
                 "voice": "Omar sends the same key again, and gets applied false with the row that won.",
                 "mark": ["omar"], "move": [[O_N, "msg", 0], [O_N, "back", 1000, "back"]],
                 "notes": [["right", "[applied] False: the claim exists", "mint"]]},
                {"say": "A plain insert took 0.71 to 0.87 ms, and the claim took 5.6 to 6.5 ms. Can one vote cover two accounts?",
                 "voice": "A plain insert took under one millisecond, and the claim took about six. Can one vote cover two accounts?",
                 "mark": ["tw", "tb"],
                 "notes": [["top", "LWT: 5.6 to 6.5 ms", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: Cassandra 6.0 alpha: Accord, one transaction across partitions
            "part": 4,
            "title": "One sealed sheet moves 30.00 across partitions, or nothing",
            "chips": ["`BEGIN TRANSACTION` ... `COMMIT TRANSACTION`", "Four rows on four partitions, or none",
                      "6.0 is an alpha, a test release"],
            "callout": ["warn", "Rule", "Treat Accord as the direction of Cassandra, not as a base for payments now."],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "set": {"tw": {"total": "10000"}, "tb": {"total": "5000"}},
            "beats": [
                {"say": "Cassandra 6.0 adds Accord. Omar hands the desks one sealed sheet: read, check, and write.",
                 "voice": "Cassandra six adds Accord. Omar hands the desks one sealed sheet: read, check, and write.",
                 "mark": ["omar"], "move": [[O_N, "msg", 0], [O_B, "msg", 0]],
                 "notes": [["top", "LET, IF, then the writes", "plain"]]},
                {"say": "The first sheet moves 30.00 to the bike shop. It reads 10000 and writes four rows.",
                 "voice": "The first sheet moves thirty to the bike shop. It reads ten thousand and writes four rows.",
                 "mark": ["tw", "tb"], "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}},
                 "notes": [["left", "4 rows on 4 partitions", "mint"]]},
                {"say": "The second sheet asks for 90.00, reads 7000, and writes nothing. The database decides, not your code.",
                 "voice": "The second sheet asks for ninety, reads seven thousand, and writes nothing. The database decides, not your code.",
                 "mark": ["nina"], "move": [[O_N, "msg", 0]],
                 "notes": [["right", "90.00 against 7000: no write", "plain"]]},
                {"say": "But 6.0 is an alpha, a test release, and the syntax can change.",
                 "voice": "But version six is an alpha, a test release, and the syntax can change.",
                 "mark": ["omar"],
                 "notes": [["top", "cassandra:6.0-alpha2: a test release", "danger"]]},
                {"say": "MongoDB needs a retry loop around your code, and DynamoDB sits between. But does a payment need a transaction at all?",
                 "voice": "Mongo DB needs a retry loop around your code, and Dynamo DB sits between. But does a payment need a transaction at all?",
                 "mark": ["kim"]},
            ],
        },
        {   # chapter 6, part 6: a better layout of the data; back to the office
            "part": 5,
            "title": "Keep the change in one item, or split the payment into steps",
            "chips": ["One document, one conditional write, or a saga", "A second run of a step changed 0 documents",
                      "Between steps, a reader sees the debit only"],
            "show": ["cab", "copier", "omar", "kim", "nina", "ben", "tw", "tb"],
            "set": {"tw": {"total": "10000"}, "tb": {"total": "5000"}},
            "beats": [
                {"say": "Each tool has a price. First, put what changes together into one item.",
                 "mark": ["tw"],
                 "notes": [["top", "one item, one guarded write", "mint"]]},
                {"say": "An idempotency claim is one conditional write: `IF NOT EXISTS`, or a unique `_id` in MongoDB.",
                 "voice": "An idempotency claim is one conditional write: if not exists, or a unique id in Mongo DB.",
                 "mark": ["nina"]},
                {"say": "For two accounts, use a saga. Debit `A-1001` with the pending payment, credit the bike shop, then mark it done.",
                 "voice": "For two accounts, use a saga. Debit the family account with the pending payment, credit the bike shop, then mark it done.",
                 "mark": ["omar"], "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}},
                 "move": [[O_N, "msg", 0], [O_B, "msg", 1200], [O_N, "msg", 2400]],
                 "notes": [["top", "a saga: three one-document steps", "plain"]]},
                {"say": "A second run of each step changed 0 documents. Between steps, readers see the debit first.",
                 "voice": "A second run of each step changed zero documents. Between steps, readers see the debit first.",
                 "mark": ["tw", "tb"],
                 "notes": [["left", "each step is idempotent", "mint"], ["right", "debit seen before the credit", "danger"]]},
                {"say": "At closing time, the office total is still 15000. In your code, which small tool keeps your rule?",
                 "voice": "At closing time, the office total is still fifteen thousand. In your code, which small tool keeps your rule?",
                 "mark": ["omar", "kim"],
                 "notes": [["top", "your code: the smallest tool for the rule", "mint"]]},
            ],
        },
    ],
}
