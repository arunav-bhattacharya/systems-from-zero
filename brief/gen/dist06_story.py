#!/usr/bin/env python3
"""The story video of dist-06, "Ordering without a shared clock: logical clocks and IDs": writes
content/story/dist-06.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist06_stage.py):
the same group chat, the same Anna, Ben and Nina, the same chat board, counter and id maker, and it plays alone.

The plan:
- The place: your group chat. Anna asks a question, and Ben answers it. In the code, each phone is a node, and the chat is the order of the events (the card payment pay-81723: node A approves, node B captures).
- The people: Anna and Ben, two phones in the chat (node A, later the merchants shard; node B, later the payouts shard), and Nina, a friend outside the chat (the server of the shop).
- The stake: Anna's phone runs 40 seconds ahead, so Ben's answer shows above her question. In the code, the capture sorts 35 ms before its approval, and with 50 ms of skew 657 of 1,950 messages arrive before they leave.
- Steps 1 to 4 (part 1): the chat and the stake; pay-81723 with A 40 ms ahead; CausalityDemo (0, 17, 153, 657 messages backwards); happens-before in three cases, concurrent events, and the rule if a then b, T(a) < T(b).
- Steps 5 to 7 (part 2): each person counts (Lamport, 1978, three rules, LamportClock.receive); a sequence diagram of LamportDemo: row 6 reads 18 ms after a send at 33 ms and still gets (4,1) above (3,0); the limits: 20 concurrent pairs ordered, no time, (2,2) before (3,0) against real time, vector clocks.
- Steps 8 to 10 (part 3): the plain one-number clock of the paper drifts ahead with no limit; the HLC pair (l, c) and HybridClock.local; a receive keeps the time of the message and counts on; pack in 48 and 16 bits; HlcDemo: c = 0 for about 90% at 1 to 9 ms, 53.5% and c up to 19 and l 88 ms ahead at 100 ms; the paper saw about 95%.
- Steps 11 to 13 (part 4): the id maker: one counter (a trip per id), UUIDv4 (122 random bits, no order), time first (UUIDv7 48 bits, Snowflake 41, 10, 12 bits); the capture id 40 ms behind sorts first; a clock step back: naive 3 distinct of 6, fixed 6 of 6; SnowflakeIds.next with maxOf(clock(), lastMs).
- Steps 14 to 16 (part 5): the hold on M-0042 and a phone call to Nina; a sequence diagram: hold (1000,0), payout (950,0), paid; Lamport (501,0) and (301,1) also fail; three ways out: carry the stamp (MongoDB cluster time), one counter (TiDB, hold 1 and payout 2, failover at 1001, a round trip each), or a bounded clock and a wait; choose by the order that you need.
- Steps 17 and 18: how to do it on your computer (19 tests fail, then pass; the demos); the return.
- The first fix that fails: better phone clocks. NTP gives no bound to count on, and 2 ms of skew already sends 17 messages backwards. Then the plain one-number clock l = max(l + 1, l of the message + 1, wall clock): a loop of messages pushes it ahead of real time with no limit.
- The turn: let the stamp grow along each message and each event of one node: a Lamport count, then an HLC, which keeps the clock in the stamp.
- The real thing: LamportClock and HybridClock and SnowflakeIds of the lab, and the output of CausalityDemo, LamportDemo, HlcDemo, SnowflakeDemo and ExternalOrderDemo, in code panels and two sequence diagrams.
- The cost or the limit: a smaller stamp does not mean earlier; a Lamport stamp says nothing about time; time-first ids sort by the clock of the maker; news that no message carries gets no order, and one counter costs a round trip for each stamp.
- The return: back in the chat, each answer sorts after its question. In your code, look for each sort by created_at across pods, and for each path, such as a webhook, that carries no stamp.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist06_stage import STAGE         # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-06"   # the measured output of the demos and the lab tests on the test Mac
LESSON = json.loads((ROOT / "content/lessons/dist-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "lamport": (LAB / "solution/kotlin/sfz/dist/l06/Lamport.kt").read_text(),
    "hybrid": (LAB / "solution/kotlin/sfz/dist/l06/Hybrid.kt").read_text(),
    "snow": (LAB / "solution/kotlin/sfz/dist/l06/Snowflake.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):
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


AC, BC, AN, NB = "ac", "bc", "an", "nb"
ALL = ["chat", "anna", "ben"]
HIDE_X = {AN: "hide", NB: "hide"}
Q0 = {"chat": {"rows": ["ask", "", "", ""]}}
BAD = {"chat": {"rows": ["answer", "ask", "", ""]}}
LAM = {"chat": {"rows": ["(3,0) ?", "(4,1) !", "", ""]}}
HLC = {"chat": {"rows": ["(l,0) ?", "(l,1) !", "", ""]}}

things = json.loads(json.dumps(STAGE["things"]))
# the deeper steps: the time server of the phones (the first fix that fails: better clocks)
things["chat"]["tag"] = "over"      # the name above the board: Nina stands in front of it from step 13
things["ntp"] = {"kind": "TallClock", "at": [6, -6], "phone": None, "name": "Time server"}

SEQ_LAMPORT = seq(["n0", "n1", "n2"], [
    {"from": "n0", "to": "n2", "label": "m0: send (1,0), recv (2,2)"},
    {"from": "n0", "to": "n0", "label": "local: (2,0)"},
    {"from": "n0", "to": "n1", "label": "send m1: (3,0), 33 ms"},
    {"from": "n1", "to": "n1", "label": "recv m1: (4,1), 18 ms"},
], label="LamportDemo: a receive jumps past the stamp of its send, whatever its wall clock reads")

SEQ_HOLD = seq(["Anna: merchants", "Nina: shop", "Ben: payouts"], [
    {"from": "Anna: merchants", "to": "Anna: merchants", "label": "hold M-0042: (1000,0)"},
    {"from": "Anna: merchants", "to": "Nina: shop", "label": "webhook", "kind": "async"},
    {"from": "Nina: shop", "to": "Ben: payouts", "label": "payout P-9, 30 ms later"},
    {"from": "Ben: payouts", "to": "Nina: shop", "label": "payout (950,0): PAID", "kind": "reply"},
], label="The hold and the payout: the link runs through the shop server, and no stamp goes with it")

STORY = {
    "slug": "dist-06", "lesson": "dist-06", "section": 0,
    "title": "A group chat with no shared clock: count, do not trust the time",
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
        # ================= part 1: wall clocks put effects first
        {"part": 0, "title": "Ben's answer shows above Anna's question",
         "chips": ["Each phone stamps by its own clock", "Anna's phone: 40 s ahead", "The answer sorts first"],
         "show": ALL, "links": HIDE_X,
         "beats": [
             {"say": "Here is your group chat. Anna asks a question, and Ben answers it.",
              "mark": ["chat"], "move": [[AC, "msg", 0], [BC, "msg", 1200, "back"], [BC, "msg", 2200]],
              "set": Q0, "notes": [["top", "one question, one answer", "sand"]]},
             {"say": "Each phone stamps each message with its own clock. The chat sorts the messages by those stamps.",
              "mark": ["chat"], "set": Q0, "notes": [["top", "sorted by the stamps", "plain"]]},
             {"say": "Anna's phone runs 40 seconds ahead. Make a guess: where does Ben's answer show?",
              "voice": "Anna's phone runs forty seconds ahead. Make a guess: where does Ben's answer show?",
              "mark": ["anna"], "set": Q0, "notes": [["left", "40 seconds ahead", "danger"]]},
             {"say": "It shows above her question. The answer comes first, and the question comes after it.",
              "mark": ["chat"], "set": BAD, "notes": [["top", "the answer sorts first", "danger"]]},
         ]},
        {"part": 0, "title": "A capture sorts before the approval that caused it",
         "chips": ["`pay-81723`: approve on A, capture on B", "A is 40 ms ahead", "Capture sorts 35 ms early"],
         "show": ALL, "set": BAD, "links": HIDE_X,
         "beats": [
             {"say": "In the code, each phone is a node, one machine of the system. Anna is node A, and Ben is node B.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: node A", "sand"], ["right", "Ben: node B", "sand"]]},
             {"say": "Node A approves the card payment `pay-81723` and sends a message to B. B captures it 5 milliseconds later.",
              "voice": "Node A approves the card payment pay eight one seven two three, and sends a message to B. B captures it five milliseconds later.",
              "mark": ["ben"], "move": [[AC, "msg", 0], [BC, "msg", 1200, "back"]]},
             {"say": "The clock of A runs 40 milliseconds ahead. So A stamps the approval at real time plus 40.",
              "voice": "The clock of A runs forty milliseconds ahead. So A stamps the approval at real time plus forty.",
              "mark": ["anna"], "notes": [["left", "approve: real + 40 ms", "plain"]]},
             {"say": "B stamps the capture at real time plus 5. Sorted by the stamps, the capture comes 35 milliseconds before its approval.",
              "voice": "B stamps the capture at real time plus five. Sorted by the stamps, the capture comes thirty-five milliseconds before its approval.",
              "mark": ["chat"], "notes": [["right", "capture: real + 5 ms", "plain"], ["top", "capture 35 ms early", "danger"]]},
             {"say": "Better clocks are the first fix. But a time server, NTP, gives no bound on the skew that you can count on.",
              "voice": "Better clocks are the first fix. But a time server, N T P, gives no bound on the skew that you can count on.",
              "mark": ["ntp"], "add": ["ntp"], "notes": [["top", "first fix: better clocks", "danger"]]},
         ]},
        {"part": 0, "title": "From 2 ms of skew, messages go backwards",
         "chips": ["`CausalityDemo`: 20 histories, 4 nodes", "Messages take 1 to 20 ms", "50 ms skew: 657 of 1,950"],
         "show": ALL, "set": BAD, "links": HIDE_X,
         "code": {"title": "Output of CausalityDemo", "lines": cut("box1 run_CausalityDemo",
             "max skew   messages backwards",
             "    0 ms       0 of  1954",
             "    2 ms      17 of  1950",
             "   10 ms     153 of  1950",
             "   50 ms     657 of  1950")},
         "beats": [
             {"say": "How often does this happen? The demo plays 20 histories of 300 events on 4 nodes, and a message takes 1 to 20 milliseconds.",
              "voice": "How often does this happen? The demo plays twenty histories of three hundred events on four nodes, and a message takes one to twenty milliseconds.",
              "mark": ["chat"], "line": [0]},
             {"say": "With clocks that agree, no message arrived before it was sent. With 2 milliseconds of skew, 17 did.",
              "voice": "With clocks that agree, no message arrived before it was sent. With two milliseconds of skew, seventeen did.",
              "mark": ["chat"], "line": [1, 2], "notes": [["top", "2 ms: 17 backwards", "danger"]]},
             {"say": "With 10 milliseconds, 153 of 1,950 messages did.",
              "voice": "With ten milliseconds, one hundred fifty-three of one thousand nine hundred fifty messages did.",
              "mark": ["chat"], "line": [3]},
             {"say": "With 50 milliseconds, 657 of 1,950 did: about one in three.",
              "voice": "With fifty milliseconds, six hundred fifty-seven of one thousand nine hundred fifty did: about one in three.",
              "mark": ["chat"], "line": [4], "notes": [["top", "50 ms: one in three", "danger"]]},
         ]},
        {"part": 0, "title": "A stamp must grow along each cause",
         "chips": ["Happens-before: a → b", "Same node, or a message, or a chain", "Else concurrent"],
         "show": ALL, "set": BAD, "links": HIDE_X,
         "code": {"title": "Happens-before, from the lesson", "lines": cut("text box1",
             "a and b are on the same node,",
             "  and a comes first.",
             "a sends a message, and b receives it.",
             "A chain of such steps leads from a to b.",
             "if a → b, then T(a) < T(b)",
             "Lamport backwards   HLC backwards")},
         "beats": [
             {"say": "The order that we need has a name: happens-before. Event a happens before event b in three cases.",
              "mark": ["chat"], "notes": [["top", "happens-before", "sand"]]},
             {"say": "First, a and b are on the same node, and a comes first. Second, a sends a message, and b receives it.",
              "mark": ["anna", "ben"], "line": [0, 1, 2], "move": [[AC, "msg", 0], [BC, "msg", 1000, "back"]]},
             {"say": "Third, a chain of such steps leads from a to b. If no chain links two events, they are concurrent.",
              "mark": ["chat"], "line": [3], "notes": [["top", "no chain: concurrent", "plain"]]},
             {"say": "So a stamp must obey one rule: if a happens before b, the stamp of a is smaller.",
              "mark": ["chat"], "line": [4], "notes": [["top", "cause: the smaller stamp", "mint"]]},
             {"say": "A stamp that grows along a node and along each message can never put an effect first. What if each person counts?",
              "mark": ["anna", "ben"], "line": [5]},
         ]},
        # ================= part 2: Lamport timestamps
        {"part": 1, "title": "Each person writes one more than the highest seen",
         "chips": ["`LamportClock`: add 1, send, jump past", "Leslie Lamport, 1978", "No clock takes part"],
         "show": ALL, "set": Q0, "links": HIDE_X,
         "code": {"title": "Lamport.kt", "lines": cut("lamport",
             "fun local(): Stamp {",
             "    counter++",
             "    return Stamp(counter, node)",
             "fun send(): Stamp = local()",
             "fun receive(message: Stamp): Stamp {",
             "counter = maxOf(counter, message.counter)...",
             "...Stamp::counter, Stamp::node)")},
         "beats": [
             {"say": "So the chat changes the rule. Each person writes a number on each message: one more than the highest number that they read.",
              "mark": ["anna"], "notes": [["top", "one more than the highest", "sand"]]},
             {"say": "Anna sends her question with 3. Ben reads 3, jumps past it, and stamps his read with 4.",
              "voice": "Anna sends her question with three. Ben reads three, jumps past it, and stamps his read with four.",
              "mark": ["ben"], "set": LAM, "move": [[AC, "msg", 0], [BC, "msg", 1000, "back"]],
              "notes": [["left", "send: 3", "plain"], ["right", "receive: 4", "mint"]]},
             {"say": "Leslie Lamport gave these rules in 1978. In the code, each node keeps a counter, and it adds 1 before each event.",
              "voice": "Leslie Lamport gave these rules in nineteen seventy-eight. In the code, each node keeps a counter, and it adds one before each event.",
              "mark": ["anna"], "set": LAM, "line": [0, 1, 2, 3]},
             {"say": "On a receive, the counter takes the larger of its own value and the message, then adds 1.",
              "voice": "On a receive, the counter takes the larger of its own value and the message, then adds one.",
              "mark": ["ben"], "set": LAM, "line": [4, 5]},
             {"say": "A stamp is the pair of counter and node id. A tie goes to the smaller node id, so the order is total.",
              "mark": ["chat"], "set": LAM, "line": [6], "notes": [["top", "(counter, node): total", "plain"]]},
         ]},
        {"part": 1, "title": "A receive at 18 ms still beats 33 ms",
         "chips": ["`LamportDemo`: 10 events, 3 nodes", "Row 6 gets (4,1) over (3,0)", "The wall clock reads earlier"],
         "flat": {"svg": SEQ_LAMPORT},
         "beats": [
             {"say": "Here is a real history from the demo, from top to bottom. Node zero sends m zero with the stamp one.",
              "n": 1, "hi": ["m0"]},
             {"say": "Node two receives m zero. It jumps past one and stamps two.",
              "n": 1, "hi": ["m0"]},
             {"say": "Node zero counts a local event, then sends m one with the stamp three. Its wall clock reads 33 milliseconds.",
              "voice": "Node zero counts a local event, then sends m one with the stamp three. Its wall clock reads thirty-three milliseconds.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Node one receives m one. Its wall clock reads 18 milliseconds, before the send.",
              "voice": "Node one receives m one. Its wall clock reads eighteen milliseconds, before the send.",
              "n": 4, "hi": ["m3"]},
             {"say": "Its Lamport stamp is four on node one, above three on node zero. The clock lies, and the count does not.",
              "n": 4, "hi": ["m2", "m3"]},
         ]},
        {"part": 1, "title": "A smaller stamp does not mean earlier",
         "chips": ["20 concurrent pairs, each one ordered", "No time in the stamp", "Vector clocks tell concurrent"],
         "show": ALL, "set": LAM, "links": HIDE_X,
         "code": {"title": "Output of LamportDemo", "lines": cut("box2 run_LamportDemo",
             " #  node  event       wall ms  Lamport",
             " 2  n0    send m1         33  (3,0)",
             " 3  n2    recv m0         30  (2,2)",
             " 6  n1    recv m1         18  (4,1)",
             "concurrent pairs (vectors incomparable): 20.",
             "...Lamport orders every one;",
             "  #3 (2,2) sorts before #2 (3,0),",
             "  but #2 happened first;")},
         "beats": [
             {"say": "Lamport stamps have real limits. The demo found 20 concurrent pairs, and the stamps order each one.",
              "voice": "Lamport stamps have real limits. The demo found twenty concurrent pairs, and the stamps order each one.",
              "mark": ["chat"], "line": [4, 5], "notes": [["top", "20 concurrent pairs", "danger"]]},
             {"say": "So a smaller stamp does not mean happened before. Row 3 sorts before row 2, but row 2 happened first.",
              "voice": "So a smaller stamp does not mean happened before. Row three sorts before row two, but row two happened first.",
              "mark": ["chat"], "line": [1, 2, 6, 7]},
             {"say": "To tell before from concurrent, you need vector clocks: one counter for each node in each stamp.",
              "mark": ["anna", "ben"], "notes": [["top", "vector clocks: one per node", "plain"]]},
             {"say": "And a number says nothing about time. You cannot ask the chat for the messages after ten o'clock.",
              "voice": "And a number says nothing about time. You cannot ask the chat for the messages after ten o clock.",
              "mark": ["chat"], "notes": [["top", "no time in the stamp", "danger"]]},
             {"say": "Can a stamp keep the guarantee of the count, and carry the clock too?",
              "mark": ["anna"]},
         ]},
        # ================= part 3: hybrid logical clocks
        {"part": 2, "title": "One number with the clock runs ahead forever",
         "chips": ["HLC: the pair (l, c)", "`l`: the largest clock seen", "`c`: counts events at that l"],
         "show": ALL, "set": Q0, "links": HIDE_X,
         "code": {"title": "Hybrid.kt", "lines": cut("hybrid",
             "fun local(): Hlc {",
             "    val pt = physical()",
             "    val l = maxOf(last.l, pt)",
             "val c = if (l == last.l) last.c + 1 else 0",
             "    return set(l, c)",
             "}")},
         "beats": [
             {"say": "A plain idea comes first: one number, the larger of the count plus 1 and the wall clock.",
              "voice": "A plain idea comes first: one number, the larger of the count plus one and the wall clock.",
              "mark": ["anna"], "notes": [["top", "one number: count or clock", "plain"]]},
             {"say": "A loop of messages pushes that number ahead of real time, with no limit. Kulkarni and others showed it in 2014.",
              "voice": "A loop of messages pushes that number ahead of real time, with no limit. Kulkarni and others showed it in twenty fourteen.",
              "mark": ["chat"], "move": [[AC, "msg", 0], [BC, "msg", 800, "back"], [BC, "msg", 1600], [AC, "msg", 2400, "back"]],
              "notes": [["top", "runs ahead, no limit", "danger"]]},
             {"say": "Their fix is a pair. Each person writes the latest clock time that they saw, and a small count.",
              "mark": ["anna"], "set": HLC, "notes": [["top", "latest time, small count", "sand"]]},
             {"say": "In the code, that is a hybrid logical clock, H L C. The pair is l, the largest wall clock seen, and c, a count.",
              "mark": ["anna"], "set": HLC, "line": [0, 1, 2]},
             {"say": "On a local event, l follows the wall clock and never goes back. If l stays the same, c goes up by 1.",
              "voice": "On a local event, l follows the wall clock and never goes back. If l stays the same, c goes up by one.",
              "mark": ["anna"], "set": HLC, "line": [2, 3]},
         ]},
        {"part": 2, "title": "A slow phone keeps the sender's time, and counts",
         "chips": ["`receive`: the largest l wins", "c continues the winner's count", "48 bits of l, 16 of c"],
         "show": ALL, "set": HLC, "links": HIDE_X,
         "code": {"title": "Hybrid.kt", "lines": cut("hybrid",
             "fun receive(m: Hlc): Hlc {",
             "    val l = maxOf(last.l, m.l, pt)",
             "        l == m.l -> m.c + 1",
             "        else -> 0",
             "fun pack(): Long = (l shl 16) or c.toLong()")},
         "beats": [
             {"say": "Anna's message arrives with her time. Ben's clock is behind that time.",
              "mark": ["ben"], "move": [[AC, "msg", 0], [BC, "msg", 900, "back"]]},
             {"say": "So Ben keeps her time and adds 1 to her count. His read sorts after her question.",
              "voice": "So Ben keeps her time and adds one to her count. His read sorts after her question.",
              "mark": ["ben"], "line": [0, 1, 2], "notes": [["right", "her time, count plus 1", "mint"]]},
             {"say": "If Ben's own clock is ahead of both, it wins, and c starts again at 0.",
              "voice": "If Ben's own clock is ahead of both, it wins, and c starts again at zero.",
              "mark": ["ben"], "line": [3]},
             {"say": "So the cause still gets the smaller stamp, as with Lamport. And l is always the value of a real clock, so it stays near real time.",
              "mark": ["chat"], "notes": [["top", "cause first, near real time", "mint"]]},
             {"say": "The paper packs l into 48 bits and c into 16 bits. So a stamp sorts as one number.",
              "voice": "The paper packs l into forty-eight bits and c into sixteen bits. So a stamp sorts as one number.",
              "mark": ["chat"], "line": [4]},
         ]},
        {"part": 2, "title": "The count stays at zero while skew is small",
         "chips": ["`HlcDemo`: 20 histories, 500 events", "1 to 9 ms skew: c = 0 for 90%", "100 ms skew: l 88 ms ahead"],
         "show": ALL, "set": HLC, "links": HIDE_X,
         "code": {"title": "Output of HlcDemo", "lines": cut("box3 run_HlcDemo",
             "max skew    c = 0    c = 1   c >= 2   max c",
             "    1 ms    90.2%     8.9%     0.9%       3",
             "    9 ms    89.4%     9.4%     1.2%       3",
             "  100 ms    53.5%    13.7%    32.7%      19",
             "l - wall clock: max",
             "                 4 ms    0.0 ms",
             "                88 ms   12.4 ms")},
         "beats": [
             {"say": "How big does the count get? Make a guess for a skew of a few milliseconds.",
              "mark": ["chat"], "line": [0]},
             {"say": "With 1 to 9 milliseconds of skew, c was 0 for about 90 percent of the events. Its largest value was 3.",
              "voice": "With one to nine milliseconds of skew, c was zero for about ninety percent of the events. Its largest value was three.",
              "mark": ["chat"], "line": [1, 2], "notes": [["top", "c = 0: about 90%", "mint"]]},
             {"say": "With 100 milliseconds of skew, c was 0 for 53.5 percent, and it reached 19.",
              "voice": "With one hundred milliseconds of skew, c was zero for fifty-three point five percent, and it reached nineteen.",
              "mark": ["chat"], "line": [3], "notes": [["top", "100 ms: c reached 19", "danger"]]},
             {"say": "And l never ran ahead of its own clock by more than the skew. It was 4 milliseconds ahead at 9, and 88 at 100.",
              "voice": "And l never ran ahead of its own clock by more than the skew. It was four milliseconds ahead at nine, and eighty-eight at one hundred.",
              "mark": ["anna"], "line": [4, 5, 6]},
             {"say": "The paper saw about 95 percent on Amazon servers in four regions. Now each message also needs an id.",
              "voice": "The paper saw about ninety-five percent on Amazon servers in four regions. Now each message also needs an id.",
              "mark": ["chat"]},
         ]},
        # ================= part 4: ids and the order they promise
        {"part": 3, "title": "An id promises the order of its maker",
         "chips": ["One counter, random, or time first", "UUIDv4: 122 random bits", "UUIDv7, Snowflake: clock first"],
         "show": ALL + ["counter", "maker"], "set": HLC, "links": HIDE_X,
         "code": {"title": "Snowflake.kt", "lines": cut("snow",
             "fun compose(ms: Long, machine: Int,",
             "  sequence: Int): Long =",
             "  ((ms - EPOCH_MS) shl 22) or",
             "  (machine.toLong() shl 12) or",
             "  sequence.toLong()")},
         "beats": [
             {"say": "Each message gets an id. Ask two questions: who picks the next number, and what does the sort order tell you?",
              "mark": ["maker"]},
             {"say": "One counter, such as a PostgreSQL sequence, gives the strongest order. But each id costs a trip to that counter.",
              "voice": "One counter, such as a Postgres sequence, gives the strongest order. But each id costs a trip to that counter.",
              "mark": ["counter"], "notes": [["top", "one counter: a trip each", "plain"]]},
             {"say": "A random id, U U I D version four, has 122 random bits. Any phone makes one, and the order means nothing.",
              "voice": "A random id, U U I D version four, has one hundred twenty-two random bits. Any phone makes one, and the order means nothing.",
              "mark": ["maker"], "set": {"maker": {"label": "random"}}, "notes": [["right", "random: no order", "plain"]]},
             {"say": "A time-first id puts milliseconds in its top bits. U U I D version seven has 48 bits of them.",
              "voice": "A time-first id puts milliseconds in its top bits. U U I D version seven has forty-eight bits of them.",
              "mark": ["maker"], "set": {"maker": {"label": "time"}}, "notes": [["right", "time first, then the rest", "sand"]]},
             {"say": "A Snowflake id has 41 bits of milliseconds, 10 bits of machine id and a 12 bit sequence.",
              "voice": "A Snowflake id has forty-one bits of milliseconds, ten bits of machine id and a twelve bit sequence.",
              "mark": ["maker"], "set": {"maker": {"label": "time"}}, "line": [0, 1, 2, 3, 4]},
         ]},
        {"part": 3, "title": "A clock step back repeats three ids",
         "chips": ["`SnowflakeDemo`: one id each 500 ms", "Clock back 1 s before id 4", "Naive: 3 distinct of 6"],
         "show": ALL + ["counter", "maker"], "set": HLC, "links": HIDE_X,
         "code": {"title": "Output of SnowflakeDemo", "lines": cut("box4 run_SnowflakeDemo",
             "naive generator:",
             "  id 109051904000028672  ms +0  seq 0",
             "  id 109051904000028672  ms +0  seq 0...",
             "  3 distinct of 6, increasing: false",
             "fixed generator:",
             "  6 distinct of 6, increasing: true",
             "two machines, 40 ms apart:",
             "...capture sorts first: true")},
         "beats": [
             {"say": "Across machines, a time-first id sorts by the clock of its maker. A capture made 40 milliseconds behind got a smaller id than its approval.",
              "voice": "Across machines, a time-first id sorts by the clock of its maker. A capture made forty milliseconds behind got a smaller id than its approval.",
              "mark": ["maker"], "line": [6, 7], "notes": [["right", "the capture sorts first", "danger"]]},
             {"say": "On one machine, the clock can step back. The demo makes an id each half second, and the clock steps back one second.",
              "mark": ["maker"], "line": [0, 1]},
             {"say": "Make a guess: what are the fourth to sixth ids?",
              "mark": ["maker"]},
             {"say": "They are copies of the first three. The naive maker made 3 distinct ids of 6.",
              "voice": "They are copies of the first three. The naive maker made three distinct ids of six.",
              "mark": ["maker"], "line": [2, 3], "set": {"maker": {"label": "copy"}}, "notes": [["right", "3 distinct of 6", "danger"]]},
             {"say": "In a table with a unique key, that is three failed inserts. The fixed maker gave 6 distinct of 6.",
              "voice": "In a table with a unique key, that is three failed inserts. The fixed maker gave six distinct of six.",
              "mark": ["maker"], "line": [4, 5], "notes": [["right", "fixed: 6 distinct of 6", "mint"]]},
         ]},
        {"part": 3, "title": "The fixed maker never goes back in time",
         "chips": ["`maxOf(clock(), lastMs)`", "Count up the sequence", "Order only within one maker"],
         "show": ALL + ["counter", "maker"], "set": HLC, "links": HIDE_X,
         "code": {"title": "Snowflake.kt", "lines": cut("snow",
             "fun next(): Long {",
             "  var ms = maxOf(clock(), lastMs)",
             "  if (ms == lastMs) {",
             "    sequence++",
             "    if (sequence > MAX_SEQUENCE) {",
             "      ms = lastMs + 1",
             "  lastMs = ms",
             "  return compose(ms, machine, sequence)")},
         "beats": [
             {"say": "The fix is one line. The maker takes the larger of the clock and the last millisecond that it used.",
              "mark": ["maker"], "set": {"maker": {"label": "id"}}, "line": [0, 1]},
             {"say": "On the same millisecond, it counts up the sequence. After 4,095, it moves to the next millisecond.",
              "voice": "On the same millisecond, it counts up the sequence. After four thousand ninety-five, it moves to the next millisecond.",
              "mark": ["maker"], "line": [2, 3, 4, 5]},
             {"say": "The Snowflake README of 2010 agrees: the maker waits until the clock passes its last time.",
              "voice": "The Snowflake read me of twenty ten agrees: the maker waits until the clock passes its last time.",
              "mark": ["maker"], "line": [6, 7]},
             {"say": "But this promise holds only within one maker. Across machines, the order of the ids is the order of their clocks.",
              "mark": ["maker"], "notes": [["right", "one maker: one order", "plain"]]},
             {"say": "And some news never goes through the chat at all.",
              "mark": ["nina"], "add": ["nina"]},
         ]},
        # ================= part 5: when no message links two events
        {"part": 4, "title": "News by phone call carries no number",
         "chips": ["A hold on `M-0042`, then a payout", "The call carries no stamp", "The payout is paid"],
         "show": ALL + ["counter", "maker", "nina"], "set": HLC, "links": {AN: "dashed"},
         "beats": [
             {"say": "The fraud team holds the payouts of the shop `M-0042`. Anna writes the hold in the chat, then she phones Nina.",
              "voice": "The fraud team holds the payouts of the shop M zero zero four two. Anna writes the hold in the chat, then she phones Nina.",
              "mark": ["anna"], "move": [[AC, "msg", 0], [AN, "req", 1400]], "notes": [["left", "hold on M-0042", "plain"]]},
             {"say": "Nina asks Ben for a payout to the shop. The phone call carries no number.",
              "mark": ["nina"], "move": [[NB, "req", 0]], "notes": [["right", "payout request", "plain"]]},
             {"say": "In the code, Anna is the merchants shard, a database with part of the data. Ben is the payouts shard.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: merchants shard", "sand"], ["right", "Ben: payouts shard", "sand"]]},
             {"say": "Nina is the server of the shop, outside the system. The phone call is a webhook.",
              "mark": ["nina"], "notes": [["top", "the call: a webhook", "sand"]]},
         ]},
        {"part": 4, "title": "The payout gets the lower stamp, and is paid",
         "chips": ["Hold (1000,0), payout (950,0)", "Lamport: (501,0), (301,1)", "Paid, although held"],
         "flat": {"svg": SEQ_HOLD},
         "code": {"title": "Output of ExternalOrderDemo", "lines": cut("box5 run_ExternalOrderDemo",
             "1,000 ms  hold on M-0042 commits...",
             "...with HLC (1000,0)",
             "1,030 ms  payout P-9 commits...",
             "...with HLC (950,0)",
             "is P-9 after the hold? false",
             "PAID, although the hold came first",
             "hold (501,0), payout (301,1)")},
         "beats": [
             {"say": "The hold commits at 1,000 milliseconds on the merchants shard. Its H L C stamp is one thousand.",
              "voice": "The hold commits at one thousand milliseconds on the merchants shard. Its H L C stamp is one thousand.",
              "n": 1, "hi": ["m0"], "line": [0, 1]},
             {"say": "The webhook reaches the shop. Thirty milliseconds later, the shop asks for a payout.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The clock of the payouts shard runs 80 milliseconds behind. So the payout gets nine hundred fifty.",
              "voice": "The clock of the payouts shard runs eighty milliseconds behind. So the payout gets nine hundred fifty.",
              "n": 4, "hi": ["m3"], "line": [2, 3]},
             {"say": "A hold blocks each payout after it. By the stamps, the payout came first, so it is paid.",
              "n": 4, "hi": ["m0", "m3"], "line": [4, 5]},
             {"say": "Lamport stamps do no better: hold five hundred one, payout three hundred one. No stamp went along the webhook.",
              "n": 4, "hi": ["m1"], "line": [6]},
         ]},
        {"part": 4, "title": "Carry the stamp, or take one counter",
         "chips": ["Stamp in the webhook", "Timestamp oracle: hold 1, payout 2", "A round trip per stamp"],
         "callout": ["insight", "Rule", "Carry the stamp across each path, or take each stamp from one counter."],
         "show": ALL + ["counter", "maker", "nina"], "set": HLC, "links": {AN: "solid"},
         "code": {"title": "Output of ExternalOrderDemo", "lines": cut("box5 run_ExternalOrderDemo",
             "with a timestamp oracle: hold 1, payout 2,",
             "payout after hold: true  ->  blocked",
             "the oracle fails over;",
             "the next timestamp is 1001:",
             "numbers skipped, none reused")},
         "beats": [
             {"say": "The first way out: carry the stamp across the gap. Anna says her stamp in the call, and Nina gives it to Ben.",
              "mark": ["nina"], "move": [[AN, "req", 0], [NB, "req", 1200]], "notes": [["top", "carry the stamp", "mint"]]},
             {"say": "The MongoDB docs describe the same move with a cluster time. It works only if each path carries the stamp.",
              "mark": ["nina"]},
             {"say": "The second way: take each stamp from one counter, a timestamp oracle. TiDB does this, with 46 bits of time and an 18 bit count.",
              "voice": "The second way: take each stamp from one counter, a timestamp oracle. Ti D B does this, with forty-six bits of time and an eighteen bit count.",
              "mark": ["counter"], "set": {"counter": {"total": "1"}}},
             {"say": "In the demo, the oracle gave the hold 1 and the payout 2, so the payout was blocked. After a failover, it continued at 1001.",
              "voice": "In the demo, the oracle gave the hold one and the payout two, so the payout was blocked. After a failover, it continued at one thousand one.",
              "mark": ["counter"], "set": {"counter": {"total": "2"}}, "line": [0, 1, 2, 3, 4],
              "notes": [["top", "oracle: payout blocked", "mint"]]},
             {"say": "The price is a round trip to one leader for each transaction. The third way is a bounded clock and a wait, as Spanner does.",
              "mark": ["counter"], "set": {"counter": {"total": "2"}}, "notes": [["top", "a round trip each", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "19 tests fail, then pass", "The stubs fail each test"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box5 run_stubTest run_solutionTest run_HlcDemo box3",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.dist.l06.*'",
             "19 tests completed, 19 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l06/Lamport.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l06/Hybrid.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l06/Snowflake.kt",
             "BUILD SUCCESSFUL in 18s",
             "./gradlew :sim:demo -Pmain=sfz.dist.l06.demo.HlcDemoKt -q",
             "  100 ms    53.5%    13.7%    32.7%      19")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of this lab with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of this lab with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 19 tests failed at first.",
              "voice": "On the test Mac, all nineteen tests failed at first.",
              "line": [2]},
             {"say": "Write the Lamport clock, the hybrid clock, and the fix of the Snowflake maker, in three files.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again. With the reference answer, all 19 tests passed in 18 seconds.",
              "voice": "Run the tests again. With the reference answer, all nineteen tests passed in eighteen seconds.",
              "line": [6]},
             {"say": "Then run the demos with the demo task of Gradle. Predict each result before you read it.",
              "line": [7, 8]},
         ]},
        {"part": 4, "title": "Back in the chat, each answer follows its question",
         "chips": ["Order by cause, not by clock", "Lamport or HLC on each message", "A path with no stamp"],
         "show": ALL + ["counter", "maker", "nina"], "set": dict(LAM, counter={"total": "2"}), "links": {AN: "solid"},
         "beats": [
             {"say": "Back in the chat. Each message carries a stamp, and each answer sorts after its question.",
              "mark": ["chat"], "move": [[AC, "msg", 0], [BC, "msg", 1000, "back"]], "notes": [["top", "the answer follows the question", "mint"]]},
             {"say": "Choose by the order that you need. For unique ids only, take version four, and for keys that sort by time, version seven or Snowflake.",
              "mark": ["maker"], "notes": [["right", "ids: by the order needed", "plain"]]},
             {"say": "Causes before effects: a Lamport or H L C stamp on each message. Real-time order across unrelated events: one counter, or a bounded clock and a wait.",
              "mark": ["counter"], "notes": [["top", "one counter for real time", "plain"]]},
             {"say": "In your code, look for each sort by created at across pods. A capture can sort before its approval.",
              "mark": ["chat"], "notes": [["top", "look for: sort by created_at", "sand"]]},
             {"say": "Then look for each path, such as a webhook, that carries no stamp.",
              "mark": ["nina"], "notes": [["top", "which path has no stamp?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}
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
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/dist-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
