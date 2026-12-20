"""Lesson cons-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons04.py

The running example: five Raft servers, n1 to n5, that keep the log of card payments pay-1, pay-2, ... of one café.
They run in the simulator of the lab (labs/internals/src/*/sfz/cons/l04/), with the reference answer. The simulator
has its own clock and a seed, so each run prints the same timeline. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/cons-04.md. No stage: another agent adds it later.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
RAFT_DEMO = f"{lab}/demo/kotlin/sfz/cons/l04/demo/RaftDemo.kt"
MEMB_DEMO = f"{lab}/demo/kotlin/sfz/cons/l04/demo/MembershipDemo.kt"
NODE_SOL = f"{lab}/solution/kotlin/sfz/cons/l04/RaftNode.kt"
PAPER = "https://raft.github.io/raft.pdf"
ETCD_TUNING = "https://etcd.io/docs/v3.6/tuning/"
RAFT_DEV = "https://groups.google.com/g/raft-dev/c/t4xj6dJTP6E"
ETCD_RAFT = "https://github.com/etcd-io/raft"


def kfun(path, name):
    """One Kotlin function of a lab file, read from disk (from `fun name(` to its closing brace)."""
    src = read(path)
    start = src.index(f"fun {name}(")
    start = src.rfind("\n", 0, start) + 1
    depth, i = 0, src.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        if depth == 0:
            break
        i += 1
    lines = src[start:i + 1].splitlines()
    pad = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return "\n".join(l[pad:] for l in lines) + "\n"


def demo(main, args=None):
    a = f" -Pargs='{args}'" if args else ""
    return f"./gradlew :internals:demo -Pmain=sfz.cons.l04.demo.{main}{a} --console=plain -q"


def bash(cmds, file):
    return {"lang": "bash", "title": "in labs/", "src": "\n".join(cmds) + "\n", "run": cmds[0], "file": file}


# ------------------------------------------------------------------ part 1
S0 = """A payment counts as saved when 3 of the 5 servers hold it in their log. Raft calls it committed then, and not before.

The example of this lesson is the payment log of one café. Each card payment is one log entry: `pay-1`, `pay-2`, up to `pay-5`. Five servers, n1 to n5, keep a copy of the log. Each server applies the committed entries in log order to its own table of balances, the state machine. The same entries in the same order give the same balances.

Why 3 of 5? Any two groups of 3 servers out of 5 share at least one server. The box checks it: all 256 pairs of majorities of 5 servers share a server. So a later decision by any majority meets a server that holds the entry. In general, 2f + 1 servers survive f crashed servers: 5 servers survive 2.

Raft adds three rules to that count:

1. Time is cut into numbered terms, with one leader at most in each term.
2. Only the leader adds entries, and entries flow from the leader to the followers.
3. Only a server whose log holds each committed entry can win an election.

The figure is the end of one run of the lab simulator on the test Mac. The leader n5 got five payments while servers crashed. Index 6, `pay-5`, is on n1, n4 and n5, so it is committed. n2 and n3 were down, and their logs stop where they crashed.

Raft is from the paper of Ongaro and Ousterhout (2014). The simulator of this lesson follows Figure 2 of that paper, and its messages have the names of the paper.

Next action: run the box, and read the count of pairs."""


def fig0(wide):
    logs = [("n1", "follower", 6), ("n2", "down", 4), ("n3", "down", 5), ("n4", "follower", 6), ("n5", "leader", 6)]
    names = ["no-op", "pay-1", "pay-2", "pay-3", "pay-4", "pay-5"]
    label = ("The logs of five servers after one run. n1, n4 and n5 hold six entries, from no-op to pay-5. n2 is down "
             "with four entries and n3 is down with five. Index 6, pay-5, is on three of five servers, so it is committed.")
    if wide:
        s = Svg(700, 300, label)
        x0, cw, gap = 170, 76, 10
        for k in range(6):
            s.text(x0 + k * (cw + gap) + cw / 2, 20, f"index {k + 1}", "cap mute")
        for r, (n, role, size) in enumerate(logs):
            y = 30 + r * 44
            s.card(10, y, 150, 34, f"{n}  {role}", "stone" if role == "down" else "sky" if role == "leader" else "")
            for k in range(size):
                s.card(x0 + k * (cw + gap), y, cw, 34, names[k], "lilac")
        s.card(430, 258, 260, 34, "index 6 on 3 of 5: committed", "acc")
        return s.svg()
    s = Svg(340, 300, label)
    x0, cw, gap = 112, 34, 4
    for k in range(6):
        s.text(x0 + k * (cw + gap) + cw / 2, 20, str(k + 1), "cap mute")
    s.text(x0 - 10, 20, "index", "cap mute", "end")
    for r, (n, role, size) in enumerate(logs):
        y = 30 + r * 44
        s.card(4, y, 102, 34, f"{n} {role}", "stone" if role == "down" else "sky" if role == "leader" else "", "lbl sm")
        for k in range(size):
            s.card(x0 + k * (cw + gap), y, cw, 34, "t1", "lilac", "cap sm")
    s.card(40, 258, 260, 34, "index 6 on 3 of 5: committed", "acc")
    return s.svg()


FIG0 = figure(
    "Index 6 is on 3 of 5 logs, so it is committed",
    "The log of each server at the end of the run `replicate`. One card is one entry; each entry is from term 1.",
    fig0(True), fig0(False),
    "Run of `RaftDemo replicate` on the test Mac. The phone drawing shows the term of each entry, t1, in place of its command.")

# ------------------------------------------------------------------ part 2 (the video "raft" sits here)
S1 = """A follower that hears nothing from a leader for a random time starts an election in a new term. The first candidate with 3 votes leads that term.

