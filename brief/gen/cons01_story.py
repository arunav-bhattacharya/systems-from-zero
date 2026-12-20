#!/usr/bin/env python3
"""The story video of cons-01, "Consistency models: what a read may return": writes content/story/cons-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cons01_stage.py): the same coffee shop
notebook with a copy at two branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your card app keeps the balance acct-1001 in the coffee shop notebook of payments, kept by a head clerk and copied at two branches. It holds 100.00; you pay 30.00, so it must show 70.
- The people: Anna, the head clerk (the leader); Ben (f1) and Nina (f2) keep the two branch copies (the followers). Checkout and the ledger service are two services, not named people.
- The stake: checkout hears ok, then the ledger reads at Nina's busy branch and gets 100. No copy is broken, nobody sees an error, and the ledger decides with the old balance.
- Steps 1 to 4 (part 1): the stale read; a copy cannot know that it is behind; a history of bars with real-time order and program order (a sequence diagram); the checker of ModelsDemo says linearizable no, sequential yes; a consistency model is the written promise.
- Steps 5 to 8 (part 2): the ladder of six house rules: linearizable (Nina phones Anna first) and sequential (Lamport 1979, opposite orders); causal (answer before question); the session guarantees with the bookmark (own write missing, Terry 1994) and eventual; Models.kt: one search, only the rule for the line changes; the price in a partition (Jepsen map, sticky available).
- Steps 9 and 10 (part 3): the first fix that fails, a serializable database: SnapshotDemo, T3 on a follower 50 ms behind reads balance=100, pay-7=-; serializable yes as T1, T3, T2, T4, strict serializable no; 5 ms makes the window short, the promise stays; write skew; the two questions.
- Steps 11 to 13 (part 4): a cut: CapDemo, Ben's copy eu is cut off from 1,000 to 3,000 ms; available mode loses the 40 to the 55 with no error; consistent mode refuses the 40 after 500 ms; the proof of CAP as a sequence diagram; Brewer 2000, Gilbert and Lynch 2002; what CAP does not say; one leader is neither CP nor AP; Brewer 2012 and the cash machine.
- Steps 14 to 17 (part 5): a quiet day: 81 ms against 1 ms, PACELC (Abadi 2012); a setting for each request (Cassandra, DynamoDB, MongoDB); MongoDB with both secondaries stopped: w: 1 ok in 12 ms, w: "majority" times out after about 2,015 ms, local returns 4400, majority 9400, linearizable times out; the two traps and the limit (seat free needs consensus); how to do it on your computer (15 tests); the return.
- The first fix that fails: a serializable database, and a shorter lag. The report on Nina's branch still reads 100; a lag of 5 ms only makes the window shorter.
- The turn: choose the promise for each read and pay for it: in a cut a branch answers stale or refuses (CAP); on a quiet day each wait for a second copy costs time (PACELC).
- The real thing: the output of ModelsDemo, SnapshotDemo and CapDemo, realTime, programOrder and satisfies of Models.kt, the store settings table and the mongosh box of the lesson, in code panels, two sequence diagrams and one large code step.
- The cost or the limit: a strict promise refuses or waits in a cut and costs a round trip on each quiet day; a setting covers only the operations that use it; no model stops two clients who both read seat free.
- The return: the next morning the ledger asks for a linearizable read, Nina phones Anna first, and the ledger reads 70. In your code, look for the reads that decide something, and the readConcern, ConsistentRead or consistency level that each one uses.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons01_stage import STAGE, desk, A_B, A_N, C_B, L_N   # noqa: E402
from flat import seq                                       # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/cons-01"
LESSON = json.loads((ROOT / "content/lessons/cons-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "code": (LAB / "solution/kotlin/sfz/cons/l01/Models.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "cmp": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n./gradlew :sim:demo -Pmain=sfz.cons.l01.demo.CapDemoKt -q",
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (brief/gen/runs/cons-01)
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, with runs of spaces made one, is in one line of one of the sources `where`. A "..." marks a
    cut: the pieces between the cuts come in this order in that same source line."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t).strip()

    def found(pieces, src):
        for row in src.splitlines():
            row, at = sq(row), 0
            for p in pieces:
                at = row.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        return False

    for l in lines:
        pieces = [sq(p) for p in l.split("...") if p.strip()]
        if pieces and not any(found(pieces, SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["book", "anna", "ben", "nina", "cb_", "cn_", "co", "lg"]
D100 = {"ben": desk("100", "ben"), "nina": desk("100", "nina")}
D70_100 = {"ben": desk("70", "ben"), "nina": desk("100", "nina")}
D70 = {"ben": desk("70", "ben"), "nina": desk("70", "nina")}
CUT = {A_B: "cut"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_HISTORY = seq(["Checkout", "Anna", "Nina", "Ledger"], [
    {"from": "Checkout", "to": "Anna", "label": "write 70"},
    {"from": "Anna", "to": "Checkout", "label": "ok", "kind": "reply"},
    {"from": "Ledger", "to": "Nina", "label": "read balance"},
    {"from": "Nina", "to": "Ledger", "label": "100", "kind": "reply"},
    {"from": "Anna", "to": "Nina", "label": "line: 70 (late)", "kind": "async"},
], label="A stale read: the ok comes back before the read starts, and the copy of the line reaches f2 after the read")

SEQ_CAP = seq(["Checkout", "Ben (eu)", "Nina (us)", "Ledger"], [
    {"from": "Checkout", "to": "Ben (eu)", "label": "write 40"},
    {"from": "Ben (eu)", "to": "Nina (us)", "label": "copy 40: lost in the cut", "kind": "async"},
    {"from": "Ledger", "to": "Nina (us)", "label": "read balance"},
    {"from": "Nina (us)", "to": "Ledger", "label": "70: answer, stale", "kind": "reply"},
    {"from": "Nina (us)", "to": "Ledger", "label": "or: refuse, or wait", "kind": "reply"},
], label="The proof of CAP: during a cut, the copy that heard nothing must answer stale, or refuse or wait")

STORY = {
    "slug": "cons-01", "lesson": "cons-01", "section": 0,
    "title": "One balance, three copies: what a read may return",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a stale read, and the promise behind it
        {"part": 0, "title": "One balance lives in three copies",
         "chips": ["One leader, two followers", "`acct-1001` holds 100.00", "Each copy can lag"],
         "show": BASE, "set": D100,
         "beats": [
             {"say": "Your card app keeps one balance, `acct-1001`, in a notebook of payments. It holds 100.00.",
              "voice": "Your card app keeps one balance, account one zero zero one, in a notebook of payments. It holds one hundred.",
              "mark": ["book"], "notes": [["top", "acct-1001: 100.00", "sand"]]},
             {"say": "Anna, the head clerk, writes each change on a new numbered line in her notebook.",
              "mark": ["anna"]},
             {"say": "Ben and Nina keep a copy of the notebook at two branches. They copy Anna's lines in number order, a little late.",
              "mark": ["ben", "nina"], "notes": [["left", "Ben: f1", "sand"], ["right", "Nina: f2", "sand"]]},
             {"say": "In the code, the notebook is the store, Anna is the leader, and Ben and Nina are two followers.",
              "mark": ["anna"], "notes": [["top", "three copies, one leader", "sand"]]},
             {"say": "Two services use the balance. Checkout writes it, and the ledger reads it and decides with it.",
              "mark": ["co", "lg"]},
         ]},
        {"part": 0, "title": "Checkout heard ok, and the ledger reads 100",
         "chips": ["A read at the follower `f2`", "Checkout writes 70, the ledger reads 100", "No copy is broken, no error"],
         "show": BASE, "set": D100,
         "beats": [
             {"say": "You pay 30.00. Anna writes 70 on a new line, and checkout hears ok.",
              "voice": "You pay thirty. Anna writes seventy on a new line, and checkout hears ok.",
              "mark": ["anna"], "set": {"book": {"rows": 4, "fresh": True}, "ben": desk("70", "ben")},
              "move": [[C_B, "req", 0], [A_B, "msg", 300], [A_N, "msg", 600], [C_B, "back", 1200, "back"]],
              "notes": [["left", "Ben: 70", "plain"]]},
             {"say": "Nina's machine is busy, so her copy of the line is late.",
              "mark": ["nina"], "set": {"book": {"rows": 4, "fresh": False}, "ben": desk("70", "ben")},
              "notes": [["left", "Ben: 70", "plain"], ["right", "Nina: still 100", "danger"]]},
             {"say": "After the ok, the ledger reads the balance at Nina's branch. Make a guess: what does it get?",
              "mark": ["lg"], "set": {"ben": desk("70", "ben")}, "move": [[L_N, "req", 0]]},
             {"say": "It gets 100, and each copy is healthy. The copies are only at different places in the same list of lines.",
              "voice": "It gets one hundred, and each copy is healthy. The copies are only at different places in the same list of lines.",
              "mark": ["nina"], "set": {"ben": desk("70", "ben")}, "move": [[L_N, "back", 0, "back"]],
              "notes": [["top", "a stale read, no error", "danger"]]},
             {"say": "Can Nina know for sure that she is behind? No: a copy cannot tell no new line from a late line.",
              "mark": ["nina"], "set": {"ben": desk("70", "ben")}},
         ]},
        {"part": 0, "title": "Judge a read only by what clients saw",
         "chips": ["A history of bars", "Real-time order, program order", "The store's instant is unknown"],
         "show": BASE, "set": D70_100,
         "flat": {"svg": SEQ_HISTORY},
         "beats": [
             {"say": "So look only at what the clients saw. That record is a history.",
              "n": 0, "hi": ["p:Checkout", "p:Ledger"]},
             {"say": "Checkout sends the write of 70, and the ok comes back. That is one bar on the timeline.",
              "voice": "Checkout sends the write of seventy, and the ok comes back. That is one bar on the timeline.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The store did the work at one instant inside the bar. Nobody outside knows that instant.",
              "n": 2, "hi": ["p:Anna"]},
             {"say": "The read starts after the ok. A bar that ends before another bar starts comes first: that is real-time order.",
              "n": 4, "hi": ["m1", "m2"]},
             {"say": "The read returns 100, and the copy of the line reaches Nina after it. The operations of one client keep their own order: program order.",
              "voice": "The read returns one hundred, and the copy of the line reaches Nina after it. The operations of one client keep their own order: program order.",
              "n": 5, "hi": ["m3", "m4"]},
         ]},
        {"part": 0, "title": "The checker says linearizable no, sequential yes",
         "chips": ["`ModelsDemo`, the history `stale`", "One line that one copy can produce", "A model is a written promise"],
         "show": BASE, "set": D70_100,
         "code": {"title": "Output of ModelsDemo", "lines": cut("run_models",
             "stale: ledger starts after the write ...",
             "  checkout  w(balance,70)   0-10",
             "  ledger    r(balance)=-   20-30",
             "  linearizable no  sequential yes ...",
             "  one order that explains it:",
             "ledger r(balance)=-, checkout w(balance,70)")},
         "beats": [
             {"say": "The lab writes this history in `ModelsDemo`. A read of a dash saw the old value, from before the write.",
              "voice": "The lab writes this history in models demo. A read of a dash saw the old value, from before the write.",
              "mark": ["lg"], "line": [0, 1, 2]},
             {"say": "Each model asks one question. Can all the operations go in one line that one copy can produce?",
              "mark": ["book"]},
             {"say": "In that line, each read returns the latest write before it. Only the rule for the line changes.",
              "mark": ["book"]},
             {"say": "On the test Mac, the checker said linearizable no, and sequential yes.",
              "mark": ["book"], "line": [3]},
             {"say": "The line that fits is: the ledger reads, then checkout writes. That order is legal, but it is not the order of the clock.",
              "mark": ["lg"], "line": [4, 5], "notes": [["top", "a model: the written promise", "plain"]]},
         ]},
        # ================= part 2: the ladder
        {"part": 1, "title": "At the top, Nina phones Anna before each answer",
         "chips": ["Linearizable, then sequential", "Sequential drops real time", "Two readers, opposite orders"],
         "show": BASE, "set": D70_100,
         "code": {"title": "Output of ModelsDemo", "lines": cut("run_models",
             "opposite orders: two readers see ...",
             "  eu      w(status,2)     0-10",
             "  us      w(status,3)     0-10",
             "  ledger  r(status)=2  20-30  r(status)=3",
             "  fraud   r(status)=3  20-30  r(status)=2",
             "  linearizable no  sequential no ...")},
         "beats": [
             {"say": "A consistency model is the house rule for what a branch may say. Six rules make a ladder, from strict to loose.",
              "mark": ["nina"], "notes": [["top", "six rules, strict to loose", "plain"]]},
             {"say": "At the top, Nina phones Anna before each answer. The branches act as one notebook, and that is linearizable.",
              "mark": ["nina"], "set": {"nina": desk("70", "nina")}, "move": [[A_N, "ping", 0, "back"], [A_N, "back", 1000]],
              "notes": [["top", "linearizable: one copy, real time", "mint"]]},
             {"say": "One step down, sequential drops real time. Leslie Lamport defined it in nineteen seventy-nine.",
              "mark": ["ben", "nina"]},
             {"say": "A sequential read can be stale. But no two clients see two writes in opposite orders.",
              "mark": ["ben", "nina"]},
             {"say": "Here two copies write the status 2 and 3 at the same time. The ledger sees 2 then 3, and fraud sees 3 then 2.",
              "voice": "Here two copies write the status two and three at the same time. The ledger sees two then three, and fraud sees three then two.",
              "mark": ["lg"], "line": [1, 2, 3, 4]},
             {"say": "No one line explains both readers. So the checker said sequential no.",
              "mark": ["lg"], "line": [5], "notes": [["top", "sequential no", "danger"]]},
         ]},
        {"part": 1, "title": "Causal keeps each cause before its effect",
         "chips": ["Causal drops the one order", "Concurrent writes, any order", "The answer before the question"],
         "show": BASE, "set": D70,
         "code": {"title": "Output of ModelsDemo", "lines": cut("run_models",
             "answer before question: the auditor ...",
             "  agent     w(question,1)   0-10",
             "  merchant  r(question)=1  20-30",
             "            w(answer,2)    40-50",
             "  auditor   r(answer)=2    60-70",
             "            r(question)=-  80-90",
             "  linearizable no  sequential no  causal no")},
         "beats": [
             {"say": "Next down, causal drops the one order. Two writes are concurrent when neither can know about the other.",
              "mark": ["ben", "nina"]},
             {"say": "Each client can see two concurrent writes in its own order. So the opposite orders are causal.",
              "mark": ["ben", "nina"], "notes": [["top", "opposite orders: causal yes", "mint"]]},
             {"say": "Cause has an exact sense here. An operation comes before each later operation of its client.",
              "mark": ["lg"]},
             {"say": "A write also comes before each read that returned its value, and these links chain.",
              "mark": ["lg"]},
             {"say": "A support agent asks a question. The merchant reads it, then answers it.",
              "mark": ["co"], "line": [1, 2, 3]},
             {"say": "An auditor reads the answer, and then does not find the question. Causal says no.",
              "mark": ["lg"], "line": [4, 5, 6], "notes": [["top", "an effect with no cause", "danger"]]},
         ]},
        {"part": 1, "title": "Promises to one client, and a bookmark",
         "chips": ["Read your writes, monotonic reads", "Eventual: copies agree in the end", "Checkout misses its own debit"],
         "show": BASE + ["mark"], "set": dict(D70_100, mark={"text": "4"}),
         "code": {"title": "Output of ModelsDemo", "lines": cut("run_models",
             "own write missing: checkout can't see ...",
             "  checkout  w(balance,70)   0-10",
             "            r(balance)=-   20-30",
             "  ... causal no  read-your-writes no",
             "  monotonic-reads yes  eventual yes")},
         "beats": [
             {"say": "Lower down are four promises to one client about its own requests. Terry and his colleagues named them in nineteen ninety-four.",
              "mark": ["co"]},
             {"say": "Read your writes is a bookmark in your pocket. It keeps your own line in sight.",
              "mark": ["mark"], "notes": [["top", "read your writes: a bookmark", "sand"]]},
             {"say": "Here checkout writes 70, then reads the balance and gets the old value. Read your writes says no.",
              "voice": "Here checkout writes seventy, then reads the balance and gets the old value. Read your writes says no.",
              "mark": ["co"], "line": [1, 2, 3]},
             {"say": "Monotonic reads says that a value that you saw does not go back. A read of 70, then the old value, breaks it.",
              "voice": "Monotonic reads says that a value that you saw does not go back. A read of seventy, then the old value, breaks it.",
              "mark": ["lg"], "line": [4]},
             {"say": "At the bottom, eventual promises only that the copies agree when the writes stop. No history that ends can break it.",
              "mark": ["ben", "nina"], "line": [4]},
         ]},
        {"part": 1, "title": "One search, and only the rule changes",
         "chips": ["`satisfies(h, model)` in `Models.kt`", "Each step down drops one demand", "Strict rules stop in a partition"],
         "show": BASE, "set": D70_100,
         "code": {"title": "Models.kt", "lines": cut("code",
             "fun realTime(a: Op, b: Op): Boolean =",
             "  a.end < b.start",
             "fun programOrder(a: Op, b: Op): Boolean =",
             "  a.process == b.process && ...",
             "Model.LINEARIZABLE -> Search.exists(...",
             "  h.ops, ::realTime)",
             "Model.SEQUENTIAL -> Search.exists(...",
             "  h.ops, ::programOrder)")},
         "beats": [
             {"say": "In the lab, `realTime` says that bar a ended before bar b started.",
              "voice": "In the lab, real time says that bar A ended before bar B started.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "`programOrder` says that a and b are of one client, and a came first.",
              "voice": "Program order says that A and B are of one client, and A came first.",
              "mark": ["book"], "line": [2, 3]},
             {"say": "Linearizable searches for a line that keeps real-time order. Sequential searches with program order only.",
              "mark": ["book"], "line": [4, 5, 6, 7]},
             {"say": "Each step down drops one demand. So a history that passes a step passes each step below it.",
              "mark": ["nina"], "notes": [["top", "each step drops one demand", "plain"]]},
             {"say": "The top steps have a price in a partition. On the Jepsen map, no model at sequential or above stays totally available.",
              "voice": "The top steps have a price in a partition. On the Jepsen map, no model at sequential or above stays totally available.",
              "mark": ["ben"], "links": CUT, "notes": [["left", "cut off: refuse", "danger"]]},
             {"say": "Causal and read your writes are sticky available: a client that stays on one server keeps its work. So is a serializable database safe?",
              "mark": ["anna"]},
         ]},
        # ================= part 3: serializable is not linearizable (the first fix that fails)
        {"part": 2, "title": "A serializable report still reads 100",
         "chips": ["`SnapshotDemo`: reports on a follower", "`T3` reads `balance=100, pay-7=-`", "Serializable, and still old"],
         "show": BASE, "set": D100,
         "code": {"title": "Output of SnapshotDemo", "lines": cut("run_snapshot",
             "read-only ... on a follower (50 ms behind)",
             "T1 setup     0-5   writes balance=100",
             "T2 checkout 20-30  writes balance=70, ...",
             "T3 ledger  60-70  reads balance=100, pay-7=-",
             "T4 ledger  100-110 reads balance=70, ...",
             "serializable: yes, as T1, T3, T2, T4",
             "strict serializable ... no")},
         "beats": [
             {"say": "Your first fix: buy a serializable database. Serializable means the result is as if the transactions ran one at a time.",
              "mark": ["anna"], "notes": [["top", "first fix: serializable", "plain"]]},
             {"say": "Anna runs each write transaction alone. The ledger report runs on Nina's branch, and Nina applies each commit 50 ms late.",
              "voice": "Anna runs each write transaction alone. The ledger report runs on Nina's branch, and Nina applies each commit fifty milliseconds late.",
              "mark": ["nina"], "line": [0], "notes": [["right", "Nina: 50 ms behind", "plain"]]},
             {"say": "`T2`, checkout, writes the balance 70 and the payment `pay-7` from 20 to 30 ms.",
              "voice": "T two, checkout, writes the balance seventy and the payment pay seven from twenty to thirty milliseconds.",
              "mark": ["co"], "line": [2], "set": {"ben": desk("70", "ben")},
              "move": [[C_B, "req", 0], [A_B, "msg", 300], [A_N, "msg", 600]]},
             {"say": "`T3`, the report, runs from 60 to 70 ms. Make a guess: what does it read?",
              "voice": "T three, the report, runs from sixty to seventy milliseconds. Make a guess: what does it read?",
              "mark": ["lg"], "set": {"ben": desk("70", "ben")}, "move": [[L_N, "req", 0]]},
             {"say": "It read balance 100, and no `pay-7`. The two changes are absent together, so the picture is consistent, only old.",
              "voice": "It read balance one hundred, and no pay seven. The two changes are absent together, so the picture is consistent, only old.",
              "mark": ["lg"], "line": [3], "set": {"ben": desk("70", "ben")}, "move": [[L_N, "back", 0, "back"]],
              "notes": [["right", "T3: balance=100", "danger"]]},
             {"say": "The order T1, T3, T2, T4 explains it. So the checker said serializable yes, and strict serializable no.",
              "voice": "The order T one, T three, T two, T four explains it. So the checker said serializable yes, and strict serializable no.",
              "mark": ["book"], "line": [5, 6], "set": {"ben": desk("70", "ben")},
              "notes": [["top", "serializable yes, strict no", "danger"]]},
         ]},
        {"part": 2, "title": "Serializable is about transactions, linearizable about recency",
         "chips": ["Strict serializable: both together", "5 ms only shortens the window", "Write skew on two rows"],
         "callout": ["insight", "Rule", "Serializable is about transactions. Linearizable is about recency."],
         "show": BASE, "set": D70,
         "code": {"title": "Output of SnapshotDemo -Pargs=5", "lines": cut("run_snapshot_5",
             "read-only ... on a follower (5 ms behind)",
             "  T3 ledger   60-70   reads  balance=70, ...",
             "  serializable: yes, as T1, T2, T3, T4",
             "  strict serializable ... yes",
             "  key balance on its own: linearizable yes")},
         "beats": [
             {"say": "Serializable is a promise about transactions. The order does not have to match the clock.",
              "mark": ["anna"]},
             {"say": "Linearizable is about one operation on one value, and real time decides its order. The two together are strict serializable.",
              "mark": ["nina"], "notes": [["top", "both: strict serializable", "mint"]]},
             {"say": "Now try a smaller lag. With Nina 5 ms behind, the report saw the payment, and each line said yes.",
              "voice": "Now try a smaller lag. With Nina five milliseconds behind, the report saw the payment, and each line said yes.",
              "mark": ["nina"], "line": [0, 1, 2, 3]},
             {"say": "But a report that starts 2 ms after the payment still misses it. The lag sets the window, not the promise.",
              "voice": "But a report that starts two milliseconds after the payment still misses it. The lag sets the window, not the promise.",
              "mark": ["lg"], "notes": [["top", "the lag sets the window", "danger"]]},
             {"say": "Linearizable also says nothing about a rule over two rows. Two transfers can still break a rule of two accounts: write skew.",
              "mark": ["book"]},
             {"say": "Does a rule cover two rows? Then use serializable transactions.", "mark": ["book"]},
             {"say": "Does a reader hear of a write by another path, and then expect it? Then use linearizable.",
              "mark": ["lg"], "notes": [["top", "two rows, or another path?", "plain"]]},
         ]},
        # ================= part 4: CAP
        {"part": 3, "title": "Cut off, Ben accepts 40, and it vanishes",
         "chips": ["`CapDemo`: copies `eu`, `us`, `apac`", "`eu` is cut off from 1,000 to 3,000 ms", "Available mode loses the 40"],
         "show": BASE, "set": D70,
         "code": {"title": "Output of CapDemo, available", "lines": cut("run_cap",
             "1000 ms  eu is cut off from us and apac",
             "1100 ms  eu   checkout  writes balance=40 ok",
             "1200 ms  us    ledger    reads  balance  70",
             "1300 ms  apac fraud     writes balance=55 ok",
             "3000 ms  the network heals",
             "3500 ms  eu    checkout  reads  balance  55",
             "  ... linearizable no, eventual yes")},
         "beats": [
             {"say": "A partition is a break that splits the machines into groups. The groups cannot talk, and each group keeps its work.",
              "mark": ["ben"], "links": CUT},
             {"say": "In `CapDemo`, three copies hold the balance. Ben's copy is `eu`, Nina's is `us`, and Anna keeps the third, `apac`.",
              "voice": "In the cap demo, three copies hold the balance. Ben's copy is E U, Nina's is U S, and Anna keeps the third, A P A C.",
              "mark": ["ben", "nina"], "links": CUT,
              "notes": [["left", "Ben: eu", "sand"], ["right", "Nina: us", "sand"]]},
             {"say": "From 1,000 to 3,000 ms, Ben is cut off. In available mode, each copy answers from what it holds.",
              "voice": "From one thousand to three thousand milliseconds, Ben is cut off. In available mode, each copy answers from what it holds.",
              "mark": ["ben"], "line": [0], "links": CUT, "notes": [["left", "eu: cut off", "danger"]]},
             {"say": "Checkout writes 40 at Ben's branch, and Ben accepts it. Nina still tells the ledger 70.",
              "voice": "Checkout writes forty at Ben's branch, and Ben accepts it. Nina still tells the ledger seventy.",
              "mark": ["ben", "nina"], "line": [1, 2], "links": CUT, "set": {"ben": desk("40", "ben")},
              "move": [[C_B, "req", 0], [C_B, "back", 800, "back"], [L_N, "req", 1400], [L_N, "back", 2100, "back"]]},
             {"say": "Fraud writes 55 at Anna's copy. After the heal, each copy keeps the 55, the write with the latest time.",
              "voice": "Fraud writes fifty-five at Anna's copy. After the heal, each copy keeps the fifty-five, the write with the latest time.",
              "mark": ["anna"], "line": [3, 4, 5], "set": {"ben": desk("55", "ben"), "nina": desk("55", "nina")},
              "links": {A_B: "solid"}, "move": [[A_B, "msg", 0], [A_N, "msg", 300]]},
             {"say": "The 40 is lost with no error. The checker said linearizable no.",
              "voice": "The forty is lost with no error. The checker said linearizable no.",
              "mark": ["ben"], "line": [6], "set": {"ben": desk("55", "ben"), "nina": desk("55", "nina")},
              "notes": [["left", "the 40 is lost", "danger"]]},
         ]},
        {"part": 3, "title": "In consistent mode, Ben refuses the 40",
         "chips": ["A majority: 2 of 3 copies", "Refused after 500 ms", "Linearizable yes, with a refusal"],
         "show": BASE, "set": D70,
         "code": {"title": "Output of CapDemo, consistent", "lines": cut("run_cap",
             "consistent: ... a majority (2 of 3 replicas)",
             "1100 ms  eu  checkout  writes balance=40",
             "refused after 500 ms: can't reach a majority",
             "1200 ms  us  ledger  reads balance 70 ...",
             "  ... after 121 ms (via apac)",
             "  ... linearizable yes, eventual yes")},
         "beats": [
             {"say": "Now run the same requests in consistent mode. Each request must first reach 2 of the 3 copies.",
              "voice": "Now run the same requests in consistent mode. Each request must first reach two of the three copies.",
              "mark": ["anna"], "line": [0], "notes": [["top", "a majority: 2 of 3", "plain"]]},
             {"say": "Checkout writes 40 at Ben's branch. Ben cannot reach a majority, so he refuses the 40 after 500 ms.",
              "voice": "Checkout writes forty at Ben's branch. Ben cannot reach a majority, so he refuses the forty after five hundred milliseconds.",
              "mark": ["ben"], "line": [1, 2], "links": CUT, "set": {"ben": desk("70", "ben", bad=True)},
              "move": [[C_B, "req", 0], [C_B, "back", 900, "back"]], "notes": [["left", "refused after 500 ms", "mint"]]},
             {"say": "Nina and Anna still form a majority, so they go on. The ledger reads 70 after 121 ms.",
              "voice": "Nina and Anna still form a majority, so they go on. The ledger reads seventy after one hundred twenty-one milliseconds.",
              "mark": ["nina"], "line": [3, 4], "links": CUT, "set": {"ben": desk("70", "ben", bad=True)},
              "move": [[L_N, "req", 0], [A_N, "ping", 500, "back"], [A_N, "back", 1200], [L_N, "back", 1800, "back"]]},
             {"say": "The checker said linearizable yes. Ben's customer got a refusal, not a wrong answer.",
              "mark": ["ben"], "line": [5], "links": CUT, "set": {"ben": desk("70", "ben", bad=True)}},
         ]},
        {"part": 3, "title": "CAP proves one choice, and nothing more",
         "chips": ["Brewer 2000, Gilbert and Lynch 2002", "Answer stale, or refuse", "CP and AP labels hide much"],
         "show": BASE, "set": D70,
         "flat": {"svg": SEQ_CAP},
         "beats": [
             {"say": "The proof is short: cut Ben off from Nina. Checkout writes 40 at Ben, and the copy is lost in the cut.",
              "voice": "The proof is short: cut Ben off from Nina. Checkout writes forty at Ben, and the copy is lost in the cut.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "A read comes to Nina, who heard nothing. If she answers, she gives the old value.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "If the store stays linearizable, Nina must refuse or wait. That choice is the CAP theorem.",
              "voice": "If the store stays linearizable, Nina must refuse or wait. That choice is the C A P theorem.",
              "n": 5, "hi": ["m4"]},
             {"say": "Eric Brewer gave the idea in two thousand. Seth Gilbert and Nancy Lynch proved it in two thousand two.",
              "n": 5, "hi": ["p:Nina (us)"]},
             {"say": "CAP covers one model, one fault, and one extreme kind of availability. You cannot drop partitions, because networks lose messages anyway.",
              "voice": "C A P covers one model, one fault, and one extreme kind of availability. You cannot drop partitions, because networks lose messages anyway.",
              "n": 5, "hi": ["m1"]},
             {"say": "One leader with followers that lag is neither C P nor A P. In twenty twelve, Brewer named a cash machine that pays out up to a limit in a cut.",
              "n": 5, "hi": ["p:Ben (eu)", "p:Nina (us)"]},
         ]},
        # ================= part 5: PACELC, how to do it, the return
        {"part": 4, "title": "A quiet day still pays for each wait",
         "chips": ["PACELC: else, latency or consistency", "81 ms against 1 ms in `CapDemo`", "A setting for each request"],
         "show": BASE + ["watch"], "set": D70,
         "code": {"title": "What each setting waits for", "lines": cut("text",
             "Cassandra, ONE ... one replica",
             "Cassandra, QUORUM ... a majority",
             "DynamoDB, default read ... any copy",
             "DynamoDB, ConsistentRead ... the latest data",
             "MongoDB 9.0, readConcern linearizable",
             "  ... the primary checks with a majority")},
         "beats": [
             {"say": "CAP says nothing about the hours with no cut. Each wait for a second copy costs time on each request.",
              "voice": "C A P says nothing about the hours with no cut. Each wait for a second copy costs time on each request.",
              "mark": ["watch"], "set": {"watch": {"value": 0.3}}},
             {"say": "On a healthy network, consistent mode took 81 ms for each request, and available mode took 1 ms.",
              "voice": "On a healthy network, consistent mode took eighty-one milliseconds for each request, and available mode took one millisecond.",
              "mark": ["watch"], "set": {"watch": {"value": 0.8}}, "notes": [["top", "81 ms against 1 ms", "plain"]]},
             {"say": "Daniel Abadi named that trade PACELC in 2012. If there is a partition, choose availability or consistency; else, choose latency or consistency.",
              "voice": "Daniel Abadi named that trade P A C E L C in twenty twelve. If there is a partition, choose availability or consistency; else, choose latency or consistency.",
              "mark": ["watch"], "set": {"watch": {"value": 0.8}}, "notes": [["top", "PACELC", "plain"]]},
             {"say": "Most stores let you choose for each request. Cassandra `ONE` waits for one copy, and `QUORUM` for a majority.",
              "voice": "Most stores let you choose for each request. Cassandra one waits for one copy, and quorum for a majority.",
              "mark": ["ben", "nina"], "line": [0, 1]},
             {"say": "A DynamoDB consistent read waits for the latest data, at twice the read cost.",
              "mark": ["anna"], "line": [2, 3]},
             {"say": "A MongoDB linearizable read makes the primary check with a majority, for one document.",
              "mark": ["anna"], "line": [4, 5]},
         ]},
        {"part": 4, "title": "With both copies stopped, strict calls wait two seconds",
         "chips": ["`db.fsyncLock()` on both secondaries", "`local` 4400 can be rolled back", "Defaults sit below linearizable"],
         "show": BASE, "set": D70,
         "code": {"title": "mongosh, on three containers", "lines": cut("box5",
             "for m in mongo2 mongo3; do ...",
             "  ... --eval 'db.fsyncLock().ok'",
             "w:1 ok 12 ms",
             "w:majority WriteConcernTimeout 2016 ms",
             "local 4400 3 ms",
             "majority 9400 1 ms",
             "linearizable MaxTimeMSExpired 2011 ms")},
         "beats": [
             {"say": "The lesson ran MongoDB on three containers. Anna is the primary, and Ben and Nina are two secondaries.",
              "mark": ["anna"]},
             {"say": "A lock stops both secondaries, so Anna is alone, as in a cut. A write to one copy was ok in 9 to 12 ms.",
              "voice": "A lock stops both secondaries, so Anna is alone, as in a cut. A write to one copy was ok in nine to twelve milliseconds.",
              "mark": ["ben", "nina"], "line": [0, 1, 2],
              "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)}},
             {"say": "A write that waits for a majority failed with a timeout error after about 2,015 ms.",
              "voice": "A write that waits for a majority failed with a timeout error after about two thousand fifteen milliseconds.",
              "mark": ["anna"], "line": [3], "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)}},
             {"say": "The `local` read returned 4400, a write that no majority holds. The docs say that such data can be rolled back.",
              "voice": "The local read returned four thousand four hundred, a write that no majority holds. The docs say that such data can be rolled back.",
              "mark": ["anna"], "line": [4], "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)},
              "notes": [["top", "local 4400: not safe", "danger"]]},
             {"say": "The majority read returned 9400, older and safe. The linearizable read failed with a time limit error after about 2,010 ms.",
              "voice": "The majority read returned nine thousand four hundred, older and safe. The linearizable read failed with a time limit error after about two thousand ten milliseconds.",
              "mark": ["anna"], "line": [5, 6], "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)}},
             {"say": "The first trap: defaults sit below linearizable. The second: a quorum write with a one-copy read gets the promise of one copy.",
              "mark": ["lg"], "notes": [["top", "a setting covers its calls", "danger"]]},
             {"say": "No model here stops two clients who both read seat free and both write mine. That needs copies that agree on one decision.",
              "mark": ["co", "lg"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "15 tests fail, then pass", "Write `realTime` and `satisfies`"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubtest run_solutiontest run_cap code",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.cons.l01.*'",
             "15 tests completed, 15 failed",
             "labs/sim/src/main/kotlin/sfz/cons/l01/Models.kt",
             "fun realTime(a: Op, b: Op): Boolean = a.end < b.start",
             "fun satisfies(h: History, model: Model): Boolean {",
             "LadderPropertyTest > a stronger model ... PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo -Pmain=sfz.cons.l01.demo.CapDemoKt -q",
             "1100 ms  eu  checkout  writes balance=40  ok ...",
             "1100 ms  eu  checkout  writes balance=40  refused ...")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 15 tests failed at first, because the functions are still empty.",
              "voice": "On the test Mac, all fifteen tests failed at first, because the functions are still empty.",
              "line": [2]},
             {"say": "Open `Models.kt`, and write `realTime` and `programOrder`, each in one line. Then write `causalOrder` and `satisfies`.",
              "voice": "Open models dot K T, and write real time and program order, each in one line. Then write causal order and satisfies.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again. With the reference answer, all 15 tests passed, also the property test of the ladder.",
              "voice": "Run the tests again. With the reference answer, all fifteen tests passed, also the property test of the ladder.",
              "line": [6, 7]},
             {"say": "Last, run the cap demo. Find the write of 40 that each mode treats in a different way.",
              "voice": "Last, run the cap demo. Find the write of forty that each mode treats in a different way.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The next morning, the ledger reads 70",
         "chips": ["`readConcern`, `ConsistentRead`, levels", "One promise for each read", "Defaults sit below linearizable"],
         "callout": ["warn", "Rule", "A setting buys a model only for the operations that use it."],
         "show": BASE, "set": D70_100,
         "code": {"title": "The read that decides", "lines": cut("cmp",
             "db.balances.find({_id: \"acct-1001\"})",
             "  .readConcern(\"linearizable\")",
             "  .maxTimeMS(2000).next()")},
         "beats": [
             {"say": "The next morning, you pay again, and Nina's copy is late again.",
              "mark": ["nina"], "notes": [["right", "Nina: still 100", "danger"]]},
             {"say": "This time the ledger asks for a linearizable read. Nina phones Anna first, and the ledger reads 70.",
              "voice": "This time the ledger asks for a linearizable read. Nina phones Anna first, and the ledger reads seventy.",
              "mark": ["lg"], "line": [0, 1], "set": {"nina": desk("70", "nina")},
              "move": [[L_N, "req", 0], [A_N, "ping", 700, "back"], [A_N, "back", 1500], [L_N, "back", 2300, "back"]],
              "notes": [["top", "the next morning", "sand"], ["right", "the read waits: 70", "mint"]]},
             {"say": "The read waits for a majority, so it needs a time limit. Here the limit is two seconds.",
              "mark": ["anna"], "line": [2], "set": {"nina": desk("70", "nina")}},
             {"say": "A read for a screen can be eventual. A read that decides needs more, or a compare-and-set.",
              "mark": ["lg"], "set": {"nina": desk("70", "nina")}},
             {"say": "In your code, look for the reads that decide: a refund check, a stock check, a username check.",
              "mark": ["lg"], "set": {"nina": desk("70", "nina")}, "notes": [["top", "which promise does it need?", "sand"]]},
             {"say": "For each read, write the model that it needs and the setting that it uses. Most code takes the default.",
              "mark": ["book"], "set": {"nina": desk("70", "nina")}},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "warning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for s in STORY["steps"] if s.get("code") or (s.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps ({code} with code), {words} spoken words, "
          f"about {words / 150:.1f} min")
