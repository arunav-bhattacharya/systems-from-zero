"""The stage of lesson derive-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your café, the night after a busy day. The notebook holds each sale, and the board by the till shows the
   balance of each card, copied from the notebook.
2. The people: Ben, who runs the nightly job and keeps the board by the till; Nina, the night clerk who checks it; Omar,
   the accountant, who gets one stamp by phone each evening.
3. The stake: the nightly job reports exit code 0 and no errors, and one file of 1,000 is gone: core 59 computed 0.
4. The search: a count at the end, then Nina's new board, rebuilt from the notebook and compared line by line.
5. The first fix: compare only the grand total. It is cheap and caught 4 of 5 bugs, but two flips of 16 cents cancel.
6. The turn: compare each line; for a big board, compare page totals and totals of totals first (21 comparisons, not
   1,024); stamp each page from the page before and phone the last stamp to Omar; check the payout file where it
   leaves for the bank, and stop it when a check fails.
7. The return: the next night, the two boards agree, Omar's stamp matches, and the payout file waits for its checks. In
   your code: what can rebuild your views?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the café notebook (the log) and the board
by the till (a view copied from it), from the lessons on write-ahead logging and on materialized views. The second board
is the audit, the slips of totals are the Merkle tree, the stamps are the hash chain, and the stamp on the phone is the
published head. The adding machine is a core, as in JVM Workbench. Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line at the back. The board
by the till (left) and Nina's new board (right) are a mirror pair, with links from the notebook along u = -8 and v = 8.
Ben (front left) and Nina (front right) are a mirror pair. The adding machine (step 1) and the phone that Ben uses
(steps 4 and 5) stand next to Ben. The stamped pages stand on the line of the phone, so their link runs along V. The count, the slips of totals, the stamped pages and the payout checks each have one
step, so they share one place on the centre line at the front.
"""

B_L, B_N, C_P = "bl", "bn", "cp"     # notebook to the board by the till, notebook to Nina's board, stamps to the phone