Each server is a follower, a candidate or a leader, and each starts as a follower. The leader sends AppendEntries messages often, every 50 ms in the lab. An empty AppendEntries is a heartbeat. A follower that hears nothing for its election timeout starts an election:

1. It adds 1 to its term, becomes a candidate, and votes for itself.
2. It sends RequestVote to each other server.
3. A server gives one vote in each term, to the first candidate that asks. It writes the vote to disk before it answers.
4. A candidate with votes from a majority becomes the leader, and sends heartbeats at once.

Each message carries the term of its sender. A server that sees a higher term takes that term and becomes a follower. A server refuses a message with a lower term.

Why a random timeout? In the run of the figure, n5 timed out at 191 ms and n3 at 192 ms, in the same term. n1 and n4 voted for n5, n2 voted for n3, and n5 won with 3 votes at 204 ms. That was nearly a split vote. With equal timeouts, the box shows a split vote that never ends: 330 elections in 10,000 ms, and no leader.

The paper measured this on five servers. With no randomness, an election took more than 10 seconds, because of split votes. With 5 ms of randomness, the median time with no leader was 287 ms. The paper suggests a timeout of 150 to 300 ms. By default, etcd uses a heartbeat of 100 ms and an election timeout of 1,000 ms.

The timeout has a lower limit. A follower cannot tell a dead leader from a slow network. If the timeout is near the round trip time, followers start elections against a healthy leader.

Next action: run the `election` scenario, and find the server that timed out first."""


def fig1(wide):
    return sequence(
        "Sequence: n5 times out at 191 ms and asks for votes in term 1. n3 times out at 192 ms and also asks. n1 and n4 "
        "vote for n5, n2 votes for n3, and n5 wins term 1 with three votes.",
        [("n5", "sky"), (("n1 and n4", "n1, n4"), "lilac"), ("n2", "lilac"), ("n3", "sky")],
        [("note", 0, ("times out, 191 ms", "191 ms"), "stone", ("term 1", "term 1")),
         ("note", 3, ("times out, 192 ms", "192 ms"), "stone", ("term 1", "term 1")),
         ("call", 0, 1, ("RequestVote, term 1", "RequestVote")),
         ("call", 3, 2, ("RequestVote", "ask")),
         ("reply", 1, 0, ("two votes", "2 votes")),
         ("reply", 2, 3, ("one vote", "1 vote")),
         ("reply", 1, 3, ("two refusals: voted", "2 refusals")),
         ("note", 0, ("wins term 1", "wins"), "acc", ("3 of 5 votes, 204 ms", "3 of 5"))], wide=wide)


FIG1 = figure(
    "n5 asks first, so n5 wins term 1 with 3 votes",
    "The election of the run `replicate`, from the top to the bottom. Each server votes one time in term 1.",
    fig1(True), fig1(False),
    "Run of `RaftDemo replicate` on the test Mac. n3 voted for itself, so its own refusal of n5 is not drawn.")

# ------------------------------------------------------------------ part 3
S2 = """The leader adds each payment to its own log, sends it in AppendEntries, and commits it when a majority holds it. Then it answers the card reader.

AppendEntries carries the new entries and two numbers about the entry before them: its index, `prevLogIndex`, and its term, `prevLogTerm`. A follower accepts only if its own log has that entry. If the follower has entries after that point that differ, it cuts them and adds the new ones.

Why check one entry only? If two logs have an entry with the same index and term, the two logs are equal up to that entry. Raft calls this the Log Matching Property. Each accepted AppendEntries extends a matching start with matching entries, so one pair of numbers stands for the full history.

On a refusal, the leader moves `nextIndex` of that follower back by one and sends again, until the logs agree. The leader never deletes an entry of its own log. A lost message needs no special case: the next heartbeat sends again from `nextIndex`.

The leader keeps `matchIndex` for each follower: how far its log is known to match. When a majority holds an entry, the leader moves its commit index, applies the entry and answers. The followers learn the commit index from the field `leaderCommit` of the next AppendEntries.

In the box, 16 of 152 messages were lost, and each payment still committed. `pay-1` committed 12 ms after the leader added it, and `pay-3` 32 ms after, because lost messages delayed it. With n1 and n2 down, n5, n3 and n4 still made 3 of 5, so `pay-4` committed in 18 ms. After n3 also crashed, `pay-5` waited 326 ms, until n1 restarted.

A real server forces each entry to disk with `fsync` before it says "I have it", as in the lesson on write-ahead logging. The simulator keeps the log in memory and counts a restart as a disk that survived.

