#!/usr/bin/env python3
"""The story video of found-03, "Faults, failures and the people who run systems": writes content/story/found-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/found03_stage.py): the same coffee counter,
the same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop at the morning rush. Order slips go on a rail, and two coffee machines stand behind the barista.
- The people: Leo, the barista (the server); Ivy, a customer (a client); Omar, the manager, who makes changes.
- The stake: a machine breaks, and with no spare nobody gets coffee. Then one slow morning, the counter makes drinks for people who left, and it does not recover when the machine is fast again.
- Steps 1 and 2 (part 1): a fault and a failure; the spare machine; a single point of failure; an outage ends, a lost payment stays wrong.
- Steps 3 to 5 (part 2): the annualized failure rate (1.36%), 12 disks 15.2%, 10,000 disks about 136 a year; memory and cores fail too; copies (1 in 73, 1 in a million); copies of one batch or rack fail together (0.51%, 3.53% with a week of repair).
- Steps 6 to 8 (part 3): one bad recipe card reaches both machines (Google Cloud, AWS, Cloudflare in 2025); error handlers that swallow an error (92% of catastrophic failures, ErrorHandlerDemo 4 of 5 payouts); retry, then fail loudly; a gray failure and a health check from the path of the users.
- Steps 9 to 11 (part 3 of the retries, part 4): Ivy reorders and her first slip stays; a sequence diagram of one request and its four attempts; 3,200 attempts a second, goodput 0 at t = 59 s, a metastable failure.
- Steps 12 to 14 (part 5): backoff with jitter still sends 3,207 attempts a second; a retry budget of 10% (back at t = 34 s); drop expired work (back at t = 15 s, 880 good answers the next second).
- Steps 15 and 16 (part 6): most outages start with a change; Amazon S3 in 2017 (9:37 AM to 1:54 PM PST); a blameless post-mortem and chaos engineering.
- Steps 17 and 18 (all parts): how to do it on your computer (the demos and the lab); the return.
- The first fix that fails: spares and backoff. A spare helps with a broken part, but a bad recipe card reaches both machines; backoff spreads the reorders, but their number stays the same.
- The turn: a budget for reorders (10%), and slips older than the timeout go in the bin with no work; changes go out in stages, a post-mortem has no blame, and recovery code runs on purpose.
- The real thing: DiskOdds and its demo output, ErrorHandlerDemo (swallow and retryThenFail), simulateStorm, StormConfig, BackoffRetry and RetryBudget, the outputs of RetryStormDemo, in code panels and one sequence diagram.
- The cost or the limit: two copies still share a batch, a rack or a bug; no retries makes each dropped connection an error; a budget still serves a backlog that nobody waits for; recovery code that never ran is slow or broken.
- The return: the next morning the rail is short, and old slips go in the bin. In your code, look for a server that works on requests whose client gave up, for retries at more than one layer, and for an empty catch block.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from found03_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-found-03/runs")
LESSON = json.loads((ROOT / "content/lessons/found-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "storm": (LAB / "solution/kotlin/sfz/found/l03/RetryStorm.kt").read_text(),
    "odds": (LAB / "solution/kotlin/sfz/found/l03/DiskOdds.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "json": json.dumps(LESSON, ensure_ascii=False),   # the commands of the try boxes
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.txt"):
        SRC["run_" + f.stem.replace("-", "_")] = f.read_text()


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


L1, L2, O1, O2, LR, LB, IR = "l1", "l2", "o1", "o2", "lr", "lb", "ir"
ALL = ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"]
NO_OMAR = {O1: "hide", O2: "hide"}
OFF = {"on": False, "cups": 0}
LATE2 = [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, "14", "15", "16", "17"]
LATE3 = [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, {"n": "14", "kind": "late"}, "15", "16", "17"]
FULL = ["12", "13", "14", "15", "16", "17"]

things = json.loads(json.dumps(STAGE["things"]))

SEQ_STORM = seq(["Ivy", "Order rail", "Leo"], [
    {"from": "Ivy", "to": "Order rail", "label": "order 12, attempt 1"},
    {"from": "Ivy", "to": "Ivy", "label": "timeout: 200 ms"},
    {"from": "Ivy", "to": "Order rail", "label": "order 12, attempt 2"},
    {"from": "Order rail", "to": "Leo", "label": "oldest slip: attempt 1"},
    {"from": "Leo", "to": "Ivy", "label": "drink: nobody waits", "kind": "reply"},
    {"from": "Ivy", "to": "Order rail", "label": "attempts 3 and 4"},
], label="A retry storm: each attempt times out, and the server serves the old attempts first")

STORY = {
    "slug": "found-03", "lesson": "found-03", "section": 0,
    "title": "Spares, reorders and a bin: faults and failures",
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
        # ================= part 1: a fault and a failure
        {"part": 0, "title": "A machine breaks, and Ivy still gets coffee",
         "chips": ["A fault: one part stops", "A spare takes over", "One part with no spare"],
         "show": ALL, "links": NO_OMAR,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Ivy orders, the slip goes on the rail, and Leo makes her coffee.",
              "mark": ["leo"], "move": [[IR, "req", 0], [LR, "req", 700], [LR, "back", 1600, "back"], [IR, "back", 2300, "back"]],
              "notes": [["top", "Leo: the server", "sand"]]},
             {"say": "Omar is the manager, and he makes the changes. Two coffee machines stand behind Leo.",
              "mark": ["omar"], "notes": [["top", "Omar: the changes", "sand"]]},
             {"say": "In the code, Leo is a server, Ivy is a client, and the rail is the queue of requests.",
              "mark": ["rail"], "notes": [["left", "the rail: a queue", "sand"]]},
             {"say": "Then one coffee machine breaks. Leo turns to the second machine, and Ivy notices nothing.",
              "mark": ["m2"], "dim": ["m1"], "set": {"m1": OFF}, "move": [[L2, "req", 0], [L2, "back", 900, "back"]],
              "notes": [["left", "a fault: one part stops", "plain"]]},
             {"say": "A fault is one part that does not work. Here, the fault stays a fault.",
              "mark": ["m1"], "set": {"m1": OFF}},
         ]},
        {"part": 0, "title": "With no spare, a fault becomes a failure",
         "chips": ["Failure: the promise is missed", "One machine, one database", "A single point of failure"],
         "show": ALL, "set": {"m1": OFF}, "links": NO_OMAR,
         "code": {"title": "The setup of a payments company", "lines": cut("box1",
             "two servers run the payments program,",
             "behind one load balancer",
             "one PostgreSQL database keeps the payments",
             "a copy of the database, ...",
             "  ... sits in the same rack",
             "a nightly job pays the shops, on one...",
             "and one engineer knows its schedule")},
         "beats": [
             {"say": "Now take away the spare. With one machine only, nobody gets coffee.",
              "mark": ["m1"], "dim": ["m2"], "notes": [["left", "no spare: no coffee", "danger"]]},
             {"say": "A failure is the whole service that misses its promise to the users. In the code, the promise is a target, such as 99.9% of payments answered well.",
              "voice": "A failure is the whole service that misses its promise to the users. In the code, the promise is a target, such as ninety-nine point nine percent of payments answered well.",
              "mark": ["leo"], "notes": [["top", "a failure: a missed promise", "danger"]]},
             {"say": "A part whose fault alone is a failure is a single point of failure. Examples: one database with no copy, or one load balancer.",
              "mark": ["m1"], "line": [0, 1, 2]},
             {"say": "One engineer who alone can restart the nightly payout job is one too. And a copy in the same rack shares its power.",
              "mark": ["omar"], "line": [3, 4, 5, 6]},
             {"say": "An outage ends, but a payment that the system accepted and then lost stays wrong. So refuse a payment before you accept one that you can lose.",
              "mark": ["ivy"], "notes": [["left", "refuse before you lose", "mint"]]},
         ]},
        # ================= part 2: hardware faults, counted
        {"part": 1, "title": "At 1.36% a year, 10,000 disks lose 136",
         "chips": ["AFR × the size of the fleet", "12 disks: 15.2% a year", "Rare for one, routine for many"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "DiskOdds.kt and its demo", "lines": cut("odds box2",
             "fun chanceOfAnyFailure(disks: Int,",
             "    afr: Double): Double =",
             "  1 - (1 - afr).pow(disks)",
             "AFR 1.36%, repair 24 h",
             "     12 disks:    0.2 failures a year ...",
             "  ... chance of at least one: 15.2%",
             " 10,000 disks:  136.0 failures a year ...")},
         "beats": [
             {"say": "How often does a machine break? In the code, a machine is a disk, and Backblaze counts the failures of its drives.",
              "mark": ["m1"]},
             {"say": "For 2025, it reported 1.36% over 344,196 drives. That number is the annualized failure rate, the AFR.",
              "voice": "For twenty twenty-five, it reported one point three six percent over three hundred forty-four thousand one hundred ninety-six drives. That number is the annualized failure rate, the A F R.",
              "mark": ["m1"], "line": [3], "notes": [["top", "AFR: 1.36% a year", "plain"]]},
             {"say": "Make a guess: what is the chance that a server with 12 disks loses one this year?",
              "voice": "Make a guess: what is the chance that a server with twelve disks loses one this year?",
              "mark": ["m2"], "line": [0, 1, 2]},
             {"say": "The demo gave 15.2%. A fleet of 10,000 disks loses about 136 disks a year, one each 2 or 3 days.",
              "voice": "The demo gave fifteen point two percent. A fleet of ten thousand disks loses about one hundred thirty-six disks a year, one each two or three days.",
              "mark": ["m1", "m2"], "line": [4, 5, 6], "notes": [["left", "10,000 disks: 136 a year", "danger"]]},
             {"say": "At that size, a dead disk is a routine job. The software must treat it so.",
              "mark": ["leo"]},
         ]},
        {"part": 1, "title": "Two copies make a loss one in a million",
         "chips": ["Redundancy: more than one copy", "2 copies, 24 h repair: 1.03e-06", "Memory and cores fail too"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "DiskOdds.kt and its demo", "lines": cut("odds box2",
             "fun lossChancePerYear(copies: Int,",
             "  ... afr: Double, repairHours: Double)...",
             "  copies * lambda.pow(copies) *",
             "    repairHours.pow(copies - 1) * ...",
             "  1 copy : 1.37e-02",
             "  2 copies: 1.03e-06",
             "  3 copies: 5.78e-11")},
         "beats": [
             {"say": "Memory fails too. A Google study of 2009 found memory errors on about a third of its machines in a year.",
              "voice": "Memory fails too. A Google study of two thousand nine found memory errors on about a third of its machines in a year.",
              "mark": ["m1"]},
             {"say": "ECC memory corrects these errors. But 1.3% of the machines got an error that ECC did not correct.",
              "voice": "E C C memory corrects these errors. But one point three percent of the machines got an error that E C C did not correct.",
              "mark": ["m1"]},
             {"say": "And a few bad cores in each several thousand machines compute wrong results with no error: silent data corruption.",
              "mark": ["m2"], "notes": [["top", "silent data corruption", "danger"]]},
             {"say": "The fix for hardware faults is redundancy: more than one copy, on more than one disk. With a 24-hour repair, one copy loses its data about 1 time in 73 a year.",
              "voice": "The fix for hardware faults is redundancy: more than one copy, on more than one disk. With a twenty-four hour repair, one copy loses its data about one time in seventy-three a year.",
              "mark": ["m1", "m2"], "line": [0, 1, 2, 3, 4], "move": [[L1, "back", 0, "back"], [L2, "back", 300, "back"]]},
             {"say": "With 2 copies, the data is lost only when the second disk dies before the repair. That is about 1 in a million a year.",
              "voice": "With two copies, the data is lost only when the second disk dies before the repair. That is about one in a million a year.",
              "mark": ["m1", "m2"], "line": [5, 6], "notes": [["left", "2 copies: 1.03e-06", "mint"]]},
         ]},
        {"part": 1, "title": "Copies of one batch or rack fail together",
         "chips": ["5,000 mirrored pairs", "0.51% a year; a week: 3.53%", "Disks do not fail independently"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "Output of DiskOddsDemo", "lines": cut("box2",
             "10,000 disks as 5,000 mirrored pairs:",
             "  ...pair loses its data this year: 0.51%",
             "same pairs, repair takes a week ...",
             "  ... instead of a day: 3.53%")},
         "beats": [
             {"say": "Now take a fleet of 10,000 disks as 5,000 mirrored pairs. The chance that some pair loses its data this year was 0.51%.",
              "voice": "Now take a fleet of ten thousand disks as five thousand mirrored pairs. The chance that some pair loses its data this year was zero point five one percent.",
              "mark": ["m1", "m2"], "line": [0, 1]},
             {"say": "With a week of repair in place of a day, it was 3.53%. So make the repair fast.",
              "voice": "With a week of repair in place of a day, it was three point five three percent. So make the repair fast.",
              "mark": ["m1", "m2"], "line": [2, 3], "notes": [["left", "a slow repair: 3.53%", "danger"]]},
             {"say": "The formula assumes that disks fail independently. They do not, quite.",
              "mark": ["m1"]},
             {"say": "Drives of one batch share defects, and the disks of one rack share one power supply. So put the copies in different racks and zones.",
              "mark": ["m1", "m2"], "notes": [["top", "different racks and zones", "mint"]]},
             {"say": "But what if both machines get one bad recipe card?",
              "mark": ["omar"]},
         ]},
        # ================= part 3: software faults reach each copy
        {"part": 2, "title": "A bad recipe card stops both machines",
         "chips": ["A change reaches each copy at once", "Google Cloud, AWS, Cloudflare in 2025", "Redundancy copies the damage"],
         "show": ALL,
         "beats": [
             {"say": "Omar sends a new recipe card to both machines at once, and one field is blank.",
              "mark": ["omar"], "move": [[O1, "poison", 0], [O2, "poison", 0]],
              "notes": [["top", "one change, each copy", "plain"]]},
             {"say": "Both machines stop together. The spare copies the damage, because each copy gets the same input.",
              "mark": ["m1", "m2"], "set": {"m1": OFF, "m2": OFF}, "notes": [["top", "both machines stop", "danger"]]},
             {"say": "In the code, the card is a change of settings. On 12 June 2025, a policy change with blank fields reached each region of Google Cloud.",
              "voice": "In the code, the card is a change of settings. On the twelfth of June twenty twenty-five, a policy change with blank fields reached each region of Google Cloud.",
              "mark": ["omar"], "set": {"m1": OFF, "m2": OFF}},
             {"say": "In October, a race condition left an empty DNS record for DynamoDB. In November, a feature file of Cloudflare doubled in size and went over a limit.",
              "voice": "In October, a race condition left an empty D N S record for Dynamo D B. In November, a feature file of Cloudflare doubled in size and went over a limit.",
              "mark": ["m1", "m2"], "set": {"m1": OFF, "m2": OFF}},
             {"say": "So roll out a change in stages. Check each input for size and blank fields, and keep the last good version.",
              "mark": ["omar"], "set": {"m1": OFF, "m2": OFF}, "notes": [["top", "stages, checks, feature flags", "mint"]]},
         ]},
        {"part": 2, "title": "An empty catch says OK, and a shop loses",
         "chips": ["An error handler that swallows", "92% of catastrophic failures", "4 of 5 payouts, and OK"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "ErrorHandlerDemo.kt and output", "lines": cut("box3",
             "try {",
             "  bank.upload(m, c)",
             "} catch (e: IOException) {",
             "  // TODO: retry",
             "}",
             "return \"job finished: OK\"",
             "reports: job finished: OK",
             "the bank received 4 of 5 payouts")},
         "beats": [
             {"say": "Error handlers hide many of these bugs. Yuan and others studied 198 failures of five data systems, Redis among them.",
              "voice": "Error handlers hide many of these bugs. Yuan and others studied one hundred ninety-eight failures of five data systems, Redis among them.",
              "mark": ["leo"]},
             {"say": "In 92% of the catastrophic failures, the code handled a known error in the wrong way.",
              "voice": "In ninety-two percent of the catastrophic failures, the code handled a known error in the wrong way.",
              "mark": ["leo"], "notes": [["left", "92%: wrong error handling", "danger"]]},
             {"say": "In the demo, a nightly job sends five payouts to a bank, and one upload fails one time. The handler catches the error and does nothing.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4]},
             {"say": "The job reports OK, and the bank received 4 of 5 payouts. One shop does not get paid.",
              "voice": "The job reports okay, and the bank received four of five payouts. One shop does not get paid.",
              "mark": ["bin"], "line": [5, 6, 7], "notes": [["right", "OK, and 4 of 5", "danger"]]},
             {"say": "In 35% of the failures, the handler was trivial. In 58%, a simple test of the handler finds the bug.",
              "voice": "In thirty-five percent of the failures, the handler was trivial. In fifty-eight percent, a simple test of the handler finds the bug.",
              "mark": ["leo"]},
         ]},
        {"part": 2, "title": "Retry, then fail loudly, and check from outside",
         "chips": ["`retryThenFail`", "5 of 5, or a loud FAILED", "A green lamp and no coffee"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "ErrorHandlerDemo.kt and output", "lines": cut("box3",
             "for (attempt in 1..attempts) {",
             "  try { bank.upload(m, c); sent = true; ...",
             "}",
             "if (!sent) missing += m",
             "the bank received 5 of 5 payouts",
             "reports: job FAILED: no payout for ...",
             "  ... [m-bikes], settlement blocked")},
         "beats": [
             {"say": "The third version retries the upload, so one dropped connection does no harm. The bank received 5 of 5 payouts.",
              "voice": "The third version retries the upload, so one dropped connection does no harm. The bank received five of five payouts.",
              "mark": ["leo"], "line": [0, 1, 2, 4]},
             {"say": "When the bank fails each time, the job fails loudly, and a person learns it the same night.",
              "mark": ["leo"], "line": [3, 5, 6], "notes": [["left", "fail loudly", "mint"]]},
             {"say": "The retry is safe only because the bank drops a repeated payout with the same idempotency key.",
              "mark": ["bin"]},
             {"say": "The hardest faults crash nothing. A machine shows a green lamp and makes no coffee: in the code, a gray failure.",
              "mark": ["m1"], "set": {"m1": {"on": True, "cups": 0}}, "notes": [["top", "a gray failure", "danger"]]},
             {"say": "Azure VMs lost their network, and their heartbeats came through a separate path. So check health through the path that the users take.",
              "voice": "Azure virtual machines lost their network, and their heartbeats came through a separate path. So check health through the path that the users take.",
              "mark": ["ivy"], "set": {"m1": {"on": True, "cups": 0}}, "notes": [["top", "check from the users", "mint"]]},
         ]},
        # ================= part 4: the retry storm
        {"part": 3, "title": "Ivy reorders, and her first slip stays",
         "chips": ["Timeout 200 ms, up to 4 attempts", "800 new a second, 1,000 capacity", "A slow part for 5 seconds"],
         "show": ALL, "links": NO_OMAR,
         "code": {"title": "RetryStorm.kt", "lines": cut("storm",
             "data class StormConfig(",
             "  val newPerSecond: Int = 800,",
             "  val capacityPerSecond: Int = 1_000,",
             "  val timeoutMs: Int = 200,",
             "  val triggerFromSec: Int = 10,",
             "  val triggerToSec: Int = 15,",
             "  val triggerCapacity: Int = 400,")},
         "beats": [
             {"say": "One morning, a machine is slow for a while. The slips pile up on the rail.",
              "mark": ["rail"], "set": {"rail": {"orders": FULL}}, "move": [[IR, "req", 0], [IR, "req", 500], [IR, "req", 1000]]},
             {"say": "Ivy waits until her alarm rings, gives up, and orders again. Her first slip stays on the rail.",
              "mark": ["ivy"], "set": {"rail": {"orders": FULL}, "clock": {"ringing": True}}, "move": [[IR, "kill", 0], [IR, "kill", 700]],
              "notes": [["right", "a timeout, then a reorder", "danger"]]},
             {"say": "In the code, the alarm is a timeout of 200 ms, and a reorder is a retry. A client sends up to 4 attempts in all.",
              "voice": "In the code, the alarm is a timeout of two hundred milliseconds, and a reorder is a retry. A client sends up to four attempts in all.",
              "mark": ["clock"], "line": [3], "set": {"rail": {"orders": FULL}, "clock": {"ringing": True}}},
             {"say": "The server of the lab finishes 1,000 requests a second, and clients send 800 new ones. From t = 10 s to t = 15 s, a slow part cuts it to 400.",
              "voice": "The server of the lab finishes one thousand requests a second, and clients send eight hundred new ones. From ten to fifteen seconds, a slow part cuts it to four hundred.",
              "mark": ["leo"], "line": [0, 1, 2, 4, 5, 6], "set": {"rail": {"orders": FULL}}},
             {"say": "Each second, 400 more come in than go out. After 0.2 s, each attempt waits longer than its timeout.",
              "voice": "Each second, four hundred more come in than go out. After a fifth of a second, each attempt waits longer than its timeout.",
              "mark": ["rail"], "set": {"rail": {"orders": FULL}}, "notes": [["left", "each attempt times out", "danger"]]},
         ]},
        {"part": 3, "title": "Leo serves old slips, and nobody waits",
         "chips": ["Oldest first, in the queue", "Goodput: answers someone waits for", "Goodput 0 at t = 11 s"],
         "flat": {"svg": SEQ_STORM},
         "beats": [
             {"say": "Here is the order, from top to bottom. Ivy sends order twelve, and the slip goes on the rail.",
              "n": 1, "hi": ["m0"]},
             {"say": "After 200 ms, her timeout ends, and she sends attempt two.",
              "voice": "After two hundred milliseconds, her timeout ends, and she sends attempt two.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Leo works oldest first, so he takes attempt one. He cannot see that Ivy gave up.",
              "n": 4, "hi": ["m3"]},
             {"say": "His drink goes to nobody. Goodput is the rate of answers that a client still waits for.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then attempts three and four go on the rail too. At t = 11 s, goodput was 0.",
              "voice": "Then attempts three and four go on the rail too. At eleven seconds, goodput was zero.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 3, "title": "The slow part recovers, and the storm stays",
         "chips": ["3,200 attempts a second", "t = 59 s: goodput 0, 111,557 queued", "A metastable failure"],
         "show": ALL, "set": {"rail": {"orders": LATE3}}, "links": NO_OMAR,
         "code": {"title": "Output of RetryStormDemo", "lines": cut("box4",
             "-- retry up to 4 attempts: recovered at...",
             "t   new  attempts  goodput  wasted  queued",
             "10   800      1757      161     239    1357",
             "11   800      3200        0     400    4157",
             "15   800      3200        0    1000   14757",
             "59   800      3200        0    1000  111557")},
         "beats": [
             {"say": "Each new request becomes 4 attempts, so the server gets 3,200 attempts a second.",
              "voice": "Each new request becomes four attempts, so the server gets thirty-two hundred attempts a second.",
              "mark": ["rail"], "line": [1, 3], "move": [[IR, "kill", 0], [IR, "kill", 400], [IR, "kill", 800]],
              "notes": [["left", "3,200 attempts a second", "danger"]]},
             {"say": "At t = 15 s, the slow part is fast again, and the server finishes 1,000 a second. Make a guess: does goodput come back?",
              "voice": "At fifteen seconds, the slow part is fast again, and the server finishes one thousand a second. Make a guess: does goodput come back?",
              "mark": ["m1"], "line": [4]},
             {"say": "No. At t = 59 s, goodput was still 0, and 111,557 attempts waited in the queue.",
              "voice": "No. At fifty-nine seconds, goodput was still zero, and one hundred eleven thousand five hundred fifty-seven attempts waited in the queue.",
              "mark": ["rail"], "line": [5], "notes": [["left", "goodput 0 at 59 s", "danger"]]},
             {"say": "Bronson and others named this a metastable failure. A trigger puts the system in a bad state, and a second effect keeps it there.",
              "mark": ["rail"], "notes": [["top", "a metastable failure", "sand"]]},
             {"say": "Here the retries are that second effect. A study of 22 such failures found that retries sustained more than half of them.",
              "voice": "Here the retries are that second effect. A study of twenty-two such failures found that retries sustained more than half of them.",
              "mark": ["ivy"], "move": [[IR, "kill", 0], [IR, "kill", 600]]},
         ]},
        # ================= part 5: the retry budget and dropping expired work
        {"part": 4, "title": "Longer waits between reorders do not help",
         "chips": ["Exponential backoff with jitter", "Still 3,207 attempts a second", "No retries: each blip fails"],
         "show": ALL, "set": {"rail": {"orders": LATE2}}, "links": NO_OMAR,
         "code": {"title": "RetryStorm.kt and output", "lines": cut("storm run_storm_backoff",
             "class BackoffRetry(...",
             "  override fun delayMs(attempt: Int) =",
             "    rnd.nextInt(minOf(capMs, baseMs shl ...",
             "-- backoff with jitter, 4 attempts: ...",
             "  ... recovered at never",
             "59   800      3207        0    1000  111120")},
         "beats": [
             {"say": "Leo tries a first fix: customers wait longer before each reorder. Each wait is two times as long, with a random part.",
              "mark": ["ivy"], "line": [0, 1, 2], "move": [[IR, "kill", 0], [IR, "kill", 1200]]},
             {"say": "In the code, that is exponential backoff with jitter. The jitter stops clients that retry together.",
              "mark": ["clock"], "line": [1, 2]},
             {"say": "Backoff spreads the retries over time. But each attempt still times out, so their number stays the same.",
              "mark": ["rail"], "line": [3, 4]},
             {"say": "At t = 59 s, it still sent 3,207 attempts in one second. It never recovered.",
              "voice": "At fifty-nine seconds, it still sent thirty-two hundred seven attempts in one second. It never recovered.",
              "mark": ["rail"], "line": [5], "notes": [["left", "backoff: 3,207 a second", "danger"]]},
             {"say": "No retries at all recovered at t = 24 s. But then each dropped connection on a normal day is an error for the user.",
              "voice": "No retries at all recovered at twenty-four seconds. But then each dropped connection on a normal day is an error for the user.",
              "mark": ["ivy"]},
         ]},
        {"part": 4, "title": "A bucket of tokens caps the reorders at 10%",
         "chips": ["`RetryBudget`, ratio 0.1", "880 attempts a second; back at t = 34 s", "A backlog that nobody waits for"],
         "show": ALL, "set": {"rail": {"orders": LATE2}, "bucket": {"fill": 0.3}}, "links": NO_OMAR,
         "code": {"title": "RetryStorm.kt and output", "lines": cut("storm box5",
             "override fun onRequest() {",
             "  tokens = minOf(maxTokens, tokens + ratio)",
             "override fun allowRetry(attempt: Int)...",
             "  if (attempt >= maxAttempts ||",
             "      tokens < 1.0) return false",
             "  tokens -= 1.0",
             "-- retry budget, 10%: recovered at t=34s",
             "15   800       880        0    1000    2257")},
         "beats": [
             {"say": "So reorders get a budget. Each new order adds a tenth of a token to the bucket, and each reorder spends one token.",
              "mark": ["bucket"], "line": [0, 1, 5], "notes": [["left", "a retry budget: 10%", "plain"]]},
             {"say": "With no token, there is no reorder. In the code, that is a retry budget.",
              "mark": ["bucket"], "line": [2, 3, 4], "set": {"bucket": {"fill": 0.05}}},
             {"say": "Retries now add at most 10% to the load. The server never got more than 880 attempts a second.",
              "voice": "Retries now add at most ten percent to the load. The server never got more than eight hundred eighty attempts a second.",
              "mark": ["rail"], "line": [7]},
             {"say": "The service came back at t = 34 s, slowly. Why so late?",
              "voice": "The service came back at thirty-four seconds, slowly. Why so late?",
              "mark": ["rail"], "line": [6], "notes": [["left", "budget: back at 34 s", "plain"]]},
             {"say": "At t = 14 s, 2,377 attempts waited. Leo works through them first, and each of them is too late.",
              "voice": "At fourteen seconds, two thousand three hundred seventy-seven attempts waited. Leo works through them first, and each of them is too late.",
              "mark": ["leo"], "move": [[LR, "req", 0], [LR, "back", 900, "back"]]},
         ]},
        {"part": 4, "title": "Old slips go in the bin; Leo is back",
         "chips": ["Drop expired work", "Back at t = 15 s; 880 good next second", "Each attempt carries a deadline"],
         "callout": ["insight", "Rule", "Give retries a budget, and drop each request whose client gave up."],
         "show": ALL, "set": {"rail": {"orders": LATE2}, "bucket": {"fill": 0.3}}, "links": NO_OMAR,
         "code": {"title": "RetryStorm.kt and output", "lines": cut("storm box5",
             "val a = queue.pollFirst()",
             "if (config.shedExpired &&",
             "    now > a.deadline) continue",
             "-- retry up to 4, server sheds expired ...",
             "11   800      2000      400       0     404",
             "15   800       978     1000       0      80",
             "16   800       800      880       0       0")},
         "beats": [
             {"say": "Then Leo looks at the time on each slip. He puts each slip older than the timeout in the bin, with no work on it.",
              "mark": ["bin"], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}}, "move": [[LB, "empty", 0], [LB, "empty", 600]],
              "notes": [["right", "old slips: the bin", "sand"]]},
             {"say": "In the code, each attempt carries its deadline, and the server drops an attempt after its deadline.",
              "mark": ["bin"], "line": [0, 1, 2], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}}},
             {"say": "Ivy still reorders up to 4 times. But during the slow part, all 400 answers a second were useful.",
              "voice": "Ivy still reorders up to four times. But during the slow part, all four hundred answers a second were useful.",
              "mark": ["ivy"], "line": [3, 4], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}}},
             {"say": "At t = 15 s, the service was back. In the next second, it gave 880 good answers.",
              "voice": "At fifteen seconds, the service was back. In the next second, it gave eight hundred eighty good answers.",
              "mark": ["leo"], "line": [5, 6], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}},
              "move": [[LR, "req", 0], [LR, "back", 800, "back"], [IR, "back", 1500, "back"]],
              "notes": [["left", "back at 15 s", "mint"]]},
             {"say": "The budget caps the load, and the bin removes the work that nobody waits for. But most outages do not start with a slow part.",
              "mark": ["bucket"], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}}},
         ]},
        # ================= part 6: changes and people
        {"part": 5, "title": "One wrong input switches off many machines",
         "chips": ["Most outages start with a change", "S3, 2017: down 9:37 AM to 1:54 PM", "A restart that nobody ran"],
         "show": ALL, "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}},
         "beats": [
             {"say": "The Google SRE book says that roughly 70% of outages come from changes in a live system.",
              "voice": "The Google S R E book says that roughly seventy percent of outages come from changes in a live system.",
              "mark": ["omar"], "notes": [["top", "most outages: a change", "plain"]]},
             {"say": "Omar runs a checklist to remove a few machines. One input is wrong, and many machines go off.",
              "mark": ["omar"], "move": [[O1, "msg", 0], [O2, "msg", 0]], "set": {"m1": OFF, "m2": OFF}},
             {"say": "In the code, this is Amazon S3 on 28 February 2017. A command from a playbook removed many more servers than planned.",
              "voice": "In the code, this is Amazon S three on the twenty-eighth of February twenty seventeen. A command from a playbook removed many more servers than planned.",
              "mark": ["m1", "m2"], "set": {"m1": OFF, "m2": OFF}, "notes": [["top", "one wrong input", "danger"]]},
             {"say": "Two subsystems that each S3 request needs had to restart fully. Nobody did that for years, and the restart was slow.",
              "voice": "Two subsystems that each S three request needs had to restart fully. Nobody did that for years, and the restart was slow.",
              "mark": ["m1", "m2"], "set": {"m1": OFF, "m2": OFF}},
             {"say": "The outage started at 9:37 AM PST. S3 worked normally at 1:54 PM.",
              "voice": "The outage started at nine thirty-seven in the morning, Pacific time. S three worked normally at one fifty-four in the afternoon.",
              "mark": ["m1", "m2"], "set": {"m1": OFF, "m2": OFF}, "notes": [["top", "9:37 AM to 1:54 PM", "danger"]]},
         ]},
        {"part": 5, "title": "Ask what the system allowed, then test it",
         "chips": ["Blameless post-mortems, chaos tests", "AWS changed the tool", "Recovery code that never ran"],
         "show": ALL, "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}, "m1": OFF},
         "code": {"title": "A post-mortem line, rewritten", "lines": cut("box6",
             "\"No test made the upload fail, so the ...",
             "  ... empty handler never ran.\"",
             "Action: a test that makes the upload ...",
             "  ... fail and expects the job to fail.")},
         "beats": [
             {"say": "Human error is where the search starts. The engineer followed the playbook, so why did one wrong input remove so much?",
              "mark": ["omar"]},
             {"say": "AWS changed the tool. It now removes capacity more slowly, and it does not let a subsystem go below its minimum.",
              "voice": "A W S changed the tool. It now removes capacity more slowly, and it does not let a subsystem go below its minimum.",
              "mark": ["omar"], "notes": [["top", "change the tool", "mint"]]},
             {"say": "Omar writes down what happened, with no blame. In the code, that is a blameless post-mortem: a person who expects blame hides facts.",
              "mark": ["omar"], "line": [0, 1, 2, 3], "notes": [["top", "a blameless post-mortem", "sand"]]},
             {"say": "Later, he stops one machine on purpose, at a time that he chooses. In the code, that is chaos engineering, like Chaos Monkey of Netflix.",
              "mark": ["m1"], "notes": [["top", "a fault on purpose", "sand"]]},
             {"say": "Both habits come back to one result of Yuan: the worst bugs hide in recovery code that never ran. So run that code.",
              "mark": ["leo"], "move": [[L2, "req", 0], [L2, "back", 900, "back"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "14 tests, 10 fail at first", "No Docker needed"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task json text run_l03_test run_l03_sol",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.found.l03.demo.DiskOddsDemoKt",
             "... -Pmain=sfz.found.l03.demo.ErrorHandlerDemoKt",
             "... -Pmain=sfz.found.l03.demo.RetryStormDemoKt ...",
             "  ... -Pargs=retry",
             "./gradlew :sim:test --tests 'sfz.found.l03.*'",
             "14 tests completed, 10 failed",
             "sim/src/main/kotlin/sfz/found/l03/RetryStorm.kt",
             "sim/src/main/kotlin/sfz/found/l03/DiskOdds.kt",
             "./gradlew :sim:test --tests 'sfz.found.l03.*'",
             "BUILD SUCCESSFUL in 2s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the three demos with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the three demos with Gradle.",
              "line": [0, 1, 2, 3, 4]},
             {"say": "Run the storm demo with the arguments `retry`, `budget` and `shed`, and compare the queues.",
              "voice": "Run the storm demo with the arguments retry, budget and shed, and compare the queues.",
              "line": [3, 4]},
             {"say": "Then run the lab tests. On the test Mac, 14 tests ran and 10 failed at first.",
              "voice": "Then run the lab tests. On the test Mac, fourteen tests ran and ten failed at first.",
              "line": [5, 6]},
             {"say": "Write the retry budget in `RetryStorm.kt`, and the four functions in `DiskOdds.kt`.",
              "voice": "Write the retry budget in retry storm dot K T, and the four functions in disk odds dot K T.",
              "line": [7, 8]},
             {"say": "With the reference answer, all 14 tests passed in 2 seconds.",
              "voice": "With the reference answer, all fourteen tests passed in two seconds.",
              "line": [9, 10]},
         ]},
        {"part": 5, "title": "The next morning, the rail is short",
         "chips": ["Spares, a budget, a bin", "Each fix has a limit", "Does your server drop expired work?"],
         "show": ALL, "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}, "bucket": {"fill": 0.6}},
         "code": {"title": "In your world", "lines": cut("text",
             "A client library that retries 3 times,",
             "under service code that retries 3 times,",
             "sends up to 9 attempts for one request.",
             "Retry at one layer only, and only for",
             "requests with an idempotency key.")},
         "beats": [
             {"say": "The next morning, the rail is short. Ivy orders, and Leo makes her coffee.",
              "mark": ["rail"], "move": [[IR, "req", 0], [LR, "req", 700], [LR, "back", 1600, "back"], [IR, "back", 2300, "back"]],
              "notes": [["left", "a short rail", "mint"]]},
             {"say": "Each fix has its limit. A spare does not stop a bad change, and a budget still serves old work without the bin.",
              "mark": ["bucket"], "notes": [["right", "each fix has a limit", "plain"]]},
             {"say": "In your code, count the layers that retry. Three retries under three retries send up to nine attempts for one request.",
              "mark": ["ivy"], "line": [0, 1, 2]},
             {"say": "Retry at one layer only, and only with an idempotency key. Search your payout jobs for an empty catch block.",
              "mark": ["leo"], "line": [3, 4]},
             {"say": "And ask one question of each server: does it drop the requests that nobody waits for?",
              "mark": ["bin"], "move": [[LB, "empty", 0]], "notes": [["top", "do you drop expired work?", "sand"]]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "during", "everything", "anything", "engineering"}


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
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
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
                elif "show" in st and k not in st["show"] + [a for x in st["beats"][:b + 1] for a in x.get("add", [])]:
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/found-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flats = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {flats} sequence, "
          f"{words} spoken words, about {words / 150:.1f} min")