SALES = ["sale"] * 8
BEN = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "mid", "hair": "#2b211c"}
NINA = {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "light", "hair": "#6b4a2e", "bun": True}
LIVE = ["acct A", "acct B", "acct C"]
BAD = ["A +16", "B -16", "sum ok"]
FORM = {"title": "payouts", "rows": ["unique p-2", "range: 0", "total: off"], "mark": "bad"}
NUMS = ["1", "412", "900", "1000"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric café after closing. An open notebook stands at the back. A whiteboard by the till stands on the "
           "left, and a second whiteboard on the right, each with a line from the notebook. Ben stands at the front "
           "left and Nina at the front right. In turn, the front holds an adding machine, a paper tally, slips of "
           "totals, stamped pages with a telephone, and a checklist.",
    "legend": [["a line copied from the notebook", "msg"], ["the last stamp, sent by phone", "ping"]],
    "view": {"wide": [-350, -250, 700, 470], "phone": [-170, -245, 340, 515]},
    "slots": {
        "top": {"wide": [0, -228], "phone": [0, 246]},
    },
    "things": {
        "book": {"kind": "LogPage", "at": [-8, 8], "phone": [-12, 12], "name": "Notebook: the log", "tag": "over",
                 "opts": {"lines": SALES}},
        "live": {"kind": "WallBoard", "at": [-8, -3], "phone": [-12, 3], "name": "Till board", "tag": "over",
                 "opts": {"rows": LIVE}},
        "fresh": {"kind": "WallBoard", "at": [3, 8], "phone": [-3, 12], "name": "Nina's board", "tag": "over",
                  "opts": {"rows": []}},
        "ben": {"kind": "Person", "at": [-2, -13], "phone": [-1, -8], "name": "Ben", "opts": BEN},
        "nina": {"kind": "Person", "at": [13, 2], "phone": [8, 1], "name": "Nina", "opts": NINA},
        "core": {"kind": "Adder", "at": [5, -11], "phone": [6, -12], "name": "Core 59"},
        "phone": {"kind": "Telephone", "at": [6, -13], "phone": [8, -14], "name": "Omar's phone"},
        "count": {"kind": "Tally", "at": [6, -6], "phone": [6, -6], "name": "Files out", "opts": {"total": "1,000", "marks": 10}},
        "tree": {"kind": "TotalTree", "at": [6, -6], "phone": [6, -6], "name": "Slips of totals"},
        "chain": {"kind": "PageChain", "at": [6, -4], "phone": [8, -6], "name": "Stamped pages", "opts": {"nums": NUMS}},
        "form": {"kind": "NoteCard", "at": [6, -6], "phone": [6, -6], "name": "Payout checks", "opts": FORM},
    },
    "links": {
        B_L: ["book", "live", {"heads": "end"}],
        B_N: ["book", "fresh", {"heads": "end"}],
        C_P: ["chain", "phone", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a core computes one number wrong, and the job reports success
            "part": 0,
            "title": "The job says done, and one file is gone",
            "chips": ["`pow(1.1, 53)` on core 59", "Exit code 0, and 999 files out", "A wrong answer raises no error"],
            "callout": ["warn", "Rule", "Count the output at the end. Exit code 0 says only that the code ran."],
            "show": ["book", "live", "fresh", "ben", "nina", "core", "count"],
            "links": {B_N: "hide", C_P: "hide"},
            "beats": [
                {"say": "After a busy day, Ben runs the nightly job. It unpacks 1,000 files on 64 cores.",
                 "voice": "After a busy day, Ben runs the nightly job. It unpacks one thousand files on sixty-four cores.",
                 "mark": ["ben"],
                 "notes": [["top", "1,000 files in, on 64 cores", "plain"]]},
                {"say": "Core 59 returns 0 for `pow(1.1, 53)`. So one file looks empty, and the job skips it.",
                 "voice": "Core fifty-nine returns zero for one point one to the power fifty-three. So one file looks empty, and the job skips it.",
                 "mark": ["core"],
                 "notes": [["top", "core 59: pow(1.1, 53) = 0", "danger"]]},
                {"say": "The job prints exit code 0, with no errors. Only the count at the end shows 999 files out.",
                 "voice": "The job prints exit code zero, with no errors. Only the count at the end shows nine hundred ninety-nine files out.",
                 "mark": ["count"], "set": {"count": {"total": "999", "marks": 9}},
                 "notes": [["top", "exit code 0, no errors logged", "danger"]]},
                {"say": "Checksums guard bytes on their way. None of them sees a sum that came out wrong.",
                 "mark": ["core"], "set": {"count": {"total": "999", "marks": 9}}},
                {"say": "In the code, this is silent data corruption. So who checks the answers?",
                 "mark": ["nina"], "set": {"count": {"total": "999", "marks": 9}},
                 "notes": [["top", "silent data corruption", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: rebuild the view from the log, and compare it key by key
            "part": 1,
            "title": "A rebuilt board shows each wrong line",
            "chips": ["Replay from offset 0, compare each key", "5 bugs: from 1 to 497 accounts off",
                      "A total misses two flips that cancel"],
            "show": ["book", "live", "fresh", "ben", "nina"],
            "links": {C_P: "hide"},
            "beats": [
                {"say": "That night, Nina rebuilds a new board from the notebook, from the first line.",
                 "mark": ["nina"], "set": {"fresh": {"rows": LIVE}},
                 "move": [[B_N, "msg", 0], [B_N, "msg", 500], [B_N, "msg", 1000]],
                 "notes": [["top", "replay the log from offset 0", "plain"]]},
                {"say": "In the code, the notebook is the log, and each board is a view built from it.",
                 "mark": ["book"], "set": {"fresh": {"rows": LIVE}},
                 "notes": [["top", "the log: the system of record", "sand"]]},
                {"say": "Nina compares her board with the board by the till, key by key.",
                 "mark": ["live", "fresh"], "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}},
                 "notes": [["top", "dropping each 1,000th record: 5 off", "danger"]]},
                {"say": "A flipped bit leaves one account off by 1,048,576 cents. That is a sign of hardware.",
                 "voice": "A flipped bit leaves one account off by one million forty-eight thousand five hundred seventy-six cents. That is a sign of hardware.",
                 "mark": ["live"], "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}},
                 "notes": [["top", "bit 20 flipped: +1,048,576 cents", "danger"]]},
                {"say": "The grand total is cheaper, and it caught 4 of 5 bugs. Two flips of 16 cents cancel, so it missed them.",
                 "voice": "The grand total is cheaper, and it caught four of five bugs. Two flips of sixteen cents cancel, so it missed them.",
                 "mark": ["live"], "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}},
                 "notes": [["top", "+16 and -16: the total stays the same", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: page totals and totals of totals, a Merkle tree
            "part": 2,
            "title": "Totals of totals find the bad page",
            "chips": ["A Merkle tree over 1,024 key ranges", "21 comparisons, not 1,024",
                      "100 bad accounts: 369 in 256 ranges"],
            "show": ["book", "live", "fresh", "ben", "nina", "tree"],
            "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}},
            "links": {C_P: "hide"},
            "beats": [
                {"say": "The till board is in the app, and Nina's is in the warehouse. A line-by-line compare is slow.",
                 "mark": ["live", "fresh"],
                 "notes": [["top", "each row crosses the network", "plain"]]},
                {"say": "So each page of the board gets a total, and each pair of pages a total of totals.",
                 "mark": ["tree"], "set": {"tree": {"path": -1}},
                 "notes": [["top", "a Merkle tree: hashes of hashes", "sand"]]},
                {"say": "Nina compares the top totals first. They differ, so she opens only the half that differs.",
                 "mark": ["tree"], "set": {"tree": {"path": 2, "walk": True}},
                 "notes": [["top", "go down only where the hashes differ", "mint"]]},
                {"say": "For 1,024 ranges, one bad key costs 21 comparisons, not 1,024.",
                 "voice": "For one thousand twenty-four ranges, one bad key costs twenty-one comparisons, not one thousand twenty-four.",
                 "mark": ["tree"], "set": {"tree": {"path": 2, "walk": True}},
                 "notes": [["top", "1 + 2 × 10 = 21 comparisons", "mint"]]},
                {"say": "With 100 bad accounts in 256 ranges, it took 369. But who checks the notebook?",
                 "voice": "With one hundred bad accounts in two hundred fifty-six ranges, it took three hundred sixty-nine. But who checks the notebook?",
                 "mark": ["book"], "set": {"tree": {"path": 2, "walk": True}},
                 "notes": [["top", "100 bad: 369 comparisons, not 256", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a stamp on each page, and the last stamp on Omar's phone
            "part": 3,
            "title": "Only the phoned stamp catches a rewrite",
            "chips": ["`hash = SHA-256(prev + payload)`", "Rewrite from 412: head check says 1000",
                      "A chain cannot show the right entries"],
            "show": ["book", "live", "fresh", "ben", "nina", "chain", "phone"],
            "set": {"fresh": {"rows": LIVE}, "live": {"rows": LIVE}},
            "links": {B_L: "hide", B_N: "hide"},
            "beats": [
                {"say": "But a person with access can edit an old sale in the notebook.",
                 "mark": ["book"]},
                {"say": "So each page gets a stamp made from the page before. Edit page 412, and its stamp breaks.",
                 "voice": "So each page gets a stamp made from the page before. Edit page four hundred twelve, and its stamp breaks.",
                 "mark": ["chain"], "set": {"chain": {"nums": NUMS, "bad": 1}},
                 "notes": [["top", "a hash chain: each check returns 412", "sand"]]},
                {"say": "An insider can make each later stamp again. Then the chain agrees with itself.",
                 "mark": ["chain"], "set": {"chain": {"nums": NUMS, "bad": None, "redone": 1}},
                 "notes": [["top", "verify() returns null", "danger"]]},
                {"say": "Each evening, Ben phones the last stamp to Omar, the accountant. Against that head, the rewrite shows at entry 1000.",
                 "voice": "Each evening, Ben phones the last stamp to Omar, the accountant. Against that head, the rewrite shows at entry one thousand.",
                 "mark": ["phone"], "set": {"chain": {"nums": NUMS, "redone": 1, "head": True}, "phone": {"state": "ring"}},
                 "move": [[C_P, "ping", 0]],
                 "notes": [["top", "verify(published) returns 1000", "mint"]]},
                {"say": "In the code, that stamp is the published head. But who checks what comes in?",
                 "mark": ["chain"], "set": {"chain": {"nums": NUMS, "head": True}},
                 "notes": [["top", "the head: where the owner cannot change it", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: check data where it crosses teams; back to the first scene
            "part": 4,
            "title": "Nina stops the payout file at the door",
            "chips": ["`unique`, range and total checks in SQL", "`p-2` two times: 228040 against 174040",
                      "A check that only warns drops data"],
            "callout": ["insight", "Rule", "When a check fails, stop the line."],
            "show": ["book", "live", "fresh", "ben", "nina", "form", "phone"],
            "set": {"fresh": {"rows": LIVE}, "live": {"rows": LIVE}},
            "links": {B_N: "hide", C_P: "hide"},
            "beats": [
                {"say": "A partner team sends euros in place of cents. Both are whole numbers, so nothing fails.",
                 "mark": ["book"], "move": [[B_L, "msg", 0]],
                 "notes": [["top", "euros in place of cents: no error", "danger"]]},
                {"say": "So Nina checks data between teams. A check returns the rows that break a rule.",
                 "mark": ["nina"],
                 "notes": [["top", "0 rows is a pass", "plain"]]},
                {"say": "The payout file for the bank holds `p-2` two times, and the unique check returns it.",
                 "voice": "The payout file for the bank holds P two two times, and the unique check returns it.",
                 "mark": ["form"],
                 "notes": [["top", "p-2 | 2", "danger"]]},
                {"say": "The file total is 228040, and the ledger says 174040. Nina stops the file.",
                 "voice": "The file total is two hundred twenty-eight thousand forty, and the ledger says one hundred seventy-four thousand forty. Nina stops the file.",
                 "mark": ["form"],
                 "notes": [["top", "228040 against 174040: stop the file", "mint"]]},
                {"say": "The next night, both boards agree and Omar's stamp matches. What can rebuild the views in your code?",
                 "mark": ["live", "fresh"], "set": {"phone": {"state": "ring"}},
                 "notes": [["top", "what can rebuild your views?", "mint"]]},
            ],
        },
    ],
}