Next action: run the `replicate` scenario, and predict which payment waits for a restart."""


def fig2(wide):
    return sequence(
        "Sequence: a card reader sends pay-4 to the leader n5, which appends it at index 5 and sends AppendEntries to n3 "
        "and n4. Both answer with match index 5. Now three of five servers hold it, so n5 moves its commit index to 5 and "
        "answers OK. The next AppendEntries tells n3 the commit index.",
        [(("Card reader", "Reader"), "peach"), (("n5 leader", "n5"), "sky"), ("n3", "lilac"), ("n4", "lilac")],
        [("call", 0, 1, "pay-4"),
         ("note", 1, ("append at index 5", "index 5"), "lilac"),
         ("call", 1, 2, ("AppendEntries, prev 4", "prev 4")),
         ("call", 1, 3, ("AppendEntries, prev 4", "prev 4")),
         ("reply", 2, 1, ("match 5", "match 5")),
         ("reply", 3, 1, ("match 5", "match 5")),
         ("note", 1, ("commit index 5", "commit 5"), "acc", ("3 of 5 hold it", "3 of 5")),
         ("reply", 1, 0, "OK"),
         ("call", 1, 2, ("leaderCommit 5", "commit 5"))], wide=wide)


FIG2 = figure(
    "pay-4 commits when 3 of 5 servers hold it",
    "The messages of one payment in the run `replicate`, with n1 and n2 down. Only n3, n4 and n5 answer.",
    fig2(True), fig2(False),
    "Run of `RaftDemo replicate` on the test Mac: pay-4 was added at 339 ms and committed at 357 ms. n4 also gets leaderCommit.")

# ------------------------------------------------------------------ part 4
S3 = """A voter refuses a candidate whose log is less up to date than its own, so each new leader already holds each committed entry.

RequestVote carries the index and the term of the last entry of the candidate. Which log is more up to date? The log whose last entry has the higher term. If the last terms are equal, the longer log wins. So a long log that ends in an old term loses to a short log that ends in a newer term.

Put the majorities together. A committed entry is on a majority. A winner needs votes from a majority. The two majorities share a server, and that server votes only for a candidate that holds the entry.

One trap is left: Figure 8 of the paper. A new leader finds an entry of an older term on a majority. That entry can still be lost, because a server whose last entry has a newer term can win and overwrite it. So a leader counts copies only for entries of its own term. An older entry commits when an entry of the current term after it commits. For this reason, a new leader of the lab adds a `no-op` entry the moment it wins.

The box cuts the leader off. On the test Mac, n2 led term 1 and was cut off at 292 ms. A card reader still sent it `pay-2`, and n2 added it at index 3. It did not reach a majority, so `pay-2` never committed. The other four elected n1 in term 2, and n1 committed `pay-3`. When n2 came back at 573 ms, it saw term 2, stepped down, and dropped `pay-2`.

The card reader of `pay-2` got no answer, so it sends the payment again. The paper gives each command a unique serial number, so the state machine applies a repeat one time. Payment systems call this number an idempotency key.

Next action: run the `partition` scenario, and find the line where n2 drops `pay-2`."""


def fig3(wide):
    return sequence(
        "Sequence: n2, the leader of term 1, is cut off. A card reader sends it pay-2, and n2 appends it at index 3 with "
        "no majority. n1 wins term 2 and commits pay-3 on n3, n4 and n5. When n2 is reachable again, n1 sends "
        "AppendEntries of term 2, and n2 steps down and drops pay-2.",
        [(("Card reader", "Reader"), "peach"), (("n2 old leader", "n2"), "sky"), (("n1 new leader", "n1"), "sky"),
         (("n3, n4, n5", "n3 to n5"), "lilac")],
        [("note", 1, ("cut off, 292 ms", "cut off"), "stone"),
         ("call", 0, 1, "pay-2"),
         ("note", 1, ("index 3, term 1", "index 3"), "lilac", ("no majority", "no majority")),
         ("note", 2, ("wins term 2", "term 2"), "stone"),
         ("call", 2, 3, ("pay-3 at index 4", "pay-3")),
         ("reply", 3, 2, "stored"),
         ("note", 1, ("back, 573 ms", "back"), "stone"),
         ("call", 2, 1, ("AppendEntries, term 2", "term 2")),
         ("note", 1, ("drops pay-2", "drops pay-2"), "acc", ("steps down", "steps down"))], wide=wide)


FIG3 = figure(
    "Cut-off leader drops pay-2 on seeing term 2",
    "The run `partition`, from the top to the bottom. The card reader of pay-2 gets no answer.",
    fig3(True), fig3(False),
    "Run of `RaftDemo partition` on the test Mac. After the heal, each of the five logs ends with t2:no-op t2:pay-3.")

# ------------------------------------------------------------------ part 5
S4 = """Before a leader answers a read from its own copy, it checks with a heartbeat round that a majority still follows it. That method is ReadIndex.

Why check? A leader can be replaced and not know it. In the box of the part above, before the heal, n2 still printed `leader term 1 commit 2`. At the same time, n1 committed `pay-3` at index 4. A balance read from n2 then misses `pay-3`, also after another reader saw it. That breaks linearizability, the rule of the lesson "Linearizability: one copy, one timeline".

A read through the log is safe, and it costs the same as a write. The paper gives two cheaper ways:

1. ReadIndex. The leader notes its commit index. It sends a heartbeat round and waits for a majority to answer in its term. When it applied each entry up to the noted index, it answers. That is one round trip and no disk write.
2. A lease. The leader answers alone, because followers promise not to start an election for one timeout after they last heard from it. This is safe only if the clocks of the servers run at nearly the same rate.

A new leader must commit its `no-op` before ReadIndex works, because before that it does not know its own commit index. The cut-off n2 cannot finish a heartbeat round with a majority, so it cannot answer a ReadIndex read. It waits, and the read times out.

The library etcd-io/raft gives both methods. Its README says that the lease method depends on the clocks of all machines of the group. A clock that jumps and a process that pauses are the faults of the lessons on clocks and on process pauses.

