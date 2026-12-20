#!/usr/bin/env python3
"""The story video of cons-03, "Total order broadcast and the many faces of consensus": writes content/story/cons-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cons03_stage.py): the same coffee shop
notebook copied at three branches, the same clerks and the same desks, and it plays alone.

The plan:
- The place: your booking service keeps the coffee shop notebook copied at three branches. Six customers race for seat 12A, and each branch must give the seat to the same customer.
- The people: Anna, the head clerk (the sequencer), who numbers each request. Ben and Nina, two branch clerks who each try to take over when Anna is gone (the proposers).
- The stake: Anna falls ill, and nothing gets a number. If a second head clerk starts while Anna is only slow, two branches see two different lines number 8, and a payment is captured at one branch and voided at another.
- Steps 1 to 5 (part 1): one numbered notebook keeps three copies equal; the state machine (Replica.apply); total order broadcast and its two promises, the hold-back of line 8 (TotalOrderBroadcast); a sequence diagram of LogDemo (c5 sent first, c2 numbered first); 0 and 2 of 200; the weak point: the sequencer.
- Steps 6 to 8 (part 2): consensus and its three requirements, safety and liveness; compare-and-set gives consensus (propose); a log from compare-and-set (append), the four problems are one; consensus numbers 1, 2 and no limit; ZooKeeper versions.
- Steps 9 to 11 (part 3): ill or slow (FLP, 1985); the first fix: give up after 20 ms and call again at once, 1 of 1,000, then 97 with a random wait; partial synchrony, the 60 ms timeout, 8,000 runs with never two values (PaxosConfig, startRound).
- Steps 12 to 17 (part 4): ballots and the two notes of each clerk (Acceptor.onPrepare); accept and chosen (chooseValue, onAccepted); Nina with ballot 2.2 and the shared branch (onPromise); a sequence diagram of the proof; break the rule, break the disk: 0, 114 and 36 of 500; Multi-Paxos, noop, Chubby.
- Steps 18 to 20 (part 5): 2f + 1 clerks; 11.9, 19.9 and 27.9 messages, phase 2 alone; ZooKeeper 21,000 to 8,000 writes, reads that grow and can be stale; the cost of the timeout.
- Steps 21 and 22: how to do it on your computer (17 tests, PaxosDemo); the return.
- The first fix that fails: a branch clerk gives up after 20 ms and calls again at once. Ben and Nina cancel each other, and 1 run of 1,000 decides. Clerks that ignore the promises, or forget them, choose two values.
- The turn: Paxos. Each branch writes its promise on disk first; any two majorities share one branch, so a later caller hears the chosen value and keeps it. A random wait and a long enough timeout let a run finish.
- The real thing: Replica.apply, TotalOrderBroadcast, propose, append, PaxosConfig, Acceptor, chooseValue and onPromise of the lab; the output of LogDemo and PaxosDemo (default, timing, cost) and of the tests, in code panels and two sequence diagrams.
- The cost or the limit: a majority that runs (2f + 1), a round trip and a disk write for each step, about four messages more for each acceptor, fewer writes a second for each extra server, and a timeout that you must choose. FLP: no method can promise to finish.
- The return: the next morning Ben is the stable head clerk, and each new line needs one round trip to a majority; each branch has the same line 8. In your code, look for a failover or a leader election that uses only a heartbeat and a timeout, and take a lease from etcd or ZooKeeper with a fencing token.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons03_stage import STAGE, to_all, signs     # noqa: E402
from flat import seq                              # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/cons-03"
LESSON = json.loads((ROOT / "content/lessons/cons-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "paxos": (LAB / "solution/kotlin/sfz/cons/l03/Paxos.kt").read_text(),
    "log": (LAB / "solution/kotlin/sfz/cons/l03/LogRegister.kt").read_text(),
    "logdemo": (LAB / "demo/kotlin/sfz/cons/l03/demo/LogDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (brief/gen/runs/cons-03)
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


BASE = STAGE["steps"][0]["show"][:4]      # book, b1, b2, b3
EMPTY = signs("", "", "")
SEAT = signs("12A: c2", "12A: c2", "12A: c2")
EIGHT = signs("line 8", "line 8", "line 8")
NOLINK = {f"{c}-{d}": "hide" for c in ("anna", "ben", "nina") for d in ("b1", "b2", "b3")}


def only(who):
    """Show the links of the clerk in the middle, hide the links of the other two."""
    return {k: ("solid" if k.startswith(who + "-") else "hide") for k in NOLINK}


things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a stopwatch (the timeout of a call) and a dice (the random wait before a new call)
things["watch"] = {"kind": "Stopwatch", "at": [-9, -5], "phone": None, "name": "Timeout", "opts": {"value": 0.2}}
things["dice"] = {"kind": "Dice", "at": [5, 9], "phone": None, "name": "Random wait", "opts": {"value": 5}}

SEQ_LOG = seq(["c5", "c2", "Anna", "Branches"], [
    {"from": "c5", "to": "Anna", "label": "seat 12A? (sent at 1 ms)", "kind": "async"},
    {"from": "c2", "to": "Anna", "label": "seat 12A? (sent at 4 ms)", "kind": "async"},
    {"from": "Anna", "to": "Anna", "label": "c2 is 1, c5 is 2"},
    {"from": "Anna", "to": "Branches", "label": "line 1: c2"},
    {"from": "Anna", "to": "Branches", "label": "line 2: c5"},
    {"from": "Branches", "to": "c5", "label": "seat taken (21 ms)", "kind": "reply"},
    {"from": "Branches", "to": "c2", "label": "got the seat (35 ms)", "kind": "reply"},
], label="Total order broadcast: c5 sends first, c2 reaches the sequencer first, and each copy applies c2 first")

SEQ_PAXOS = seq(["Ben", "Branch 1", "Branch 2", "Nina"], [
    {"from": "Ben", "to": "Branch 1", "label": "accept 1.1: capture"},
    {"from": "Ben", "to": "Branch 2", "label": "accept 1.1: capture"},
    {"from": "Branch 2", "to": "Ben", "label": "accepted", "kind": "reply"},
    {"from": "Ben", "to": "Ben", "label": "crash"},
    {"from": "Nina", "to": "Branch 2", "label": "prepare 2.2"},
    {"from": "Branch 2", "to": "Nina", "label": "promise: 1.1 capture", "kind": "reply"},
    {"from": "Nina", "to": "Branch 2", "label": "accept 2.2: capture"},
], label="Paxos: Ben gets capture accepted by a majority and crashes; Nina's prepare reaches the shared branch, "
         "hears capture, and proposes capture")

STORY = {
    "slug": "cons-03", "lesson": "cons-03", "section": 0,
    "title": "Three branches, one numbered notebook: total order broadcast and consensus",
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
        # ================= part 1: same commands, same order
        {"part": 0, "title": "Six customers race for one seat",
         "chips": ["A notebook at three branches", "Six customers, seat 12A", "Two branches, two winners"],
         "show": BASE + ["anna"], "set": EMPTY, "links": only("anna"),
         "code": {"title": "LogDemo.kt", "lines": cut("logdemo",
             "Six booking services race to claim seat 12A",
             "for (i in 1..6) {",
             "  sim.after(sim.random.nextLong(0, 10)) {",
             "    reg.cas(\"c$i\", null, \"c$i\") { ok ->")},
         "beats": [
             {"say": "Your booking service keeps the coffee shop notebook at three branches. Six customers race for seat 12A.",
              "voice": "Your booking service keeps the coffee shop notebook at three branches. Six customers race for seat twelve A.",
              "mark": ["book"], "line": [0], "notes": [["top", "six customers, one seat", "sand"]]},
             {"say": "Each branch must give the seat to the same customer. Two winners for one seat make two angry customers.",
              "mark": ["b1", "b2"]},
             {"say": "Anna, the head clerk, gives each request a number. Each branch applies the lines in number order.",
              "mark": ["anna"], "set": {"book": {"rows": 5, "fresh": True}}, "move": to_all("anna", "msg"),
              "notes": [["top", "one number for each line", "plain"]]},
             {"say": "In the code, each branch is a replica, the notebook is the log, and Anna is the sequencer.",
              "mark": ["book"], "notes": [["top", "the notebook is the log", "sand"]]},
             {"say": "Each customer is a client. It asks for the seat only if nobody has it.",
              "mark": ["b3"], "line": [1, 2, 3]},
         ]},
        {"part": 0, "title": "Same commands in the same order, same state",
         "chips": ["A deterministic state machine", "Same input, same result", "Order is the only risk"],
         "show": BASE + ["anna"], "set": EMPTY, "links": only("anna"),
         "code": {"title": "LogRegister.kt: Replica", "lines": cut("log",
             "fun apply(cmd: Command): String? {",
             "  val before = value",
             "  if (cmd is Cas && before == cmd.expected)",
             "    value = cmd.value",
             "  applied += cmd",
             "  return before",
             "}")},
         "beats": [
             {"say": "Each branch clerk follows the same short rule: give seat 12A to this customer, if nobody has it.",
              "voice": "Each branch clerk follows the same short rule: give seat twelve A to this customer, if nobody has it.",
              "mark": ["b1"]},
             {"say": "The rule is deterministic. The same state and the same command always give the same result.",
              "mark": ["b2"], "line": [2, 3]},
             {"say": "Code like this is a state machine. In the lab, `Replica.apply` is that code.",
              "voice": "Code like this is a state machine. In the lab, replica dot apply is that code.",
              "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Start three copies from the same state, and give them the same commands in the same order.",
              "mark": ["b1", "b2"], "move": to_all("anna", "msg")},
             {"say": "Then each copy ends in the same state, with no other talk. That is state machine replication.",
              "mark": ["b3"], "notes": [["top", "state machine replication", "mint"]]},
         ]},
        {"part": 0, "title": "A branch holds line 8 until line 7 arrives",
         "chips": ["Total order broadcast", "Each copy, the same order", "Lines overtake on the way"],
         "show": BASE + ["anna"], "set": EMPTY, "links": only("anna"),
         "code": {"title": "LogRegister.kt: TotalOrderBroadcast", "lines": cut("log",
             "fun broadcast(cmd: Command) = net.send {",
             "  val seq = next++",
             "  for (r in waiting.indices)",
             "    net.send { arrive(r, seq, cmd) }",
             "}",
             "while (... == delivered[r] + 1) {",
             "  delivered[r]++",
             "  deliver(r, c)")},
         "beats": [
             {"say": "So the hard part is the delivery: the same commands, in the same order, to three places.",
              "mark": ["anna"], "line": [0]},
             {"say": "That delivery is total order broadcast. It gives two promises.",
              "notes": [["top", "total order broadcast", "plain"]]},
             {"say": "First, if one copy delivers a line, each copy that does not crash delivers it. Second, each copy delivers the lines in the same order.",
              "mark": ["b1", "b2"], "move": to_all("anna", "msg")},
             {"say": "Seen from one branch, it is a log: a list that only grows at the end, read from the start.",
              "mark": ["book"], "set": {"book": {"rows": 6, "fresh": True}}},
             {"say": "Anna gives the next number and sends the line on. Lines overtake each other, so a branch holds line 8 until it has line 7.",
              "voice": "Anna gives the next number and sends the line on. Lines overtake each other, so a branch holds line eight until it has line seven.",
              "mark": ["b3"], "line": [1, 5, 6, 7], "notes": [["right", "line 8 waits for 7", "plain"]]},
         ]},
        {"part": 0, "title": "c5 sent first, but c2 got the seat",
         "chips": ["`LogDemo`, seed 3", "c2 is number 1", "The answers travel apart"],
         "flat": {"svg": SEQ_LOG},
         "beats": [
             {"say": "In one race of the lab, customer `c5` sends first, at 1 ms. Customer `c2` sends at 4 ms.",
              "voice": "In one race of the lab, customer C five sends first, at one millisecond. Customer C two sends at four milliseconds.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Make a guess: who gets the seat?",
              "n": 2, "hi": ["p:c5", "p:c2"]},
             {"say": "The request of `c2` reaches Anna first, so `c2` gets number 1 and `c5` gets number 2.",
              "voice": "The request of C two reaches Anna first, so C two gets number one and C five gets number two.",
              "n": 3, "hi": ["m2"]},
             {"say": "Each branch applies line 1 first, so each branch gives the seat to `c2`.",
              "voice": "Each branch applies line one first, so each branch gives the seat to C two.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "At 21 ms, `c5` hears seat taken. At 35 ms, `c2` hears that it got the seat.",
              "voice": "At twenty-one milliseconds, C five hears seat taken. At thirty-five milliseconds, C two hears that it got the seat.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The answers travel apart. The order is in the log, not in the clock.",
              "n": 7, "hi": ["p:Anna"]},
         ]},
        {"part": 0, "title": "Each copy agrees, until the head clerk falls ill",
         "chips": ["0 of 200 through the log", "2 of 200 that skip it", "One sequencer, one weak point"],
         "show": BASE + ["anna"], "set": SEAT, "links": only("anna"),
         "code": {"title": "Output of LogDemo", "lines": cut("run_logdemo",
             "seed 3: six clients race for seat 12A",
             "   21 ms  c5 sent at 1 ms: seat taken",
             "   35 ms  c2 sent at 4 ms: got the seat",
             "r1 applied c2 c5 c1 c3 c4 c6",
             "r2 applied c2 c5 c1 c3 c4 c6",
             "r3 applied c2 c5 c1 c3 c4 c6",
             "reads through the log: 0 of 200 ...",
             "... skipping the log: 2 of 200 ...")},
         "beats": [
             {"say": "The output shows the same order at each copy: `c2 c5 c1 c3 c4 c6`. Seat 12A belongs to `c2` three times.",
              "voice": "The output shows the same order at each copy, with C two first. Seat twelve A belongs to C two three times.",
              "mark": ["b1", "b2"], "line": [3, 4, 5], "notes": [["top", "each copy: c2 first", "mint"]]},
             {"say": "Reads through the log were stale in 0 of 200 histories. Reads that skip the log and ask one copy: 2 of 200.",
              "voice": "Reads through the log were stale in zero of two hundred histories. Reads that skip the log and ask one copy: two of two hundred.",
              "mark": ["book"], "line": [6, 7]},
             {"say": "Then Anna falls ill, and nothing gets a number. The whole shop stops.",
              "mark": ["anna"], "dim": ["anna"], "notes": [["top", "no sequencer, no numbers", "danger"]]},
             {"say": "So Ben takes over. But Anna was only slow, and she sends one more line 8.",
              "voice": "So Ben takes over. But Anna was only slow, and she sends one more line eight.",
              "mark": ["ben"], "add": ["ben"], "remove": ["anna"], "links": only("ben"),
              "set": signs("8: Ben", "8: Anna", "8: Ben")},
             {"say": "Now two branches have two different lines 8. To replace Anna safely, the clerks must agree on line 8: consensus.",
              "voice": "Now two branches have two different lines eight. To replace Anna safely, the clerks must agree on line eight: consensus.",
              "mark": ["b2"], "links": only("ben"), "set": signs("8: Ben", "8: Anna", "8: Ben", o2={"bad": True}),
              "notes": [["right", "two lines 8", "danger"]]},
         ]},
        # ================= part 2: consensus in many disguises
        {"part": 1, "title": "Consensus: all clerks decide the same value",
         "chips": ["Agreement, validity, termination", "Safety and liveness", "One judge can crash"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "The three requirements", "lines": cut("text",
             "Agreement: each node outputs the same value.",
             "Validity: the value was the input of ...",
             "Termination: each node outputs a value ...")},
         "beats": [
             {"say": "Consensus means that several nodes decide one value. Each node can propose a value, and all must decide the same one.",
              "mark": ["ben"], "move": to_all("ben", "msg"), "notes": [["top", "consensus: decide one value", "plain"]]},
             {"say": "Gilbert and Lynch give three requirements. Agreement: each clerk ends with the same value.",
              "mark": ["b1", "b2"], "line": [0]},
             {"say": "Validity: the value came from some clerk. Termination: each clerk gets a value in the end.",
              "mark": ["ben"], "line": [1, 2]},
             {"say": "The first two are safety: nothing bad ever occurs. Termination is liveness: something good occurs in the end.",
              "notes": [["top", "safety, then liveness", "plain"]]},
             {"say": "Without termination, it is easy: one clerk decides. But a crash of that clerk leaves each other clerk without a value.",
              "mark": ["ben"], "dim": ["ben"], "notes": [["top", "one judge: all wait", "danger"]]},
         ]},
        {"part": 1, "title": "One compare-and-set call decides the value",
         "chips": ["`compareAndExchange(null, v)`", "Exactly one call wins", "Each loser takes the winner"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "LogRegister.kt: exercise 6", "lines": cut("log",
             "fun propose(register: LogRegister,",
             "  client: String, value: String, ...)",
             "register.compareAndExchange(client,",
             "  null, value) { before ->",
             "    done(before ?: value) }")},
         "beats": [
             {"say": "Give the clerks one empty box. Each clerk tries to put a value in the box, but only if the box is empty.",
              "mark": ["b2"], "move": [["ben-b2", "msg", 0]]},
             {"say": "That is a compare-and-set. In the lab, each proposer calls `compareAndExchange` from `null` to its own value.",
              "voice": "That is a compare and set. In the lab, each proposer calls compare and exchange, from null to its own value.",
              "line": [0, 2, 3]},
             {"say": "Exactly one call finds the box empty. Its value is the decision.",
              "mark": ["b2"], "set": signs("", "line 8", ""), "move": [["ben-b2", "back", 0, "back"]],
              "notes": [["right", "one call wins", "mint"]]},
             {"say": "Each other proposer gets back the value that was there, and decides that value.",
              "line": [4], "set": signs("", "line 8", "")},
             {"say": "So a linearizable compare-and-set gives consensus. Can consensus give a log too?",
              "voice": "So a linearizable compare and set gives consensus. Can consensus give a log too?",
              "mark": ["ben"], "set": signs("", "line 8", "")},
         ]},
        {"part": 1, "title": "Four problems, and each one builds the others",
         "chips": ["Compare-and-set, consensus, log", "Atomic commit, too", "Registers alone cannot"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "Build a log from compare-and-set", "lines": cut("box2",
             "fun append(msg: String): Int {",
             "  var i = 1",
             "  while (true) {",
             "    val before = slot[i]",
             "      .compareAndExchange(null, msg)",
             "    if (before == null) return i",
             "    i++",
             "  }")},
         "beats": [
             {"say": "Give each line of the notebook its own box. A clerk tries box 1, then box 2, until one compare-and-set wins.",
              "voice": "Give each line of the notebook its own box. A clerk tries box one, then box two, until one compare and set wins.",
              "mark": ["book"], "line": [2, 3, 4, 5, 6], "set": {"book": {"rows": 6, "fresh": True}}},
             {"say": "So one round of consensus for each position gives a log. And from a log, the first entry is a decision.",
              "mark": ["book"], "move": to_all("ben", "msg"), "set": EIGHT},
             {"say": "Atomic commit fits too. Make the commit decision a consensus value, so any member can finish the job.",
              "mark": ["b1", "b2"], "set": EIGHT, "notes": [["top", "four problems, one problem", "mint"]]},
             {"say": "Not each operation is this strong. In 1991, Herlihy gave each shared object a consensus number.",
              "voice": "Not each operation is this strong. In nineteen ninety-one, Herlihy gave each shared object a consensus number.",
              "mark": ["b3"], "set": EIGHT},
             {"say": "Plain read and write registers have 1, and fetch-and-add has 2. Compare-and-swap has no limit.",
              "voice": "Plain read and write registers have one, and fetch and add has two. Compare and swap has no limit.",
              "set": EIGHT, "notes": [["top", "registers 1, CAS no limit", "plain"]]},
             {"say": "ZooKeeper gives each update an expected version number, which is a compare-and-set. But can the clerks always finish?",
              "voice": "ZooKeeper gives each update an expected version number, which is a compare and set. But can the clerks always finish?",
              "mark": ["ben"], "set": EIGHT},
         ]},
        # ================= part 3: FLP
        {"part": 2, "title": "A slow clerk looks like an ill one",
         "chips": ["FLP, 1985", "No limit on a message", "No promise to finish"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "beats": [
             {"say": "Ben calls branch 1 about line 8, and no answer comes.",
              "voice": "Ben calls branch one about line eight, and no answer comes.",
              "mark": ["b1"], "set": signs("", "", "", o1={"sleep": True}), "move": [["ben-b1", "msg", 0]]},
             {"say": "Is that clerk ill, or only slow? If a message can be late without limit, the two look the same.",
              "mark": ["b1"], "set": signs("", "", "", o1={"sleep": True}), "notes": [["left", "ill, or slow?", "danger"]]},
             {"say": "If Ben waits for branch 1, he can wait forever. If he goes on, the late answer can change the outcome.",
              "voice": "If Ben waits for branch one, he can wait forever. If he goes on, the late answer can change the outcome.",
              "mark": ["ben"], "set": signs("", "", "", o1={"sleep": True})},
             {"say": "In 1985, Fischer, Lynch and Paterson proved it. With one crash and no limit on time, no consensus method can promise to finish.",
              "voice": "In nineteen eighty-five, Fischer, Lynch and Paterson proved it. With one crash and no limit on time, no consensus method can promise to finish.",
              "set": signs("", "", "", o1={"sleep": True}), "notes": [["top", "FLP: no promise to finish", "danger"]]},
             {"say": "Each safe method has a run with no failures that never ends. But FLP does not break safety, only the promise to finish.",
              "mark": ["b2", "b3"], "set": signs("", "", "", o1={"sleep": True})},
         ]},
        {"part": 2, "title": "Retry at once, and 1 run in 1,000 decides",
         "chips": ["`PaxosDemo -Pargs=timing`", "A 20 ms timeout", "Ben and Nina cancel each other"],
         "show": BASE + ["ben", "watch"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "Output of PaxosDemo -Pargs=timing", "lines": cut("run_timing",
             "timeout  retry ... runs that decided",
             "20 ms  at once  ...      1 of 1,000",
             "20 ms  random backoff   97 of 1,000",
             "40 ms  at once  ...    477 of 1,000",
             "60 ms  at once  ...   1000 of 1,000",
             "120 ms random backoff 1000 of 1,000")},
         "beats": [
             {"say": "Ben and Nina both want line 8. Each gives up on a round after 20 ms and calls again at once.",
              "voice": "Ben and Nina both want line eight. Each gives up on a round after twenty milliseconds and calls again at once.",
              "mark": ["watch"], "move": to_all("ben", "msg"), "notes": [["top", "first fix: 20 ms timeout", "plain"]]},
             {"say": "In the lab, a message takes 1 to 30 ms, so a round trip can take 60 ms. Make a guess: how many runs decide?",
              "voice": "In the lab, a message takes one to thirty milliseconds, so a round trip can take sixty milliseconds. Make a guess: how many runs decide?",
              "mark": ["watch"], "set": {"watch": {"value": 0.6}}},
             {"say": "Each new call of Nina cancels the round of Ben, and his next call cancels hers.",
              "mark": ["nina"], "add": ["nina"], "remove": ["ben"], "links": only("nina"), "move": to_all("nina", "msg")},
             {"say": "Only 1 run of 1,000 decided. The clerks gave up on each round before the answers came.",
              "voice": "Only one run of one thousand decided. The clerks gave up on each round before the answers came.",
              "mark": ["watch"], "links": only("nina"), "line": [1], "notes": [["top", "1 of 1,000 decided", "danger"]]},
             {"say": "Add a random wait before each new call, and 97 runs decide. With a 60 ms timeout, each run decides.",
              "voice": "Add a random wait before each new call, and ninety-seven runs decide. With a sixty millisecond timeout, each run decides.",
              "mark": ["dice"], "add": ["dice"], "links": only("nina"), "line": [2, 4]},
         ]},
        {"part": 2, "title": "Timing decides if you finish, never what",
         "chips": ["Partial synchrony, 1988", "Random waits, timeouts", "8,000 runs, never two values"],
         "callout": ["warn", "Rule", "Timing can decide if you finish. It must never decide what you decide."],
         "show": BASE + ["nina", "watch", "dice"], "set": EMPTY, "links": only("nina"),
         "code": {"title": "Paxos.kt: PaxosConfig, runPaxos", "lines": cut("paxos",
             "val timeoutMs: Long = 60,",
             "val randomBackoff: Boolean = true,",
             "val delay = if (c.randomBackoff)",
             "  sim.random.nextLong(0, c.timeoutMs + 1)",
             "  else 0L")},
         "beats": [
             {"say": "Real systems step outside the rules of FLP. The network can be wild for a time, but it becomes calm again.",
              "mark": ["watch"]},
             {"say": "Dwork, Lynch and Stockmeyer showed it in 1988: if the system stays stable long enough, consensus ends.",
              "voice": "Dwork, Lynch and Stockmeyer showed it in nineteen eighty-eight: if the system stays stable long enough, consensus ends.",
              "mark": ["b1", "b2"], "notes": [["top", "partial synchrony", "plain"]]},
             {"say": "Lamport adds that a leader election must use randomness or real time. In the lab, that is the timeout and the random wait.",
              "mark": ["dice"], "line": [0, 1, 2, 3, 4]},
             {"say": "From 60 ms, each run decided, in 4.7 to 10.7 rounds on average.",
              "voice": "From sixty milliseconds, each run decided, in four point seven to ten point seven rounds on average.",
              "mark": ["watch"], "line": [0], "set": {"watch": {"value": 0.9}}},
             {"say": "And in all 8,000 runs, no run chose two values. The time decides if you finish, never what you decide.",
              "voice": "And in all eight thousand runs, no run chose two values. The time decides if you finish, never what you decide.",
              "mark": ["book"], "notes": [["top", "8,000 runs: never two values", "mint"]]},
             {"say": "So what keeps the value safe while the clerks cancel each other?",
              "mark": ["nina"]},
         ]},
        # ================= part 4: Paxos
        {"part": 3, "title": "Each clerk writes a promise before it answers",
         "chips": ["Phase 1: prepare and promise", "Ballot 1.1", "Two notes, on disk"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "Paxos.kt: Acceptor", "lines": cut("paxos",
             "  var promised: Ballot? = null",
             "  var acceptedBallot: Ballot? = null",
             "  var acceptedValue: String? = null",
             "  fun onPrepare(m: Prepare): Message {",
             "    if (p != null && m.ballot < p)",
             "      return Reject(m.ballot, p)",
             "    promised = m.ballot",
             "    return Promise(m.ballot, ...)")},
         "beats": [
             {"say": "Leslie Lamport's Paxos has two roles. Ben and Nina are proposers, and the three branch clerks are acceptors, who vote.",
              "voice": "Leslie Lamport's Paxos has two roles. Ben and Nina are proposers, and the three branch clerks are acceptors, who vote.",
              "mark": ["ben"], "notes": [["top", "proposers and acceptors", "plain"]]},
             {"say": "Line 8 is payment `pay-77`. Ben wants it captured, and Nina wants it voided.",
              "voice": "Line eight is payment pay seventy-seven. Ben wants it captured, and Nina wants it voided.",
              "mark": ["book"]},
             {"say": "Each branch clerk keeps two notes on disk: the highest ballot promised, and the last proposal accepted.",
              "mark": ["b1"], "line": [0, 1, 2], "notes": [["left", "two notes, on disk", "sand"]]},
             {"say": "Phase one: Ben sends prepare with ballot 1.1. The ballot is round 1 of proposer 1, and no other proposer uses it.",
              "voice": "Phase one: Ben sends prepare with ballot one point one. The ballot is round one of proposer one, and no other proposer uses it.",
              "mark": ["ben"], "line": [3], "move": to_all("ben", "msg")},
             {"say": "Each clerk that promised nothing higher writes 1.1 on disk. Then it answers with its last accepted proposal.",
              "voice": "Each clerk that promised nothing higher writes one point one on disk. Then it answers with its last accepted proposal.",
              "mark": ["b2"], "line": [6, 7], "set": signs("1.1", "1.1", "1.1"), "move": to_all("ben", "back", 0, True)},
             {"say": "A clerk that promised a higher ballot rejects the call.",
              "line": [4, 5], "set": signs("1.1", "1.1", "1.1")},
         ]},
        {"part": 3, "title": "A majority accepts capture, so capture is chosen",
         "chips": ["Phase 2: accept", "The value of the highest ballot", "Chosen at a majority"],
         "show": BASE + ["ben"], "set": signs("1.1", "1.1", "1.1"), "links": only("ben"),
         "code": {"title": "Paxos.kt", "lines": cut("paxos",
             "fun chooseValue(own: String,",
             "  promises: Collection<Promise>): String =",
             "  promises.filter { it.accepted != null }",
             "    .maxByOrNull { it.accepted!! }",
             "    ?.value ?: own",
             "  accepts += from",
             "  if (accepts.size < majority) return null",
             "  decided = proposed")},
         "beats": [
             {"say": "With promises from a majority, Ben chooses the value. He takes the value of the highest accepted proposal in the answers.",
              "mark": ["ben"], "line": [0, 1, 2, 3, 4]},
             {"say": "No clerk accepted a value yet, so Ben can use his own value: capture.",
              "line": [4], "notes": [["top", "no value yet: his own", "plain"]]},
             {"say": "Phase two: Ben sends accept, ballot 1.1, capture. An acceptor accepts unless it promised a higher ballot.",
              "voice": "Phase two: Ben sends accept, ballot one point one, capture. An acceptor accepts unless it promised a higher ballot.",
              "mark": ["ben"], "move": [["ben-b1", "msg", 0], ["ben-b2", "msg", 250]]},
             {"say": "Branches 1 and 2 accept. A majority accepted one value under one ballot, so capture is chosen.",
              "voice": "Branches one and two accept. A majority accepted one value under one ballot, so capture is chosen.",
              "mark": ["b1", "b2"], "line": [5, 6, 7], "set": signs("1.1 cap", "1.1 cap", "1.1"),
              "notes": [["top", "a majority: capture is chosen", "mint"]]},
             {"say": "Then Ben crashes, before he tells anyone. Nobody knows the decision yet.",
              "mark": ["ben"], "dim": ["ben"], "set": signs("1.1 cap", "1.1 cap", "1.1")},
         ]},
        {"part": 3, "title": "Two majorities share a clerk, and the value stays",
         "chips": ["Ballot 2.2 beats 1.1", "Branch 2 is in both majorities", "Nina proposes capture"],
         "show": BASE + ["nina"], "set": signs("1.1 cap", "1.1 cap", "1.1"), "links": only("nina"),
         "code": {"title": "Paxos.kt: Proposer.onPromise", "lines": cut("paxos",
             "fun onPromise(from: Int, m: Promise, ...)",
             "  promises[from] = m",
             "  if (promises.size < majority) return null",
             "  val v = choose(value, promises.values)",
             "  proposed = v",
             "  return Accept(ballot, v)")},
         "beats": [
             {"say": "Nina takes over with ballot 2.2, round 2 of proposer 2, which beats 1.1. She wants voided.",
              "voice": "Nina takes over with ballot two point two, round two of proposer two, which beats one point one. She wants voided.",
              "mark": ["nina"], "move": [["nina-b2", "msg", 0], ["nina-b3", "msg", 250]],
              "notes": [["top", "ballot 2.2 beats 1.1", "plain"]]},
             {"say": "Branches 2 and 3 promise 2.2. Branch 2 also reports its last accepted proposal: 1.1, capture.",
              "voice": "Branches two and three promise two point two. Branch two also reports its last accepted proposal: one point one, capture.",
              "mark": ["b2"], "line": [1, 2], "set": signs("1.1 cap", "2.2 cap", "2.2"),
              "move": [["nina-b2", "back", 0, "back"], ["nina-b3", "back", 250, "back"]]},
             {"say": "Any two majorities of three clerks share at least one clerk. Here, branch 2 is in both.",
              "voice": "Any two majorities of three clerks share at least one clerk. Here, branch two is in both.",
              "mark": ["b2"], "set": signs("1.1 cap", "2.2 cap", "2.2"), "notes": [["right", "the shared clerk", "mint"]]},
             {"say": "The rule of the highest ballot makes Nina propose capture, not voided. The chosen value stays chosen.",
              "mark": ["nina"], "line": [3, 4, 5], "set": signs("1.1 cap", "2.2 cap", "2.2 cap"),
              "move": [["nina-b2", "msg", 0], ["nina-b3", "msg", 250]]},
         ]},
        {"part": 3, "title": "The proof is one shared clerk",
         "chips": ["\"Paxos Made Simple\"", "Accept, crash, prepare", "The promise carries the value"],
         "flat": {"svg": SEQ_PAXOS},
         "beats": [
             {"say": "Here is the same order as a sequence diagram. Ben sends accept for capture to two branches.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The branches accept, and Ben crashes.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Nina sends prepare with ballot 2.2. Her majority must include branch 1 or branch 2.",
              "voice": "Nina sends prepare with ballot two point two. Her majority must include branch one or branch two.",
              "n": 5, "hi": ["m4"]},
             {"say": "Branch 2 promises, and its promise carries 1.1, capture.",
              "voice": "Branch two promises, and its promise carries one point one, capture.",
              "n": 6, "hi": ["m5"]},
             {"say": "`chooseValue` picks capture, and Nina sends accept 2.2 for capture. Lamport gives this proof in \"Paxos Made Simple\".",
              "voice": "Choose value picks capture, and Nina sends accept two point two for capture. Lamport gives this proof in Paxos Made Simple.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 3, "title": "Skip the rule or the disk: two values",
         "chips": ["`PaxosDemo`: 500 runs a line", "Lost and repeated messages", "114 and 36 runs: two values"],
         "show": BASE + ["nina"], "set": signs("1.1 cap", "2.2 cap", "2.2 cap"), "links": only("nina"),
         "code": {"title": "Output of PaxosDemo", "lines": cut("run_paxos",
             "3 proposers (capture, void, refund), ...",
             "20% of messages lost, 10% duplicated,",
             "Paxos as written",
             "  ... two different values were chosen: 0",
             "proposers ignore the promises ...",
             "  ... two different values were chosen: 114",
             "acceptors forget their promises ...",
             "  ... two different values were chosen: 36")},
         "beats": [
             {"say": "The lab attacks Paxos: three proposers, five acceptors, 20 percent of messages lost, and 10 percent sent two times.",
              "voice": "The lab attacks Paxos: three proposers, five acceptors, twenty percent of messages lost, and ten percent sent two times.",
              "line": [0, 1]},
             {"say": "Up to two acceptors are down at a time, and each line is 500 seeded runs. Make a guess first.",
              "voice": "Up to two acceptors are down at a time, and each line is five hundred seeded runs. Make a guess first.",
              "mark": ["b1"]},
             {"say": "Paxos as written: 0 runs chose two values.",
              "voice": "Paxos as written: zero runs chose two values.",
              "mark": ["b2"], "line": [2, 3], "notes": [["top", "as written: 0", "mint"]]},
             {"say": "Proposers that ignore the promises and push their own value: 114 runs chose two values.",
              "voice": "Proposers that ignore the promises and push their own value: one hundred fourteen runs chose two values.",
              "mark": ["nina"], "line": [4, 5], "notes": [["top", "no rule: 114", "danger"]]},
             {"say": "Acceptors that forget their promises on a restart: 36 runs. That is a promise sent before the write to disk.",
              "voice": "Acceptors that forget their promises on a restart: thirty-six runs. That is a promise sent before the write to disk.",
              "mark": ["b2"], "line": [6, 7], "set": signs("1.1 cap", "", "2.2 cap", o2={"bad": True}),
              "notes": [["top", "no disk: 36", "danger"]]},
         ]},
        {"part": 3, "title": "A stable leader skips phase one",
         "chips": ["Multi-Paxos", "Phase 2 for each command", "A noop fills each gap"],
         "show": BASE + ["ben"], "set": signs("2.2 cap", "2.2 cap", "2.2 cap"), "links": only("ben"),
         "code": {"title": "LogRegister.kt and the tests", "lines": cut("log run_solutionTest",
             "Making the sequencer fault tolerant is",
             "consensus, one",
             "Paxos instance per log slot (Multi-Paxos),",
             "or Raft.",
             "",
             "... decides in two round trips() PASSED")},
         "beats": [
             {"say": "One decision takes two round trips. A real notebook needs many lines, so a real system runs Multi-Paxos.",
              "mark": ["book"], "line": [5], "set": {"book": {"rows": 6, "fresh": True}}},
             {"say": "A stable leader runs phase one one time, for all later lines. Each new command then needs phase two only.",
              "mark": ["ben"], "move": [["ben-b1", "msg", 0], ["ben-b2", "msg", 250], ["ben-b3", "msg", 500]],
              "notes": [["top", "Multi-Paxos: phase 2 only", "mint"]]},
             {"say": "A new leader fills each gap with a noop command, a line that changes nothing.",
              "mark": ["book"]},
             {"say": "In the lab, the fixed sequencer is the weak point. One Paxos instance for each line of the log fixes it.",
              "mark": ["b3"], "line": [0, 1, 2, 3]},
             {"say": "Google's lock service Chubby runs on Multi-Paxos. What does all this safety cost?",
              "mark": ["ben"]},
         ]},
        # ================= part 5: what consensus costs
        {"part": 4, "title": "Three clerks survive one crash; four do too",
         "chips": ["2f + 1 nodes", "A fourth buys nothing", "No majority, no decision"],
         "show": BASE + ["ben"], "set": EIGHT, "links": only("ben"),
         "beats": [
             {"say": "Each step needs a majority that runs. To survive f crashed clerks, you need 2f + 1 clerks.",
              "voice": "Each step needs a majority that runs. To survive F crashed clerks, you need two F plus one clerks.",
              "mark": ["b1", "b2"], "notes": [["top", "2f + 1 clerks", "plain"]]},
             {"say": "Three survive one crash, and five survive two.",
              "mark": ["b3"], "set": signs("line 8", "line 8", "line 8", o3={"sleep": True})},
             {"say": "A fourth clerk buys nothing. A majority of four is three, so four clerks still survive only one crash.",
              "mark": ["ben"], "set": signs("line 8", "line 8", "line 8", o3={"sleep": True})},
             {"say": "In a partition, the side with no majority decides nothing.",
              "mark": ["b3"], "links": dict(only("ben"), **{"ben-b3": "cut"}), "set": signs("line 8", "line 8", "line 8", o3={"bad": True}),
              "notes": [["right", "no majority: no decision", "danger"]]},
         ]},
        {"part": 4, "title": "Each acceptor adds about four messages",
         "chips": ["`PaxosDemo -Pargs=cost`", "Two round trips, two disk writes", "More nodes, fewer writes"],
         "show": BASE + ["ben"], "set": EIGHT, "links": only("ben"),
         "code": {"title": "Output of PaxosDemo -Pargs=cost", "lines": cut("run_cost",
             "acceptors   messages   phase 2 only",
             "3           11.9       6",
             "5           19.9       10",
             "7           27.9       14") + [""] + cut("run_cost",
             "acceptors ... ms, whole round",
             "3 ... 22.2",
             "7 ... 22.0")},
         "beats": [
             {"say": "Each acceptor writes its promise or its accepted proposal to disk before it answers.",
              "mark": ["b2"]},
             {"say": "The lab counts the messages of one decision, with one proposer and no loss. Make a guess: do more acceptors make it slower?",
              "mark": ["ben"], "move": to_all("ben", "msg") + to_all("ben", "back", 1100, True)},
             {"say": "Three acceptors took 11.9 messages, five took 19.9, and seven took 27.9.",
              "voice": "Three acceptors took eleven point nine messages, five took nineteen point nine, and seven took twenty-seven point nine.",
              "line": [1, 2, 3], "notes": [["top", "3: 11.9, 7: 27.9 messages", "plain"]]},
             {"say": "Phase two alone takes half the messages. The time stayed at about 22 ms, because the simulation has no disks.",
              "voice": "Phase two alone takes half the messages. The time stayed at about twenty-two milliseconds, because the simulation has no disks.",
              "line": [5, 6, 7]},
         ]},
        {"part": 4, "title": "More servers, fewer writes, and a timeout to choose",
         "chips": ["ZooKeeper, 3 to 13 servers", "Reads grow, and can be stale", "A timeout cuts both ways"],
         "show": BASE + ["ben", "watch"], "set": EIGHT, "links": only("ben"),
         "code": {"title": "ZooKeeper paper, Table 1 (a source)", "lines": cut("text",
             "| Servers | 3 | 5 | ... | 13 |",
             "| Writes a second | 21,000 | ... | 8,000 |",
             "| Reads a second | 87,000 | ... | 460,000 |")},
         "beats": [
             {"say": "On real servers, each extra node is more work for the leader on each write.",
              "mark": ["ben"]},
             {"say": "The ZooKeeper paper measured 21,000 writes a second with 3 servers, and 8,000 with 13.",
              "voice": "The ZooKeeper paper measured twenty-one thousand writes a second with three servers, and eight thousand with thirteen.",
              "mark": ["book"], "line": [0, 1], "notes": [["top", "writes: 21,000, then 8,000", "danger"]]},
             {"say": "Reads went from 87,000 to 460,000, because each server answers reads from its own copy. So those reads can be stale.",
              "voice": "Reads went from eighty-seven thousand to four hundred sixty thousand, because each server answers reads from its own copy. So those reads can be stale.",
              "mark": ["b1", "b2"], "line": [2]},
             {"say": "The last cost is the timeout. A long one makes a dead leader a long outage.",
              "mark": ["watch"], "set": {"watch": {"value": 0.9}}},
             {"say": "A short one makes slow round trips look like failures, as the 20 ms timeout showed.",
              "voice": "A short one makes slow round trips look like failures, as the twenty millisecond timeout showed.",
              "mark": ["watch"], "set": {"watch": {"value": 0.2}}, "notes": [["top", "long: outage. Short: false alarms", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "17 tests fail, then pass", "Seeded runs"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box4 run_paxos",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.cons.l03.*'",
             "17 tests completed, 17 failed",
             "labs/sim/src/main/kotlin/sfz/cons/l03/Paxos.kt",
             "labs/sim/src/main/kotlin/sfz/cons/l03/LogRegister.kt",
             "PaxosTest > two proposers learn the same value() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo -Pmain=sfz.cons.l03.demo.PaxosDemoKt -q",
             "Paxos as written",
             "  runs where two different values were chosen: 0",
             "proposers ignore the promises and push their own value",
             "  runs where two different values were chosen: 114")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "At the start, all 17 tests fail.",
              "voice": "At the start, all seventeen tests fail.",
              "line": [2]},
             {"say": "Write the acceptor, the value rule and the proposer in `Paxos.kt`. Then write the replica and `propose` in `LogRegister.kt`.",
              "voice": "Write the acceptor, the value rule and the proposer in the Paxos file. Then write the replica and propose in the log register file.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 17 tests passed in two seconds.",
              "voice": "Run the tests again. With the reference answer, all seventeen tests passed in two seconds.",
              "line": [5, 6]},
             {"say": "Last, run `PaxosDemo`, and predict the three counts of two values first. The runs are seeded, so you get the same numbers.",
              "voice": "Last, run the Paxos demo, and predict the three counts of two values first. The runs are seeded, so you get the same numbers.",
              "line": [7, 8, 9, 10, 11]},
         ]},
        {"part": 4, "title": "Back at the shop, one line 8 everywhere",
         "chips": ["etcd or ZooKeeper", "A lease and a fencing token", "A heartbeat is not consensus"],
         "show": BASE + ["ben"], "set": EMPTY, "links": only("ben"),
         "code": {"title": "The usual mistake", "lines": cut("text",
             "no heartbeat for 10 seconds, ...",
             "... so I am the leader now")},
         "beats": [
             {"say": "The next morning, Ben is the stable head clerk. After phase one, each new line needs one round trip to a majority.",
              "mark": ["ben"], "set": {"book": {"rows": 6, "fresh": True}, **EIGHT},
              "move": to_all("ben", "msg") + to_all("ben", "back", 1100, True),
              "notes": [["top", "the next morning", "sand"]]},
             {"say": "Each branch has the same line 8, and seat 12A has one owner.",
              "voice": "Each branch has the same line eight, and seat twelve A has one owner.",
              "mark": ["b1", "b2"], "set": EIGHT, "notes": [["top", "one line 8 everywhere", "mint"]]},
             {"say": "The usual mistake is a leader election on a heartbeat and a timeout. No heartbeat for 10 seconds, so I am the leader now.",
              "voice": "The usual mistake is a leader election on a heartbeat and a timeout. No heartbeat for ten seconds, so I am the leader now.",
              "mark": ["ben"], "line": [0, 1], "set": EIGHT},
             {"say": "In tests, the old leader is dead. In production, it was only paused, so it comes back, and two nodes act as leader.",
              "mark": ["b3"], "set": EIGHT, "notes": [["top", "a paused leader comes back", "danger"]]},
             {"say": "In your code, look for a failover that uses only a heartbeat and a timeout.",
              "mark": ["book"], "set": EIGHT, "notes": [["top", "look for your failover", "sand"]]},
             {"say": "Replace it with a lease from etcd or ZooKeeper, and stamp each write with its fencing token.",
              "mark": ["ben"], "set": EIGHT},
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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "booking", "something", "fencing"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for s in STORY["steps"] if s.get("code") or (s.get("flat") or {}).get("code"))
    flat = sum(1 for s in STORY["steps"] if s.get("flat"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps ({code} with code, {flat} flat), {words} spoken words, "
          f"about {words / 150:.1f} min")
