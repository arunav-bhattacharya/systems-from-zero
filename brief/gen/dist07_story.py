#!/usr/bin/env python3
"""The story video of dist-07, "System models: crashes, lies, safety and liveness": writes content/story/dist-07.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist07_stage.py): the same club room, the same
members Anna, Ben and Nina, the same ballot box, register and clock, and it plays alone.

The plan:
- The place: your club room, on the evening that the club elects its chair with paper ballots. A winner needs 2 of the 3 votes (the election of n1, n2 and n3 for term 1).
- The people: Anna and Nina, the two candidates (n1 and n3), and Ben, who votes for the first one who asks (n2). Later an unnamed fourth member joins.
- The stake: two chairs. Anna gets Ben's vote, faints, forgets her vote and votes for Nina, so both win (the explorer: two leaders after 6 steps).
- Steps 1 to 6 (part 1): the club and the guess; the argument "two chairs need 4 votes" and its hidden assumption; Anna faints and votes again (recover keeps only the disk); a sequence diagram of the 6 steps of the explorer; the three system models (NodeModel); the vote on disk before the reply (castVote, 268 states), Raft votedFor, and the NATS cost (131,418 of 930,005 lost).
- Steps 7 to 9 (part 2): safety (one leader in each state, oneLeader, the moment that nothing undoes); Ben goes home and the count never ends: liveness (someoneWon, 144 states, 5 stuck); the full output of ExploreDemo, the design rule, and a deadline is safety.
- Steps 10 to 13 (part 3): a timeout for a new round and no clock on the wall: dead or slow; the three timing models, FLP 1985 and partial synchrony 1988; Raft's random 150 to 300 ms, a wrong timeout costs a round; Cloudflare on November 2, 2020: etcd stalled, read-only, and stayed correct.
- Steps 14 to 16 (part 4): Nina, the chair, sends a verdict, and a Byzantine node lies; a sequence diagram of the two worlds that Anna cannot tell apart (3 nodes: each tie rule broke in 16 rounds); a fourth member: 40 rounds held, 3f + 1, decide, PBFT 3%, the same bug four times.
- Steps 17 to 19 (part 5): honest machines tell small lies (0.031% SSD, 1.4% HDD, mercurial cores), a check number on each register line (CRC-32C); the three damages of pay-7731 (a word swap passes the Internet checksum); a wrong amount at the source passes both, and validate catches it.
- Steps 20 and 21: how to do it on your computer (20 tests fail, then pass; ExploreDemo); the return.
- The first fix that fails: tick the register after the ballot goes in (the vote on disk after the reply). Anna can faint between the two, and the explorer broke it after 6 steps too.
- The turn: name the faults first. The tick goes in before the ballot (the vote on disk before the reply), a timeout may only cost a round, one liar needs four members, and each register line carries a check number plus a check of its meaning.
- The real thing: Election.kt (recover, castVote, oneLeader), Explorer.kt (explore), Generals.kt (decide), ChecksumDemo.kt (internetChecksum, crc32c, validate) and the measured output of the three demos and of the tests, in code panels and two sequence diagrams.
- The cost or the limit: a timeout costs one more round, and a stall is the price of safety; Byzantine tolerance needs 3f + 1 nodes and fails when each copy runs the same bug; a checksum guards the bytes and not the sum.
- The return: the next election evening, Anna reads her tick after she faints, and the club has one chair. In your code, look for state that a node promised and keeps only in memory, and for a reply before the write reaches the disk.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist07_stage import STAGE         # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-07"
LESSON = json.loads((ROOT / "content/lessons/dist-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {}) or {}
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "elec": (LAB / "solution/kotlin/sfz/dist/l07/Election.kt").read_text(),
    "expl": (LAB / "solution/kotlin/sfz/dist/l07/Explorer.kt").read_text(),
    "gen": (LAB / "solution/kotlin/sfz/dist/l07/Generals.kt").read_text(),
    "chk": (LAB / "demo/kotlin/sfz/dist/l07/demo/ChecksumDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))) + "\n" + json.dumps(LESSON["lab"]),
    # the commands that gave the measured output in brief/gen/runs/dist-07/
    "task": ("cd labs && ./gradlew :sim:test --tests 'sfz.dist.l07.*'\n"
             "./gradlew :sim:solutionTest --tests 'sfz.dist.l07.*'"),
}
for f in RUN.glob("*.txt"):   # the measured output of the demos and the tests, on the test Mac
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


AX, NX, BX, FX = "ax", "nx", "bx", "fx"
ALL = ["box", "anna", "nina", "ben", "register"]
NOF = {FX: "hide"}
REG3 = {"register": {"rows": 3}}

things = json.loads(json.dumps(STAGE["things"]))
things["clock"]["at"] = [-8, 8]   # one cell further back than the stage: its name stays clear of the ballot box

SEQ_TRACE = seq(["Anna (n1)", "Ben (n2)", "Nina (n3)"], [
    {"from": "Anna (n1)", "to": "Ben (n2)", "label": "1. n1 asks n2"},
    {"from": "Ben (n2)", "to": "Anna (n1)", "label": "2. n2's vote", "kind": "reply"},
    {"from": "Anna (n1)", "to": "Anna (n1)", "label": "3. crash"},
    {"from": "Anna (n1)", "to": "Anna (n1)", "label": "4. restart"},
    {"from": "Nina (n3)", "to": "Anna (n1)", "label": "5. n3 asks n1"},
    {"from": "Anna (n1)", "to": "Nina (n3)", "label": "6. n1's vote", "kind": "reply"},
], label="The shortest run that breaks the election: a vote, a crash, a restart, a second vote")

SEQ_WORLDS = seq(["Anna", "Nina (leader)", "Ben"], [
    {"from": "Nina (leader)", "to": "Anna", "label": "A: APPROVE"},
    {"from": "Nina (leader)", "to": "Ben", "label": "A: APPROVE"},
    {"from": "Ben", "to": "Anna", "label": "A: DECLINE (a lie)"},
    {"from": "Nina (leader)", "to": "Anna", "label": "B: APPROVE (a lie)"},
    {"from": "Nina (leader)", "to": "Ben", "label": "B: DECLINE"},
    {"from": "Ben", "to": "Anna", "label": "B: DECLINE"},
], label="Two worlds: in A, Ben lies; in B, the leader lies. Anna hears the same in both")

STORY = {
    "slug": "dist-07", "lesson": "dist-07", "section": 0,
    "title": "One club, one chair: name the faults before you trust the proof",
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
        # ================= part 1: a proof holds only for its faults
        {"part": 0, "title": "Three members, two candidates, one chair",
         "chips": ["Three nodes elect a leader", "A winner needs 2 of 3 votes", "Two chairs must be impossible"],
         "show": ALL, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "class Election(",
             "    val size: Int = 3,",
             "    val model: NodeModel,",
             "    val persist: Persist,",
             ") {",
             "  ...listOf(names.first(), names.last())",
             "  val majority: Int = size / 2 + 1")},
         "beats": [
             {"say": "It is election evening at your club. The members choose a chair with paper ballots.",
              "mark": ["box"], "notes": [["top", "election evening: one chair", "sand"]]},
             {"say": "Anna and Nina stand for chair. Ben votes for the first one who asks, and he refuses each later one.",
              "mark": ["ben"], "notes": [["left", "Anna: a candidate", "sand"], ["right", "Nina: a candidate", "sand"]]},
             {"say": "Each candidate votes for herself and asks the others. A candidate with 2 of the 3 votes wins.",
              "voice": "Each candidate votes for herself and asks the others. A candidate with two of the three votes wins.",
              "mark": ["anna", "nina"], "move": [[AX, "msg", 0], [NX, "msg", 300]],
              "notes": [["top", "needs 2 of 3 votes", "plain"]]},
             {"say": "In the code, a member is a node. Anna is `n1`, Ben is `n2`, and Nina is `n3`.",
              "voice": "In the code, a member is a node. Anna is N one, Ben is N two, and Nina is N three.",
              "mark": ["anna", "nina"], "line": [0, 1, 5, 6]},
             {"say": "Make a guess: can the club end the evening with two chairs?",
              "mark": ["box"]},
         ]},
        {"part": 0, "title": "Two chairs need four votes, and three exist",
         "chips": ["Each node votes one time", "3 votes; two winners need 4", "One assumption nobody wrote"],
         "show": ALL, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "is RequestVote -> {",
             "    val voter = w.node(m.to)",
             "    if (voter.memVote != null) {",
             "        w.copy(network = rest) ...",
             "    } else {",
             "  w.with(castVote(voter, m.from, persist))")},
         "beats": [
             {"say": "Here is the argument. Each member votes one time, so the club has three votes.",
              "mark": ["box"], "notes": [["top", "three members, three votes", "plain"]]},
             {"say": "Two chairs need four votes. So at most one chair wins, in any order of ballots.",
              "mark": ["box"], "notes": [["top", "two chairs need 4 votes", "mint"]]},
             {"say": "In the code, a node refuses each request after its first vote.",
              "mark": ["ben"], "line": [0, 1, 2, 3]},
             {"say": "The argument hides one assumption: a member who faints casts no more votes. Nobody wrote it down.",
              "mark": ["anna"], "notes": [["left", "hidden: a faint, no vote", "danger"]]},
             {"say": "What if a member faints, and then wakes up?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "Anna faints, forgets her vote, and votes again",
         "chips": ["The vote lives in memory only", "`n1` restarts with empty memory", "Two leaders after 6 steps"],
         "show": ALL, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "fun recover(node: Node): Node =",
             "  node.copy(up = true, ...",
             "    memVote = node.diskVote, ...",
             "    votes = emptySet())")},
         "beats": [
             {"say": "Anna votes for herself, and the ballot of Ben reaches Anna. She has two votes, so Anna wins.",
              "mark": ["anna"], "move": [[BX, "msg", 0], [AX, "msg", 800, "back"]],
              "notes": [["left", "Anna: 2 votes, a chair", "plain"]]},
             {"say": "Then Anna faints. When she wakes up, she forgets that she voted.",
              "mark": ["anna"], "dim": ["anna"]},
             {"say": "Nina asks Anna for her vote. Anna sees no vote in her memory, so she votes for Nina.",
              "mark": ["anna"], "move": [[NX, "msg", 0], [AX, "msg", 700, "back"], [AX, "msg", 1500], [NX, "msg", 2200, "back"]]},
             {"say": "Now Nina also has two votes. The club has two chairs.",
              "mark": ["nina"], "notes": [["top", "two chairs", "danger"]]},
             {"say": "In the code, a restart keeps only the disk. Here `recover` copies the vote from the disk, and the disk holds no vote.",
              "voice": "In the code, a restart keeps only the disk. Here, recover copies the vote from the disk, and the disk holds no vote.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "notes": [["left", "restart: only the disk stays", "plain"]]},
         ]},
        {"part": 0, "title": "The explorer found the break in six steps",
         "chips": ["`ExploreDemo` tries each order", "Crash-recovery, vote in memory", "Winners: `n1` and `n3`"],
         "flat": {"svg": SEQ_TRACE},
         "code": {"title": "Output of ExploreDemo", "lines": cut("run_ExploreDemo box1",
             "   1. n1 asks n2 for its vote",
             "   2. n2's vote reaches n1",
             "   3. n1 crashes",
             "   4. n1 restarts",
             "   5. n3 asks n1 for its vote",
             "   6. n1's vote reaches n3",
             "  winners of the term: n1 and n3")},
         "beats": [
             {"say": "The lab has an explorer. It tries each order of messages, with one crash at each possible moment.",
              "n": 0},
             {"say": "Step one: Anna asks Ben. Step two: the vote of Ben reaches Anna.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1]},
             {"say": "Steps three and four: Anna crashes, and she restarts with empty memory.",
              "n": 4, "hi": ["m2", "m3"], "line": [2, 3]},
             {"say": "Steps five and six: Nina asks Anna, and Anna gives her vote to Nina.",
              "n": 6, "hi": ["m4", "m5"], "line": [4, 5]},
             {"say": "The term has two winners, and no line of the argument was wrong. The fault was not in its list.",
              "n": 6, "line": [6]},
         ]},
        {"part": 0, "title": "The list of faults is the system model",
         "chips": ["Crash-stop, crash-recovery, Byzantine", "Real machines restart", "A proof covers only its list"],
         "show": ALL, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "enum class NodeModel {",
             "    /** A crashed node never comes back. */",
             "    CRASH_STOP,",
             "    CRASH_RECOVERY,",
             "}")},
         "beats": [
             {"say": "That list of faults is the system model. For nodes, three models are common.",
              "mark": ["box"], "notes": [["top", "the system model", "sand"]]},
             {"say": "Crash-stop: a node works until it stops, and it never comes back.",
              "mark": ["ben"], "dim": ["ben"], "line": [0, 1, 2]},
             {"say": "Crash-recovery: a node can stop and start again. The disk survives, and the memory is gone.",
              "mark": ["anna"], "line": [3], "notes": [["left", "disk stays, memory goes", "plain"]]},
             {"say": "Byzantine: a node can do anything, also send false messages.",
              "mark": ["nina"], "notes": [["right", "Byzantine: anything, also lies", "danger"]]},
             {"say": "Real machines restart, so crash-recovery is the model to use. And that model shows the fix.",
              "mark": ["register"]},
         ]},
        {"part": 0, "title": "A tick in the register before the ballot",
         "chips": ["`votedFor` on disk before the reply", "After the reply: broken in 6 steps",
                   "Before the reply: 268 states, one leader"],
         "show": ALL, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "fun castVote(node: Node, ...",
             "  Persist.NEVER ->",
             "    node.copy(memVote = candidate)",
             "  Persist.AFTER_REPLY -> ...",
             "  // the reply leaves before the disk write",
             "  Persist.BEFORE_REPLY -> node.copy(",
             "  memVote = candidate, diskVote = candidate)",
             "  // on disk first, then the reply")},
         "beats": [
             {"say": "So each member ticks the register before the ballot goes in. The Raft paper asks the same of `votedFor`.",
              "voice": "So each member ticks the register before the ballot goes in. The Raft paper asks the same of voted for.",
              "mark": ["register"], "set": REG3, "line": [5, 6, 7], "notes": [["top", "tick first, then the ballot", "mint"]]},
             {"say": "A first fix fails: a tick after the ballot. Anna can faint between the ballot and the tick.",
              "mark": ["anna"], "line": [3, 4], "notes": [["left", "tick after: still two chairs", "danger"]]},
             {"say": "In the code, the explorer broke that version after 6 steps too. The vote on disk before the reply kept one leader in all 268 states.",
              "voice": "In the code, the explorer broke that version after six steps too. The vote on disk before the reply kept one leader in all two hundred sixty-eight states.",
              "mark": ["register"], "line": [5, 6], "notes": [["top", "before the reply: 268 states", "mint"]]},
             {"say": "Jepsen found the cost of a late write in NATS. It wrote to disk only once each two minutes.",
              "voice": "Jepsen found the cost of a late write in N A T S. It wrote to disk only once each two minutes.",
              "mark": ["register"]},
             {"say": "A simulated power failure lost 131,418 of 930,005 confirmed messages.",
              "voice": "A simulated power failure lost one hundred thirty-one thousand four hundred eighteen of nine hundred thirty thousand five confirmed messages.",
              "mark": ["register"], "notes": [["top", "NATS: 131,418 messages lost", "danger"]]},
         ]},
        # ================= part 2: safety and liveness
        {"part": 1, "title": "One chair in each run: that is safety",
         "chips": ["Safety: nothing bad ever happens", "One leader in all 268 states", "A second leader cannot be undone"],
         "show": ALL, "set": REG3, "links": NOF,
         "code": {"title": "Election.kt and Explorer.kt", "lines": cut("elec expl",
             "fun oneLeader(w: World): Boolean =",
             "    w.elected.size <= 1",
             "if (!invariant(s)) return Exploration(")},
         "beats": [
             {"say": "With the register, the club never gets a second chair. That promise is a safety property: nothing bad ever happens.",
              "mark": ["register"], "notes": [["top", "safety: nothing bad happens", "mint"]]},
             {"say": "In the code, the safety rule is one leader, and the explorer checks it in each state.",
              "mark": ["box"], "line": [0, 1, 2]},
             {"say": "Payments have safety promises too. One tap never charges a card two times, and a balance never goes below zero.",
              "mark": ["box"], "notes": [["top", "one tap, one charge", "plain"]]},
             {"say": "When safety breaks, you can point at the moment: the second chair won at step 6.",
              "voice": "When safety breaks, you can point at the moment: the second chair won at step six.",
              "mark": ["nina"]},
             {"say": "Nothing after that moment undoes it, because the second chair can act at once.",
              "mark": ["nina"], "notes": [["right", "nothing undoes it", "danger"]]},
         ]},
        {"part": 1, "title": "Ben goes home, and the count never ends",
         "chips": ["Liveness: a good end, in the end", "Crash-stop: 144 states, 5 stuck", "Nobody wins, and no rule breaks"],
         "show": ALL, "set": REG3, "links": NOF,
         "code": {"title": "Election.kt and Explorer.kt", "lines": cut("elec expl",
             "fun someoneWon(w: World): Boolean =",
             "    w.elected.isNotEmpty()",
             "if (steps.isEmpty() && !done(s)) stuck++")},
         "beats": [
             {"say": "Another evening, Ben goes home before he votes. Anna and Nina each wait for his ballot forever.",
              "mark": ["ben"], "dim": ["ben"], "move": [[AX, "msg", 0], [NX, "msg", 300]],
              "notes": [["left", "Anna waits", "plain"], ["right", "Nina waits", "plain"]]},
             {"say": "Nobody wins, and no rule breaks. The club misses a different kind of promise.",
              "mark": ["box"], "dim": ["ben"]},
             {"say": "A liveness property says that something good happens in the end. Here, the good thing is a chair.",
              "mark": ["box"], "dim": ["ben"], "line": [0, 1], "notes": [["top", "liveness: a good end", "sand"]]},
             {"say": "In the code, a stuck state has no next step and no winner. Crash-stop had 144 states, and 5 were stuck.",
              "voice": "In the code, a stuck state has no next step and no winner. Crash-stop had one hundred forty-four states, and five were stuck.",
              "mark": ["anna", "nina"], "dim": ["ben"], "line": [2], "notes": [["top", "5 of 144 states stuck", "danger"]]},
             {"say": "A stuck count can still end later. Eventual consistency is a liveness property too, so alone it says nothing about a read now.",
              "mark": ["box"], "dim": ["ben"]},
         ]},
        {"part": 1, "title": "Safety holds in each run; liveness needs conditions",
         "chips": ["`ExploreDemo`, five models", "Even the fix: 2 stuck states", "A deadline is safety"],
         "flat": {"code": {"title": "Output of ExploreDemo", "lines": cut("run_ExploreDemo box1",
             "model           vote stored           states   stuck",
             "no crashes      memory only               36       0  yes",
             "crash-stop      memory only              144       5  yes",
             "crash-recovery  memory only                -       -  NO...",
             "crash-recovery  disk, after reply          -       -  NO...",
             "crash-recovery  disk, before reply        268       2  yes")}},
         "beats": [
             {"say": "Here is the full output of the explorer. Look at the column of stuck states.",
              "line": [0]},
             {"say": "Crash-stop never had two leaders, but five of its states were stuck.",
              "line": [2]},
             {"say": "Even the fixed election had two stuck states of two hundred sixty-eight. In both, a candidate restarted and lost its tally.",
              "line": [5]},
             {"say": "So safety must hold in each run that the model allows. Liveness can depend on conditions that you name, such as a majority that is up.",
              "line": [3, 4, 5]},
             {"say": "A deadline is safety too: a nightly job due by six in the morning breaks at one moment. So what gives the stuck club a second try?",
              "line": [2]},
         ]},
        # ================= part 3: timing models, FLP and timeouts
        {"part": 2, "title": "Dead or slow: no member can tell",
         "chips": ["A timeout starts a new round", "No shared clock on the wall", "A timeout is a bet about time"],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "beats": [
             {"say": "The fix for a stuck count is a timeout. A member who waits too long starts a new round, with new votes.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "notes": [["top", "a timeout: a new round", "plain"]]},
             {"say": "Each member still votes one time in each round, so safety stays.",
              "mark": ["register"], "set": {"clock": {"ringing": False}}},
             {"say": "But in the club, everybody sees the clock on the wall. Nodes have no such clock.",
              "mark": ["clock"], "notes": [["top", "no clock on the wall", "danger"]]},
             {"say": "Ben does not answer. Anna cannot tell if he went home or if he is only slow.",
              "mark": ["ben"], "dim": ["ben"], "move": [[AX, "msg", 0]], "notes": [["left", "dead or slow?", "danger"]]},
             {"say": "So a timeout is a bet about time. The timing model of the system says if that bet is allowed.",
              "mark": ["clock"]},
         ]},
        {"part": 2, "title": "Three timing models, and what each allows",
         "chips": ["Synchronous, asynchronous, partial", "FLP, 1985", "Timeouts only for progress"],
         "flat": {"code": {"title": "The timing models", "lines": cut("text",
             "Synchronous",
             "  Known limits on delay, pauses and clock drift",
             "  A missed reply proves a crash",
             "Asynchronous",
             "  No limits and no clocks",
             "  No timeout at all",
             "Partially synchronous",
             "  Limits that hold most of the time...",
             "  Timeouts for progress, never for safety")}},
         "beats": [
             {"say": "The timing model says how long a message takes, how long a process stops, and how far a clock drifts.",
              "line": []},
             {"say": "In the synchronous model, the limits are known, so a missed reply proves a crash. Queues and long pauses break that model.",
              "line": [0, 1, 2]},
             {"say": "The asynchronous model has no limits. Fischer, Lynch and Paterson proved in 1985 that consensus can then fail to finish.",
              "voice": "The asynchronous model has no limits. Fischer, Lynch and Paterson proved in nineteen eighty-five that consensus can then fail to finish.",
              "line": [3, 4, 5]},
             {"say": "In the partially synchronous model, the limits hold most of the time. Dwork, Lynch and Stockmeyer described it in 1988.",
              "voice": "In the partially synchronous model, the limits hold most of the time. Dwork, Lynch and Stockmeyer described it in nineteen eighty-eight.",
              "line": [6, 7]},
             {"say": "There, an algorithm is safe in each run, and it makes progress once timing behaves.",
              "line": [8]},
         ]},
        {"part": 2, "title": "A wrong timeout costs a round, never a chair",
         "chips": ["Raft: a random 150 to 300 ms", "A wrong guess: one more election", "Never two leaders"],
         "callout": ["warn", "Rule", "Use a timeout only in a design that is safe without it."],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "beats": [
             {"say": "Raft is an algorithm for this model. Each node picks its election timeout at random, from 150 to 300 ms in the paper.",
              "voice": "Raft is an algorithm for this model. Each node picks its election timeout at random, from one hundred fifty to three hundred milliseconds in the paper.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "notes": [["top", "random: 150 to 300 ms", "plain"]]},
             {"say": "Anna rings too early, because Ben is only slow. She starts a new round, and the club votes again.",
              "mark": ["anna"], "move": [[AX, "msg", 0], [BX, "msg", 900, "back"]]},
             {"say": "A wrong timeout costs one more election. It never gives two leaders, because each member still votes one time in each round.",
              "mark": ["register"], "notes": [["top", "wrong timeout: one more round", "mint"]]},
             {"say": "So the rule is short. Use a timeout only in a design that is safe without it.",
              "mark": ["clock"]},
         ]},
        {"part": 2, "title": "etcd stalled for hours, and stayed correct",
         "chips": ["Cloudflare, November 2, 2020", "etcd read-only until the switch recovered", "6 hours 33 minutes of impact"],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "beats": [
             {"say": "On November 2, 2020, a switch at Cloudflare failed in part. It recovered six minutes later.",
              "voice": "On November second, twenty twenty, a switch at Cloudflare failed in part. It recovered six minutes later.",
              "mark": ["box"], "notes": [["top", "a switch failed in part", "danger"]]},
             {"say": "The etcd cluster did not elect a leader that node 1 reached. So the cluster stayed read-only until the switch recovered.",
              "voice": "The E T C D cluster did not elect a leader that node one reached. So the cluster stayed read-only until the switch recovered.",
              "mark": ["box"], "notes": [["top", "etcd: read-only", "danger"]]},
             {"say": "The API and the dashboard had 6 hours and 33 minutes of impact. The report calls it an omission fault: lost messages, not lies.",
              "voice": "The A P I and the dashboard had six hours and thirty-three minutes of impact. The report calls it an omission fault: lost messages, not lies.",
              "mark": ["box"], "notes": [["top", "an omission fault", "plain"]]},
             {"say": "The etcd cluster stalled, and it never disagreed with itself. A stall is the price of safety.",
              "voice": "The E T C D cluster stalled, and it never disagreed with itself. A stall is the price of safety.",
              "mark": ["register"], "notes": [["top", "stall: the price of safety", "mint"]]},
             {"say": "But what if a member does not only go quiet? What if a member lies?",
              "mark": ["ben"]},
         ]},
        # ================= part 4: Byzantine faults, one liar takes four
        {"part": 3, "title": "Nina sends one verdict, and somebody lies",
         "chips": ["A Byzantine node lies", "A leader and two followers", "Majority over two verdicts"],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "beats": [
             {"say": "Nina is now the chair. She decides one card payment, approve or decline, and sends her verdict to Anna and Ben.",
              "mark": ["nina"], "move": [[NX, "msg", 0], [AX, "msg", 800, "back"], [BX, "msg", 800, "back"]],
              "notes": [["right", "the verdict: APPROVE", "plain"]]},
             {"say": "Anna and Ben tell each other what Nina said. Each follower decides by majority over the two verdicts that it heard.",
              "mark": ["anna", "ben"], "move": [[AX, "msg", 0], [BX, "msg", 800, "back"]]},
             {"say": "A node that sends different answers to different nodes has a Byzantine fault. It lies.",
              "mark": ["ben"], "move": [[BX, "poison", 0], [AX, "poison", 800, "back"]],
              "notes": [["top", "Byzantine: a node that lies", "sand"]]},
             {"say": "The name comes from a paper about generals and messengers, by Lamport, Shostak and Pease, in 1982.",
              "voice": "The name comes from a paper about generals and messengers, by Lamport, Shostak and Pease, in nineteen eighty-two.",
              "mark": ["box"]},
             {"say": "Now one of the three lies. Can Anna still find the truth?",
              "mark": ["anna"]},
         ]},
        {"part": 3, "title": "Anna hears the same in both worlds",
         "chips": ["`GeneralsDemo`: each lie, each tie rule", "3 nodes: each rule broke", "16 rounds or fewer"],
         "flat": {"svg": SEQ_WORLDS},
         "code": {"title": "Output of GeneralsDemo", "lines": cut("run_GeneralsDemo box4",
             "nodes  on a tie  rounds",
             "    3  approve       16  follower 1 lies...",
             "    3  decline       16  follower 1 lies...",
             "    3  leader        16  the leader lies...")},
         "beats": [
             {"say": "World A: Nina is honest and says approve. Ben lies, and tells Anna that Nina said decline.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "World B: Nina lies. She tells Anna approve and Ben decline, and Ben passes his decline on.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "Anna hears the same in both worlds: approve from Nina, and decline from Ben.",
              "n": 6, "hi": ["m0", "m2", "m3", "m5"]},
             {"say": "In world A she must approve, and in world B she must decide as Ben does. A tie cannot tell the two worlds apart.",
              "n": 6, "hi": ["p:Anna"]},
             {"say": "The lab tries each tie rule and each lie. With three nodes, each of the three tie rules broke in sixteen rounds or fewer.",
              "n": 6, "line": [0, 1, 2, 3]},
         ]},
        {"part": 3, "title": "A fourth member lets one liar lose",
         "chips": ["f liars need 3f + 1 nodes", "4 nodes: 40 rounds held", "A bug lies the same way four times"],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "code": {"title": "Generals.kt", "lines": cut("gen",
             "fun decide(fromLeader: Verdict, ...",
             "  val approve = relayed.count { ...",
             "  val decline = relayed.size + 1 - approve",
             "    approve > decline -> Verdict.APPROVE",
             "    decline > approve -> Verdict.DECLINE",
             "    else -> when (tie) {",
             "      Tie.LEADER -> fromLeader")},
         "beats": [
             {"say": "A fourth member joins. Now each follower hears three verdicts, and one liar spoils one at most.",
              "mark": ["fourth"], "add": ["fourth"], "links": {FX: "solid"},
              "move": [[NX, "msg", 0], [FX, "msg", 800, "back"]], "notes": [["top", "4 nodes: 40 rounds held", "mint"]]},
             {"say": "With four nodes, all forty rounds kept each rule. In the code, `decide` counts the approvals and takes the majority.",
              "voice": "With four nodes, all forty rounds kept each rule. In the code, decide counts the approvals and takes the majority.",
              "mark": ["fourth"], "line": [0, 1, 2, 3, 4]},
             {"say": "With five nodes, the rule to trust the leader on a tie broke again. The honest followers split two to two.",
              "mark": ["nina"], "line": [5, 6], "notes": [["right", "5 nodes: a split", "danger"]]},
             {"say": "The rule: to survive f liars, run at least 3f + 1 nodes. For crashes only, 2f + 1 nodes are sufficient.",
              "voice": "The rule: to survive f liars, run at least three f plus one nodes. For crashes only, two f plus one nodes are sufficient.",
              "mark": ["box"], "notes": [["top", "f liars: 3f + 1", "sand"]]},
             {"say": "PBFT, from 1999, was only 3% slower than plain NFS. But each copy of a payments database runs the same code, so a bug lies the same way four times.",
              "voice": "P B F T, from nineteen ninety-nine, was only three percent slower than plain N F S. But each copy of a payments database runs the same code, so a bug lies the same way four times.",
              "mark": ["fourth"], "notes": [["top", "one bug, four liars", "danger"]]},
         ]},
        # ================= part 5: small lies, and checks that catch them
        {"part": 4, "title": "Honest machines tell small lies too",
         "chips": ["Disks return wrong bytes", "Cores compute wrong results", "A CRC-32C with each record"],
         "show": ALL + ["clock"], "set": REG3, "links": NOF,
         "code": {"title": "ChecksumDemo.kt", "lines": cut("chk",
             "import java.util.zip.CRC32C",
             "fun crc32c(data: ByteArray): Long = ...",
             "fun internetChecksum(data: ByteArray): Int {",
             "    sum += (hi shl 8) or lo")},
         "beats": [
             {"say": "Even an honest member can misread a ballot. Honest machines tell small lies too.",
              "mark": ["register"]},
             {"say": "Each year, 0.031% of SSDs returned corrupt data in the studies that TigerBeetle cites. For enterprise hard disks, it was 1.4%.",
              "voice": "Each year, zero point zero three one percent of S S Ds returned corrupt data. For enterprise hard disks, it was one point four percent.",
              "mark": ["register"], "notes": [["top", "disks: 0.031% and 1.4%", "danger"]]},
             {"say": "A few mercurial cores in several thousand machines compute wrong results, and they do not crash.",
              "mark": ["box"], "notes": [["top", "cores that compute wrong", "danger"]]},
             {"say": "So each register line gets a check number: a checksum, a short number computed from the bytes of a record.",
              "mark": ["register"], "set": {"register": {"rows": 4}}, "notes": [["top", "a check on each line", "sand"]]},
             {"say": "In the code, the check number is a CRC-32C from Java. The Internet checksum of TCP only adds 16-bit words.",
              "voice": "In the code, the check number is a C R C thirty-two C from Java. The Internet checksum of T C P only adds sixteen-bit words.",
              "mark": ["register"], "line": [0, 1, 2, 3]},
         ]},
        {"part": 4, "title": "A word swap fools the sum, not the CRC",
         "chips": ["`pay-7731`, 40.00 EUR", "A swap passes the Internet checksum", "CRC-32C catches both"],
         "show": ALL + ["clock"], "set": {"register": {"rows": 4}}, "links": NOF,
         "code": {"title": "Output of ChecksumDemo", "lines": cut("run_ChecksumDemo box5",
             "...EUR|00004000|CAPTURED   inet=3694",
             "...EUR|00005000|CAPTURED   inet=3594",
             "inet caught, crc32c caught, validation: ok",
             "...EUR|00400000|CAPTURED   inet=3694",
             "inet MISSED, crc32c caught, validation: ok",
             "...EUR|04000000|CAPTURED",
             "inet passes, crc32c passes, validation: ...",
             "amount 40000.00 is over m-cafe's limit")},
         "beats": [
             {"say": "The record `pay-7731` holds 40.00 euros for the coffee shop `m-cafe`.",
              "voice": "The record pay seven seven three one holds forty euros for the coffee shop M cafe.",
              "mark": ["register"], "line": [0]},
             {"say": "One flipped bit makes 50.00 euros. The Internet checksum and the CRC both catch it.",
              "voice": "One flipped bit makes fifty euros. The Internet checksum and the C R C both catch it.",
              "mark": ["register"], "line": [1, 2], "notes": [["left", "a bit flip: both caught", "mint"]]},
             {"say": "Two swapped words make 4,000.00 euros. The Internet checksum stays 3694, because a sum does not care about order.",
              "voice": "Two swapped words make four thousand euros. The Internet checksum stays the same, because a sum does not care about order.",
              "mark": ["register"], "line": [3, 4], "notes": [["left", "word swap: the sum missed", "danger"]]},
             {"say": "The CRC changes, and it catches the swap. The sum also covers only one hop, and not memory or disk.",
              "voice": "The C R C changes, and it catches the swap. The sum also covers only one hop, and not memory or disk.",
              "mark": ["register"], "line": [4], "notes": [["right", "word swap: CRC caught", "mint"]]},
             {"say": "Now a harder case: the amount was wrong before anyone computed a checksum.",
              "mark": ["register"], "line": [5, 6]},
         ]},
        {"part": 4, "title": "A check number guards bytes, not sums",
         "chips": ["Wrong at the source passes both", "`m-cafe` limit: 5,000.00", "A cryptographic hash for an attacker"],
         "show": ALL + ["clock"], "set": {"register": {"rows": 4}}, "links": NOF,
         "code": {"title": "ChecksumDemo.kt", "lines": cut("chk",
             "fun validate(record: String): String? {",
             "  val limit = 500_000L",
             "  currency !in setOf(\"EUR\", ...",
             "  status !in setOf(\"AUTHORIZED\", ...",
             "  cents.toLong() > limit -> ...",
             "  else -> null")},
         "beats": [
             {"say": "The wrong amount passes both checksums. Each check number describes the wrong bytes, and it describes them faithfully.",
              "mark": ["register"], "notes": [["right", "wrong at source: both pass", "danger"]]},
             {"say": "A checksum proves only that the bytes did not change after someone computed it.",
              "mark": ["register"]},
             {"say": "So check the meaning too. In the code, `validate` knows that the coffee shop never takes more than 5,000.00 euros in one payment.",
              "voice": "So check the meaning too. In the code, validate knows that the coffee shop never takes more than five thousand euros in one payment.",
              "mark": ["register"], "line": [0, 1, 4], "notes": [["right", "the limit rule caught it", "mint"]]},
             {"say": "It also refuses a currency that it does not know, and a status outside the allowed few.",
              "mark": ["register"], "line": [2, 3]},
             {"say": "If somebody can change the data on purpose, use a cryptographic hash. Nobody can forge it.",
              "mark": ["register"], "line": [5]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK only", "20 tests fail, then pass", "No database, no container"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest run_ExploreDemo box1",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.dist.l07.*'",
             "20 tests completed, 20 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l07/Explorer.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l07/Election.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l07/Generals.kt",
             "./gradlew :sim:solutionTest --tests 'sfz.dist.l07.*'",
             "...no single liar can break agreement or validity() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo -Pmain=sfz.dist.l07.demo.ExploreDemoKt",
             "crash-recovery  disk, before reply        268       2  yes")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0, 1]},
             {"say": "The lab needs no database and no container. On the test Mac, all twenty tests failed at first.",
              "line": [2]},
             {"say": "Write explore in Explorer dot K T. Then write recover and cast vote in Election dot K T, and decide in Generals dot K T.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again. With the reference answer, all twenty tests passed.",
              "line": [6, 7, 8]},
             {"say": "Last, run the explore demo, and predict the last column of each row before you read it.",
              "line": [9, 10]},
         ]},
        {"part": 4, "title": "Back at the club: one chair, checked lines",
         "chips": ["Name the faults first", "Vote on disk before the reply", "Which faults does your proof list?"],
         "show": ALL + ["clock"], "set": {"register": {"rows": 4}}, "links": NOF,
         "code": {"title": "Election.kt", "lines": cut("elec",
             "Persist.BEFORE_REPLY -> node.copy(",
             "  memVote = candidate, diskVote = candidate)",
             "// on disk first, then the reply")},
         "beats": [
             {"say": "The next election evening, each member ticks the register before the ballot goes in. Anna faints, wakes up and reads her tick.",
              "mark": ["register"], "move": [[BX, "msg", 0], [AX, "msg", 800, "back"]]},
             {"say": "She refuses Nina, so the club has one chair. Each register line also carries a check number.",
              "mark": ["anna"], "notes": [["top", "one chair, checked lines", "mint"]]},
             {"say": "Name the faults first: crashes that restart, slow members, liars and small lies. Then prove safety for that list.",
              "mark": ["box"]},
             {"say": "In your code, look for state that a node promised and keeps only in memory. Also look for a reply before the write reaches the disk.",
              "mark": ["register"], "line": [0, 1, 2]},
             {"say": "The fix is to write and `fsync` before the reply, and to read the state back on start. Which faults does your proof list?",
              "voice": "The fix is to write and F sync before the reply, and to read the state back on start. Which faults does your proof list?",
              "mark": ["box"], "notes": [["top", "which faults, in your proof?", "sand"]]},
         ]},
    ],
}


OK_ING = {"morning", "evening", "nothing", "something", "thing", "string", "timing", "anything", "meaning"}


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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/dist-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