Next action: read the figure, and mark the step that the cut-off n2 cannot finish."""


def fig4(wide):
    return sequence(
        "Sequence: a client asks the leader n1 for a balance. n1 notes its commit index 4 as the read index, and sends a "
        "heartbeat to n3 and n4. Both answer in term 2, so with its own vote three of five follow n1. n1 answers with "
        "the balance as of index 4.",
        [("Client", "peach"), (("n1 leader", "n1"), "sky"), ("n3", "lilac"), ("n4", "lilac")],
        [("call", 0, 1, ("read the balance", "read")),
         ("note", 1, ("read index = 4", "index 4"), "lilac", ("its commit index", "commit index")),
         ("call", 1, 2, "heartbeat"),
         ("call", 1, 3, "heartbeat"),
         ("reply", 2, 1, ("ack, term 2", "ack")),
         ("reply", 3, 1, ("ack, term 2", "ack")),
         ("note", 1, ("still the leader", "still leader"), "acc", ("3 of 5 in term 2", "3 of 5")),
         ("reply", 1, 0, ("balance as of index 4", "balance"))], wide=wide)


FIG4 = figure(
    "A ReadIndex read waits for 3 of 5 to answer",
    "The messages of one read with ReadIndex, from the top to the bottom. No entry goes to the log.",
    fig4(True), fig4(False),
    "From section 8 of the Raft paper. The lab simulator does not run reads; the state of n1 is from the run `partition`.")

# ------------------------------------------------------------------ part 6
S5 = """Change the members of a group one server at a time. Start a change only after the leader committed an entry of its own term.

Why is a change hard? Servers switch to the new list of members at different moments. For a time, some count majorities of the old list and some of the new list. Go from 3 servers to 5 in one step, and 2 old servers and 3 new servers can each make a majority. Then they elect two leaders in one term. The paper solves it with joint consensus: during the change, each decision needs a majority of both lists.

A simpler rule is one server at a time. Each majority of the old list then shares a server with each majority of the new list. The box shows it for 4 servers: adding S5 and removing S1 are each safe.

On 9 July 2015, Ongaro posted on the list raft-dev that this rule alone is not safe:

1. S1 leads term 1 of {S1, S2, S3, S4}. It adds S5, gives the change only to S5, and goes offline.
2. S2 leads term 2 with the votes of S2, S3 and S4. It removes S1, and commits that on S2 and S3.
3. S1 comes back and wins term 3 with the votes of S1, S4 and S5. Its new entry overwrites the committed change on S2 and S3.

Two changes started from the same list, so the two new lists differ by two servers. The box finds 3 of 64 pairs of majorities that share no server. The fix of the post is one rule. A leader adds no change of members before it commits an entry of its own term, its `no-op`.

The same box shows the jump from 3 to 5 servers: 3 of 64 pairs of majorities share no server.

