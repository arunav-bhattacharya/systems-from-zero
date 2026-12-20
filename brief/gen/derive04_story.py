#!/usr/bin/env python3
"""The story video of derive-04, "Constraints without coordination: timeliness and integrity": writes
content/story/derive-04.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/derive04_stage.py):
the same cloakroom with the coat rail, the same people and the same objects, and it plays alone.

The plan:
- The place: launch day of your wallet app. Each user picks a handle, such as @ana, and friends send money to the handle. A coat rail stands in the middle, with a notebook on each hook (a partition of the log) and one clerk for each hook (a processor); the handles sheet (the table handles) stands at the back.
- The people: Mia (user u-17, wallet w-03) and Leo (user u-43, wallet w-12). A colleague without a name tries the fixes that fail.
- The stake: Mia and Leo both get @ana, and no session reports an error, so a friend's money goes to a handle with two owners. Later the money count of the wallets grows from 400,000 cents to 1,045,600, and nobody notices.
- Steps 1 to 3 (part 1): two sign-ups each find @ana free; a sequence diagram of SELECT, SELECT, INSERT, INSERT on PostgreSQL 18.7 (no row, so no lock); the unique index inside one database, then 64 app servers with no database in the middle give 31 handles a second owner; one decider for each handle, one claim at a time; regions alone cannot.
- Steps 4 to 7 (part 2): one notebook and one clerk is correct and slow (ClaimProcessor.decide, p99 5,785 steps); the hash of the handle picks the hook (floorMod, ana 96,724, hook 0; p99 2,274 with 8 and 1,955 with 16); keyed by user ID, two clerks say yes (1,137 granted, 937 extra); the request ID gives one answer, also after a crash.
- Steps 8 to 11 (part 3): Mia sends 8.00 from w-03 (hook 1) to w-12 (hook 3) with no coordinator (Online Event Processing, May 2019); a sequence diagram of Requested, the debit, Credit, Accepted, the crash and the dropped copy; WalletProcessor.handle and the four rules; 1,000 transfers, 22 crashes, 854 credits for 764 accepted, 400,000 cents at the end.
- Steps 12 to 14 (part 4): Leo looks early and the 8.00 is in neither wallet (timeliness heals); two separate writes with balance += delta end at 1,045,600 (29, 279, 183; 905,600 with no fault); 847,400 with no ID check and 400,000 with it; integrity never heals, and eventually consistent is a promise about timeliness only.
- Steps 15 to 17 (part 5): the airline sells more seats and says sorry (a compensating action, Helland and Campbell 2009, 15%); the merge test of Bailis and colleagues 2014 (invariant confluence, Table 2); 12.7 million New-Order a second on 200 servers, and uniqueness in app code lets 70 duplicates in, a unique index none.
- Step 18: how to do it (the lab tests and the transfers demo). Step 19: the return.
- The first fix that fails: a log with a notebook on each hook, but the colleague picks the hook by user ID, so two clerks each say yes. For money, the first fix is two separate writes with balance += delta.
- The turn: the handle picks the hook, so one clerk reads both claims in order and Leo hears no. Money moves as one logged request with a request ID; clerk 3 drops a replayed credit by that ID.
- The real thing: the psql race and the unique index error, ClaimProcessor.decide, partitionFor, throughLog, WalletProcessor.handle, the output of ClaimsDemo and TransfersDemo, Table 2 of the paper, in code panels and two sequence diagrams.
- The cost or the limit: one clerk for one handle is a queue, and each claim waits for its answer; regions that accept writes alone cannot keep a value unique; the money is in neither wallet for some steps; rules that a merge can break still need one decider.
- The return: the next launch day, @ana has one owner and the money count is 400,000 cents. In your code, look for a SELECT followed by an INSERT, a uniqueness check in app code, and the value that picks each partition.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from derive04_stage import STAGE, M_R, L_R, M_S, L_S   # noqa: E402
from flat import seq                                    # noqa: E402

ID = "derive-04"
LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / f"content/lessons/{ID}.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "").replace("`", "")


# ---- the rows of the demo output, cut down to the width of a panel (each number is read from the expect text)
ROW = re.compile(r"^(\S.*?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+(\d+)$")
CLAIMS = {m.group(1): m.groups()[1:] for m in (ROW.match(l.strip()) for l in _try(1).splitlines()) if m}


def p99_rows():
    out = [f"{'design':<20}{'granted':>8}{'p99 wait':>10}"]
    for n in (1, 2, 4, 8, 16):
        name = f"log keyed by handle, {n} partition{'s' if n > 1 else ''}"
        g, _, _, p99 = CLAIMS[name]
        out.append(f"{name.replace('log keyed by ', ''):<20}{g:>8}{p99:>10}")
    return out


def key_rows():
    out = [f"{'design':<30}{'granted':>7}{'extra':>7}"]
    for name in ("check-then-insert, 64 servers", "log keyed by handle, 8 partitions", "log keyed by userId, 8 partitions"):
        g, d, _, _ = CLAIMS[name]
        out.append(f"{name.replace('log keyed', 'keyed'):<30}{g:>7}{d:>7}")
    return out


def table2_rows():
    """The table of rules of part 5, read from the Markdown table of the lesson body."""
    body = LESSON["sections"][4]["body"]
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in body.splitlines() if l.strip().startswith("|")]
    rows = [r for r in rows if not set(r[0]) <= set("-: ")]
    return [f"{a:<48}{b:>10}" for a, b in rows]


P99, KEYS, TABLE2 = p99_rows(), key_rows(), table2_rows()

SRC = {
    "claims": (LAB / "solution/kotlin/sfz/derive/l04/Claims.kt").read_text(),
    "transfers": (LAB / "solution/kotlin/sfz/derive/l04/Transfers.kt").read_text(),
    "box1": _try(0), "box2": _try(1), "box3": _try(2),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "note": (ROOT / f"brief/retrofit/{ID}.md").read_text().replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + "\n".join(
        (sec.get("try", {}).get("code") or {}).get("run", "") for sec in LESSON["sections"]),
    "rows": "\n".join(P99 + KEYS + TABLE2),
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


ALL = ["rail", "mia", "leo"]
NOSHEET = {M_S: "hide", L_S: "hide"}
NORAIL = {M_R: "hide", L_R: "hide"}
THINGS = dict(STAGE["things"])
# the video frame keeps its bottom 118 px for the captions, so the front place of the stage ([7, -7]) moves to the
# right of the rail, under Leo
FRONT = [9, 9]
THINGS["cam"] = dict(THINGS["cam"], at=FRONT)
THINGS["card"] = dict(THINGS["card"], at=FRONT)
THINGS["plane"] = {"kind": "Plane", "at": [12, 10], "phone": [8, -8], "name": "Airline"}

SEQ_RACE = seq(["Mia's server", "PostgreSQL", "Leo's server"], [
    {"from": "Mia's server", "to": "PostgreSQL", "label": "SELECT ana"},
    {"from": "PostgreSQL", "to": "Mia's server", "label": "0 rows", "kind": "reply"},
    {"from": "Leo's server", "to": "PostgreSQL", "label": "SELECT ana"},
    {"from": "PostgreSQL", "to": "Leo's server", "label": "0 rows", "kind": "reply"},
    {"from": "Mia's server", "to": "PostgreSQL", "label": "INSERT ana, u-17"},
    {"from": "Leo's server", "to": "PostgreSQL", "label": "INSERT ana, u-43"},
    {"from": "PostgreSQL", "to": "PostgreSQL", "label": "2 rows, no error"},
], label="Two servers each find no row for ana, and each inserts one")

SEQ_MONEY = seq(["Clerk 1", "Clerk 3", "Mia's phone"], [
    {"from": "Mia's phone", "to": "Clerk 1", "label": "Requested(t-9, 800)"},
    {"from": "Clerk 1", "to": "Clerk 1", "label": "w-03: -800"},
    {"from": "Clerk 1", "to": "Clerk 3", "label": "Credit(t-9, w-12, 800)", "kind": "async"},
    {"from": "Clerk 1", "to": "Mia's phone", "label": "Accepted", "kind": "reply"},
    {"from": "Clerk 3", "to": "Clerk 3", "label": "w-12: +800"},
    {"from": "Clerk 1", "to": "Clerk 1", "label": "crash: back to checkpoint"},
    {"from": "Clerk 1", "to": "Clerk 3", "label": "Credit(t-9) again", "kind": "async"},
    {"from": "Clerk 3", "to": "Clerk 3", "label": "t-9 known: drop"},
], label="One logged request: the debit, the credit, a crash and the dropped copy")

STORY = {
    "slug": ID, "lesson": ID, "section": 0,
    "title": "One clerk for each handle, and one logged request for each transfer",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"], "alt": STAGE["alt"], "legend": STAGE["legend"], "view": STAGE["view"],
    "slots": STAGE["slots"], "things": THINGS, "links": STAGE["links"],
    "steps": [
        # ================= part 1: two claims for @ana need one decider
        {"part": 0, "title": "Two sign-ups each find @ana free",
         "chips": ["`SELECT`, then `INSERT`", "Each `SELECT` finds 0 rows", "Two owners, and no error"],
         "show": ["mia", "leo", "sheet"], "links": NORAIL,
         "set": {"sheet": {"lines": ["line", "line", "free"]}},
         "beats": [
             {"say": "It is launch day of your wallet app. Each user picks a handle, and friends send money to that handle.",
              "mark": ["sheet"], "notes": [["top", "launch day: pick a handle", "plain"]]},
             {"say": "Mia and Leo ask for the handle `@ana` at the same moment.",
              "voice": "Mia and Leo ask for the handle ana at the same moment.",
              "mark": ["mia", "leo"], "notes": [["top", "u-17 and u-43 want @ana", "sand"]]},
             {"say": "Each sign-up reads the handles sheet first. The line for `ana` is empty, so each one writes.",
              "voice": "Each sign-up reads the handles sheet first. The line for ana is empty, so each one writes.",
              "mark": ["sheet"],
              "move": [[M_S, "back", 0, "back"], [L_S, "back", 200, "back"], [M_S, "write", 1500], [L_S, "write", 1700]]},
             {"say": "Now the sheet holds two lines for `ana`. No session reports an error.",
              "voice": "Now the sheet holds two lines for ana. No session reports an error.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", ["clash", True], ["clash", True]]}},
              "notes": [["top", "two owners, no error", "danger"]]},
             {"say": "Then a friend sends money to `@ana`. Which of the two gets it?",
              "voice": "Then a friend sends money to ana. Which of the two gets it?",
              "mark": ["mia", "leo"], "set": {"sheet": {"lines": ["line", "line", "clash", "clash"]}}},
         ]},
        {"part": 0, "title": "No row exists, so nothing waits",
         "chips": ["Read committed, PostgreSQL 18.7", "Two `SELECT`s before two `INSERT`s", "Tests of one sign-up pass"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "In the code, the sheet is the table `handles`. The sign-up code runs `SELECT` for the handle, and gets 0 rows.",
              "voice": "In the code, the sheet is the handles table. The sign-up code runs a select for the handle, and gets zero rows.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Leo's server runs the same `SELECT` before Mia's server writes. It also gets 0 rows.",
              "voice": "Leo's server runs the same select before Mia's server writes. It also gets zero rows.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then each server runs `INSERT`, and each insert works. A test with one sign-up at a time never sees this.",
              "voice": "Then each server runs an insert, and each insert works. A test with one sign-up at a time never sees this.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The box ran it in two psql sessions on PostgreSQL 18.7, at read committed. The table then held two rows for `ana`.",
              "voice": "The box ran it in two P S Q L sessions on Postgres eighteen point seven, at read committed. The table then held two rows for ana.",
              "n": 7, "hi": ["m6"]},
             {"say": "A writer waits for a lock on a row that exists. Here no row existed, so nothing was locked.",
              "n": 7, "hi": ["m4", "m5"]},
         ]},
        {"part": 0, "title": "A unique index decides inside one database",
         "chips": ["`CREATE UNIQUE INDEX`", "64 servers: 31 handles, two owners", "Regions alone cannot decide"],
         "show": ["mia", "leo", "sheet"], "links": NORAIL,
         "set": {"sheet": {"lines": ["line", "line", "new"]}},
         "code": {"title": "two psql sessions", "lines": cut("box1",
             "-- the fix: one decider inside the database",
             "CREATE UNIQUE INDEX handles_name",
             "  ON handles (name);",
             "-- terminal 2: this INSERT waits",
             "INSERT INTO handles VALUES ('ana', 'u-43');",
             "ERROR:  duplicate key value violates...",
             "DETAIL:  Key (name)=(ana) already exists.")},
         "beats": [
             {"say": "Inside one database, the fix is a unique index. Now the table itself decides.",
              "mark": ["sheet"], "line": [0, 1, 2], "set": {"sheet": {"lines": ["line", "line", "new"], "stamp": True}},
              "notes": [["top", "a unique index decides", "mint"]]},
             {"say": "The second insert waits for the first session. When the first one commits, the second fails with a duplicate key error.",
              "mark": ["sheet"], "line": [3, 4, 5, 6], "move": [[M_S, "write", 0], [L_S, "write", 300], [L_S, "back", 1500, "back"]]},
             {"say": "But your system keeps logs and copies on many machines, with no single database in the middle.",
              "mark": ["mia", "leo"], "notes": [["top", "no database in the middle", "plain"]]},
             {"say": "The lab gives the same race to 64 app servers: 2,000 claims for 200 handles. 31 handles got a second owner.",
              "voice": "The lab gives the same race to sixty-four app servers: two thousand claims for two hundred handles. Thirty-one handles got a second owner.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "clash", "clash", "line", "clash", "clash"], "stamp": False}},
              "notes": [["top", "31 handles, two owners", "danger"]]},
             {"say": "So each handle needs one decider, and it answers one claim, then the next. Two regions that each accept writes alone each say yes.",
              "mark": ["mia", "leo"], "notes": [["top", "one decider each", "mint"]]},
         ]},
        # ================= part 2: split the log by the handle
        {"part": 1, "title": "One notebook and one clerk: correct, and slow",
         "chips": ["`ClaimProcessor.decide`", "First claim wins, the rest hear no", "p99 wait: 5,785 steps"],
         "show": ALL, "links": NOSHEET, "set": {"rail": {"hooks": 1, "lines": 2}},
         "code": {"title": "Claims.kt", "lines": cut("claims",
             "fun decide(claim: Claim): Decision {",
             "  val holder = owner[claim.username]",
             "  val decision = if (holder == null...",
             "    owner[claim.username] = claim.userId",
             "    Granted(claim.requestId...",
             "  } else {",
             "    Rejected(claim.requestId...",
             "  }")},
         "beats": [
             {"say": "So you hang one notebook on the coat rail, with one clerk. Each claim goes into the notebook, one line under the other.",
              "mark": ["rail"], "move": [[M_R, "req", 0], [L_R, "req", 300]],
              "notes": [["top", "one notebook, one clerk", "sand"]]},
             {"say": "In the code, the notebook is a log, and the clerk is a processor. A processor reads its log in order, one claim at a time.",
              "mark": ["rail"], "line": [0], "notes": [["top", "a clerk: a processor", "sand"]]},
             {"say": "Its table of taken handles comes only from the claims that it read.",
              "mark": ["rail"], "line": [1]},
             {"say": "The first claim for `@ana` gets the handle. Each later claim hears no, with the name of the holder.",
              "voice": "The first claim for ana gets the handle. Each later claim hears no, with the name of the holder.",
              "mark": ["mia", "leo"], "line": [2, 3, 4, 5, 6],
              "move": [[M_R, "back", 0, "back"], [L_R, "back", 400, "back"]]},
             {"say": "In the lab, 64 clients sent 2,000 claims through one log. The p99 wait was 5,785 scheduler steps.",
              "voice": "In the lab, sixty-four clients sent two thousand claims through one log. The P ninety-nine wait was five thousand seven hundred eighty-five steps.",
              "mark": ["rail"], "notes": [["top", "p99 wait: 5,785 steps", "danger"]]},
         ]},
        {"part": 1, "title": "The handle picks the hook, so queues stay short",
         "chips": ["`floorMod(hashCode, partitions)`", "`ana` hashes to hook 0", "200 owners for 200 names"],
         "show": ALL + ["card"], "links": NOSHEET,
         "set": {"rail": {"hooks": 4, "lines": 1}, "card": {"title": "p99 wait", "rows": []}},
         "code": {"title": "Claims.kt and ClaimsDemo output", "lines": cut("claims rows",
             "fun partitionFor(key: String,...",
             "  Math.floorMod(key.hashCode(), partitions)",
             *P99)},
         "beats": [
             {"say": "One clerk is too slow. So you hang a notebook on each of 4 hooks, with one clerk for each.",
              "voice": "One clerk is too slow. So you hang a notebook on each of four hooks, with one clerk for each.",
              "mark": ["rail"], "notes": [["top", "a hook: a partition", "sand"]]},
             {"say": "In the code, a hook is a partition. A hash of the handle picks the partition.",
              "mark": ["rail"], "line": [0, 1]},
             {"say": "The hash of `ana` is 96,724. With 4 partitions, `ana` goes to partition 0, so both claims meet one clerk.",
              "voice": "The hash of ana is ninety-six thousand seven hundred twenty-four. With four partitions, ana goes to partition zero, so both claims meet one clerk.",
              "mark": ["rail"], "line": [1], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1]}},
              "move": [[M_R, "req", 0], [L_R, "req", 300]], "notes": [["top", "ana: hook 0", "plain"]]},
             {"say": "Claims for other handles go to other hooks, so they do not wait. Make a guess: what do more hooks do to the wait?",
              "mark": ["rail"], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 2, 2, 2]}}},
             {"say": "With 1 partition, the p99 wait was 5,785 steps. With 16, it was 1,955, and no handle got two owners.",
              "voice": "With one partition, the P ninety-nine wait was five thousand seven hundred eighty-five steps. With sixteen, it was one thousand nine hundred fifty-five, and no handle got two owners.",
              "mark": ["card"], "line": [2, 3, 7], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 2, 2, 2]},
                                                           "card": {"title": "p99 wait", "rows": ["1: 5,785", "8: 2,274", "16: 1,955"]}},
              "notes": [["top", "200 owners for 200", "mint"]]},
         ]},
        {"part": 1, "title": "Key by user ID, and two clerks say yes",
         "chips": ["The partition key is the rule", "1,137 granted: 937 extra owners", "No component reports an error"],
         "callout": ["insight", "Rule", "Let the value that the rule is about pick the hook."],
         "show": ALL + ["card"], "links": NOSHEET,
         "set": {"rail": {"hooks": 4, "lines": 1}, "card": {"title": "granted", "rows": []}},
         "code": {"title": "Claims.kt and ClaimsDemo", "lines": cut("claims box2 rows",
             "keyOf: (Claim) -> String = Claim::username,",
             "logs[partitionFor(keyOf(claim), partitions)]",
             "...keyOf = Claim::userId))",
             *KEYS)},
         "beats": [
             {"say": "A colleague picks the hook by user ID, for an even load. The claims of Mia and Leo land on hooks 2 and 3.",
              "voice": "A colleague picks the hook by user I D, for an even load. The claims of Mia and Leo land on hooks two and three.",
              "mark": ["rail"], "line": [1, 2], "set": {"rail": {"hooks": 4, "pick": [2, 3], "lines": [1, 1, 2, 2]}},
              "move": [[M_R, "req", 0], [L_R, "req", 200]]},
             {"say": "Each clerk has a table of its own, and each one says yes. Mia and Leo both get `@ana`.",
              "voice": "Each clerk has a table of its own, and each one says yes. Mia and Leo both get ana.",
              "mark": ["rail"], "set": {"rail": {"hooks": 4, "pick": [2, 3], "bad": [2, 3], "lines": [1, 1, 2, 2]}},
              "move": [[M_R, "back", 0, "back"], [L_R, "back", 200, "back"]], "notes": [["top", "two clerks say yes", "danger"]]},
             {"say": "Keyed by user ID, the log granted 1,137 handles for 200 names. That is 937 extra owners.",
              "voice": "Keyed by user I D, the log granted one thousand one hundred thirty-seven handles for two hundred names. That is nine hundred thirty-seven extra owners.",
              "mark": ["card"], "line": [6], "set": {"rail": {"hooks": 4, "pick": [2, 3], "bad": [2, 3], "lines": [1, 1, 2, 2]},
                                                     "card": {"title": "granted", "rows": ["check 231", "user 1,137", "handle 200"], "mark": "bad"}}},
             {"say": "Check-then-insert gave 31 extra owners, so this fix is worse. No component reported an error.",
              "voice": "Check-then-insert gave thirty-one extra owners, so this fix is worse. No component reported an error.",
              "mark": ["card"], "line": [4], "notes": [["top", "937 extra, no error", "danger"]]},
             {"say": "The partition key is the value that picks the partition. Here the key must be the value of the rule: the handle.",
              "mark": ["rail"], "line": [0, 5], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1]}},
              "notes": [["top", "key by the handle", "mint"]]},
         ]},
        {"part": 1, "title": "One request ID, one answer, also after a crash",
         "chips": ["One request ID for each tap", "A repeat gets the first answer", "A new clerk replays from 0"],
         "show": ALL, "links": NOSHEET, "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1]}},
         "code": {"title": "Claims.kt", "lines": cut("claims",
             "val decided = HashMap<String, Decision>()",
             "fun decide(claim: Claim): Decision {",
             "decided[claim.requestId]?.let { return it }",
             "  val holder = owner[claim.username]",
             "  ...",
             "  decided[claim.requestId] = decision",
             "  return decision",
             "}")},
         "beats": [
             {"say": "Each claim carries a request ID, one for each tap. Mia's phone waits for the answer with its own ID.",
              "voice": "Each claim carries a request I D, one for each tap. Mia's phone waits for the answer with its own I D.",
              "mark": ["mia"], "move": [[M_R, "req", 0], [M_R, "back", 1200, "back"]]},
             {"say": "A claim that arrives two times gets the same answer two times. The clerk stores each answer before it replies.",
              "mark": ["rail"], "line": [0, 2, 5, 6], "notes": [["top", "same ID, same answer", "mint"]]},
             {"say": "A clerk who faints still has her paper. A processor loses its memory, so a new one reads its partition again from offset 0.",
              "voice": "A clerk who faints still has her paper. A processor loses its memory, so a new one reads its partition again from offset zero.",
              "mark": ["rail"], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1], "off": [0]}},
              "notes": [["top", "replay from offset 0", "plain"]]},
             {"say": "It reads the same claims in the same order, so it makes the same decisions. Mia keeps `@ana`.",
              "voice": "It reads the same claims in the same order, so it makes the same decisions. Mia keeps ana.",
              "mark": ["rail"], "line": [1, 3], "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1]}}},
             {"say": "The lab tests check each of these facts. Can clerks move money in the same way?",
              "mark": ["leo"]},
         ]},
        # ================= part 3: move money with one logged request
        {"part": 2, "title": "Mia sends Leo 8.00 across two hooks",
         "chips": ["Wallets split over 4 partitions", "`w-03` on hook 1, `w-12` on hook 3", "A dead coordinator locks both"],
         "show": ALL, "links": NOSHEET, "set": {"rail": {"hooks": 4, "lines": 1}},
         "code": {"title": "Transfers.kt", "lines": cut("transfers",
             "data class Transfer(val requestId: String,",
             "  val from: String, val to: String,",
             "  val amount: Long)",
             "data class Requested(val transfer: Transfer)",
             "data class Credit(override val requestId...",
             "fun wallet(i: Int) = \"w-%02d\".format(i)")},
         "beats": [
             {"say": "The next day, Mia sends 8.00 from her wallet `w-03` to Leo's wallet `w-12`. Amounts are in cents, so the request is 800.",
              "voice": "The next day, Mia sends eight from her wallet, W zero three, to Leo's wallet, W twelve. Amounts are in cents, so the request is eight hundred.",
              "mark": ["mia"], "line": [0, 1, 2], "notes": [["top", "800 cents: w-03 to w-12", "plain"]]},
             {"say": "`w-03` is on hook 1, and `w-12` is on hook 3. Only the clerk of a hook changes its wallets.",
              "voice": "W zero three is on hook one, and W twelve is on hook three. Only the clerk of a hook changes its wallets.",
              "mark": ["rail"], "line": [5], "set": {"rail": {"hooks": 4, "pick": [1, 3], "lines": 1}}},
             {"say": "Two-phase commit moves such money with a coordinator. A dead coordinator leaves both sides locked.",
              "mark": ["rail"], "set": {"rail": {"hooks": 4, "pick": [1, 3], "lines": 1}},
              "notes": [["top", "a coordinator can die", "danger"]]},
             {"say": "Kleppmann, Beresford and Svingen describe a design with no coordinator, Online Event Processing, from May 2019. It uses two messages.",
              "voice": "Kleppmann, Beresford and Svingen describe a design with no coordinator, online event processing, from May twenty nineteen. It uses two messages.",
              "mark": ["rail"], "line": [3, 4], "set": {"rail": {"hooks": 4, "pick": [1, 3], "lines": 1}},
              "notes": [["top", "no coordinator", "mint"]]},
         ]},
        {"part": 2, "title": "One append, one debit, one credit, one drop",
         "chips": ["`Requested`, then `Credit`", "The same request ID travels", "A replay sends the credit again"],
         "flat": {"svg": SEQ_MONEY},
         "beats": [
             {"say": "Mia's phone makes the request ID `t-9`. It appends `Requested` for 800 cents to notebook 1.",
              "voice": "Mia's phone makes the request I D, T nine. It appends a requested message for eight hundred cents to notebook one.",
              "n": 1, "hi": ["m0"]},
             {"say": "That one append happens fully or not at all. Clerk 1 reads it, and `w-03` holds enough, so she takes out 800.",
              "voice": "That one append happens fully or not at all. Clerk one reads it, and W zero three holds enough, so she takes out eight hundred.",
              "n": 2, "hi": ["m1"]},
             {"say": "She appends `Credit(t-9)` to notebook 3, and answers Accepted. With too little money, she answers Declined.",
              "voice": "She appends a credit for T nine to notebook three, and answers accepted. With too little money, she answers declined.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Clerk 3 reads the credit and adds 800 to `w-12`. Then clerk 1 crashes, and she restarts from her checkpoint.",
              "voice": "Clerk three reads the credit and adds eight hundred to W twelve. Then clerk one crashes, and she restarts from her checkpoint.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "She reads the same request with the same balances, and sends the same credit again. Clerk 3 knows `t-9`, and drops the copy.",
              "voice": "She reads the same request with the same balances, and sends the same credit again. Clerk three knows T nine, and drops the copy.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 2, "title": "Four rules make the replay safe",
         "chips": ["`WalletProcessor.handle`", "A checkpoint: balances and place", "A clock or a random number breaks it"],
         "show": ALL + ["cam"], "links": NOSHEET, "set": {"rail": {"hooks": 4, "pick": [1, 3], "lines": [1, 2, 1, 2]}},
         "code": {"title": "Transfers.kt", "lines": cut("transfers",
             "is Requested -> {",
             "outcomes[msg.requestId]?.let { reply(it)...",
             "  if (balance >= t.amount) {",
             "    balances[t.from] = balance - t.amount",
             "  send(Credit(t.requestId, t.to, t.amount))",
             "is Credit -> {",
             "  if (!creditsApplied.add(msg.requestId))...",
             "  balances[msg.wallet] = balances...")},
         "beats": [
             {"say": "A checkpoint is a saved copy of the balances of a clerk and of her place in the notebook. In the code, she is a `WalletProcessor`.",
              "voice": "A checkpoint is a saved copy of the balances of a clerk and of her place in the notebook. In the code, she is a wallet processor.",
              "mark": ["cam"], "set": {"cam": {"flash": True}}, "notes": [["top", "a checkpoint: a saved copy", "sand"]]},
             {"say": "For a request, she looks for a known answer first. Then she takes out the money and sends a credit with the same ID.",
              "voice": "For a request, she looks for a known answer first. Then she takes out the money and sends a credit with the same I D.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 4]},
             {"say": "For a credit, the set of applied IDs returns false for a repeat. So the copy changes nothing.",
              "voice": "For a credit, the set of applied I Ds returns false for a repeat. So the copy changes nothing.",
              "mark": ["rail"], "line": [5, 6, 7], "notes": [["top", "a repeat: no change", "mint"]]},
             {"say": "Four things make the design safe. Each hook keeps its lines in order, and each line arrives at least one time.",
              "mark": ["rail"], "notes": [["top", "in order, at least once", "plain"]]},
             {"say": "A clerk decides only from what she read, never from a clock or a random number. And one request ID goes from the phone to the last write.",
              "voice": "A clerk decides only from what she read, never from a clock or a random number. And one request I D goes from the phone to the last write.",
              "mark": ["rail"], "notes": [["top", "one ID, end to end", "mint"]]},
         ]},
        {"part": 2, "title": "1,000 transfers, 22 crashes, and the money adds up",
         "chips": ["Crashes and client retries", "854 credits for 764 transfers", "90 copies, each one dropped"],
         "show": ALL + ["card"], "links": NOSHEET,
         "set": {"rail": {"hooks": 4, "lines": [2, 2, 2, 2]}, "card": {"title": "cents", "rows": ["start", "400,000"]}},
         "code": {"title": "Transfers.kt and TransfersDemo output", "lines": cut("transfers box3",
             "val transfers: Int = 1_000,",
             "val initialBalance: Long = 10_000,",
             "val crashChance: Double = 0.01,",
             "val clientRetryChance: Double = 0.05,",
             "...request ids checked",
             "crashes 22, credits sent 854...",
             "  ...for 764 accepted transfers",
             "money in the system: 400000...")},
         "beats": [
             {"say": "The lab sends 1,000 transfers through this design. Clerks crash about once in 100 messages, and 5% of phones send two times.",
              "voice": "The lab sends one thousand transfers through this design. Clerks crash about once in one hundred messages, and five percent of phones send two times.",
              "mark": ["rail"], "line": [0, 2, 3]},
             {"say": "Make a guess: how much money is in the system at the end? It started with 400,000 cents.",
              "voice": "Make a guess: how much money is in the system at the end? It started with four hundred thousand cents.",
              "mark": ["card"], "line": [1]},
             {"say": "On the test Mac, the clerks crashed 22 times. They sent 854 credits for 764 accepted transfers.",
              "voice": "On the test Mac, the clerks crashed twenty-two times. They sent eight hundred fifty-four credits for seven hundred sixty-four accepted transfers.",
              "mark": ["rail"], "line": [4, 5, 6], "notes": [["top", "854 credits, 764 transfers", "plain"]]},
             {"say": "The money at the end was 400,000 cents, the same as at the start.",
              "voice": "The money at the end was four hundred thousand cents, the same as at the start.",
              "mark": ["card"], "line": [7], "set": {"card": {"title": "cents", "rows": ["start", "400,000", "end 400,000"], "mark": "ok"}},
              "notes": [["top", "400,000 at the end", "mint"]]},
             {"say": "The extra 90 credits were copies from replays, and clerk 3 dropped each one by its request ID. But what does Leo see in between?",
              "voice": "The extra ninety credits were copies from replays, and clerk three dropped each one by its request I D. But what does Leo see in between?",
              "mark": ["leo"], "set": {"card": {"title": "cents", "rows": ["start", "400,000", "end 400,000"], "mark": "ok"}}},
         ]},
        # ================= part 4: timeliness and integrity
        {"part": 3, "title": "Leo looks early, and the 8.00 is nowhere",
         "chips": ["Timeliness and integrity", "A stale read of `w-12`", "Consistency joins two promises"],
         "show": ALL, "links": NOSHEET, "set": {"rail": {"hooks": 4, "pick": [1, 3], "lines": [1, 2, 1, 2]}},
         "beats": [
             {"say": "Leo looks at his wallet right after Mia sends. The 8.00 left `w-03`, and it is not yet in `w-12`.",
              "voice": "Leo looks at his wallet right after Mia sends. The eight left her wallet, and it is not yet in his.",
              "mark": ["leo"], "move": [[L_R, "back", 0, "back"]], "notes": [["top", "in neither wallet", "plain"]]},
             {"say": "Some steps later, the credit arrives, and Leo sees the 8.00.",
              "voice": "Some steps later, the credit arrives, and Leo sees the eight.",
              "mark": ["leo"], "move": [[L_R, "back", 0, "back"]]},
             {"say": "The word consistency often joins two different promises. The first is timeliness: a reader sees data that is up to date.",
              "mark": ["leo"], "notes": [["top", "timeliness: up to date", "sand"]]},
             {"say": "A break of timeliness is a stale read. Wait, and it goes away.",
              "mark": ["leo"], "notes": [["top", "a stale read heals", "mint"]]},
             {"say": "The second promise is integrity: nothing is lost, nothing is made up, and each view agrees with the log.",
              "mark": ["rail"], "notes": [["top", "integrity: none lost, none extra", "sand"]]},
         ]},
        {"part": 3, "title": "Two separate writes make up money",
         "chips": ["`balance += delta`, no request ID", "29 half-written, 279 applied twice", "905,600 even with no fault"],
         "show": ALL + ["card"], "links": NOSHEET,
         "set": {"rail": {"hooks": 4, "lines": [2, 2, 2, 2]}, "card": {"title": "cents", "rows": ["start", "400,000"]}},
         "code": {"title": "Transfers.kt and TransfersDemo output", "lines": cut("transfers box3",
             "...Step(t.requestId, t.from, -t.amount)",
             "...Step(t.requestId, t.to, t.amount)",
             "balances[step.wallet] = balance + step.delta",
             "half-written transfers 29, debits refused...",
             "...on their own 183, steps applied twice 279",
             "money in the system: 1045600...",
             "-- the same two writes with no faults at all",
             "money in the system: 905600...")},
         "beats": [
             {"say": "A colleague tries a design with no logged request. The debit and the credit are two separate writes, and each clerk runs `balance += delta`.",
              "voice": "A colleague tries a design with no logged request. The debit and the credit are two separate writes, and each clerk runs balance plus equals delta.",
              "mark": ["rail"], "line": [0, 1, 2]},
             {"say": "The 40 wallets start with 10,000 cents each, so 400,000 in all. Make a guess: where does this design end?",
              "voice": "The forty wallets start with ten thousand cents each, so four hundred thousand in all. Make a guess: where does this design end?",
              "mark": ["card"]},
             {"say": "With crashes and retries, it ended with 1,045,600 cents.",
              "voice": "With crashes and retries, it ended with one million forty-five thousand six hundred cents.",
              "mark": ["card"], "line": [5], "set": {"card": {"title": "cents", "rows": ["start", "400,000", "1,045,600"], "mark": "bad"}},
              "notes": [["top", "1,045,600 at the end", "danger"]]},
             {"say": "It left 29 debits with no credit, and applied 279 changes two times. It refused 183 debits whose credits still went in.",
              "voice": "It left twenty-nine debits with no credit, and applied two hundred seventy-nine changes two times. It refused one hundred eighty-three debits whose credits still went in.",
              "mark": ["rail"], "line": [3, 4]},
             {"say": "With no fault at all, it still ended with 905,600 cents. The credit of a refused debit does not hear about the refusal.",
              "voice": "With no fault at all, it still ended with nine hundred five thousand six hundred cents. The credit of a refused debit does not hear about the refusal.",
              "mark": ["card"], "line": [6, 7], "set": {"card": {"title": "cents", "rows": ["start", "400,000", "1,045,600"], "mark": "bad"}},
              "notes": [["top", "no fault: 905,600", "danger"]]},
         ]},
        {"part": 3, "title": "A late answer heals; extra money never does",
         "chips": ["847,400 with no ID check", "400,000 with the checks", "Eventually consistent hides a bug"],
         "callout": ["insight", "Rule", "Keep integrity everywhere. Pay for timeliness where a person waits."],
         "show": ALL + ["card"], "links": NOSHEET,
         "set": {"rail": {"hooks": 4, "lines": [2, 2, 2, 2]}, "card": {"title": "cents", "rows": ["1,045,600", "847,400", "400,000"]}},
         "code": {"title": "Output of TransfersDemo", "lines": cut("box3",
             "-- debit and credit as two separate writes",
             "money in the system: 1045600...",
             "-- the same two writes with no faults at all",
             "money in the system: 905600...",
             "...request ids not checked",
             "money in the system: 847400...",
             "...request ids checked",
             "money in the system: 400000...")},
         "beats": [
             {"say": "The logged request with no check of request IDs ended with 847,400 cents. With the checks, it ended with 400,000.",
              "voice": "The logged request with no check of request I Ds ended with eight hundred forty-seven thousand four hundred cents. With the checks, it ended with four hundred thousand.",
              "mark": ["card"], "line": [4, 5, 6, 7], "set": {"card": {"title": "cents", "rows": ["1,045,600", "847,400", "400,000"], "mark": "ok"}}},
             {"say": "In each design, the 8.00 was in neither wallet for some steps. That is a timeliness cost, and it heals.",
              "voice": "In each design, the eight was in neither wallet for some steps. That is a timeliness cost, and it heals.",
              "mark": ["leo"], "notes": [["top", "late: it heals", "mint"]]},
             {"say": "The extra 645,600 cents of the first design never heal. That integrity break stays until somebody finds it and writes a correction.",
              "voice": "The extra six hundred forty-five thousand six hundred cents of the first design never heal. That integrity break stays until somebody finds it and writes a correction.",
              "mark": ["card"], "line": [0, 1], "notes": [["top", "wrong: it stays", "danger"]]},
             {"say": "Eventually consistent is a promise about timeliness: the copies agree when the writes stop. It is never a reason to accept an integrity bug.",
              "mark": ["rail"]},
             {"say": "A database transaction gives the two promises together. The log design gets integrity from one append, the request ID and decisions that come only from the log.",
              "voice": "A database transaction gives the two promises together. The log design gets integrity from one append, the request I D and decisions that come only from the log.",
              "mark": ["rail"], "notes": [["top", "append, ID, log only", "mint"]]},
         ]},
        # ================= part 5: check late, and say sorry
        {"part": 4, "title": "An airline sells extra seats, then says sorry",
         "chips": ["A compensating action", "Overbook by no more than 15%", "A known state with a process"],
         "show": ALL + ["plane", "sheet"], "links": {M_R: "hide", L_R: "hide", M_S: "hide", L_S: "hide"},
         "set": {"rail": {"hooks": 4, "lines": 1}, "sheet": {"lines": ["line", "line", "new"]}},
         "beats": [
             {"say": "Businesses broke rules long before computers. An airline sells more seats than the plane has.",
              "mark": ["plane"], "notes": [["top", "more seats than the plane", "plain"]]},
             {"say": "When the passengers come, it pays some of them to take a later flight. That later step is a compensating action.",
              "mark": ["plane"], "set": {"plane": {"fly": True}}, "notes": [["top", "a compensating action", "sand"]]},
             {"say": "Helland and Campbell wrote in 2009 that a computer works with memories, guesses and apologies.",
              "voice": "Helland and Campbell wrote in two thousand nine that a computer works with memories, guesses and apologies.",
              "mark": ["plane"], "set": {"plane": {"fly": True}}},
             {"say": "One of their business rules: overbook the airplane by no more than 15%. An overbooked seat is a known state with a process.",
              "voice": "One of their business rules: overbook the airplane by no more than fifteen percent. An overbooked seat is a known state with a process.",
              "mark": ["plane"], "notes": [["top", "no more than 15%", "plain"]]},
             {"say": "A lost reservation is not, so integrity still holds. Which rules can wait for a sorry, and which need one clerk?",
              "mark": ["sheet"]},
         ]},
        {"part": 4, "title": "A merge test tells which rules need one clerk",
         "chips": ["Invariant confluence, VLDB 2014", "A row check: no decider", "Unique or a floor: one decider"],
         "flat": {"code": {"title": "Coordination Avoidance, VLDB 2014, Table 2", "lines": cut("rows",
             TABLE2[0], *TABLE2[1:])}},
         "beats": [
             {"say": "Bailis and colleagues made the test exact in 2014. Two copies start in one valid state, change alone, and then merge.",
              "voice": "Bailis and colleagues made the test exact in twenty fourteen. Two copies start in one valid state, change alone, and then merge.",
              "line": [0]},
             {"say": "A rule is invariant confluent if each such merge still keeps it. Such a rule needs no coordination.",
              "line": [0]},
             {"say": "A check on one row survives a merge. So does a payment that points to a shop that exists, on insert.",
              "line": [1, 2]},
             {"say": "The delete of a shop breaks that rule. One copy deletes the shop while the other adds a payment to it.",
              "line": [3]},
             {"say": "A unique value that the user picks fails the test, and so does a counter with a floor. So `@ana` keeps one clerk.",
              "voice": "A unique value that the user picks fails the test, and so does a counter with a floor. So ana keeps one clerk.",
              "line": [4, 5]},
         ]},
        {"part": 4, "title": "A uniqueness check in app code still races",
         "chips": ["12.7 million New-Order a second", "Rails validation: 70 duplicates", "A unique index: none"],
         "callout": ["insight", "Rule", "Use one clerk only for a rule that a merge can break."],
         "show": ["mia", "leo", "sheet", "card"], "links": NORAIL,
         "set": {"sheet": {"lines": ["line", "line", "new"]}, "card": {"title": "dup rows", "rows": []}},
         "beats": [
             {"say": "The paper reports a prototype that coordinated only where the analysis said it must. It ran over 12.7 million TPC-C New-Order transactions a second on 200 servers.",
              "voice": "The paper reports a prototype that coordinated only where the analysis said it must. It ran over twelve point seven million new order transactions a second on two hundred servers.",
              "mark": ["sheet"], "notes": [["top", "12.7 million a second", "plain"]]},
             {"say": "In 2015, they sent 64 requests with one key at once, 100 times, to a Rails app.",
              "voice": "In twenty fifteen, they sent sixty-four requests with one key at once, one hundred times, to a Rails app.",
              "mark": ["mia", "leo"], "move": [[M_S, "write", 0], [L_S, "write", 200]]},
             {"say": "With no check, 6,300 duplicates went in. With the uniqueness check in app code and two app processes, 70 went in.",
              "voice": "With no check, six thousand three hundred duplicates went in. With the uniqueness check in app code and two app processes, seventy went in.",
              "mark": ["card"], "set": {"card": {"title": "dup rows", "rows": ["none 6,300", "app: 70"], "mark": "bad"}},
              "notes": [["top", "app code: 70 duplicates", "danger"]]},
             {"say": "With a unique index, none did. The check in app code is the same race as the sheet of launch day.",
              "mark": ["sheet"], "set": {"card": {"title": "dup rows", "rows": ["none 6,300", "app: 70", "index: 0"], "mark": "ok"}},
              "notes": [["top", "a unique index: 0", "mint"]]},
             {"say": "Put each unique value in one place: a unique index, or one partition of a log keyed by it.",
              "mark": ["sheet"], "set": {"card": {"title": "dup rows", "rows": ["none 6,300", "app: 70", "index: 0"], "mark": "ok"}},
              "notes": [["top", "one place for each value", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "19 tests: 18 fail, then pass", "Off by 0 cents"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box3",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.derive.l04.*'",
             "On the test Mac, 19 tests ran and 18 failed",
             "labs/sim/src/main/kotlin/sfz/derive/l04/Claims.kt",
             "  partitionFor, then ClaimProcessor.decide",
             "Run ClaimsTest: its 10 tests pass.",
             "labs/sim/src/main/kotlin/sfz/derive/l04/Transfers.kt",
             "  write WalletProcessor.handle from its KDoc",
             "Run TransfersTest: its 9 tests pass.",
             "Reference answer: 19 tests pass",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.derive.l04.demo.TransfersDemoKt",
             "money in the system: 400000 (should be 400000, off by 0)")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, 19 tests ran and 18 failed. The race test passes, because check-then-insert is given.",
              "voice": "On the test Mac, nineteen tests ran and eighteen failed. The race test passes, because check-then-insert is given.",
              "line": [2]},
             {"say": "In `Claims.kt`, write the partition function and the decide function. Then the ten claims tests pass.",
              "voice": "In claims dot K T, write the partition function and the decide function. Then the ten claims tests pass.",
              "line": [3, 4, 5]},
             {"say": "In `Transfers.kt`, write the handle function of the wallet processor. Then the nine transfer tests pass.",
              "voice": "In transfers dot K T, write the handle function of the wallet processor. Then the nine transfer tests pass.",
              "line": [6, 7, 8]},
             {"say": "With the reference answer, all 19 passed. Then run the transfers demo, and look for off by zero.",
              "voice": "With the reference answer, all nineteen passed. Then run the transfers demo, and look for off by zero.",
              "line": [9, 10, 11, 12]},
         ]},
        {"part": 4, "title": "Next launch day, @ana has one owner",
         "chips": ["One clerk for each handle", "One logged request for each transfer", "The wrong key brings duplicates back"],
         "show": ALL + ["sheet", "card"], "links": {},
         "set": {"rail": {"hooks": 4, "pick": 0, "lines": [2, 1, 1, 1]}, "sheet": {"lines": ["line", "line", "free"]},
                 "card": {"title": "cents", "rows": ["400,000"], "mark": "ok"}},
         "beats": [
             {"say": "The next launch day, Mia and Leo ask for `@ana` again at the same moment. Both claims land on hook 0.",
              "voice": "The next launch day, Mia and Leo ask for ana again at the same moment. Both claims land on hook zero.",
              "mark": ["rail"], "move": [[M_R, "req", 0], [L_R, "req", 200]]},
             {"say": "Mia gets `@ana`, and Leo hears no. The money count is 400,000 cents again.",
              "voice": "Mia gets ana, and Leo hears no. The money count is four hundred thousand cents again.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", ["new", True]]}},
              "move": [[M_S, "write", 0], [L_R, "back", 300, "back"]], "notes": [["top", "one owner, 400,000 cents", "mint"]]},
             {"say": "In your code, look for a `SELECT` followed by an `INSERT`, or a uniqueness check in app code.",
              "voice": "In your code, look for a select followed by an insert, or a uniqueness check in app code.",
              "mark": ["sheet"], "notes": [["top", "SELECT, then INSERT?", "sand"]]},
             {"say": "For each log, ask which value picks the partition. If a rule covers two values, such as shop and request ID, key by the two together.",
              "voice": "For each log, ask which value picks the partition. If a rule covers two values, such as shop and request I D, key by the two together.",
              "mark": ["rail"], "notes": [["top", "which value picks the hook?", "sand"]]},
             {"say": "Then ask of each rule: can it wait for a check and a sorry, or does it need one clerk?",
              "mark": ["rail"], "notes": [["top", "which rule needs one clerk?", "mint"]]},
         ]},
    ],
}

OK_ING = {"compensating", "processing", "morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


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
