#!/usr/bin/env python3
"""The story video of cons-04, "Consensus with Raft": writes content/story/cons-04.json (rules: brief/STORY.md). It
continues the stage of the lesson (brief/gen/cons04_stage.py): the same coffee shop notebook at five branches, the same
head clerk, the same Mia at the card reader, and it plays alone.

The plan:
- The place: your coffee shop keeps its payment notebook (the log) at five branches, n1 to n5. The head clerk (the leader) numbers each new line and phones it to each branch.
- The people: Mia, a customer at the card reader. The branches n1 to n5 are the servers; the one that leads a shift is the head clerk.
- The stake: two branches are down. Is Mia's payment pay-5 saved, and does she get a true balance? Two head clerks in one shift, or an old balance from a cut-off branch, cost real money.
- Steps 1 to 3 (part 1): five branches, one notebook; pay-5 at index 6 on n1, n4, n5 is committed (the final logs of the replicate run); any two majorities of 5 share a server (all 256 pairs); 2f + 1 survive f; the three rules.
- Steps 4 to 6 (part 2): follower, candidate, leader; a heartbeat every 50 ms; a timeout starts an election (startElection); equal timers: 330 elections in 10,000 ms, term 66, no leader; random timers: n5 at 191 ms, n3 at 192 ms, n5 wins at 204 ms with 3 votes (a sequence diagram); the paper's median of 287 ms.
- Steps 7 to 11 (part 3): AppendEntries carries prevLogIndex and prevLogTerm; the Log Matching Property and the cut of a conflict (handleAppendEntries); a refusal moves nextIndex back (handleAppendReply); the commit index on a majority (advanceCommitIndex), leaderCommit, fsync; the replicate run: 16 of 152 lost, pay-4 in 18 ms, pay-5 waits 326 ms for n1.
- Steps 12 to 14 (part 4): the vote compares last term, then length (handleRequestVote); the partition run: n2 cut off at 292 ms, pay-2 at index 3, n1 wins term 2 at 453 ms, pay-3 at 488 ms, heal at 573 ms, n2 drops pay-2 at 608 ms; an idempotency key for the retry; Figure 8 and the no-op of a new leader.
- Steps 15 to 17 (part 5): n2 still prints leader term 1 commit 2 and gives a stale read; ReadIndex: note the commit index, a heartbeat round, then answer (a sequence diagram); a lease read trusts each clock.
- Steps 18 to 19 (part 6): two lists switch at different moments, 3 to 5 servers: 3 of 64 pairs share no server, joint consensus; one server at a time (80 and 20 pairs); the 2015 post: S1 overwrites a committed change, 3 of 64 pairs; the fix: a no-op of the new term first.
- Step 20: how to do it on your computer: the 14 tests fail, the four handlers in RaftNode.kt, the 14 tests pass, the replicate run.
- The first fix that fails: equal timers (330 elections, no leader); then a read from the leader with no check (the cut-off n2 answers with no pay-3); then one change at a time with no other rule (the 2015 bug).
- The turn: random timers and one vote in each term; a line counts on 3 of 5; a voter refuses a less up-to-date log; ReadIndex phones a majority before a read; one change at a time, after a line of the leader's own term.
- The real thing: RaftNode.kt and Messages.kt of the lab, the output of RaftDemo (split, replicate, partition) and of MembershipDemo, in code panels and two sequence diagrams.
- The cost or the limit: writes stop without a majority; a line waits for a third copy (326 ms); the timeout cannot be near the round trip time; ReadIndex costs a round trip, and a lease depends on the clocks.
- The return: back at the five branches, pay-5 is on 3 of 5 and saved. In your code, look for the number of places your servers stand in, and for the read your client uses.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons04_stage import STAGE, desks, d, links, names, DOWN, BASE, N1, N2, N3, N4, N5   # noqa: E402
from cons04_stage import L51, L52, L53, L54, L13, L14, L32, LM                           # noqa: E402
from flat import seq                                                                     # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = ROOT / "brief/gen/runs/cons-04"
LESSON = json.loads((ROOT / "content/lessons/cons-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    s = c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))
    return s + "\n" + s.replace("`", "")


SRC = {
    "node": (LAB / "solution/kotlin/sfz/cons/l04/RaftNode.kt").read_text(),
    "stub": (LAB / "main/kotlin/sfz/cons/l04/RaftNode.kt").read_text(),
    "msgs": (LAB / "solution/kotlin/sfz/cons/l04/Messages.kt").read_text(),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/cons-04.md").read_text(),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && " + json.loads((ROOT / "content/lessons/cons-04.json").read_text())["lab"]["run"],
}
for i in range(6):
    SRC[f"box{i + 1}"] = _try_text(i)
for f in RUN.glob("*.txt"):   # the measured output of this lesson (RaftDemo, MembershipDemo, the lab tests)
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


ALL_UP = links(solid=(L51, L52, L53, L54))
DAY1 = desks(n5="head t1", n1="pay-5", n4="pay-5", n2=("down", DOWN), n3=("down", DOWN))
DAY1_L = links(solid=(L51, L54), dashed=(L52, L53))
CUT = desks(n2="head t1", n1="pay-1", n3="pay-1", n4="pay-1", n5="pay-1")
CUT_L = links(solid=(LM,), dashed=(L52, L32))
AFTER = desks(n2="head t1", n1="head t2", n3="pay-3", n4="pay-3", n5="pay-3")
AFTER_L = links(solid=(LM, L13, L14, L51), dashed=(L52, L32))
S_NAMES = names("S1", "S3", "S4", "S5", "S2")    # n1 is S1, n2 is S3, n3 is S4, n4 is S5, n5 is S2 (as in the stage)

SEQ_VOTE = seq(["n3", "n5", "n1", "n4"], [
    {"from": "n5", "to": "n1", "label": "RequestVote, term 1"},
    {"from": "n5", "to": "n4", "label": "RequestVote, term 1"},
    {"from": "n3", "to": "n1", "label": "RequestVote, term 1"},
    {"from": "n1", "to": "n5", "label": "yes, 197 ms", "kind": "reply"},
    {"from": "n4", "to": "n5", "label": "yes, 198 ms", "kind": "reply"},
    {"from": "n1", "to": "n3", "label": "no: voted for n5", "kind": "reply"},
    {"from": "n5", "to": "n5", "label": "wins, 204 ms"},
], label="An election: n5 times out first, gets the votes of n1 and n4, and wins term 1")

SEQ_READ = seq(["Mia", "n1", "n3", "n4"], [
    {"from": "Mia", "to": "n1", "label": "read my balance"},
    {"from": "n1", "to": "n1", "label": "note commit 4"},
    {"from": "n1", "to": "n3", "label": "heartbeat, term 2"},
    {"from": "n1", "to": "n4", "label": "heartbeat, term 2"},
    {"from": "n3", "to": "n1", "label": "ok, term 2", "kind": "reply"},
    {"from": "n4", "to": "n1", "label": "ok, term 2", "kind": "reply"},
    {"from": "n1", "to": "Mia", "label": "balance with pay-3", "kind": "reply"},
], label="A ReadIndex read: the leader notes its commit index, a majority answers a heartbeat round, then it answers")

STORY = {
    "slug": "cons-04", "lesson": "cons-04", "section": 0,
    "title": "Five branches, one notebook: consensus with Raft",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a log on five servers
        {"part": 0, "title": "Five branches keep one payment notebook",
         "chips": ["`n1` to `n5` keep one log", "Mia pays: `pay-5`", "Two branches are down"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "beats": [
             {"say": "Your coffee shop keeps its payment notebook at five branches, `n1` to `n5`. Each card payment is one numbered line.",
              "voice": "Your coffee shop keeps its payment notebook at five branches, N one to N five. Each card payment is one numbered line.",
              "mark": [N5], "notes": [["top", "one notebook, five branches", "sand"]]},
             {"say": "One branch is the head clerk, here `n5`. It numbers each new line and phones it to each branch.",
              "voice": "One branch is the head clerk, here N five. It numbers each new line and phones it to each branch.",
              "mark": [N5], "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "msg", 300], [L53, "msg", 450]]},
             {"say": "Today, `n2` and `n3` are down. Then Mia pays for a coffee by card: payment `pay-5`.",
              "voice": "Today, N two and N three are down. Then Mia pays for a coffee by card: payment pay five.",
              "mark": ["mia"], "set": desks(n5="head t1", n2=("down", DOWN), n3=("down", DOWN)), "links": DAY1_L,
              "notes": [["right", "n2 and n3 are down", "danger"]]},
             {"say": "Is her payment saved, with two branches down? A lost payment, or a wrong balance, costs real money.",
              "mark": ["mia"], "notes": [["top", "is pay-5 saved?", "danger"]]},
             {"say": "In the code, each branch is a server, the notebook is its log, and the head clerk is the leader.",
              "mark": [N5], "notes": [["top", "notebook: the log", "sand"]]},
         ]},
        {"part": 0, "title": "A line counts when three of five hold it",
         "chips": ["`pay-5` at index 6", "On `n1`, `n4` and `n5`", "A line on 2 of 5 is not saved"],
         "show": BASE, "set": desks(n5="head t1", n2=("down", DOWN), n3=("down", DOWN)), "links": DAY1_L,
         "code": {"title": "Output of RaftDemo replicate", "lines": cut("run_replicate box3 node",
             "n1  follower  term 1  commit 6  log ...",
             "n2  down      term 1  commit 4  log ...",
             "n3  down      term 1  commit 5  log ...",
             "n4  follower  term 1  commit 6  log ...",
             "n5  leader    term 1  commit 6  log ...",
             "val majority: Int get() =",
             "  clusterSize / 2 + 1")},
         "beats": [
             {"say": "`n5` writes `pay-5` at index 6 and phones each branch. Only `n1` and `n4` answer the phone.",
              "voice": "N five writes pay five at index six and phones each branch. Only N one and N four answer the phone.",
              "mark": [N5], "set": {N5: d(N5, "pay-5")},
              "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "empty", 300], [L53, "empty", 450]]},
             {"say": "`n1` and `n4` write the line down. Make a guess: is `pay-5` saved now?",
              "voice": "N one and N four write the line down. Make a guess: is pay five saved now?",
              "mark": [N1], "set": desks(n5="pay-5", n1="pay-5", n4="pay-5", n2=("down", DOWN), n3=("down", DOWN)),
              "move": [[L51, "back", 0, "back"], [L54, "back", 150, "back"]]},
             {"say": "Yes: three of five branches hold it, so the line is committed. A majority of five is three.",
              "mark": [N4], "line": [0, 3, 4, 5, 6], "notes": [["top", "3 of 5: committed", "mint"]]},
             {"say": "Each branch applies the committed lines in order to its own table of balances. In the code, that table is the state machine.",
              "mark": [N1], "line": [0, 3, 4]},
             {"say": "`n2` and `n3` show commit 4 and commit 5. Their logs stop where they crashed.",
              "voice": "N two and N three show commit four and commit five. Their logs stop where they crashed.",
              "mark": [N3], "line": [1, 2], "notes": [["right", "logs stop at the crash", "plain"]]},
         ]},
        {"part": 0, "title": "Any two majorities of five share a branch",
         "chips": ["`MembershipDemo`", "All 256 pairs share a server", "5 servers survive 2 crashes"],
         "show": BASE, "set": DAY1, "links": DAY1_L,
         "code": {"title": "Output of MembershipDemo", "lines": cut("run_membership5 box1",
             "{S1, S2, S3, S4, S5} and",
             "  {S1, S2, S3, S4, S5}: all 256 pairs",
             "  of majorities share a server",
             "A list of 5 servers has 16 majorities:",
             "10 of 3 servers, 5 of 4, and 1 of 5.",
             "So there are 256 pairs,",
             "and each pair shares a server.")},
         "beats": [
             {"say": "Why three? Any two groups of three branches out of five share at least one branch.",
              "mark": [N5], "notes": [["top", "majorities always overlap", "mint"]]},
             {"say": "So a later decision by any majority meets a branch that holds `pay-5`.",
              "voice": "So a later decision by any majority meets a branch that holds pay five.",
              "mark": [N1]},
             {"say": "The lab checks it. Five servers have 16 majorities, so there are 256 pairs, and each pair shares a server.",
              "voice": "The lab checks it. Five servers have sixteen majorities, so there are two hundred fifty-six pairs, and each pair shares a server.",
              "mark": [N4], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "In general, 2f + 1 servers survive f crashed servers. So five servers survive two.",
              "voice": "In general, two F plus one servers survive F crashed servers. So five servers survive two.",
              "mark": [N3], "notes": [["top", "5 servers survive 2", "plain"]]},
             {"say": "Raft, the method of this shop, adds three rules to the count. The first rule: one head clerk at most in each shift.",
              "mark": [N5], "notes": [["top", "rule 1: one leader", "sand"]]},
         ]},
        # ================= part 2: terms, votes and timers
        {"part": 1, "title": "A quiet head clerk starts an election",
         "chips": ["`startElection` and `RequestVote`", "A follower times out", "One vote in each term"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "RaftNode.kt", "lines": cut("node",
             "private fun startElection(now: Long) {",
             "  currentTerm++",
             "  role = Role.CANDIDATE",
             "  votedFor = id",
             "  val req = RequestVote(currentTerm, id,",
             "    lastLogIndex, termAt(lastLogIndex))",
             "  for (peer in 0 until clusterSize)",
             "    if (peer != id) send(peer, req)")},
         "beats": [
             {"say": "Each branch is a follower, a candidate or a leader. Each branch starts as a follower.",
              "mark": [N1]},
             {"say": "The head clerk phones every 50 milliseconds, also with no new line. That empty call is a heartbeat, like a text that says all good.",
              "voice": "The head clerk phones every fifty milliseconds, also with no new line. That empty call is a heartbeat, like a text that says all good.",
              "mark": [N5], "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "msg", 300], [L53, "msg", 450]],
              "notes": [["top", "a heartbeat: 50 ms", "plain"]]},
             {"say": "Now `n5` goes quiet. A follower waits for its election timeout, and then it starts an election.",
              "voice": "Now N five goes quiet. A follower waits for its election timeout, and then it starts an election.",
              "mark": [N1], "set": {N5: d(N5, "head t1", sleep=True)}, "dim": [N5]},
             {"say": "It adds one to the shift number and becomes a candidate. It votes for itself and phones RequestVote to each branch.",
              "voice": "It adds one to the shift number and becomes a candidate. It votes for itself and phones request vote to each branch.",
              "mark": [N1], "line": [1, 2, 3, 4, 5, 6, 7], "set": {N1: d(N1, "asks t2"), N5: d(N5, "head t1", sleep=True)},
              "dim": [N5], "links": {L13: "solid", L14: "solid"}, "move": [[L13, "msg", 0], [L14, "msg", 200]]},
             {"say": "In the code, the shift number is the term. A branch gives one vote in each term, and it writes the vote to disk before it answers.",
              "mark": [N3], "dim": [N5], "set": {N1: d(N1, "asks t2"), N5: d(N5, "head t1", sleep=True)}, "links": {L13: "solid", L14: "solid"},
              "move": [[L13, "back", 0, "back"]], "notes": [["top", "the shift: a term", "sand"]]},
         ]},
        {"part": 1, "title": "Equal timers split the vote with no end",
         "chips": ["Each timeout is 150 ms", "All five ask at once", "330 elections, no leader"],
         "show": BASE, "set": desks(), "links": links(solid=(L51, L52, L53, L54, L13, L14, L32)),
         "code": {"title": "Output of RaftDemo split", "lines": cut("run_split box2",
             "t=  150  n1  times out ...",
             "t=  150  n2  times out ...",
             "t=  150  n5  times out ...",
             "t=  155  all 20 refusals: every server ...",
             "t=  300  n1  times out ...",
             "...",
             "after 10,000 ms: 330 elections started,",
             "  highest term 66, leader: none")},
         "beats": [
             {"say": "First, the shop gives each branch the same timer: 150 milliseconds. Make a guess: who wins?",
              "voice": "First, the shop gives each branch the same timer: one hundred fifty milliseconds. Make a guess: who wins?",
              "mark": [N5]},
             {"say": "All five branches time out in the same millisecond. Each votes for itself, so each refuses the other four.",
              "mark": [N3], "line": [0, 1, 2], "set": desks(n1="asks t1", n2="asks t1", n3="asks t1", n4="asks t1", n5="asks t1"),
              "move": [[L51, "msg", 0], [L53, "msg", 0], [L14, "msg", 100], [L32, "msg", 100], [L52, "msg", 200], [L54, "msg", 200]]},
             {"say": "All 20 requests get a no. 150 milliseconds later, all five try again, in term 2.",
              "voice": "All twenty requests get a no. One hundred fifty milliseconds later, all five try again, in term two.",
              "mark": [N1], "line": [3, 4], "set": desks(n1="asks t2", n2="asks t2", n3="asks t2", n4="asks t2", n5="asks t2"),
              "move": [[L51, "back", 0, "back"], [L53, "back", 0, "back"], [L14, "back", 100, "back"], [L32, "back", 100, "back"]],
              "notes": [["top", "20 refusals each time", "danger"]]},
             {"say": "After 10,000 milliseconds: 330 elections, term 66, and still no leader. That is a split vote with no end.",
              "voice": "After ten thousand milliseconds: three hundred thirty elections, term sixty-six, and still no leader. That is a split vote with no end.",
              "mark": [N5], "line": [6, 7], "set": desks(n1="asks t66", n2="asks t66", n3="asks t66", n4="asks t66", n5="asks t66"),
              "notes": [["top", "330 elections, no leader", "danger"]]},
         ]},
        {"part": 1, "title": "A random timer lets one branch ask first",
         "chips": ["Timeout from 150 to 300 ms", "`n5` wins term 1 at 204 ms", "`n3` asks 1 ms later"],
         "flat": {"svg": SEQ_VOTE},
         "code": {"title": "Messages.kt and RaftNode.kt", "lines": cut("msgs node",
             "data class Timing(",
             "  val electionTimeoutMin: Long = 150,",
             "  val electionTimeoutMax: Long = 300,",
             "  val heartbeatInterval: Long = 50,",
             ")",
             "electionDeadline = now +",
             "  timing.electionTimeoutMin +",
             "  random.nextLong(span)")},
         "beats": [
             {"say": "So each timer is random, from 150 to 300 milliseconds. In this run, `n5` times out first, at 191 milliseconds.",
              "voice": "So each timer is random, from one hundred fifty to three hundred milliseconds. In this run, N five times out first, at one hundred ninety-one milliseconds.",
              "n": 1, "hi": ["m0"], "line": [1, 2, 5, 6, 7]},
             {"say": "It asks `n1` and `n4` for a vote in term 1. One millisecond later, `n3` asks too.",
              "voice": "It asks N one and N four for a vote in term one. One millisecond later, N three asks too.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "`n1` and `n4` vote for `n5`, because its call came first. Only `n2` votes for `n3`.",
              "voice": "N one and N four vote for N five, because its call came first. Only N two votes for N three.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "With its own vote, `n5` has 3 of 5 at 204 milliseconds. It leads term 1 and sends heartbeats at once.",
              "voice": "With its own vote, N five has three of five at two hundred four milliseconds. It leads term one and sends heartbeats at once.",
              "n": 7, "hi": ["m6"]},
             {"say": "That was nearly a split vote. With only 5 milliseconds of randomness, the paper measured a median of 287 milliseconds with no leader.",
              "voice": "That was nearly a split vote. With only five milliseconds of randomness, the paper measured a median of two hundred eighty-seven milliseconds with no leader.",
              "n": 7, "line": [5, 6, 7]},
         ]},
        # ================= part 3: AppendEntries and the commit index
        {"part": 2, "title": "Each call names the line before the new lines",
         "chips": ["`AppendEntries`", "`prevLogIndex` and `prevLogTerm`", "No match: the follower says no"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "Messages.kt", "lines": cut("msgs",
             "data class AppendEntries(",
             "  override val term: Long,",
             "  val leaderId: Int,",
             "  val prevLogIndex: Int,",
             "  val prevLogTerm: Long,",
             "  val entries: List<Entry>,",
             "  val leaderCommit: Int,",
             ")")},
         "beats": [
             {"say": "Now `n5` leads term 1, and the payments come in. Only the leader adds lines, and lines go from it to the followers.",
              "voice": "Now N five leads term one, and the payments come in. Only the leader adds lines, and lines go from it to the followers.",
              "mark": [N5], "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "msg", 300], [L53, "msg", 450]],
              "notes": [["top", "rule 2: leader adds lines", "sand"]]},
             {"say": "Each call carries the new lines, and two numbers about the line before them: its index and its term.",
              "mark": [N5], "line": [3, 4, 5]},
             {"say": "A follower writes the new lines only if its own log has that line. If not, it says no.",
              "mark": [N4], "move": [[L54, "back", 0, "back"]], "notes": [["left", "no match: it says no", "plain"]]},
             {"say": "In the code, the call is AppendEntries. The two numbers are `prevLogIndex` and `prevLogTerm`.",
              "voice": "In the code, the call is append entries. The two numbers are prev log index and prev log term.",
              "mark": [N5], "line": [0, 3, 4]},
         ]},
        {"part": 2, "title": "Same index and term: the logs agree",
         "chips": ["`handleAppendEntries`", "The Log Matching Property", "A conflict is cut off"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "RaftNode.kt", "lines": cut("node",
             "if (req.prevLogIndex > lastLogIndex ||",
             "  termAt(req.prevLogIndex)",
             "    != req.prevLogTerm) {",
             "  return AppendReply(currentTerm, false, 0)",
             "}",
             "if (termAt(index) == e.term) continue",
             "while (log.size >= index)",
             "  log.removeAt(log.size - 1)")},
         "beats": [
             {"say": "Two logs with a line of the same index and term are equal up to that line.",
              "mark": [N4], "notes": [["left", "same index, same term", "plain"]]},
             {"say": "Each accepted call adds lines to a start that agrees. Raft calls this the Log Matching Property.",
              "mark": [N5], "notes": [["top", "the Log Matching Property", "sand"]]},
             {"say": "So one pair of numbers stands for the full history. In the code, the follower refuses if it has no line at `prevLogIndex` with that term.",
              "voice": "So one pair of numbers stands for the full history. In the code, the follower refuses if it has no line at prev log index with that term.",
              "mark": [N4], "line": [0, 1, 2, 3]},
             {"say": "If a later line of the follower has another term, the follower cuts it and each line after it. Then it adds the new lines.",
              "mark": [N4], "line": [6, 7], "notes": [["left", "a conflict is cut", "danger"]]},
             {"say": "A line that agrees stays. When a follower says no, the leader steps back one line and phones again.",
              "mark": [N5], "line": [5], "move": [[L54, "msg", 0], [L54, "back", 900, "back"], [L54, "msg", 1800]]},
         ]},
        {"part": 2, "title": "The leader commits on three copies, then answers",
         "chips": ["`advanceCommitIndex`", "`leaderCommit` in the next call", "A real server waits for `fsync`"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "RaftNode.kt", "lines": cut("node",
             "fun advanceCommitIndex() {",
             " for (n in lastLogIndex downTo",
             "     commitIndex + 1) {",
             "  if (termAt(n) != currentTerm) return",
             "  val copies = matchIndex.count { it >= n }",
             "  if (copies >= majority) {",
             "   commitIndex = n",
             "   return")},
         "beats": [
             {"say": "When a majority holds a line, the leader moves its commit index up to that line.",
              "mark": [N5], "line": [4, 5, 6], "move": [[L51, "back", 0, "back"], [L54, "back", 150, "back"]]},
             {"say": "Then it applies the line to its balances, and it answers the card reader of Mia: the payment is saved.",
              "mark": ["mia"], "notes": [["right", "Mia hears: saved", "mint"]]},
             {"say": "The followers learn the new commit index from `leaderCommit`, in the next call.",
              "voice": "The followers learn the new commit index from leader commit, in the next call.",
              "mark": [N5], "move": [[L51, "msg", 0], [L54, "msg", 150], [L52, "msg", 300], [L53, "msg", 450]]},
             {"say": "A real server forces each line to disk with `fsync` before it says yes. The lab keeps the log in memory.",
              "voice": "A real server forces each line to disk with F sync before it says yes. The lab keeps the log in memory.",
              "mark": [N4], "notes": [["left", "yes after fsync", "plain"]]},
             {"say": "So what does the lab show when calls get lost and branches crash?",
              "mark": [N5]},
         ]},
        {"part": 2, "title": "pay-5 waits for a third copy",
         "chips": ["`RaftDemo replicate`", "16 of 152 calls lost", "`pay-5` waits 326 ms"],
         "show": BASE, "set": desks(n5="head t1", n1="pay-3", n2="pay-3", n3="pay-3", n4="pay-3"), "links": ALL_UP,
         "code": {"title": "Output of RaftDemo replicate", "lines": cut("run_replicate box3",
             "t=  339  n1  crashes",
             "t=  339  n2  crashes",
             "t=  339  client \"pay-4\" to n5, appended ...",
             "t=  357  n5  commits pay-4 at 5",
             "t=  489  n3  crashes",
             "t=  489  client \"pay-5\" to n5, appended ...",
             "t=  789  n1  restarts as a follower ...",
             "t=  815  n5  commits pay-5 at 6")},
         "beats": [
             {"say": "In the lab run, one call in ten got lost: 16 of 152. Each payment still committed.",
              "voice": "In the lab run, one call in ten got lost: sixteen of one hundred fifty-two. Each payment still committed.",
              "mark": [N5], "move": [[L51, "msg", 0], [L52, "empty", 150], [L53, "msg", 300], [L54, "msg", 450]],
              "notes": [["top", "16 of 152 calls lost", "plain"]]},
             {"say": "At 339 milliseconds, `n1` and `n2` crash. `n5`, `n3` and `n4` still make 3 of 5.",
              "voice": "At three hundred thirty-nine milliseconds, N one and N two crash. N five, N three and N four still make three of five.",
              "mark": [N1], "line": [0, 1],
              "set": desks(n5="head t1", n1=("down", DOWN), n2=("down", DOWN), n3="pay-3", n4="pay-3"),
              "links": links(solid=(L53, L54), dashed=(L51, L52))},
             {"say": "So `pay-4` commits 18 milliseconds after the leader adds it.",
              "voice": "So pay four commits eighteen milliseconds after the leader adds it.",
              "mark": [N3], "line": [2, 3],
              "set": desks(n5="pay-4", n1=("down", DOWN), n2=("down", DOWN), n3="pay-4", n4="pay-4"),
              "move": [[L53, "msg", 0], [L54, "msg", 150], [L53, "back", 1200, "back"], [L54, "back", 1350, "back"]],
              "notes": [["top", "pay-4: 18 ms", "mint"]]},
             {"say": "Then `n3` crashes too. Make a guess: what occurs to `pay-5`?",
              "voice": "Then N three crashes too. Make a guess: what occurs to pay five?",
              "mark": [N3], "line": [4, 5],
              "set": desks(n5="pay-5", n1=("down", DOWN), n2=("down", DOWN), n3=("down", DOWN), n4="pay-5"),
              "links": links(solid=(L54,), dashed=(L51, L52, L53))},
             {"say": "It waits 326 milliseconds, until `n1` restarts and gets the two lines that it lacks. Then `pay-5` commits at index 6.",
              "voice": "It waits three hundred twenty-six milliseconds, until N one restarts and gets the two lines that it lacks. Then pay five commits at index six.",
              "mark": [N1], "line": [6, 7], "set": DAY1, "links": DAY1_L,
              "move": [[L51, "msg", 0], [L51, "back", 1300, "back"]], "notes": [["top", "pay-5 waits 326 ms", "danger"]]},
         ]},
        # ================= part 4: why a new leader holds each commit
        {"part": 3, "title": "A voter refuses a log less up to date",
         "chips": ["`handleRequestVote`", "Last term first, then length", "A short log can beat a long one"],
         "callout": ["insight", "Rule", "A voter refuses a candidate whose log is less up to date than its own."],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "RaftNode.kt", "lines": cut("node",
             "if (req.term < currentTerm)",
             "  return VoteReply(currentTerm, false)",
             "val myLastTerm = termAt(lastLogIndex)",
             "val upToDate =",
             "  req.lastLogTerm > myLastTerm ||",
             "  (req.lastLogTerm == myLastTerm &&",
             "   req.lastLogIndex >= lastLogIndex)",
             "votedFor = req.candidateId")},
         "beats": [
             {"say": "A new leader must hold each committed line: the third rule. How does a vote make sure of it?",
              "mark": [N1], "notes": [["top", "rule 3: complete log wins", "sand"]]},
             {"say": "RequestVote carries the index and the term of the last line of the candidate.",
              "voice": "Request vote carries the index and the term of the last line of the candidate.",
              "mark": [N1], "move": [[L13, "msg", 0], [L14, "msg", 150]], "line": [2]},
             {"say": "The voter compares last lines. The higher last term wins, and with equal terms, the longer log wins.",
              "mark": [N3], "line": [3, 4, 5, 6]},
             {"say": "So a long log with an old last term loses to a short log with a newer last term.",
              "mark": [N3], "notes": [["left", "newer last term wins", "plain"]]},
             {"say": "A committed line is on a majority, and a winner needs a majority. The shared branch votes only for a candidate with that line.",
              "mark": [N3], "line": [7], "move": [[L13, "back", 0, "back"]]},
         ]},
        {"part": 3, "title": "The cut-off head clerk drops pay-2",
         "chips": ["`RaftDemo partition`", "`n1` wins term 2 at 453 ms", "`pay-2` never committed"],
         "show": BASE, "set": CUT, "links": CUT_L,
         "code": {"title": "Output of RaftDemo partition", "lines": cut("run_partition box4",
             "t=  292  n2  is cut off from the network",
             "t=  292  client \"pay-2\" to n2, appended ...",
             "t=  453  n1  wins term 2 with 3 votes",
             "t=  488  n1  commits pay-3 at 4",
             "t=  573  n2  is reachable again",
             "t=  608  n2  steps down: saw term 2 from n1",
             "t=  608  n2  drops t1:pay-2 from index 3:",
             "  they conflict with n1's log")},
         "beats": [
             {"say": "On another day, `n2` leads term 1. At 292 milliseconds, its phone lines are cut.",
              "voice": "On another day, N two leads term one. At two hundred ninety-two milliseconds, its phone lines are cut.",
              "mark": [N2], "line": [0], "notes": [["right", "n2 is cut off", "danger"]]},
             {"say": "Mia pays at `n2`, and `n2` writes `pay-2` at index 3. No other branch hears it.",
              "voice": "Mia pays at N two, and N two writes pay two at index three. No other branch hears it.",
              "mark": ["mia"], "line": [1], "set": {N2: d(N2, "pay-2")},
              "move": [[LM, "req", 0], [L52, "empty", 1000], [L32, "empty", 1100]]},
             {"say": "The other four elect `n1` for term 2 at 453 milliseconds. Then `n1` commits `pay-3` at 488.",
              "voice": "The other four elect N one for term two at four hundred fifty-three milliseconds. Then N one commits pay three at four hundred eighty-eight.",
              "mark": [N1], "line": [2, 3], "set": dict(AFTER, **{N2: d(N2, "pay-2")}), "links": AFTER_L,
              "move": [[L13, "msg", 0], [L14, "msg", 150], [L51, "msg", 300], [L13, "back", 1200, "back"], [L14, "back", 1350, "back"]]},
             {"say": "At 573 milliseconds, the lines come back. Each call carries the term of its sender, and a server that sees a higher term becomes a follower.",
              "voice": "At five hundred seventy-three milliseconds, the lines come back. Each call carries the term of its sender, and a server that sees a higher term becomes a follower.",
              "mark": [N2], "line": [4, 5], "set": dict(AFTER, **{N2: d(N2, "pay-2")}),
              "links": links(solid=(LM, L13, L14, L51, L52, L32)), "move": [[L52, "msg", 0]]},
             {"say": "So `n2` steps down and drops `pay-2`. It never reached a majority, so nobody heard that it was saved.",
              "voice": "So N two steps down and drops pay two. It never reached a majority, so nobody heard that it was saved.",
              "mark": [N2], "line": [5, 6, 7], "set": dict(AFTER, **{N2: d(N2, "pay-3")}),
              "links": links(solid=(LM, L13, L14, L51, L52, L32)), "notes": [["right", "pay-2 is dropped", "plain"]]},
             {"say": "Mia got no answer, so her card reader sends `pay-2` again. A unique number on each payment, an idempotency key, stops a second charge.",
              "voice": "Mia got no answer, so her card reader sends pay two again. A unique number on each payment, an idempotency key, stops a second charge.",
              "mark": ["mia"], "set": dict(AFTER, **{N2: d(N2, "pay-3")}),
              "links": links(solid=(LM, L13, L14, L51, L52, L32)), "move": [[LM, "req", 0]]},
         ]},
        {"part": 3, "title": "An old line commits only behind a new one",
         "chips": ["Figure 8 of the paper", "Count copies of the own term only", "A `no-op` at the start"],
         "show": BASE, "set": dict(AFTER, **{N2: d(N2, "pay-3")}), "links": links(solid=(L13, L14, L51, L52)),
         "code": {"title": "RaftNode.kt", "lines": cut("node",
             "private fun becomeLeader(now: Long) {",
             "  role = Role.LEADER",
             "  log += Entry(currentTerm, NO_OP)",
             "fun advanceCommitIndex() {",
             "  for (n in lastLogIndex downTo",
             "      commitIndex + 1) {",
             "    if (termAt(n) != currentTerm) return")},
         "beats": [
             {"say": "One trap is left: Figure 8 of the Raft paper. A new leader finds a line of an older term on a majority.",
              "voice": "One trap is left: Figure eight of the Raft paper. A new leader finds a line of an older term on a majority.",
              "mark": [N1]},
             {"say": "That line can still be lost. A branch whose last line has a newer term can win and overwrite it.",
              "mark": [N3], "notes": [["top", "an old line: lost", "danger"]]},
             {"say": "So a leader counts copies only for lines of its own term. In the code, the loop stops at the first line of an older term.",
              "mark": [N1], "line": [3, 4, 5, 6]},
             {"say": "An older line commits when a line of the current term after it commits.",
              "mark": [N1]},
             {"say": "So a new leader adds an empty line, a no-op, at once. `n1` committed its no-op at index 3, at 461 milliseconds.",
              "voice": "So a new leader adds an empty line, a no op, at once. N one committed its no op at index three, at four hundred sixty-one milliseconds.",
              "mark": [N1], "line": [0, 1, 2], "move": [[L13, "msg", 0], [L14, "msg", 150], [L51, "msg", 300]],
              "notes": [["top", "a no-op of term 2", "mint"]]},
         ]},
        # ================= part 5: safe reads
        {"part": 4, "title": "A cut-off leader gives Mia an old balance",
         "chips": ["A read with no check", "`n2` misses `pay-3`", "Linearizability breaks"],
         "show": BASE, "set": dict(AFTER, **{N2: d(N2, "pay-2")}), "links": AFTER_L,
         "code": {"title": "Output of RaftDemo partition", "lines": cut("run_partition box4 box5",
             "-- before the partition heals:",
             "n1  leader    term 2  commit 4",
             "  log t1:no-op t1:pay-1 t2:no-op t2:pay-3",
             "n2  leader    term 1  commit 2",
             "  log t1:no-op t1:pay-1 t1:pay-2",
             "The local read of n2 sees pay-1 and pay-2.",
             "It misses pay-3, which n1 committed",
             "  at 488 ms")},
         "beats": [
             {"say": "Back to the cut. Before the lines come back, Mia asks `n2` for her balance.",
              "voice": "Back to the cut. Before the lines come back, Mia asks N two for her balance.",
              "mark": ["mia"], "move": [[LM, "req", 0]]},
             {"say": "`n2` still prints leader, term 1, commit 2. It does not know that `n1` took its place.",
              "voice": "N two still prints leader, term one, commit two. It does not know that N one took its place.",
              "mark": [N2], "line": [0, 1, 3]},
             {"say": "Its answer misses `pay-3`, which `n1` committed at 488 milliseconds. It also shows `pay-2`, which never committed.",
              "voice": "Its answer misses pay three, which N one committed at four hundred eighty-eight milliseconds. It also shows pay two, which never committed.",
              "mark": [N2], "line": [2, 4, 5, 6, 7], "set": {N2: d(N2, "pay-2", bad=True)},
              "move": [[LM, "back", 0, "back"]], "notes": [["right", "a stale read", "danger"]]},
             {"say": "Another reader already saw `pay-3` at `n1`. That breaks linearizability: the rule that all readers see one copy on one timeline.",
              "voice": "Another reader already saw pay three at N one. That breaks linearizability: the rule that all readers see one copy on one timeline.",
              "mark": [N1], "set": {N2: d(N2, "pay-2", bad=True)}},
             {"say": "The usual mistake is a read from the leader with no check. So how does a leader know that it still leads?",
              "mark": [N2], "set": {N2: d(N2, "pay-2", bad=True)}},
         ]},
        {"part": 4, "title": "ReadIndex asks a majority before it answers",
         "chips": ["ReadIndex: one round trip", "No disk write", "The cut-off `n2` times out"],
         "flat": {"svg": SEQ_READ},
         "code": {"title": "ReadIndex, in the lesson", "lines": cut("text",
             "The leader notes its commit index.",
             "It sends a heartbeat round",
             "and waits for a majority to answer",
             "in its term.",
             "When it applied each entry",
             "up to the noted index, it answers.",
             "That is one round trip and no disk write.")},
         "beats": [
             {"say": "A read through the log is safe, but it costs the same as a write. The paper gives a cheaper way: ReadIndex.",
              "voice": "A read through the log is safe, but it costs the same as a write. The paper gives a cheaper way: read index.",
              "n": 1, "hi": ["m0"]},
             {"say": "Mia asks `n1` for her balance. `n1` notes its commit index, 4, and sends a heartbeat round in term 2.",
              "voice": "Mia asks N one for her balance. N one notes its commit index, four, and sends a heartbeat round in term two.",
              "n": 4, "hi": ["m1", "m2", "m3"], "line": [0, 1, 2, 3]},
             {"say": "`n3` and `n4` answer in term 2. With its own vote, that is 3 of 5, so `n1` still leads.",
              "voice": "N three and N four answer in term two. With its own vote, that is three of five, so N one still leads.",
              "n": 6, "hi": ["m4", "m5"], "line": [2, 3]},
             {"say": "When `n1` applied each line up to index 4, it answers Mia, with `pay-3`. That costs one round trip and no disk write.",
              "voice": "When N one applied each line up to index four, it answers Mia, with pay three. That costs one round trip and no disk write.",
              "n": 7, "hi": ["m6"], "line": [4, 5, 6]},
             {"say": "The cut-off `n2` cannot finish a round with a majority, so its read times out. And a new leader must commit its no-op before ReadIndex works.",
              "voice": "The cut-off N two cannot finish a round with a majority, so its read times out. And a new leader must commit its no op before read index works.",
              "n": 7},
         ]},
        {"part": 4, "title": "A lease read trusts every clock",
         "chips": ["A lease: no calls", "Followers wait one timeout", "A jump or a pause breaks it"],
         "show": BASE, "set": AFTER, "links": links(solid=(L13, L14, L51)),
         "code": {"title": "The lesson", "lines": cut("text",
             "A lease. The leader answers alone,",
             "because followers promise not to start",
             "an election for one timeout after",
             "they last heard from it.",
             "This is safe only if the clocks",
             "of the servers run at nearly the same rate.")},
         "beats": [
             {"say": "The second way is a lease. `n1` answers a read alone, with no calls.",
              "voice": "The second way is a lease. N one answers a read alone, with no calls.",
              "mark": [N1], "line": [0], "notes": [["top", "a lease: no calls", "plain"]]},
             {"say": "That is safe because each follower promises no election for one timeout after it last heard from `n1`.",
              "voice": "That is safe because each follower promises no election for one timeout after it last heard from N one.",
              "mark": [N3], "line": [1, 2, 3]},
             {"say": "But the promise counts time. It is safe only if the clocks of the servers run at nearly the same rate.",
              "mark": [N1], "line": [4, 5], "notes": [["top", "it trusts every clock", "danger"]]},
             {"say": "A clock that jumps, or a process that pauses, breaks the promise. The library etcd-io raft warns about this.",
              "voice": "A clock that jumps, or a process that pauses, breaks the promise. The library E T C D I O raft warns about this.",
              "mark": [N1]},
             {"say": "Then the shop opens a new branch. Which list of branches counts for a majority?",
              "mark": [N5]},
         ]},
        # ================= part 6: change members one at a time
        {"part": 5, "title": "Two lists of branches switch at different moments",
         "chips": ["From 3 servers to 5 in one step", "3 of 64 pairs never meet", "Two leaders in one term"],
         "show": BASE, "set": desks(n5="head t1"), "links": ALL_UP,
         "code": {"title": "Output of MembershipDemo", "lines": cut("run_membership box6",
             "one change at a time:",
             "{S1, S2, S3, S4} and {S1, S2, S3, S4, S5}:",
             "  all 80 pairs of majorities share a server",
             "{S1, S2, S3, S4} and {S2, S3, S4}:",
             "  all 20 pairs of majorities share a server",
             "{S1, S2, S3} and {S1, S2, S3, S4, S5}:",
             "  3 of 64 pairs share no server",
             "    {S2, S3} and {S1, S4, S5}")},
         "beats": [
             {"say": "Say the shop grows from 3 branches to 5 in one step. Each branch switches to the new list at its own moment.",
              "voice": "Say the shop grows from three branches to five in one step. Each branch switches to the new list at its own moment.",
              "mark": [N5]},
             {"say": "For a time, some branches count majorities of the old list, and some count majorities of the new list.",
              "mark": [N1], "notes": [["top", "two lists at once", "danger"]]},
             {"say": "Then 2 old branches and 3 new branches can each make a majority. They elect two leaders in one term.",
              "voice": "Then two old branches and three new branches can each make a majority. They elect two leaders in one term.",
              "mark": [N3], "line": [5, 6, 7], "notes": [["top", "two leaders, one term", "danger"]]},
             {"say": "The lab finds 3 of 64 such pairs. The paper fixes it with joint consensus: each decision needs a majority of both lists.",
              "voice": "The lab finds three of sixty-four such pairs. The paper fixes it with joint consensus: each decision needs a majority of both lists.",
              "mark": [N5], "line": [6]},
             {"say": "A simpler rule changes one server at a time. Then each old majority meets each new majority: all 80 pairs, and all 20 pairs.",
              "voice": "A simpler rule changes one server at a time. Then each old majority meets each new majority: all eighty pairs, and all twenty pairs.",
              "mark": [N5], "line": [0, 1, 2, 3, 4], "notes": [["top", "one server at a time", "mint"]]},
         ]},
        {"part": 5, "title": "One at a time still failed in 2015",
         "chips": ["A post of 9 July 2015", "`S1` overwrites a committed change", "Fix: a `no-op` first"],
         "callout": ["warn", "Rule", "Change one server at a time, and only after an entry of your own term commits."],
         "show": BASE, "set": dict(S_NAMES, **{N1: dict(d(N1, "head t1"), name="S1"), N4: dict(d(N4, "new", sleep=True), name="S5")}),
         "links": links(solid=(L14,)),
         "code": {"title": "Output of MembershipDemo", "lines": cut("run_membership box6",
             "two changes, each started from C",
             "  by a different leader:",
             "{S1, S2, S3, S4, S5} and {S2, S3, S4}:",
             "  3 of 64 pairs share no server",
             "    {S1, S2, S5} and {S3, S4}",
             "    {S1, S3, S5} and {S2, S4}",
             "    {S1, S4, S5} and {S2, S3}")},
         "beats": [
             {"say": "On 9 July 2015, Ongaro, an author of Raft, posted that this rule alone is not safe.",
              "voice": "On the ninth of July, twenty fifteen, Ongaro, an author of Raft, posted that this rule alone is not safe.",
              "mark": [N1]},
             {"say": "`S1` leads term 1 of the branches `S1` to `S4`. It adds `S5`, tells only `S5`, and goes offline.",
              "voice": "S one leads term one of the branches S one to S four. It adds S five, tells only S five, and goes offline.",
              "mark": [N1], "move": [[L14, "msg", 0]], "notes": [["top", "S1 adds S5", "plain"]]},
             {"say": "`S2` wins term 2 with `S2`, `S3` and `S4`. It removes `S1`, and that change commits on `S2` and `S3`.",
              "voice": "S two wins term two with S two, S three and S four. It removes S one, and that change commits on S two and S three.",
              "mark": [N5], "set": {N1: dict(d(N1, "head t1", sleep=True), name="S1"), N5: dict(d(N5, "head t2"), name="S2"),
                                    N2: dict(d(N2, "no S1"), name="S3")},
              "links": {L52: "solid", L53: "solid"},
              "move": [[L52, "msg", 0], [L53, "msg", 150], [L52, "back", 1200, "back"]]},
             {"say": "`S1` comes back and wins term 3 with `S1`, `S4` and `S5`. Its new line overwrites the committed change.",
              "voice": "S one comes back and wins term three with S one, S four and S five. Its new line overwrites the committed change.",
              "mark": [N1], "line": [6], "set": {N1: dict(d(N1, "head t3"), name="S1"), N2: dict(d(N2, "no S1", bad=True), name="S3")},
              "links": {L13: "solid", L51: "solid"},
              "move": [[L13, "msg", 0], [L14, "msg", 150], [L51, "msg", 1200]], "notes": [["top", "a commit is lost", "danger"]]},
             {"say": "Two changes started from one list, so the two new lists differ by two servers. The lab finds 3 of 64 pairs that never meet.",
              "voice": "Two changes started from one list, so the two new lists differ by two servers. The lab finds three of sixty-four pairs that never meet.",
              "mark": [N1], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "The fix is one rule. A leader adds no change of members before it commits a line of its own term, its no-op.",
              "voice": "The fix is one rule. A leader adds no change of members before it commits a line of its own term, its no op.",
              "mark": [N1], "notes": [["top", "a no-op, then a change", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "14 tests fail, then pass", "No Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box3 stub note run_stubTest run_solutionTest run_replicate",
             "cd labs",
             "./gradlew :internals:test --tests 'sfz.cons.l04.*'",
             "14 tests completed, 14 failed",
             "internals/src/main/kotlin/sfz/cons/l04/RaftNode.kt",
             "  handleRequestVote, handleAppendEntries,",
             "  handleAppendReply and advanceCommitIndex.",
             "./gradlew -q :internals:solutionTest ...",
             "tests=\"14\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "./gradlew :internals:demo ...",
             "  -Pmain=sfz.cons.l04.demo.RaftDemoKt",
             "  -Pargs='replicate' --console=plain -q",
             "messages sent: 152, lost: 16")}},
         "beats": [
             {"say": "Now do it on your own computer. You need only JDK 21, and no Docker.",
              "voice": "Now do it on your own computer. You need only J D K twenty-one, and no Docker.",
              "line": [0]},
             {"say": "From the `labs` folder, run the tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "From the labs folder, run the tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [1, 2]},
             {"say": "Write the four handlers in `RaftNode.kt`: the vote, the append, the reply and the commit index.",
              "voice": "Write the four handlers in raft node dot K T: the vote, the append, the reply and the commit index.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again. With the reference answer, all 14 tests passed, also the Figure 8 test.",
              "voice": "Run the tests again. With the reference answer, all fourteen tests passed, also the Figure eight test.",
              "line": [6, 7]},
             {"say": "Last, run the `replicate` scenario of `RaftDemo`, and find the payment that waits for a restart.",
              "voice": "Last, run the replicate scenario of raft demo, and find the payment that waits for a restart.",
              "line": [8, 9, 10, 11]},
         ]},
        {"part": 5, "title": "Back at the shop, pay-5 is saved",
         "chips": ["etcd, CockroachDB, TiKV, KRaft", "3 survive 1, 5 survive 2", "Writes stop with no majority"],
         "show": BASE, "set": DAY1, "links": DAY1_L,
         "beats": [
             {"say": "Back at the coffee shop, `n2` and `n3` are down. `pay-5` is on `n1`, `n4` and `n5`, so it is saved.",
              "voice": "Back at the coffee shop, N two and N three are down. Pay five is on N one, N four and N five, so it is saved.",
              "mark": [N5], "move": [[L51, "back", 0, "back"], [L54, "back", 150, "back"]],
              "notes": [["top", "pay-5 on 3 of 5", "mint"]]},
             {"say": "You run Raft in etcd, and so in Kubernetes. CockroachDB, TiKV and Kafka with KRaft use it too.",
              "voice": "You run Raft in E T C D, and so in Kubernetes. Cockroach D B, Ti K V and Kafka with K raft use it too.",
              "mark": [N4]},
             {"say": "Each stops writes when it loses its majority. So put the servers in three separate places.",
              "mark": [N1], "notes": [["top", "three separate places", "mint"]]},
             {"say": "A follower cannot tell a dead leader from a slow line. So the etcd guide sets the election timeout at ten times the round trip time, or more.",
              "voice": "A follower cannot tell a dead leader from a slow line. So the E T C D guide sets the election timeout at ten times the round trip time, or more.",
              "mark": [N2]},
             {"say": "In your code, look for two things. In how many places do your servers stand, and which read does your client use?",
              "mark": ["mia"], "notes": [["top", "which read do you use?", "sand"]]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


def checks(story=STORY):
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words = [], 0
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            big = "code" in (st.get("flat") or {})
            w, n = (60, 14) if big else (44, 8)
            if len(code["lines"]) > n:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l) > w:
                    bad.append(f"step {s + 1}: code line of {len(l)} characters: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w_ in re.findall(r"\b\w+ing\b", t.replace("Log Matching Property", "")):
                if w_.lower() not in ING_OK:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w_!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words: {sent[:40]}")
            for n_ in bt.get("notes", []):
                if len(n_[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n_[1].split())} words: {n_[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
