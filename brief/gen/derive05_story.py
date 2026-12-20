#!/usr/bin/env python3
"""The story video of derive-05, "Trust, but verify: audits, checksums and silent corruption": writes
content/story/derive-05.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/derive05_stage.py):
the same coffee shop after closing, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop, the night after a busy day. The notebook holds each sale (the log), and the board by the till shows the balance of each card, copied from the notebook (a view).
- The people: Ben runs the nightly job and keeps the board by the till; Nina, the night clerk, checks it; Omar, the accountant, gets one stamp by phone each evening.
- The stake: the nightly job reports exit code 0 and no errors, and one file of 1,000 is gone: core 59 computed 0 for pow(1.1, 53). Later a partner sends euros in place of cents, and a payout file holds one payout two times.
- Steps 1 to 4 (part 1): the job says done and one file is gone; the demo code and its output (999 out, file 59 on core 59); a sequence diagram of the real case at Meta (Dixit and colleagues, 2021); ECC, TCP checksums and CRCs guard bytes, not answers, so the check comes at the end.
- Steps 5 to 7 (part 2): Nina rebuilds a board from offset 0 (recompute and diff), the builder reads no clock; five silent bugs and their traces (AuditDemo); a grand total catches 4 of 5 and misses two flips of 16 cents.
- Steps 8 to 10 (part 3): page totals and totals of totals, a Merkle tree over 1,024 ranges (SHA-256, leafOf); the walk goes down only where hashes differ, 1 + 2k = 21; the cost grows with bad ranges (17 to 1,137; 369 against a scan of 256).
- Steps 11 to 13 (part 4): a stamp on each page, a hash chain (append and verify), an edit in place at 412; a rewrite agrees with itself and only the phoned head finds it (1000, and 900 for a cut); Certificate Transparency, the end of QLDB on 31 July 2025, and the limit of a chain.
- Steps 14 to 16 (part 5): euros in place of cents raise no error, and a data quality check returns the rows that break a rule; three checks on the settlement file (p-2 two times, 0 rows, 228040 against 174040), and Nina stops the file; dbt tests, model contracts, a data contract (ODCS 3.2.0) and three places to check.
- Step 17: how to do it (the lab tests and the audit demo). Step 18: the return.
- The first fix that fails: compare only the grand total. It is cheap and caught 4 of 5 bugs, but two flips of 16 cents cancel. For the log itself, the first fix is a chain that checks only itself: an insider makes each stamp again.
- The turn: rebuild the view from the log and compare each key; compare page totals and totals of totals first; phone the last stamp to Omar; check the payout file where it leaves for the bank, and stop it when a check fails.
- The real thing: MercurialCoreDemo, Audit.kt, the output of AuditDemo and MerkleDemo, Merkle.kt (leafOf and compare), HashChain.kt (append and verify), the output of ChainDemo and the three SQL checks of the psql box, in code panels, one large code step and one sequence diagram.
- The cost or the limit: a full rebuild costs a replay, so the total runs each minute and the rebuild less often; when most ranges differ, a plain scan is cheaper than the walk; a chain shows that no entry changed, never that the right entries went in; a check that only warns drops data.
- The return: the next night the two boards agree, Omar's stamp matches and the payout file waits for its checks. In your code, look for each view kept from a log or a queue: can a job rebuild it and compare it?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from derive05_stage import STAGE, B_L, B_N, C_P, LIVE, BAD, NUMS   # noqa: E402
from flat import seq                                                # noqa: E402

ID = "derive-05"
LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / f"content/lessons/{ID}.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "").replace("`", "")


# ---- demo output cut down to the width of a panel; each number is read from the expect text of the lesson
AUD = re.compile(r"^(\S.*?)\s{2,}(\d+)\s+(-?\d+)\s+(yes|NO)\s+(\d+)$")
AUDIT = [m.groups() for m in (AUD.match(l.strip()) for l in _try(1).splitlines()) if m]
MRK = re.compile(r"^(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)$")
MERKLE = [tuple(map(int, m.groups())) for m in (MRK.match(l.strip()) for l in _try(2).splitlines()) if m]


def audit_rows():
    out = [f"{'fault':<39}{'off':>5}{'drift':>10}"]
    out += [f"{name:<39}{off:>5}{drift:>10}" for name, off, drift, _, _ in AUDIT]
    return out


def match_rows():
    out = [f"{'fault':<38}{'match':>5}"]
    out += [f"{name:<38}{m:>5}" for name, _, _, m, _ in AUDIT]
    return out


def merkle_rows():
    by = {(k, leaves): (found, comp) for k, leaves, found, comp, _ in MERKLE}
    sizes = (256, 1024, 4096)
    out = [f"{'bad accounts':<14}" + "".join(f"{s:>7}" for s in sizes)]
    for k in (1, 3, 10, 100):
        out.append(f"{k:<14}" + "".join(f"{by[(k, s)][1]:>7}" for s in sizes))
    out.append(f"{'found of 100':<14}" + "".join(f"{by[(100, s)][0]:>7}" for s in sizes))
    out.append(f"{'a plain scan':<14}" + "".join(f"{s:>7}" for s in sizes))
    return out


AROWS, MROWS, KROWS = audit_rows(), match_rows(), merkle_rows()

SRC = {
    "audit": (LAB / "solution/kotlin/sfz/derive/l05/Audit.kt").read_text(),
    "merkle": (LAB / "solution/kotlin/sfz/derive/l05/Merkle.kt").read_text(),
    "chain": (LAB / "solution/kotlin/sfz/derive/l05/HashChain.kt").read_text(),
    "box1": _try(0), "box2": _try(1), "box3": _try(2), "box4": _try(3), "box5": _try(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "note": (ROOT / f"brief/retrofit/{ID}.md").read_text().replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + "\n".join(
        (sec.get("try", {}).get("code") or {}).get("run", "") for sec in LESSON["sections"]),
    "rows": "\n".join(AROWS + MROWS + KROWS),
}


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


# the front objects of the stage sit near the captions in a video: move them back a little
THINGS = dict(STAGE["things"])
for k, at in (("tree", [4, -4]), ("form", [4, -4]), ("chain", [5, -3]), ("phone", [4, -12])):
    THINGS[k] = dict(THINGS[k], at=at)

BASE = ["book", "live", "fresh", "ben", "nina"]
GOOD = {"fresh": {"rows": LIVE}, "live": {"rows": LIVE}}

SEQ_META = seq(["Spark job", "Core 59", "Database"], [
    {"from": "Spark job", "to": "Core 59", "label": "Int(1.1^53)"},
    {"from": "Core 59", "to": "Spark job", "label": "0, each time", "kind": "reply"},
    {"from": "Spark job", "to": "Spark job", "label": "size 0: skip"},
    {"from": "Spark job", "to": "Database", "label": "files, one missing"},
    {"from": "Spark job", "to": "Spark job", "label": "no crash, no error"},
], label="The real case: one core computes 0, the job skips a file and reports nothing")

STORY = {
    "slug": ID, "lesson": ID, "section": 0,
    "title": "Rebuild the board, compare it, stamp the notebook, and check the file at the door",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"], "alt": STAGE["alt"], "legend": STAGE["legend"], "view": STAGE["view"],
    "slots": STAGE["slots"], "things": THINGS, "links": STAGE["links"],
    "steps": [
        # ================= part 1: wrong answers raise no error
        {"part": 0, "title": "The job says done, and one file is gone",
         "chips": ["`pow(1.1, 53)` on core 59", "Exit code 0, and 999 files out", "A wrong answer raises no error"],
         "show": ["book", "live", "ben", "nina", "core", "count"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}},
         "beats": [
             {"say": "It is the night after a busy day at your coffee shop. The notebook holds each sale, one line under the other.",
              "mark": ["book"], "notes": [["top", "the notebook: each sale", "sand"]]},
             {"say": "The board by the till shows the balance of each card, copied from the notebook. Ben keeps it, and Nina, the night clerk, checks it.",
              "mark": ["live"], "move": [[B_L, "msg", 0], [B_L, "msg", 500]]},
             {"say": "Each night, Ben runs a job. It unpacks 1,000 files on 64 cores.",
              "voice": "Each night, Ben runs a job. It unpacks one thousand files on sixty-four cores.",
              "mark": ["ben"], "notes": [["top", "1,000 files, 64 cores", "plain"]]},
             {"say": "Core 59 returns 0 for `pow(1.1, 53)`. So one file looks empty, and the job skips it.",
              "voice": "Core fifty-nine returns zero for one point one to the power fifty-three. So one file looks empty, and the job skips it.",
              "mark": ["core"], "notes": [["top", "core 59 returns 0", "danger"]]},
             {"say": "The job prints exit code 0, with no errors. Only the count at the end shows 999 files out.",
              "voice": "The job prints exit code zero, with no errors. Only the count at the end shows nine hundred ninety-nine files out.",
              "mark": ["count"], "set": {"count": {"total": "999", "marks": 9}},
              "notes": [["top", "exit code 0, no errors", "danger"]]},
         ]},
        {"part": 0, "title": "Only the count at the end finds the gap",
         "chips": ["`MercurialCoreDemo.kt`", "1,000 in, 999 out, 1 missing", "No code review finds it"],
         "show": ["book", "live", "ben", "nina", "core", "count"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}, "count": {"total": "999", "marks": 9}},
         "code": {"title": "MercurialCoreDemo.kt and its output", "lines": cut("box1",
             "fun pow(core: Int, x: Double, y: Double)...",
             "if (core == 59 && x == 1.1 && y == 53.0)...",
             "if (size == 0) continue",
             "job: unpacked 999 files, exit code 0...",
             "audit: 1000 files in, 999 files out...",
             "  file 59: level 53, unpacked on core 59",
             "pow(1.1, 53) on a good core = 156...",
             "  ...on core 59 = 0")},
         "beats": [
             {"say": "In the code, the job is a small Kotlin demo. Core 59 returns 0 for one input only, and the right answer for each other input.",
              "voice": "In the code, the job is a small Kotlin demo. Core fifty-nine returns zero for one input only, and the right answer for each other input.",
              "mark": ["core"], "line": [0, 1]},
             {"say": "A file with size 0 looks empty, so the job skips it.",
              "voice": "A file with size zero looks empty, so the job skips it.",
              "mark": ["core"], "line": [2]},
             {"say": "The job printed: unpacked 999 files, exit code 0, no errors logged.",
              "voice": "The job printed: unpacked nine hundred ninety-nine files, exit code zero, no errors logged.",
              "mark": ["ben"], "line": [3]},
             {"say": "Only the count at the end found the gap: 1,000 files in, 999 out. The lost file was the one on core 59.",
              "voice": "Only the count at the end found the gap: one thousand files in, nine hundred ninety-nine out. The lost file was the one on core fifty-nine.",
              "mark": ["count"], "line": [4, 5], "notes": [["top", "1 file missing: core 59", "mint"]]},
             {"say": "On a good core, the formula gives 156, and on core 59 it gives 0. A code review finds no bad line, because the bug is in the core.",
              "voice": "On a good core, the formula gives one hundred fifty-six, and on core fifty-nine it gives zero. A code review finds no bad line, because the bug is in the core.",
              "mark": ["core"], "line": [6, 7]},
         ]},
        {"part": 0, "title": "Meta found the same bug in a real job",
         "chips": ["Dixit and colleagues, 2021", "`Int(1.1^53)` = 0 on core 59", "Hundreds of such CPUs"],
         "flat": {"svg": SEQ_META},
         "beats": [
             {"say": "This bug is real. In 2021, Meta published a paper on silent data corruptions at scale.",
              "voice": "This bug is real. In twenty twenty-one, Meta published a paper on silent data corruptions at scale.",
              "n": 0},
             {"say": "A Spark job unpacked files. Before each file, it computed the size with a power function in Scala.",
              "n": 1, "hi": ["m0"]},
             {"say": "On core 59 of one CPU, 1.1 to the power 53 gave 0, each time. The power 52 came out right.",
              "voice": "On core fifty-nine of one C P U, one point one to the power fifty-three gave zero, each time. The power fifty-two came out right.",
              "n": 2, "hi": ["m1"]},
             {"say": "Files of size 0 were skipped as empty, and the database that the job fed lost files. Nothing crashed.",
              "voice": "Files of size zero were skipped as empty, and the database that the job fed lost files. Nothing crashed.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "That is silent data corruption: hardware computes or stores a wrong value, and raises no error. Tests on hundreds of thousands of machines found hundreds of such CPUs.",
              "voice": "That is silent data corruption: hardware computes or stores a wrong value, and raises no error. Tests on hundreds of thousands of machines found hundreds of such C P Us.",
              "n": 5, "hi": ["p:Core 59"]},
         ]},
        {"part": 0, "title": "Each checksum guards bytes, not answers",
         "chips": ["ECC, TCP checksum, CRC", "Each check guards one place", "A wrong sum passes them all"],
         "callout": ["warn", "Rule", "Count the output at the end. Exit code 0 says only that the code ran."],
         "show": ["book", "live", "ben", "nina", "core", "count"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}, "count": {"total": "999", "marks": 9}},
         "beats": [
             {"say": "Why did no check below the job catch it? Each check guards bytes in one place.",
              "mark": ["core"], "notes": [["top", "each check: one place", "plain"]]},
             {"say": "Memory with ECC repairs a flipped bit. A TCP checksum catches a packet that the network damaged.",
              "voice": "Memory with E C C repairs a flipped bit. A T C P checksum catches a packet that the network damaged.",
              "mark": ["core"]},
             {"say": "The CRC of a log record catches a record that the disk damaged.",
              "voice": "The C R C of a log record catches a record that the disk damaged.",
              "mark": ["book"]},
             {"say": "Each one checks that bytes stayed as they were. None can tell that the bytes were computed wrong, or that the code was wrong.",
              "mark": ["core"], "notes": [["top", "bytes kept, answer wrong", "danger"]]},
             {"say": "So the check comes at the end, in code that knows what the data must be. That is the end-to-end argument, applied to correctness.",
              "mark": ["count"], "notes": [["top", "check at the end", "mint"]]},
         ]},
        # ================= part 2: rebuild the view, compare each key
        {"part": 1, "title": "Nina rebuilds a board from the first line",
         "chips": ["`recompute` and `diff`", "Replay from offset 0", "A clock in the builder breaks it"],
         "show": BASE, "links": {C_P: "hide"}, "set": {"live": {"rows": LIVE}, "fresh": {"rows": []}},
         "code": {"title": "Audit.kt", "lines": cut("audit",
             "fun recompute(log: List<Posting>)...",
             "  val view = sortedMapOf<String, Long>()",
             "  for (p in log) view[p.account] =",
             "    (view[p.account] ?: 0L) + p.cents",
             "fun diff(live: Map<String, Long>,...",
             "  (live.keys + expected.keys).toSortedSet()",
             "    .filter { live[it] != expected[it] }",
             "  .map { Drift(it, live[it], expected[it]) }")},
         "beats": [
             {"say": "That night, Nina rebuilds a new board from the notebook, from the first line.",
              "mark": ["nina"], "set": {"fresh": {"rows": LIVE}},
              "move": [[B_N, "msg", 0], [B_N, "msg", 500], [B_N, "msg", 1000]],
              "notes": [["top", "replay from offset 0", "plain"]]},
             {"say": "In the code, the notebook is the log, and each board is a view built from it. The audit job replays the log from offset 0.",
              "voice": "In the code, the notebook is the log, and each board is a view built from it. The audit job replays the log from offset zero.",
              "mark": ["book"], "line": [0, 1, 2, 3], "notes": [["top", "the log, then views", "sand"]]},
             {"say": "You can check only what you can compute again. A table that code changes in place has no second source.",
              "mark": ["live"]},
             {"say": "Here the log is the system of record, and nothing changes it. Each view comes from the log in the same way each time.",
              "mark": ["book"], "line": [2, 3]},
             {"say": "So the builder reads no clock and calls no service whose answer changes. Put such an input, such as an exchange rate, into the event.",
              "mark": ["fresh"], "notes": [["top", "the rate in the event", "mint"]]},
         ]},
        {"part": 1, "title": "Five silent bugs leave five traces",
         "chips": ["`AuditDemo`: 5,000 postings", "From 1 to 497 accounts off", "Each bug, its own trace"],
         "flat": {"code": {"title": "AuditDemo.kt and its output", "lines": cut("box2 rows",
             "val live = liveBalances(log, *faults)",
             "val drift = diff(live, truth)",
             *AROWS)}},
         "beats": [
             {"say": "Nina compares her board with the board by the till, key by key. `diff` returns each account where the two disagree.",
              "voice": "Nina compares her board with the board by the till, key by key. Diff returns each account where the two disagree.",
              "line": [0, 1]},
             {"say": "The lab has 5,000 postings over 500 accounts. The demo runs the live consumer with no fault, then with each of five silent bugs.",
              "voice": "The lab has five thousand postings over five hundred accounts. The demo runs the live consumer with no fault, then with each of five silent bugs.",
              "line": [2, 3]},
             {"say": "Drop each 1,000th record, and 5 accounts end short. Get offsets 10 to 12 again, and 3 accounts end high, by 8,420 cents.",
              "voice": "Drop each thousandth record, and five accounts end short. Get offsets ten to twelve again, and three accounts end high, by eight thousand four hundred twenty cents.",
              "line": [4, 5]},
             {"say": "When bit 20 flips, one account is off by 1,048,576 cents. That is a sign of hardware, not of logic.",
              "voice": "When bit twenty flips, one account is off by one million forty-eight thousand five hundred seventy-six cents. That is a sign of hardware, not of logic.",
              "line": [6]},
             {"say": "Cut the cents from offset 2,500, and 497 of 500 accounts change. Each bug leaves its own trace.",
              "voice": "Cut the cents from offset two thousand five hundred, and four hundred ninety-seven of five hundred accounts change. Each bug leaves its own trace.",
              "line": [8]},
         ]},
        {"part": 1, "title": "A grand total misses two flips that cancel",
         "chips": ["Sum of balances, sum of postings", "4 of 5 bugs caught", "+16 and -16 keep the total"],
         "show": BASE, "links": {C_P: "hide"}, "set": {"fresh": {"rows": LIVE}, "live": {"rows": LIVE}},
         "code": {"title": "AuditDemo.kt and its output", "lines": cut("box2 rows",
             "val totalsMatch = live.values.sum() ==", *MROWS)},
         "beats": [
             {"say": "A reconciliation compares only the grand totals: the sum of the balances against the sum of the postings.",
              "mark": ["live"], "line": [0], "notes": [["top", "only the grand total", "plain"]]},
             {"say": "It is cheap, and it caught 4 of the 5 bugs. Make a guess: which bug did it miss?",
              "voice": "It is cheap, and it caught four of the five bugs. Make a guess: which bug did it miss?",
              "mark": ["live"], "line": [3, 4, 5, 7]},
             {"say": "It missed the two flips. One account went up by 16 cents, and another went down by 16.",
              "voice": "It missed the two flips. One account went up by sixteen cents, and another went down by sixteen.",
              "mark": ["live"], "line": [6], "set": {"live": {"rows": BAD, "torn": True}},
              "notes": [["top", "+16 and -16", "danger"]]},
             {"say": "So the total stayed the same. A total also cannot say which key is wrong.",
              "mark": ["live"], "line": [6], "set": {"live": {"rows": BAD, "torn": True}},
              "notes": [["top", "total right, view wrong", "danger"]]},
             {"say": "Use the total as an alarm each minute. Run the full rebuild often enough to repair a bug while the log still holds what you need.",
              "mark": ["fresh"], "set": {"live": {"rows": BAD, "torn": True}}, "notes": [["top", "an alarm and an audit", "mint"]]},
         ]},
        # ================= part 3: a tree of hashes finds the bad range
        {"part": 2, "title": "Totals of totals point to the bad page",
         "chips": ["A Merkle tree over 1,024 ranges", "SHA-256: 32 bytes", "One hash says only: they differ"],
         "show": BASE + ["tree"], "links": {C_P: "hide"},
         "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}, "tree": {"path": -1}},
         "code": {"title": "Merkle.kt", "lines": cut("merkle",
             "class MerkleTree(view: Map<String, Long>,...",
             "  val leaves: Int = 1_024)",
             "fun leafOf(key: String, leaves: Int): Int =",
             "  Math.floorMod(ByteBuffer.wrap(sha256(...",
             "for (i in leaves - 1 downTo 1)",
             "  nodes[i] = sha256(nodes[2 * i],...",
             "val root: ByteArray get() = nodes[1]")},
         "beats": [
             {"say": "The till board is in the database of the app, and Nina's board is in the warehouse. A row-by-row compare sends each row across the network.",
              "mark": ["live", "fresh"], "notes": [["top", "each row crosses the network", "danger"]]},
             {"say": "A hash function such as SHA-256 turns any data into 32 bytes. A change of one bit gives a different hash.",
              "voice": "A hash function such as S H A two hundred fifty-six turns any data into thirty-two bytes. A change of one bit gives a different hash.",
              "mark": ["fresh"]},
             {"say": "So each page of the board gets a total. Each pair of pages gets a total of totals, up to one top slip.",
              "mark": ["tree"], "notes": [["top", "page totals, then totals", "sand"]]},
             {"say": "In the code, each total is a hash, and the slips form a Merkle tree. A hash of each key picks one of 1,024 ranges.",
              "voice": "In the code, each total is a hash, and the slips form a Merkle tree. A hash of each key picks one of one thousand twenty-four ranges.",
              "mark": ["tree"], "line": [0, 1, 2, 3], "notes": [["top", "a Merkle tree", "sand"]]},
             {"say": "Each leaf is the hash of the entries of its range. Each parent is the hash of its two children, up to one root.",
              "mark": ["tree"], "line": [4, 5, 6]},
         ]},
        {"part": 2, "title": "The walk opens only the half that differs",
         "chips": ["`compare`: visit only differences", "1 + 2 × 10 = 21 comparisons", "Rows only in the one range"],
         "show": BASE + ["tree"], "links": {C_P: "hide"},
         "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}, "tree": {"path": -1}},
         "code": {"title": "Merkle.kt", "lines": cut("merkle",
             "fun visit(node: Int) {",
             "  comparisons++",
             "  if (a.nodes[node].contentEquals(...",
             "  // equal hashes: the whole subtree matches",
             "  if (node >= a.leaves) {...",
             "  visit(2 * node)",
             "  visit(2 * node + 1)",
             "visit(1)")},
         "beats": [
             {"say": "Nina compares the top slips of the two boards first. They differ, so she compares the two slips under them.",
              "mark": ["tree"], "line": [7, 0, 1, 2], "set": {"tree": {"path": 2, "walk": True}}},
             {"say": "She goes down only into a slip that differs. Equal hashes mean that each entry below is equal.",
              "mark": ["tree"], "line": [2, 3, 5, 6], "set": {"tree": {"path": 2, "walk": True}},
              "notes": [["top", "down only where they differ", "mint"]]},
             {"say": "At a leaf, she writes down the range. Then she compares rows only inside that range.",
              "mark": ["tree"], "line": [4], "set": {"tree": {"path": 2, "walk": True}}},
             {"say": "One bad key costs one plus two times k comparisons: the root, then two children on each of k levels.",
              "mark": ["tree"], "line": [1], "set": {"tree": {"path": 2, "walk": True}}},
             {"say": "For 1,024 ranges, k is 10, so that is 21 comparisons, not 1,024. In the audit demo, the flipped bit also cost 21.",
              "voice": "For one thousand twenty-four ranges, K is ten, so that is twenty-one comparisons, not one thousand twenty-four. In the audit demo, the flipped bit also cost twenty-one.",
              "mark": ["tree"], "set": {"tree": {"path": 2, "walk": True}}, "notes": [["top", "21, not 1,024", "mint"]]},
         ]},
        {"part": 2, "title": "The cost grows with bad ranges, not size",
         "chips": ["`MerkleDemo`: 256 to 4,096 ranges", "1 bad in 4,096: 25", "100 bad: 369, a scan 256"],
         "show": BASE + ["tree"], "links": {C_P: "hide"},
         "set": {"fresh": {"rows": LIVE}, "live": {"rows": BAD, "torn": True}, "tree": {"path": 2, "walk": True}},
         "code": {"title": "Output of MerkleDemo (comparisons)", "lines": cut("rows", *KROWS)},
         "beats": [
             {"say": "Make a guess: what does one bad account cost in 4,096 ranges?",
              "voice": "Make a guess: what does one bad account cost in four thousand ninety-six ranges?",
              "mark": ["tree"], "line": [0]},
             {"say": "It cost 25: one plus two times twelve. Three bad accounts in 1,024 ranges cost 53.",
              "voice": "It cost twenty-five: one plus two times twelve. Three bad accounts in one thousand twenty-four ranges cost fifty-three.",
              "mark": ["tree"], "line": [1, 2]},
             {"say": "The cost grows with the number of bad ranges, not with the size of the view.",
              "mark": ["tree"], "line": [1, 2, 3, 4], "notes": [["top", "cost: the bad ranges", "plain"]]},
             {"say": "With 100 bad accounts in 256 ranges, the walk made 369 comparisons. A plain scan of the ranges makes 256.",
              "voice": "With one hundred bad accounts in two hundred fifty-six ranges, the walk made three hundred sixty-nine comparisons. A plain scan of the ranges makes two hundred fifty-six.",
              "mark": ["tree"], "line": [4, 6], "notes": [["top", "369 against 256", "danger"]]},
             {"say": "When most ranges differ, a scan is cheaper. Then you have one big bug, not 100 small ones, so some ranges are enough to find it.",
              "voice": "When most ranges differ, a scan is cheaper. Then you have one big bug, not one hundred small ones, so some ranges are enough to find it.",
              "mark": ["live"], "line": [5, 6]},
         ]},
        # ================= part 4: a hash chain and a published head
        {"part": 3, "title": "A stamp on each page shows an edit",
         "chips": ["`hash = SHA-256(prev + payload)`", "Edit 412 in place: both say 412", "Disk damage looks like this"],
         "show": ["book", "ben", "nina", "chain"], "links": {B_L: "hide", B_N: "hide", C_P: "hide"},
         "set": {"chain": {"nums": NUMS}},
         "code": {"title": "HashChain.kt", "lines": cut("chain",
             "fun append(payload: String): Entry {",
             "  val prev = head",
             "val e = Entry(entries.size, payload,...",
             "    sha256(prev, payload.toByteArray()))",
             "fun verify(publishedHead: ByteArray? = null)",
             "if (!e.prev.contentEquals(expectedPrev))...")},
         "beats": [
             {"say": "But who checks the notebook? A disk can damage an old page, and a person with access can edit a sale from last month.",
              "mark": ["book"], "notes": [["top", "who checks the notebook?", "plain"]]},
             {"say": "So each page gets a stamp made from the page before it. In the code, the stamp is a hash, and the pages form a hash chain.",
              "mark": ["chain"], "notes": [["top", "a hash chain", "sand"]]},
             {"say": "Each entry stores the hash of the entry before it. Its own hash is SHA-256 of that hash and its payload.",
              "voice": "Each entry stores the hash of the entry before it. Its own hash is S H A two hundred fifty-six of that hash and its payload.",
              "mark": ["chain"], "line": [0, 1, 2, 3]},
             {"say": "The lab chains 1,000 postings and edits entry 412 in place. Both checks return 412, because that stamp no longer matches.",
              "voice": "The lab chains one thousand postings and edits entry four hundred twelve in place. Both checks return four hundred twelve, because that stamp no longer matches.",
              "mark": ["chain"], "line": [4, 5], "set": {"chain": {"nums": NUMS, "bad": 1}},
              "notes": [["top", "edit in place: 412", "danger"]]},
             {"say": "Damage on a disk looks like this. The chain alone catches an edit in place.",
              "mark": ["chain"], "set": {"chain": {"nums": NUMS, "bad": 1}}, "notes": [["top", "the chain catches it", "mint"]]},
         ]},
        {"part": 3, "title": "Only the phoned stamp catches a rewrite",
         "chips": ["`verify(published)`", "A rewrite: null, then 1000", "The head goes where no owner edits"],
         "show": ["book", "ben", "nina", "chain", "phone"], "links": {B_L: "hide", B_N: "hide"},
         "set": {"chain": {"nums": NUMS}},
         "code": {"title": "Output of ChainDemo", "lines": cut("box4",
             "published head: f51e37f4efa835a8...",
             "edit entry 412 in place:",
             "edit 412 and recompute the rest:",
             "...verify() = null, verify(published) = 1000",
             "drop the last 100 entries:",
             "...verify() = null, verify(published) = 900")},
         "beats": [
             {"say": "An insider who controls the whole notebook can make each later stamp again. Then the chain agrees with itself.",
              "mark": ["chain"], "line": [2], "set": {"chain": {"nums": NUMS, "redone": 1}}},
             {"say": "For that rewrite, `verify()` returns null: it finds nothing.",
              "voice": "For that rewrite, verify returns null: it finds nothing.",
              "mark": ["chain"], "line": [3], "set": {"chain": {"nums": NUMS, "redone": 1}},
              "notes": [["top", "verify(): null", "danger"]]},
             {"say": "So each evening, Ben phones the last stamp to Omar, the accountant. In the code, that stamp is the published head.",
              "mark": ["phone"], "line": [0], "move": [[C_P, "ping", 0]],
              "set": {"chain": {"nums": NUMS, "redone": 1, "head": True}, "phone": {"state": "ring"}},
              "notes": [["top", "the published head", "sand"]]},
             {"say": "Against the published head, the rewrite shows at entry 1000. A cut of the last 100 entries shows at 900.",
              "voice": "Against the published head, the rewrite shows at entry one thousand. A cut of the last one hundred entries shows at nine hundred.",
              "mark": ["chain"], "line": [3, 4, 5], "set": {"chain": {"nums": NUMS, "redone": 1, "head": True}},
              "notes": [["top", "verify(published): 1000", "mint"]]},
             {"say": "Publish the head where the owner of the log cannot change it. Send it to the auditors, or print it in a report that the bank signs.",
              "mark": ["phone"], "set": {"chain": {"nums": NUMS, "head": True}}},
         ]},
        {"part": 3, "title": "Public logs use stamps too, with one limit",
         "chips": ["Certificate Transparency", "QLDB ended on 31 July 2025", "A chain cannot show right entries"],
         "show": ["book", "ben", "nina", "chain", "phone"], "links": {B_L: "hide", B_N: "hide"},
         "set": {"chain": {"nums": NUMS, "head": True}},
         "beats": [
             {"say": "Certificate Transparency uses this for logs that the public checks. Each log keeps a Merkle tree over each certificate that it adds.",
              "mark": ["chain"], "notes": [["top", "logs that anyone checks", "sand"]]},
             {"say": "Monitors check the logs for strange certificates. Chrome and Safari require at least 2 signed timestamps from logs on a certificate.",
              "voice": "Monitors check the logs for strange certificates. Chrome and Safari require at least two signed timestamps from logs on a certificate.",
              "mark": ["phone"]},
             {"say": "A ledger product can go away. AWS ended support for Amazon QLDB on 31 July 2025.",
              "voice": "A ledger product can go away. A W S ended support for Amazon Q L D B on the thirty-first of July, twenty twenty-five.",
              "mark": ["book"], "notes": [["top", "QLDB: gone in 2025", "danger"]]},
             {"say": "So build an audit trail on parts that you can take with you. A hash chain, a Merkle tree and an exported log go with you.",
              "mark": ["chain"], "notes": [["top", "parts you can take", "mint"]]},
             {"say": "A chained log shows that no entry changed after it was written. It cannot show that the right entries went in.",
              "mark": ["book"], "notes": [["top", "right entries? not shown", "danger"]]},
         ]},
        # ================= part 5: check data where it arrives
        {"part": 4, "title": "Euros in place of cents raise no error",
         "chips": ["A data quality check", "0 rows is a pass", "A schema checks only the shape"],
         "show": ["book", "live", "ben", "nina"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}},
         "beats": [
             {"say": "One night, a partner team starts to send whole euros in place of cents.",
              "mark": ["book"], "move": [[B_L, "msg", 0], [B_L, "msg", 500]]},
             {"say": "Both are whole numbers, so each program that reads them computes wrong data with no error. A schema checks only the shape of a record.",
              "mark": ["live"], "set": {"live": {"rows": LIVE, "torn": True}}, "notes": [["top", "euros, not cents", "danger"]]},
             {"say": "So Nina checks data where it crosses from one team to another. A data quality check is a rule about data that runs like a test.",
              "mark": ["nina"], "notes": [["top", "a test for data", "sand"]]},
             {"say": "It returns the rows that break the rule, so 0 rows is a pass.",
              "voice": "It returns the rows that break the rule, so zero rows is a pass.",
              "mark": ["nina"], "notes": [["top", "0 rows: a pass", "mint"]]},
             {"say": "Most checks are of four kinds: validity, reference, freshness and volume, and the reconciliation of two totals.",
              "mark": ["nina"], "notes": [["top", "four kinds of check", "plain"]]},
         ]},
        {"part": 4, "title": "Nina stops the payout file at the door",
         "chips": ["Unique, range and total checks", "`p-2` two times: 540.00 over", "A paid payout never comes back"],
         "callout": ["insight", "Rule", "When a check fails, stop the line."],
         "show": ["book", "live", "ben", "nina", "form"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}, "form": {"title": "payouts", "rows": ["unique", "range", "total"]}},
         "code": {"title": "one psql session", "lines": cut("box5",
             "-- check 1, unique: each payout_id one time",
             "SELECT payout_id, count(*) FROM...",
             "  ...HAVING count(*) > 1;",
             " p-2       |     2",
             "-- check 2, range: an amount between...",
             "(0 rows)",
             "-- check 3, reconciliation: the file total",
             "     228040 |       174040")},
         "beats": [
             {"say": "Check hardest at the nightly settlement file, the list of payouts for the bank. A paid payout does not come back.",
              "mark": ["form"], "notes": [["top", "the file for the bank", "plain"]]},
             {"say": "The box builds a small table of settlement lines on PostgreSQL 18.7, with one payout sent two times.",
              "voice": "The box builds a small table of settlement lines on Postgres eighteen point seven, with one payout sent two times.",
              "mark": ["form"], "line": [0, 1, 2]},
             {"say": "The unique check returned `p-2` with a count of 2. The range check returned 0 rows, because each amount is in range.",
              "voice": "The unique check returned P two with a count of two. The range check returned zero rows, because each amount is in range.",
              "mark": ["form"], "line": [3, 4, 5], "set": {"form": {"title": "payouts", "rows": ["unique p-2", "range: 0", "total"], "mark": "bad"}}},
             {"say": "The file total was 228040, and the ledger total 174040. The file is 540.00 over.",
              "voice": "The file total was two hundred twenty-eight thousand forty, and the ledger total one hundred seventy-four thousand forty. The file is five hundred forty over.",
              "mark": ["form"], "line": [6, 7], "set": {"form": {"title": "payouts", "rows": ["unique p-2", "range: 0", "total: off"], "mark": "bad"}},
              "notes": [["top", "540.00 over the ledger", "danger"]]},
             {"say": "Nina stops the file before the bank gets it. The unique check and the reconciliation must each stop it.",
              "mark": ["nina"], "set": {"form": {"title": "payouts", "rows": ["unique p-2", "range: 0", "total: off"], "mark": "bad"}},
              "notes": [["top", "stop the file", "mint"]]},
         ]},
        {"part": 4, "title": "Write the promise down, and stop the line",
         "chips": ["dbt data tests, model contracts", "ODCS 3.2.0, a data contract", "A warning drops data quietly"],
         "show": ["book", "live", "ben", "nina", "form"], "links": {B_N: "hide", C_P: "hide"},
         "set": {"live": {"rows": LIVE}, "form": {"title": "contract", "rows": ["schema", "units", "owner"], "mark": "ok"}},
         "beats": [
             {"say": "The SQL build tool dbt has these checks built in as data tests. They are unique, not null, accepted values and relationships.",
              "voice": "The S Q L build tool D B T has these checks built in as data tests. They are unique, not null, accepted values and relationships.",
              "mark": ["form"]},
             {"say": "A model contract with `enforced: true` fails the build when the columns and types do not match.",
              "voice": "A model contract with enforced true fails the build when the columns and types do not match.",
              "mark": ["form"]},
             {"say": "A data contract writes down what the producer promises: the schema, the units, the allowed values, freshness and an owner.",
              "mark": ["form"], "notes": [["top", "a data contract", "sand"]]},
             {"say": "The Open Data Contract Standard of the Bitol project gives a YAML format for it. It is at version 3.2.0.",
              "voice": "The Open Data Contract Standard of the Bitol project gives a Y A M L format for it. It is at version three point two point zero.",
              "mark": ["form"]},
             {"say": "Run checks where the producer publishes, where the consumer builds views, and before each step that you cannot undo. A check that only warns drops the bad record in silence.",
              "mark": ["nina"], "notes": [["top", "a warning drops data", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "19 tests: 19 fail, then pass", "The totals miss one bug"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.derive.l05.*'",
             "On the test Mac, 19 tests ran and 19 failed.",
             "labs/sim/src/main/kotlin/sfz/derive/l05/Audit.kt",
             "  write recompute and diff",
             "Run AuditTest: its 8 tests pass.",
             "labs/sim/src/main/kotlin/sfz/derive/l05/Merkle.kt",
             "  write buildInternalNodes and compare",
             "The 21-comparison test fails if the walk goes...",
             "labs/sim/src/main/kotlin/sfz/derive/l05/HashChain.kt",
             "  write append and verify",
             "Reference answer: 19 tests pass",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.derive.l05.demo.AuditDemoKt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, 19 tests ran and 19 failed. `Ledger.kt` is given: the log, the live consumer and its faults.",
              "voice": "On the test Mac, nineteen tests ran and nineteen failed. Ledger dot K T is given: the log, the live consumer and its faults.",
              "line": [2]},
             {"say": "In `Audit.kt`, write `recompute` and `diff`, and the eight audit tests pass. In `Merkle.kt`, write the tree and the walk.",
              "voice": "In audit dot K T, write recompute and diff, and the eight audit tests pass. In merkle dot K T, write the tree and the walk.",
              "line": [3, 4, 5, 6, 7]},
             {"say": "The test of 21 comparisons fails if the walk goes below equal nodes. In `HashChain.kt`, write `append` and `verify`.",
              "voice": "The test of twenty-one comparisons fails if the walk goes below equal nodes. In hash chain dot K T, write append and verify.",
              "line": [8, 9, 10]},
             {"say": "With the reference answer, all 19 passed. Then run the audit demo, and find the bug that the totals miss.",
              "voice": "With the reference answer, all nineteen passed. Then run the audit demo, and find the bug that the totals miss.",
              "line": [11, 12, 13]},
         ]},
        {"part": 4, "title": "The next night, the two boards agree",
         "chips": ["Rebuild, compare, stamp, check", "A total each minute, an audit nightly", "A view nobody can rebuild"],
         "show": BASE + ["phone"], "links": {C_P: "hide"},
         "set": dict(GOOD, phone={"state": "ring"}),
         "beats": [
             {"say": "The next night, Nina's board and the board by the till agree on each key. Omar's stamp matches the notebook.",
              "mark": ["live", "fresh"], "move": [[B_L, "msg", 0], [B_N, "msg", 0]],
              "notes": [["top", "both boards agree", "mint"]]},
             {"say": "The payout file waits until each check returns 0 rows.",
              "voice": "The payout file waits until each check returns zero rows.",
              "mark": ["nina"]},
             {"say": "In your code, find each view that you keep from a log or a queue: balances, counters, search indexes, caches.",
              "mark": ["book"], "notes": [["top", "views built from a log?", "sand"]]},
             {"say": "Ask if a job can rebuild it and compare it. If the builder reads the clock or calls a service, put that input into the event.",
              "mark": ["fresh"], "notes": [["top", "can a job rebuild it?", "sand"]]},
             {"say": "Add a total as an alarm each minute, and an audit key by key each night. Check each file before it leaves the company.",
              "mark": ["live"], "notes": [["top", "alarm, audit, file check", "mint"]]},
         ]},
    ],
}

OK_ING = {"evening", "processing", "morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


def checks(story):
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words, code = [], 0, 0
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        if st.get("code") or (st.get("flat") or {}).get("code"):
            code += 1
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t + bt["say"]):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words, code


if __name__ == "__main__":
    bad, words, code = checks(STORY)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{ID}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {code} with code, {words} spoken words, "
          f"about {words / 150:.1f} min")
