"""The stage of lesson msg-10: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your coffee shop. Mia copies each payment from the cafe notebook into the ledger
   notebook, and moves a bookmark in the cafe notebook after each batch.
2. The people: Mia (copy 1 of the ledger program), Ben (copy 2), and Nina, who reads the ledger notebook and trusts
   only ink (a read_committed reader).
3. The stake: the doorbell stops Mia after four lines, before the bookmark moves. Ben goes on from the bookmark, and
   the ledger notebook holds 10 entries for 6 payments.
4. The search: one batch, from near: two writes, the lines and the bookmark, and nothing ties them.
5. The first fix: let the notebook drop a repeat. It fails: Ben is a new writer, a new producer id, so the broker
   drops nothing.
6. The turn: the lines and the bookmark move in pencil, and one line in the office diary turns them into ink. Nina
   stops at the first pencil line. A newer badge number stops a frozen copy. The limit: the diary decides only what
   is in Kafka.
7. The return: the next morning, the balances are right, but the call to the bank is not pencil. In your code: which
   writes leave Kafka?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the cafe notebook is the course
picture for a log, the bookmark is the course picture for a consumer offset, and the office diary with one line that
decides is the picture of the lesson on two-phase commit. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The cafe notebook and the ledger notebook are on the
centre line. Mia (left) and Ben (right) are a mirror pair, each with a link from the cafe notebook and to the ledger
notebook. The bookmark (behind Mia) and the office diary (behind Ben) are a mirror pair, and so are the doorbell (by
Mia) and the telephone (by Ben). Nina and the reader on the default setting are a mirror pair in front.
"""

CM, CB, MP, BP, BD, BT, PN, PR = "cm", "cb", "mp", "bp", "bd", "bt", "pn", "pr"

P = lambda t, k="ink", **kw: dict(t=t, k=k, **kw)


def lines(*xs):
    return {"lines": list(xs)}