Next action: run the default scenario of `MembershipDemo`, and find the pair {S1, S4, S5} and {S2, S3}."""


def fig5(wide):
    return sequence(
        "Sequence: S1 leads term 1, adds S5 and gives the change only to S5, then goes offline. S2 leads term 2, removes "
        "S1, and commits that on S3. S1 comes back with the votes of S4 and S5, wins term 3, and its entry overwrites "
        "the committed change on S3.",
        [("S1", "sky"), (("S4 and S5", "S4, S5"), "lilac"), ("S2", "sky"), ("S3", "lilac")],
        [("note", 0, ("leads term 1", "term 1"), "stone"),
         ("call", 0, 1, ("add S5, only to S5", "add S5")),
         ("note", 0, "offline", "stone"),
         ("note", 2, ("leads term 2", "term 2"), "stone"),
         ("call", 2, 3, ("remove S1", "remove S1")),
         ("reply", 3, 2, "stored"),
         ("note", 2, ("committed on S2, S3", "committed"), "lilac"),
         ("reply", 1, 0, ("votes, term 3", "votes")),
         ("call*", 0, 3, ("S1 overwrites the committed entry", "overwrites"))], wide=wide)


FIG5 = figure(
    "2 changes from one list: S1 overwrites a commit",
    "The counter-example of the raft-dev post, from the top to the bottom. Each change adds or removes one server.",
    fig5(True), fig5(False),
    "From Ongaro on raft-dev, 9 July 2015. `MembershipDemo` on the test Mac found the same two majorities: {S1, S4, S5} and {S2, S3}.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cons-04",
 "format": 2,
 "title": "Consensus with Raft",
 "minutes": 65,
 "goal": "By the end, you can build the four handlers of a Raft server in a simulator. You can say why a committed entry survives a crash of the leader. You can also say when a read and a change of members are safe.",
 "before": [
  {"id": "cons-03", "idea": "Any two majorities of one group of servers share at least one server, so a decision of one majority reaches each later majority."},
  {"id": "repl-01", "idea": "One leader takes each write and sends its log to the followers, and a failover must not lose a write that a client saw confirmed."},
  {"id": "dist-02", "idea": "A server cannot tell a dead peer from a slow network, so it uses a timeout on heartbeats."}
 ],
 "warmup": {
  "q": "Five Raft servers keep a payment log. The leader adds `pay-4`. Two followers are down, and the other two store it. What does the leader do next?",
  "options": ["It waits until the two crashed followers restart",
              "It commits `pay-4`, because three of five servers hold it",
              "It commits `pay-4` only after an fsync on all five servers",
              "It starts a new election, because two servers do not answer"],
  "answer": 1,
  "why": "On the test Mac, the lab simulator ran this case. With n1 and n2 down, the leader n5 committed `pay-4` 18 ms after it added it. n5, n3 and n4 are 3 of 5, a majority. A commit needs a majority, not each server, so two slow or dead servers do not stop the writes."
 },
 "sections": [
  {"h": "A log on five servers", "body": S0, "figure": FIG0,
   "refs": [{"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm (extended version)", "url": PAPER, "kind": "read"}],
   "try": {"title": "Check that majorities of 5 overlap", "minutes": 3,
    "steps": ["Read `MembershipDemo.kt`. It lists each majority of two lists of servers.",
              "Predict how many pairs of majorities of 5 servers share no server.",
              "From the `labs` folder, run the box. No Docker is necessary."],
    "code": bash([demo("MembershipDemoKt", "S1,S2,S3,S4,S5 S1,S2,S3,S4,S5")], MEMB_DEMO),
    "expect": "```text\n  {S1, S2, S3, S4, S5} and {S1, S2, S3, S4, S5}: all 256 pairs of majorities share a server\n```\n\nA list of 5 servers has 16 majorities: 10 of 3 servers, 5 of 4, and 1 of 5. So there are 256 pairs, and each pair shares a server."}},
  {"h": "Terms, votes and random timers", "body": S1, "figure": FIG1,
   "refs": [{"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm, section 5.2 and section 9.3", "url": PAPER, "kind": "read"},
            {"title": "etcd v3.6: Tuning (heartbeat interval and election timeout)", "url": ETCD_TUNING, "kind": "docs"}],
   "try": {"title": "Watch an election, then a split vote", "minutes": 4,
    "steps": ["Run the `election` scenario. Each message takes 1 to 10 ms, and a seed fixes each random choice.",
              "Find the server that timed out first, and count its votes.",
              "Predict what occurs when each timeout is 150 ms and each message 5 ms. Then run `split`."],
    "code": bash([demo("RaftDemoKt", "election"), demo("RaftDemoKt", "split")], RAFT_DEMO),
    "expect": "```text\nt=  186  n4  times out, starts an election for term 1\nt=  187  n1  votes for n4 in term 1\nt=  190  n2  votes for n4 in term 1\nt=  190  n3  votes for n4 in term 1\nt=  192  n4  wins term 1 with 3 votes\nt=  194  n5  votes for n4 in term 1\nt=  200  n4  commits no-op at 1\n```\n\n```text\nt=  150  n1  times out, starts an election for term 1\n...\nt=  150  n5  times out, starts an election for term 1\nt=  155  all 20 refusals: every server already voted for itself in term 1\nt=  300  n1  times out, starts an election for term 2\n...\nafter 10,000 ms: 330 elections started, highest term 66, leader: none\n```\n\nn4 timed out first and won term 1 at 192 ms. A vote arrives some ms after the voter sends it, so n4 counts 3 votes at 192 ms. With equal timers, all five servers vote for themselves in the same ms, every 150 ms. The seed makes each run equal; `-Pargs='election 7'` gives another run, where n5 wins."}},
  {"h": "AppendEntries and the commit index", "body": S2, "figure": FIG2,
   "refs": [{"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm, section 5.3", "url": PAPER, "kind": "read"}],
   "try": {"title": "Copy payments through lost messages", "minutes": 4,
    "steps": ["Run the `replicate` scenario. One message in ten is lost, and followers crash.",
              "Before you read the end, predict which payment waits for a restart.",
              "Compare the five logs at the end, and the commit index of each."],
    "code": bash([demo("RaftDemoKt", "replicate")], RAFT_DEMO),
    "expect": "```text\nt=  204  n5  wins term 1 with 3 votes\nt=  214  n5  commits no-op at 1\nt=  224  client \"pay-1\" to n5, appended at index 2 in term 1\nt=  236  n5  commits pay-1 at 2\nt=  234  client \"pay-3\" to n5, appended at index 4 in term 1\nt=  266  n5  commits pay-3 at 4\nt=  339  n1  crashes\nt=  339  n2  crashes\nt=  339  client \"pay-4\" to n5, appended at index 5 in term 1\nt=  357  n5  commits pay-4 at 5\nt=  489  n3  crashes\nt=  489  client \"pay-5\" to n5, appended at index 6 in term 1\nt=  789  n1  restarts as a follower in term 1 with 4 log entries\nt=  815  n5  commits pay-5 at 6\nn1  follower  term 1  commit 6  log t1:no-op t1:pay-1 t1:pay-2 t1:pay-3 t1:pay-4 t1:pay-5\nn2  down      term 1  commit 4  log t1:no-op t1:pay-1 t1:pay-2 t1:pay-3\nn3  down      term 1  commit 5  log t1:no-op t1:pay-1 t1:pay-2 t1:pay-3 t1:pay-4\nn4  follower  term 1  commit 6  log t1:no-op t1:pay-1 t1:pay-2 t1:pay-3 t1:pay-4 t1:pay-5\nn5  leader    term 1  commit 6  log t1:no-op t1:pay-1 t1:pay-2 t1:pay-3 t1:pay-4 t1:pay-5\nmessages sent: 152, lost: 16\n```\n\nThe box shows some lines of the timeline. `pay-5` sat on n4 and n5 only, so it waited until n1 restarted with 4 entries and got the two missing ones. The log of a crashed server stops where it crashed."}},
  {"h": "Why a new leader has each commit", "body": S3, "figure": FIG3,
   "refs": [{"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm, sections 5.4 and 8", "url": PAPER, "kind": "read"}],
   "try": {"title": "Cut the leader off", "minutes": 4,
    "steps": ["Run the `partition` scenario. The leader is cut off and gets one more payment.",
              "Before the heal, compare the commit index of n1 and of n2.",
              "After the heal, find the line where n2 drops an entry."],
    "code": bash([demo("RaftDemoKt", "partition")], RAFT_DEMO),
    "expect": "```text\nt=  292  n2  is cut off from the network\nt=  292  client \"pay-2\" to n2, appended at index 3 in term 1\nt=  453  n1  wins term 2 with 3 votes\nt=  461  n1  commits no-op at 3\nt=  488  n1  commits pay-3 at 4\n-- before the partition heals:\nn1  leader    term 2  commit 4  log t1:no-op t1:pay-1 t2:no-op t2:pay-3\nn2  leader    term 1  commit 2  log t1:no-op t1:pay-1 t1:pay-2\nt=  573  n2  is reachable again\nt=  608  n2  steps down: saw term 2 from n1\nt=  608  n2  drops t1:pay-2 from index 3: they conflict with n1's log\n-- after:\nn2  follower  term 2  commit 4  log t1:no-op t1:pay-1 t2:no-op t2:pay-3\n```\n\nThe box shows some lines. For about 300 ms, two servers print `leader`: n1 in term 2 and n2 in term 1. Only n1 can commit. `pay-2` was never on a majority, so no client was told that it is saved."}},
  {"h": "Safe reads: ReadIndex or a lease", "body": S4, "figure": FIG4,
   "refs": [{"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm, section 8", "url": PAPER, "kind": "read"},
            {"title": "etcd-io/raft: features (linearizable reads, lease reads)", "url": ETCD_RAFT, "kind": "read"}],
   "try": {"title": "Find the stale read", "minutes": 3,
    "steps": ["Use the output of the `partition` run, before the heal.",
              "A client reads the log of n2 at 500 ms. Write the payments that it sees.",
              "Write what a ReadIndex read on n2 does at 500 ms."],
    "expect": "The local read of n2 sees `pay-1` and `pay-2`. It misses `pay-3`, which n1 committed at 488 ms, and it shows `pay-2`, which never committed. A ReadIndex read on n2 sends a heartbeat round in term 1. No server answers, because n2 is cut off, so n2 never answers the read. After the heal, the reply of n1 carries term 2, and n2 steps down."}},
  {"h": "Change members one at a time", "body": S5, "figure": FIG5,
   "refs": [{"title": "Ongaro on raft-dev: bug in single-server membership changes (9 July 2015)", "url": RAFT_DEV, "kind": "read"},
            {"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm, section 6", "url": PAPER, "kind": "read"}],
   "try": {"title": "Find two majorities that never meet", "minutes": 3,
    "steps": ["Start from C = {S1, S2, S3, S4}. D adds S5, and E removes S1.",
              "Predict: does each majority of D meet each majority of E?",
              "Run the default scenario, then the jump from 3 to 5 servers."],
    "code": bash([demo("MembershipDemoKt"), demo("MembershipDemoKt", "S1,S2,S3 S1,S2,S3,S4,S5")], MEMB_DEMO),
    "expect": "```text\nC = {S1, S2, S3, S4}   D = C + S5 = {S1, S2, S3, S4, S5}   E = C - S1 = {S2, S3, S4}\n\none change at a time:\n  {S1, S2, S3, S4} and {S1, S2, S3, S4, S5}: all 80 pairs of majorities share a server\n  {S1, S2, S3, S4} and {S2, S3, S4}: all 20 pairs of majorities share a server\n\ntwo changes, each started from C by a different leader:\n  {S1, S2, S3, S4, S5} and {S2, S3, S4}: 3 of 64 pairs share no server\n    {S1, S2, S5} and {S3, S4}\n    {S1, S3, S5} and {S2, S4}\n    {S1, S4, S5} and {S2, S3}\n```\n\n```text\n  {S1, S2, S3} and {S1, S2, S3, S4, S5}: 3 of 64 pairs share no server\n    {S1, S2} and {S3, S4, S5}\n    {S1, S3} and {S2, S4, S5}\n    {S2, S3} and {S1, S4, S5}\n```\n\nEach single change is safe. Two changes from C are not: the last pair of the first run is the 2015 counter-example."}}
 ],
 "analogy": "Picture the café notebook of the lesson on one leader, now copied at five branches. The head clerk numbers each new line and phones it to each branch. A line counts when three of five branches wrote it down.\n\nThe head clerk also calls each branch often, like the hiker who texts \"all good\". A branch that hears nothing for 1 minute asks the others to make it head clerk for the next shift. Each branch says yes to one caller in each shift. The picture breaks at the phone. A branch cannot tell a head clerk who fainted from a bad line, so Raft uses timers and shift numbers.",
 "in_your_world": "You run Raft when you run etcd (and so Kubernetes), CockroachDB, TiKV or Kafka with KRaft. Each of them stops writes when it loses its majority. So a group of 3 survives one lost server, and a group of 5 survives two. Put the servers in three separate places, so that one lost place leaves a majority. The etcd tuning guide sets the election timeout at 10 times the round trip time or more. Check that value before you stretch a group across regions.",
 "mistake": "The usual mistake is to read from the leader with no check, because \"the leader has each committed entry\". A leader that is cut off still believes it leads, and it answers with old data while a new leader commits. Read through ReadIndex, or through the log. Use a lease read only if you trust the clocks of each server and your process never pauses.",
 "worked": {
  "title": "Repair the log of a follower by hand",
  "steps": [
   {"say": "The leader of term 3 has four entries. A follower holds two extra entries at index 4 and index 5. The leader of term 2 wrote them, and they never committed.", "lang": "text",
    "code": "index:     1    2    3    4    5\nleader:    t1   t1   t2   t3\nfollower:  t1   t1   t2   t2   t2"},
   {"say": "The leader sets `nextIndex` of the follower to 5 and sends `prevLogIndex` 4, `prevLogTerm` 3. The follower has term 2 at index 4, so it refuses.", "lang": "text",
    "code": "AppendEntries(term 3, prevLogIndex 4, prevLogTerm 3, entries [])\nfollower: termAt(4) = 2, not 3  ->  refuse"},
   {"say": "The leader moves `nextIndex` back to 4. It sends `prevLogIndex` 3, `prevLogTerm` 2, and its own entry at index 4. The check passes.", "lang": "text",
    "code": "AppendEntries(term 3, prevLogIndex 3, prevLogTerm 2, entries [t3 @4])\nfollower: termAt(3) = 2  ->  match"},
   {"say": "At index 4, the follower has term 2 and the new entry has term 3: a conflict. The follower cuts index 4 and index 5, and adds the new entry. This is the loop of the reference answer.", "lang": "kotlin",
    "code": "var index = req.prevLogIndex                    // 3\nfor (e in req.entries) {\n    index++                                     // 4\n    if (index <= lastLogIndex) {\n        if (termAt(index) == e.term) continue   // same entry: keep it\n        while (log.size >= index) log.removeAt(log.size - 1)  // cuts 4 and 5\n    }\n    log += e                                    // t3 at 4\n}"},
   {"say": "The follower replies with success and match index 4. Index 4 is from term 3, the current term, so the leader commits it when a majority holds it.", "lang": "text",
    "code": "follower:  t1   t1   t2   t3\nreply:     success, matchIndex 4\nleader:    matchIndex[f] = 4, nextIndex[f] = 5"}
  ]
 },
 "lab": {
  "title": "Build the core of Raft in a simulator",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/cons/l04/RaftNode.kt", f"{lab}/main/kotlin/sfz/cons/l04/Messages.kt", f"{lab}/main/kotlin/sfz/cons/l04/Cluster.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.cons.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 tests failed.",
   "Read `Messages.kt` and the part of `RaftNode.kt` below the line \"provided\". `Cluster.kt` checks the safety rules each simulated ms.",
   "Write `handleRequestVote`. Run the tests: the first 2 pass.",
   "Write `handleAppendEntries`: the term check, the `prevLogIndex` check, the cut of a conflict, the commit index. 4 more tests pass.",
   "Write `handleAppendReply` and `advanceCommitIndex`. All 14 pass, also the Figure 8 test and the 5 cluster tests."
  ],
  "hints": [
   "In `handleAppendEntries`, check `req.prevLogIndex > lastLogIndex` before you call `termAt(req.prevLogIndex)`.",
   "Never cut entries that match. A late AppendEntries with fewer entries must leave the newer entries in place.",
   "In `advanceCommitIndex`, go from `lastLogIndex` down to `commitIndex + 1`, and stop at the first entry that is not from `currentTerm`."
  ],
  "done_when": "All 14 tests in `RaftTest` pass."
 },
 "drill": {
  "title": "Write the AppendEntries handler from memory",
  "minutes": 6,
  "prompt": "Close the lab. Write `handleAppendEntries(req)` for a follower. Include the term check and the check of `prevLogIndex` and `prevLogTerm`. Add the loop that cuts at the first conflict, and the commit index. Logs start at index 1, and `termAt(0)` is 0.\n\nThen compare with the answer. `receive` already took any higher term.",
  "answer": {"lang": "kotlin", "title": "RaftNode.kt (reference answer)", "src": kfun(NODE_SOL, "handleAppendEntries"), "file": NODE_SOL}
 },
 "recap": [
  "A payment is committed when a majority of the five servers holds it, and any two majorities share a server.",
  "A follower that hears no heartbeat for a random timeout starts an election, and each server votes one time in each term.",
  "AppendEntries checks the entry before the new ones, so one matching pair proves the full history, and a majority commits.",
  "Voters refuse a less up-to-date log, and a leader counts copies only in its own term, so each new leader holds each commit.",
  "A leader answers a read only after a heartbeat round to a majority (ReadIndex), or inside a lease that trusts the clocks.",
  "Members change one server at a time, and only after the leader committed an entry of its own term."
 ],
 "quiz": [
  {"q": "A candidate's log ends at index 8, term 2. A voter's log ends at index 5, term 3. The voter has not voted in this term. Does it give its vote?",
   "options": ["Yes, because the log of the candidate is longer", "Yes, because the voter has not voted in this term",
               "No, because the last entry of the voter has a higher term", "Only if the term of the candidate is above 8"],
   "answer": 2,
   "why": "Raft compares the terms of the last entries first, and the lengths only when the terms are equal. The term 3 entry of the voter can be committed, and a leader whose log ends in term 2 does not have it."},
  {"q": "The leader of term 4 finds an entry of term 2 at index 6, on three of five servers. Can it mark index 6 committed now?",
   "options": ["Yes, because a majority holds it", "No: an entry of term 4 must reach a majority first, and index 6 commits with it",
               "No, because a new leader deletes the entries of old terms", "Only when all five servers hold it"],
   "answer": 1,
   "why": "This is Figure 8 of the paper. A server whose last entry has a newer term can still win and overwrite the old entry. So a leader counts copies only for its own term, and the `no-op` of a new leader gives it such an entry at once."},
  {"q": "A Raft leader answers reads from its own copy with no check. A network fault cuts it off, and the others elect a new leader that commits a refund. A customer reads from the old leader. What occurs?",
   "options": ["The read is current, because a leader holds each committed entry", "The read waits until the network fault ends",
               "The old leader refuses, because it sees the higher term", "The read misses the refund, which breaks linearizability"],
   "answer": 3,
   "why": "The old leader holds the entries that committed before it was cut off, not the refund. It did not hear the higher term, so it answers with old data. In the `partition` run, n2 still printed `leader term 1` while n1 committed `pay-3`. ReadIndex needs a heartbeat round with a majority, and a cut-off leader cannot finish it.",
   "from": "cons-02"},
  {"q": "A follower says that it stored an entry before its fsync, and then it loses power. Why does that break Raft?",
   "options": ["The leader counted that follower, so a committed entry can now be on less than a majority", "The follower now votes two times in one term",
               "AppendEntries fails forever on that follower", "Nothing breaks, because the leader still has the entry"],
   "answer": 0,
   "why": "Committed means on the disks of a majority. If one of three copies is lost, a new leader can win with the votes of servers that do not have the entry. It then overwrites an entry that a client saw as OK. It is the rule of the write-ahead log: say \"stored\" only after the data is on disk.",
   "from": "store-06"},
  {"q": "From four servers, leader A adds a fifth server, and a later leader B removes a server before A's change committed. Why is that unsafe?",
   "options": ["Five servers cannot elect a leader", "A change of members needs all servers to answer",
               "The two new lists differ by two servers, so two majorities can share no server", "The removed server keeps its vote forever"],
   "answer": 2,
   "why": "`MembershipDemo` found 3 of 64 pairs of majorities of {S1..S5} and {S2, S3, S4} that share no server. The fix of the 2015 post: a leader adds no change before it commits an entry of its own term."}
 ],
 "terms": [
  {"term": "Consensus", "plain": "Servers that can crash and lose messages agree on one value, or on one order of log entries."},
  {"term": "Majority (quorum)", "plain": "More than half of the servers, such as 3 of 5. Any two majorities share a server."},
  {"term": "Term", "plain": "A numbered period of Raft with one leader at most. Each term starts with an election."},
  {"term": "Election timeout", "plain": "The random time that a follower waits with no message from a leader before it starts an election."},
  {"term": "AppendEntries", "plain": "The message of the leader that copies entries to a follower. An empty one is a heartbeat."},
  {"term": "Committed entry", "plain": "An entry on a majority of the servers. It is never lost, and each server applies it in order."},
  {"term": "Log Matching Property", "plain": "If two logs have an entry with the same index and term, they are equal up to that entry."},
  {"term": "ReadIndex", "plain": "A safe read: the leader notes its commit index, checks with a majority that it still leads, then answers."}
 ],
 "explain_back": {
  "prompt": "The leader of a group of five crashes right after it committed a payment. Only two followers store that payment. Use the vote rule to explain why the payment is not lost.",
  "answer": "The payment is committed, so three servers hold it: the old leader and two followers. A new leader needs three votes. The old leader is down, so any three of the four live servers include one of the two followers that hold the payment. That follower refuses a candidate whose log is less up to date than its own, so it votes only for a candidate that also holds the payment. The winner has the payment, and a leader never deletes its own entries, so it copies the payment to the others."
 },
 "deeper": {
  "minutes": 10,
  "body": "Log compaction. A log cannot grow forever. Section 7 of the paper lets each server save a snapshot of its state machine and drop the log up to that point. A follower that is far behind gets the snapshot of the leader through a third message, InstallSnapshot.\n\nThe Raft library of etcd. The README of etcd-io/raft lists linearizable reads by the leader and by followers, and lease reads that depend on the clocks of all machines. It also lists a step down when the leader loses its majority, and leadership transfer. It names etcd, Kubernetes, CockroachDB and TiDB among its users.\n\nKafka. Kafka also runs Raft, as KRaft, for the records of the cluster. The lesson \"Coordination services: ZooKeeper, etcd and KRaft\" runs it in Docker.\n\nThe election timeout in production. The etcd tuning guide sets the heartbeat interval near the round trip time between members. It sets the election timeout at 10 times the round trip time or more. The Raft paper gives the rule broadcastTime much less than electionTimeout, much less than the mean time between failures of one server."
 },
 "sources": [
  {"title": "Ongaro and Ousterhout: In Search of an Understandable Consensus Algorithm (extended version, 2014)", "url": PAPER},
  {"title": "Ongaro on raft-dev: bug in single-server membership changes (9 July 2015)", "url": RAFT_DEV},
  {"title": "etcd-io/raft", "url": ETCD_RAFT},
  {"title": "etcd v3.6: Tuning", "url": ETCD_TUNING}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/cons04_stage.py), added by another agent
from cons04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