MIA4 = [P("pay-0"), P("pay-1"), P("pay-2"), P("pay-3")]
TWICE = MIA4 + [P("pay-0", "red"), P("pay-1", "red"), P("pay-2", "red"), P("pay-3", "red"), P("pay-4"), P("pay-5")]
VOID4 = [P("pay-0", "void"), P("pay-1", "void"), P("pay-2", "void"), P("pay-3", "void")]
SIX = [P("pay-0"), P("pay-1"), P("pay-2"), P("pay-3"), P("pay-4"), P("pay-5")]
TXN = [P("a"), P("b"), P("C", "mark"), P("c", "void"), P("A", "mark"), P("d"), P("e", "pencil"), P("f")]
TXN5 = [P("a"), P("b"), P("C", "mark"), P("c", "void"), P("A", "mark"), P("d"), P("e"), P("f")]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. The cafe notebook lies at the back in the middle, and the ledger notebook stands "
           "open in front of it, with numbered lines. Mia sits at a desk on the left and Ben at a desk on the right. A "
           "red bookmark stands behind Mia and the office diary behind Ben. A doorbell is by Mia and a telephone by "
           "Ben. In front, Nina and a second reader look at the ledger notebook.",
    "legend": [["a payment read", "req"], ["an entry written", "write"], ["a line in the diary", "msg"],
               ["a read of the ledger", "back"], ["a write that is refused", "kill"]],
    "view": {"wide": [-350, -232, 700, 470], "phone": [-170, -226, 340, 486]},
    "slots": {
        "top": {"wide": [0, -214], "phone": [0, -208]},
        "left": {"wide": [-196, 196], "phone": [0, 210]},
        "right": {"wide": [196, 196], "phone": [0, 238]},
    },
    "things": {
        "cafe": {"kind": "Ledger", "at": [-9, 9], "phone": None, "name": "Cafe notebook", "tag": "over",
                 "opts": {"rows": 6, "fresh": False}},
        "bm": {"kind": "Bookmark", "at": [-15, -3], "phone": [-12, 5], "name": "Bookmark", "tag": "over",
               "opts": {"text": "0"}},
        "diary": {"kind": "Ledger", "at": [3, 15], "phone": [-9, 7], "name": "Office diary", "tag": "over",
                  "opts": {"rows": 3, "fresh": False, "mat": "blue"}},
        "mia": {"kind": "ServiceDesk", "at": [-9, -3], "phone": [-6, -1], "name": "Mia, copy 1",
                "opts": {"sign": "ledger", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "ben": {"kind": "ServiceDesk", "at": [3, 9], "phone": [1, 6], "name": "Ben, copy 2",
                "opts": {"sign": "ledger", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "bell": {"kind": "Bell", "at": [-9, -9], "phone": None, "name": "Doorbell"},
        "phone": {"kind": "Telephone", "at": [9, 9], "phone": [-7, 12], "name": "Bank call"},
        "page": {"kind": "LogPage", "at": [3, -3], "phone": [1, -1], "name": "Ledger notebook",
                 "opts": {"lines": []}},
        "nina": {"kind": "Person", "at": [11, -3], "phone": [8, -1], "name": "Nina: ink only",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c", "bun": True}},
        "dflt": {"kind": "Person", "at": [3, -11], "phone": None, "name": "Default reader",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#a0703c"}},
    },
    "links": {
        CM: ["cafe", "mia", {"heads": "end"}],
        CB: ["cafe", "ben", {"heads": "end"}],
        MP: ["mia", "page", {"heads": "end"}],
        BP: ["ben", "page", {"heads": "end"}],
        BD: ["ben", "diary", {"heads": "end"}],
        BT: ["ben", "phone", {"heads": "both"}],
        PN: ["page", "nina", {"heads": "end"}],
        PR: ["page", "dflt", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: two writes, one crash, four repeats
            "part": 0,
            "title": "A doorbell between two writes: 4 repeats",
            "chips": ["Entries, then the offset: two writes", "10 entries for 6 payments",
                      "A new producer id, so nothing drops the repeats"],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "links": {BD: "hide", BT: "hide", PN: "hide", PR: "hide"},
            "beats": [
                {"say": "In your coffee shop, Mia copies each payment from the cafe notebook into the ledger notebook.",
                 "mark": ["mia"], "set": {"page": lines(*MIA4[:2])},
                 "move": [[CM, "req", 0], [MP, "write", 800]],
                 "notes": [["top", "cafe notebook: payments; ledger: entries", "sand"]]},
                {"say": "After each batch, Mia moves the bookmark. In the code, the entries and the offset are two writes.",
                 "mark": ["bm"], "set": {"page": lines(*MIA4[:2])},
                 "notes": [["left", "two writes, and nothing ties them", "plain"]]},
                {"say": "The doorbell rings after pay-0 to pay-3, before the bookmark moves. Mia leaves.",
                 "voice": "The doorbell rings after payments zero to three, before the bookmark moves. Mia leaves.",
                 "mark": ["mia"], "set": {"page": lines(*MIA4), "bell": {"ringing": True}}},
                {"say": "Ben goes on from the bookmark at 0 and copies all six. The notebook now holds 10 entries for 6 payments.",
                 "voice": "Ben goes on from the bookmark at zero and copies all six. The notebook now holds ten entries for six payments.",
                 "mark": ["page"], "set": {"page": lines(*TWICE), "bm": {"text": "6"}}, "dim": ["mia"],
                 "move": [[CB, "req", 0], [BP, "write", 700], [BP, "write", 1200]],
                 "notes": [["left", "pay-0 to pay-3: two entries each", "danger"]]},
                {"say": "The broker drops repeats of one producer, and Ben is a new producer. How do two writes become one?",
                 "mark": ["ben"], "set": {"page": lines(*TWICE), "bm": {"text": "6"}}, "dim": ["mia"]},
            ],
        },
        {   # chapter 2, part 2: one transaction for the entries and the offset
            "part": 1,
            "title": "Pencil until one line says batch done",
            "chips": ["`transactional.id`, `sendOffsetsToTransaction`", "`read_committed` 6, `read_uncommitted` 10",
                      "After an abort, seek back to the batch"],
            "callout": ["insight", "Rule", "The entries and the bookmark move together, or not at all."],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "set": {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}, "bm": {"text": "0"}},
            "links": {BT: "hide"},
            "beats": [
                {"say": "Now the entries and the bookmark move in pencil. In the code, that is one transaction.",
                 "mark": ["page"], "set": {"page": lines(*[P(x["t"], "pencil") for x in MIA4])},
                 "links": {BD: "hide", PN: "hide", PR: "hide"}, "move": [[MP, "write", 0]],
                 "notes": [["top", "pencil: inside an open transaction", "sand"]]},
                {"say": "The desk name `ledger-0` stays the same after a restart. Ben starts under that name, and the pencil of Mia is aborted.",
                 "voice": "The desk name, ledger zero, stays the same after a restart. Ben starts under that name, and the pencil of Mia is aborted.",
                 "mark": ["ben"], "dim": ["mia"], "set": {"page": lines(*VOID4)},
                 "links": {PN: "hide", PR: "hide"}, "move": [[BD, "msg", 0]],
                 "notes": [["right", "initTransactions() aborts the old batch", "plain"]]},
                {"say": "Nothing is rubbed out: the notebook still holds 10 entries. The aborted lines only get a mark.",
                 "voice": "Nothing is rubbed out: the notebook still holds ten entries. The aborted lines only get a mark.",
                 "mark": ["page"], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
                 "links": {PN: "hide", PR: "hide"}, "move": [[CB, "req", 0], [BP, "write", 700]]},
                {"say": "Nina trusts only ink and reads 6 entries. A reader on the default setting reads all 10.",
                 "voice": "Nina trusts only ink and reads six entries. A reader on the default setting reads all ten.",
                 "mark": ["nina"], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
                 "move": [[PN, "back", 0], [PR, "back", 300]],
                 "notes": [["left", "read_committed: 6 entries", "mint"], ["right", "read_uncommitted: 10 entries", "danger"]]},
                {"say": "So who turns the pencil into ink? One line in the office diary.",
                 "mark": ["diary"], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
                 "links": {PN: "hide", PR: "hide"}},
            ],
        },
        {   # chapter 3, part 3: two-phase commit inside Kafka
            "part": 2,
            "title": "One diary line decides, as in 2PC",
            "chips": ["`PREPARE_COMMIT` in `__transaction_state`", "Commit markers, then `COMPLETE_COMMIT`",
                      "The lab log has 1 copy; the default is 3"],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "set": {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}, "bm": {"text": "6"},
                    "page": lines(*[P(x["t"], "pencil") for x in SIX])},
            "links": {BT: "hide", PN: "hide", PR: "hide"},
            "beats": [
                {"say": "This is the office diary of the lesson on two-phase commit. Ben writes `PREPARE_COMMIT` in it first.",
                 "voice": "This is the office diary of the lesson on two-phase commit. Ben writes prepare commit in it first.",
                 "mark": ["diary"], "dim": ["mia"], "set": {"diary": {"rows": 4, "fresh": True}},
                 "move": [[BD, "msg", 0]],
                 "notes": [["right", "PREPARE_COMMIT: the line that decides", "sand"]]},
                {"say": "Then each notebook gets a commit mark, and the diary gets its last line. Nobody votes.",
                 "mark": ["page"], "dim": ["mia"], "set": {"diary": {"rows": 5, "fresh": True}, "page": lines(*SIX)},
                 "move": [[BP, "msg", 0], [BD, "msg", 900]],
                 "notes": [["right", "COMMIT markers, then COMPLETE_COMMIT", "plain"]]},
                {"say": "In the code, the diary is the topic `__transaction_state`, with 50 partitions and compaction.",
                 "voice": "In the code, the diary is the internal topic of the transaction state, with fifty partitions and compaction.",
                 "mark": ["diary"], "dim": ["mia"], "set": {"diary": {"rows": 5, "fresh": False}, "page": lines(*SIX)}},
                {"say": "The lab keeps 1 copy of it, and the broker default is 3. So the diary does not die with one broker.",
                 "voice": "The lab keeps one copy of it, and the broker default is three. So the diary does not die with one broker.",
                 "mark": ["diary"], "dim": ["mia"], "set": {"diary": {"rows": 5, "fresh": False}, "page": lines(*SIX)},
                 "notes": [["top", "another broker can finish the commit", "mint"]]},
                {"say": "Confluent measured a cost of about 3%. But what does Nina see before the commit?",
                 "voice": "Confluent measured a cost of about three percent. But what does Nina see before the commit?",
                 "mark": ["nina"], "dim": ["mia"], "set": {"diary": {"rows": 5, "fresh": False}, "page": lines(*SIX)}},
            ],
        },
        {   # chapter 4, part 4: markers, gaps and the last stable offset
            "part": 3,
            "title": "Nina stops at the first pencil line",
            "chips": ["`isolation.level=read_committed`", "Markers at 2 and 4; a stop at offset 6",
                      "One open transaction holds back each reader"],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "set": {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}, "bm": {"text": "6"},
                    "diary": {"rows": 5, "fresh": False}, "page": lines(*TXN)},
            "links": {BT: "hide", BD: "hide"},
            "beats": [
                {"say": "Look at the page from near: lines 0 and 1 are ink, and line 2 is the commit mark.",
                 "voice": "Look at the page from near: lines zero and one are ink, and line two is the commit mark.",
                 "mark": ["page"], "dim": ["mia"], "links": {PN: "hide", PR: "hide"},
                 "notes": [["top", "a marker takes an offset: a gap", "sand"]]},
                {"say": "Line 3 is aborted, and line 4 is its mark. Nobody reads a mark, but it takes a line.",
                 "voice": "Line three is aborted, and line four is its mark. Nobody reads a mark, but it takes a line.",
                 "mark": ["page"], "dim": ["mia"], "links": {PN: "hide", PR: "hide"},
                 "notes": [["top", "control records: COMMIT at 2, ABORT at 4", "plain"]]},
                {"say": "Line 6 is still pencil. Nina stops there, and does not read line 7, which is ink.",
                 "voice": "Line six is still pencil. Nina stops there, and does not read line seven, which is ink.",
                 "mark": ["nina"], "dim": ["mia"], "set": {"page": dict(lines(*TXN), stop=6)},
                 "move": [[PN, "back", 0]], "links": {PR: "hide"},
                 "notes": [["left", "read_committed: a, b, d", "mint"], ["right", "default reader: c, e, f too", "danger"]]},
                {"say": "In the code, that stop is the last stable offset. A page gives its lines in order.",
                 "mark": ["page"], "dim": ["mia"], "set": {"page": dict(lines(*TXN), stop=6)}, "links": {PR: "hide"},
                 "notes": [["left", "the last stable offset: 6", "plain"]]},
                {"say": "When line 6 commits, Nina reads 6 and 7. What if a writer freezes with its pencil open?",
                 "voice": "When line six commits, Nina reads six and seven. What if a writer freezes with its pencil open?",
                 "mark": ["nina"], "dim": ["mia"], "set": {"page": lines(*TXN5)}, "links": {PR: "hide"},
                 "move": [[PN, "back", 0]],
                 "notes": [["left", "after step 5: e and f", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: fencing a zombie copy
            "part": 4,
            "title": "A newer badge stops the frozen copy",
            "chips": ["Each `initTransactions()` raises the epoch", "Epoch 1, then 4; 3 calls of A fail",
                      "A zombie writes entries that B already wrote"],
            "callout": ["warn", "Rule", "A copy with an older epoch can only close."],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "set": {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}, "bm": {"text": "6"},
                    "diary": {"rows": 5, "fresh": False}, "page": dict(lines(P("pay-1", i="A")), nonum=True)},
            "links": {BT: "hide", PR: "hide"},
            "beats": [
                {"say": "Mia freezes for 40 seconds, with an open batch in pencil. Ben starts under the same name, `ledger-0`.",
                 "voice": "Mia freezes for forty seconds, with an open batch in pencil. Ben starts under the same name, ledger zero.",
                 "mark": ["mia"], "set": {"mia": {"sleep": True}}, "links": {PN: "hide"},
                 "move": [[BD, "msg", 0]],
                 "notes": [["left", "copy A pauses; copy B takes over", "plain"]]},
                {"say": "Ben gets a newer badge: epoch 4, where Mia still has epoch 1. In the code, the epoch is a fencing token.",
                 "voice": "Ben gets a newer badge: epoch four, where Mia still has epoch one. In the code, the epoch is a fencing token.",
                 "mark": ["ben"], "set": {"mia": {"sleep": True}, "page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)},
                 "links": {PN: "hide"}, "move": [[BP, "write", 0], [BD, "msg", 700]],
                 "notes": [["right", "epoch 1, then epoch 4", "sand"]]},
                {"say": "Mia wakes up and writes. The notebook refuses the send and the commit, and the abort too.",
                 "mark": ["mia"], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True), "mia": {"bad": True}},
                 "links": {PN: "hide"}, "move": [[MP, "kill", 0], [MP, "kill", 700]],
                 "notes": [["left", "InvalidProducerEpochException", "danger"]]},
                {"say": "Nina sees `pay-1` of Mia and `pay-2` of Ben, and nothing that Mia tried after the fence.",
                 "voice": "Nina sees payment one of Mia and payment two of Ben, and nothing that Mia tried after the fence.",
                 "mark": ["nina"], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True), "mia": {"bad": True}},
                 "move": [[PN, "back", 0]]},
                {"say": "The writes in Kafka are safe. What about a write outside it?",
                 "mark": ["page"], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)}, "dim": ["mia"],
                 "links": {PN: "hide"}},
            ],
        },
        {   # chapter 6, part 6: where exactly-once ends; back to the first scene
            "part": 5,
            "title": "The call to the bank is not pencil",
            "chips": ["An idempotency key, or an outbox", "An abort hides entries, not a row or a call",
                      "KIP-939 is not in kafka-clients 4.4.0"],
            "show": ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"],
            "set": {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}, "bm": {"text": "0"},
                    "diary": {"rows": 5, "fresh": False}, "page": lines(*[P(x["t"], "pencil") for x in MIA4])},
            "links": {PN: "hide", PR: "hide"},
            "beats": [
                {"say": "Ben also phones the bank for each payment. A batch aborts, and Ben tries it again.",
                 "mark": ["phone"], "dim": ["mia"], "set": {"phone": {"state": "up"}, "page": lines(*VOID4)},
                 "move": [[BT, "req", 0], [BT, "back", 900, "back"]]},
                {"say": "The pencil lines vanish for Nina, but the bank hears the call two times.",
                 "mark": ["phone"], "dim": ["mia"], "set": {"phone": {"state": "up"}, "page": lines(*(VOID4 + MIA4))},
                 "move": [[BT, "req", 0], [BT, "back", 900, "back"]],
                 "notes": [["right", "the abort does not undo a call", "danger"]]},
                {"say": "So each call carries an idempotency key, and the bank drops a repeat. In the code, an outbox row also works.",
                 "mark": ["phone"], "dim": ["mia"], "set": {"page": lines(*(VOID4 + MIA4))},
                 "notes": [["right", "a key, or an outbox row", "mint"]]},
                {"say": "KIP-939 can join a database transaction. The client 4.4.0 does not have it.",
                 "voice": "K I P nine hundred thirty-nine can join a database transaction. The client four point four point zero does not have it.",
                 "mark": ["ben"], "dim": ["mia"], "set": {"page": lines(*(VOID4 + MIA4))},
                 "notes": [["top", "design as if it does not exist", "plain"]]},
                {"say": "The next morning, the balances are right. In your code, which writes leave Kafka?",
                 "mark": ["page"], "set": {"page": lines(*SIX), "bm": {"text": "6"}},
                 "notes": [["top", "which writes leave Kafka?", "mint"]]},
            ],
        },
    ],
}
