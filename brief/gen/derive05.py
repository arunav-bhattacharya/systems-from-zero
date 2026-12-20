"""Lesson derive-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive05.py

The running example: the ledger of the payments company, 5,000 postings over 500 accounts (labs/sim, package
sfz.derive.l05), a live consumer that keeps one balance for each account, and the nightly settlement file. Each number
and each output in the text comes from a run on the test Mac or from a source that the text names. The runs are listed
in brief/retrofit/derive-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/derive/l05/demo/"
MERKLE_SOLUTION = f"{lab}/solution/kotlin/sfz/derive/l05/Merkle.kt"
DIXIT = "https://arxiv.org/abs/2102.11245"
CT = "https://certificate.transparency.dev/howctworks/"
QLDB = "https://www.infoq.com/news/2024/07/aws-kill-qldb"
DBT_TESTS = "https://docs.getdbt.com/docs/build/data-tests"
DBT_CONTRACTS = "https://docs.getdbt.com/docs/mesh/govern/model-contracts"
ODCS = "https://bitol-io.github.io/open-data-contract-standard/latest/home"

# ------------------------------------------------------------------ part 1
S0 = """Count or compute the output again at the end of a job, because a wrong answer from hardware or code raises no error. Exit code 0 says that the code ran. It does not say that the answers are right.

Meta published a real case in 2021 (Dixit and colleagues, "Silent Data Corruptions at Scale"). A Spark job decompressed files. Before each file, it computed the file size with a formula that called `math.pow` in Scala. On core 59 of one CPU, `Int(1.1^53)` came out as 0, each time. `Int(1.1^52)` came out right. Files with size 0 were skipped as empty, and the database that the job fed had missing files.

Nothing crashed. Not measured; source: the paper.

This is silent data corruption: hardware that computes or stores a wrong value and raises no error. The paper reports that Meta ran its tests across hundreds of thousands of machines and found hundreds of such CPUs.

The demo of the box is the same bug, made small. A job unpacks 1,000 files on 64 cores, and core 59 returns 0 for `pow(1.1, 53)`. On the test Mac, the job printed `unpacked 999 files, exit code 0, no errors logged`. Only the count at the end found the gap: 1,000 files in, 999 out, and the missing file was the one on core 59.

Why did no check below the job catch it? Each check guards bytes in one place.

 Memory with ECC repairs a flipped bit. A TCP checksum catches a packet that the network damaged. The CRC of a log record catches a record that the disk damaged. Each one checks that bytes stayed as they were. None can tell that the bytes were computed wrong, or that the code was wrong.

So the check must come at the end, in code that knows what the data must be. That is the end-to-end argument of the lesson "The end-to-end argument: idempotence from client to storage", applied to correctness.

Next action: run the box, and predict what the job reports before you read the audit line."""

def fig0(wide):
    return sequence(
        "Sequence: the job asks core 59 for pow of 1.1 and 53, and core 59 returns 0. The job skips file 59 as empty and "
        "reports exit code 0. The audit counts 1,000 files in and 999 out, and finds file 59 missing.",
        [("Job", "sky"), (("Core 59", "Core 59"), "mint"), (("Output", "Output"), "lilac"), ("Audit", "sky")],
        [("call", 0, 1, ("pow(1.1, 53)", "pow(1.1, 53)")), ("reply", 1, 0, ("0, no error", "0")),
         ("note", 0, ("skip file 59", "skip 59"), "stone"),
         ("call", 0, 2, ("999 files, exit 0", "999 files")),
         ("call", 3, 2, ("count", "count")),
         ("note", 3, ("1 file missing", "1 missing"), "acc", ("1,000 in, 999 out", "1,000 in, 999 out"))], wide=wide)

FIG0 = figure(
    "Job says success; only the count sees the gap",
    "The calls of the small copy of the bug, from the top to the bottom.",
    fig0(True), fig0(False),
    "`MercurialCoreDemo` on the test Mac, three runs with the same output. The real case is from Dixit et al., 2021.")

# ------------------------------------------------------------------ part 2
S1 = """Rebuild the view from its log, and compare it with the live view key by key. Each difference is a bug, and each bug leaves its own trace.

You can check only what you can compute again. A table of balances that code changes in place has no second source: the table is its own only record. The design of this track fixes that. The log is the system of record, and nothing changes it. Each view comes from the log in the same way each time. So an audit job replays the log from offset 0 into a new view, and compares the two.

To replay, the code that builds the view cannot read the clock or call a service whose answer changes. Put such an input, such as an exchange rate, into the event.

The lab has a ledger of 5,000 postings over 500 accounts. A live consumer keeps one balance for each account. The audit demo runs it once with no fault and once with each of five silent bugs. On the test Mac:

| Bug in the live consumer | Accounts off | Total drift (cents) | Totals match? |
|---|---|---|---|
| drops each 1,000th record | 5 | -12,056 | no |
| gets offsets 10 to 12 again | 3 | +8,420 | no |
| flips bit 20 of one balance | 1 | +1,048,576 | no |
| two flips that cancel | 2 | 0 | yes |
| cuts cents from offset 2,500 | 497 | -44,780 | no |

Dropped records leave accounts short by the dropped amounts. A flipped bit leaves one account off by a power of two, 2^20 cents here: a sign of hardware, not of logic.

A reconciliation compares only the grand totals: the sum of the balances against the sum of the postings. It is cheap, and it caught four of the five bugs. It missed the two flips: one account went up by 16 cents and another went down by 16, so the total stayed the same.

Use a total as an alarm that runs each minute. Run the full rebuild often enough to find a bug while the log still holds what you need to repair it.

Next action: run the audit demo, and predict which bug the totals miss."""

def flips(audit):
    def draw(s, x, y):
        s.card(x + 4, y + 4, 150, 46, "acct A", "lilac", sub="16 cents up")
        s.card(x + 166, y + 4, 150, 46, "acct B", "lilac", sub="16 cents down")
        if audit:
            s.card(x + 60, y + 96, 200, 46, "diff: 2 accounts off", "acc", sub="A +16, B -16")
        else:
            s.card(x + 60, y + 96, 200, 46, "totals match", "stone", sub="drift 0: no alarm")
        s.line(x + 79, y + 54, x + 130, y + 90, "ln", True)
        s.line(x + 241, y + 54, x + 190, y + 90, "ln", True)
    return draw

L1 = ("Two versions of one check on the same live view, where acct A is 16 cents up and acct B is 16 cents down. Left: the "
      "reconciliation adds the balances, gets the right total and raises no alarm. Right: the audit compares key by key "
      "and finds two accounts off, A by plus 16 and B by minus 16.")
V1 = [("Reconciliation: one total", flips(False)), ("Audit: each key", flips(True))]
FIG1 = figure(
    "A total misses two errors that cancel",
    "The same live view checked two ways. A card is one account, or the result of the check.",
    compare(L1, 148, *V1), compare(L1, 148, *V1, wide=False),
    "`AuditDemo` on the test Mac: the two flips of bit 4 left the totals equal; the key-by-key diff found 2 accounts.")

# ------------------------------------------------------------------ part 3 (the video "merkle-audit" sits here)
S2 = """Compare two big views with a tree of hashes, and go down only into the branches whose hashes differ. Only hashes cross the network until the last step.

The live view is in the database of the app, and the rebuilt view is in the warehouse, on other machines. A row-by-row compare sends each row across the network for each check.

A hash function such as SHA-256 turns any data into 32 bytes. The same data always gives the same hash, and a change of one bit gives a different hash. One hash for each view says that the views differ, but not where.

A Merkle tree says where:

1. Cut the keys into 2^k ranges, with a hash of each key, so that the ranges are even. The lab uses 1,024 ranges.
2. Each leaf is the hash of each entry of its range, in key order.
3. Each parent is the hash of its two children, up to one root.

Compare the roots. If they differ, compare the two children, and go down only into a child that differs. One bad key costs 1 + 2k comparisons: the root, then two children on each of k levels. For 1,024 ranges that is 1 + 2 × 10 = 21 comparisons, in place of 1,024. Then compare rows only inside the one range that the walk found. The lesson on leaderless replication met the same tree, which keeps copies in step.

The cost grows with the number of bad ranges, not with the size of the view. The Merkle demo flipped one bit in some accounts. On the test Mac:

| Bad accounts | 256 ranges | 1,024 ranges | 4,096 ranges |
|---|---|---|---|
| 1 | 17 | 21 | 25 |
| 3 | 43 | 53 | 65 |
| 10 | 101 | 147 | 185 |
| 100 | 369 | 717 | 1,137 |

With 100 bad accounts in 256 ranges, the walk made 369 comparisons, more than the 256 of a plain scan of the ranges. When most ranges differ, a scan is cheaper. Then you also have one big bug, not 100 small bugs, so some ranges are enough to find it.

Next action: predict the comparisons for one bad account in 4,096 ranges, then run the box."""

def tree(wide):
    W = 700 if wide else 340
    s = Svg(W, 262 if wide else 286, "A Merkle tree with 8 ranges. The walk compares the root, which differs; its left child, the same; its "
            "right child, which differs; under it the left child, the same, and the right child, which differs; and the leaves "
            "range 6, which differs, and range 7, the same. Seven comparisons find range 6. The other nodes are not compared.")
    lw, gap = (78, 6) if wide else (34, 6)
    x0 = (W - (8 * lw + 7 * gap)) / 2
    leaf = [x0 + lw / 2 + i * (lw + gap) for i in range(8)]
    lv = [leaf]
    for _ in range(3):
        lv.append([(lv[-1][2 * i] + lv[-1][2 * i + 1]) / 2 for i in range(len(lv[-1]) // 2)])
    ys = {3: 8, 2: 62, 1: 116, 0: 170}
    # node state: d = differs, s = same, n = not compared, f = found
    state = {3: ["d"], 2: ["s", "d"], 1: ["n", "n", "s", "d"], 0: ["n"] * 6 + ["f", "s"]}
    hue = {"d": "peach", "s": "mint", "n": "stone", "f": "acc"}
    if wide:
        word = {"d": "differs", "s": "same", "n": "", "f": "range 6"}
    else:
        word = {"d": "≠", "s": "=", "n": "", "f": "6"}
    nw = 84 if wide else 50
    for L in (3, 2, 1, 0):
        for i, cx in enumerate(lv[L]):
            if L:
                for c in (2 * i, 2 * i + 1):
                    s.line(cx, ys[L] + 32, lv[L - 1][c], ys[L - 1], "ln-b")
    for L in (3, 2, 1, 0):
        for i, cx in enumerate(lv[L]):
            w = lw if L == 0 else nw
            st = state[L][i]
            t = word[st] or ((f"range {i}" if wide else str(i)) if L == 0 else ("not compared" if wide else "skip"))
            if L == 0 and st == "s":
                t = "range 7" if wide else "7"
            if L and st == "n" and wide:
                t = "skipped"
            s.card(cx - w / 2, ys[L], w, 32, t, hue[st], "lbl" if wide else "lbl sm")
    if wide:
        y = 222
        for x, h, t in ((70, "peach", "hash differs"), (270, "mint", "same: stop"), (470, "stone", "not compared")):
            s.rect(x, y, 18, 18, "card " + h, rx=3)
            s.text(x + 26, y + 14, t, "cap", "start")
    else:
        for k, (h, t) in enumerate((("peach", "≠ hash differs"), ("mint", "= same: stop"), ("stone", "not compared"))):
            y = 214 + k * 24
            s.rect(40, y, 16, 16, "card " + h, rx=3)
            s.text(64, y + 13, t, "cap sm", "start")
    return s.svg()

FIG2 = figure(
    "Seven comparisons find the one bad range of 8",
    "A Merkle tree over 8 key ranges, the root at the top. The walk goes down only where the hashes differ.",
    tree(True), tree(False),
    "With 1,024 ranges the same walk takes 21 comparisons, as the lab test and `MerkleDemo` show on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Chain each log entry to the hash of the entry before it. Publish the newest hash where the owner of the log cannot change it. Then an edit of history shows.

The audit trusts the log. A disk can damage an old part of it, and a person with access can edit a posting from last month.

In a hash chain, each entry stores the hash of the entry before it: `hash = SHA-256(prev + payload)`. The lab chains 1,000 postings and attacks three copies. On the test Mac, `verify()` checks the chain against itself, and `verify(published)` also compares the head:

1. Edit entry 412 in place: each check returns 412. Damage on a disk looks like this.
2. Edit entry 412 and compute each later hash again: `verify()` returns null, and `verify(published)` returns 1000.
3. Drop the last 100 entries: `verify()` returns null, and `verify(published)` returns 900.

So the chain alone catches an edit in place. An insider who controls the full log can compute each hash again, and the chain then agrees with itself. The defence is the head, the hash of the newest entry, published where the owner cannot change it. Send it each night to the auditors, or print it in the payout report that the bank signs.

Transparency logs use this for logs that the public checks. A Certificate Transparency log keeps a Merkle tree over each certificate that it adds. Monitors check the logs for strange certificates, and a consistency proof shows that a later tree still holds the earlier one. Chrome and Safari require at least 2 signed timestamps from logs on a certificate. Not measured; source: certificate.transparency.dev.

A ledger product can go away. AWS ended support for Amazon QLDB, its hash-chained ledger database, on 31 July 2025, and told users to move to Aurora PostgreSQL. Not measured; source: InfoQ. So build an audit trail on parts that you can take with you. A hash chain, a Merkle tree and an exported log go with you.

A chained log shows that no entry changed after it was written. It cannot show that the right entries went in. That is the job of the rebuild, and of the checks where data comes in.

Next action: run the chain demo, and predict the two answers of each attack."""

def chain(rewrite):
    def draw(s, x, y):
        s.card(x + 2, y + 4, 94, 40, "entry 411", "lilac")
        if rewrite:
            s.card(x + 113, y + 4, 94, 40, "rehashed", "peach")
            s.card(x + 224, y + 4, 94, 40, "new head", "lilac")
        else:
            s.card(x + 113, y + 4, 94, 40, "entry 412", "peach")
            s.card(x + 224, y + 4, 94, 40, "old head", "lilac")
        s.line(x + 109, y + 24, x + 100, y + 24, "ln-b")
        s.line(x + 220, y + 24, x + 211, y + 24, "ln-b")
        if rewrite:
            s.card(x + 4, y + 84, 150, 46, "verify()", "stone", sub="null: links hold")
            s.card(x + 166, y + 84, 150, 46, "against head", "acc", sub="1000: new head")
        else:
            s.card(x + 4, y + 84, 150, 46, "verify()", "mint", sub="412: hash wrong")
            s.card(x + 166, y + 84, 150, 46, "against head", "mint", sub="412: hash wrong")
    return draw

L3 = ("Two attacks on one hash chain. Left: entry 412 is edited in place, so verify and verify with the published head both "
      "return 412. Right: entry 412 is edited and each later hash is computed again, so verify returns null and only "
      "verify with the published head finds it, at 1000.")
V3 = [("Edit 412 in place", chain(False)), ("Edit 412, rehash the rest", chain(True))]
FIG3 = figure(
    "Only the published head catches a rewrite",
    "The same chain of 1,000 postings, attacked two ways. The top row is the chain, the bottom row the two checks.",
    compare(L3, 136, *V3), compare(L3, 136, *V3, wide=False),
    "`ChainDemo` on the test Mac. A cut of the last 100 entries also passes `verify()` and fails `verify(published)` at 900.")

# ------------------------------------------------------------------ part 5
S4 = """Check data where it crosses from one team to another, and stop the batch when a check fails. A schema checks the shape of a record, and many bad records have the right shape.

The team that sends you payments starts to send whole euros in place of cents. An amount in cents and an amount in euros are both whole numbers, so each program that reads them computes wrong data with no error.

A data quality check is a rule about data that runs like a test. It returns the rows that break the rule, so 0 rows is a pass. Most problems fall into these kinds:

1. Validity: a value is not empty, unique, allowed, and in a sane range.
2. Reference: each payout points to a shop that exists.
3. Freshness and volume: the newest row is recent, and the row count is near that of the same weekday one week before.
4. Reconciliation: two totals that must agree do agree.

Check hardest at the nightly settlement file, the list of payouts for the bank: a paid payout does not come back. The box builds a small `settlement_lines` table with one payout sent two times. On PostgreSQL 18.7 on the test Mac, the unique check returned `p-2 | 2`, and the range check returned 0 rows. The reconciliation returned a file total of 228040 against a ledger total of 174040.

The SQL build tool dbt has four of these checks built in as data tests: `unique`, `not_null`, `accepted_values` and `relationships`. A model contract with `enforced: true` fails the build when the columns and types do not match the declared ones. Not measured; source: the dbt docs.

A data contract writes down what the producer promises, so that a machine can check it. It holds the schema, the units, the allowed values, freshness and an owner. The Open Data Contract Standard of the Bitol project gives a YAML format for it, at version 3.2.0. Not measured; source: the ODCS site.

Run checks at three places. The producer checks before it publishes, and the consumer checks before it builds views. Each output gets a check before a step that you cannot undo. When a check fails, stop the line. A check that only logs a warning drops the bad record in silence.

Next action: run the box, and decide which check must block the file."""

def fig4(wide):
    return flow("Flow in four stages: the producer checks on publish, your view checks on read, the settlement file checks "
                "before it is sent, and the bank pays with no undo.",
                [("Producer", ("checks on publish", "checks on publish"), "peach"),
                 ("Your view", "checks on read", "lilac"),
                 (("Settlement file", "Settlement file"), "checks on send", "acc"),
                 ("Bank", "pays, no undo", "stone")], wide=wide)

FIG4 = figure(
    "The last check runs before the bank pays",
    "The trip of one batch of payouts from left to right, with the check at each crossing.",
    fig4(True), fig4(False),
    "The check before the file is the last one that can stop a wrong payout: a bank payment does not come back.")

TRY4 = psql("one psql session", r"""
CREATE TABLE ledger_postings (day date, kind text, merchant_id text, cents bigint);
CREATE TABLE settlement_lines (payout_id text, merchant_id text, amount_cents bigint, currency text, settled_on date);
INSERT INTO ledger_postings VALUES
  ('2026-03-02', 'payout', 'm-cafe', 120040), ('2026-03-02', 'payout', 'm-books', 54000);
INSERT INTO settlement_lines VALUES
  ('p-1', 'm-cafe', 120040, 'EUR', '2026-03-02'),
  ('p-2', 'm-books', 54000, 'EUR', '2026-03-02'),
  ('p-2', 'm-books', 54000, 'EUR', '2026-03-02');

-- check 1, unique: each payout_id one time
SELECT payout_id, count(*) FROM settlement_lines GROUP BY payout_id HAVING count(*) > 1;

-- check 2, range: an amount between 0.01 and 50,000.00
SELECT * FROM settlement_lines WHERE amount_cents NOT BETWEEN 1 AND 5000000;

-- check 3, reconciliation: the file total against the ledger total of the day
SELECT s.total AS file_total, l.total AS ledger_total
FROM (SELECT sum(amount_cents) AS total FROM settlement_lines WHERE settled_on = '2026-03-02') s,
     (SELECT sum(cents) AS total FROM ledger_postings WHERE kind = 'payout' AND day = '2026-03-02') l
WHERE s.total <> l.total;
""")


def solution_compare():
    src = read(MERKLE_SOLUTION)
    body = src[src.index("fun compare"):]
    return body.strip() + "\n"


# ------------------------------------------------------------------ the record
L = {
 "id": "derive-05",
 "format": 2,
 "title": "Trust, but verify: audits, checksums and silent corruption",
 "minutes": 60,
 "goal": "By the end, you can rebuild a view from its log and compare it key by key. You can find the bad range of a big view with a Merkle tree. You can show that nobody rewrote a log. You can also place data checks where data crosses between teams.",
 "before": [
  {"id": "derive-04", "idea": "Integrity means that nothing is lost or made up, and an integrity break stays until somebody repairs it."},
  {"id": "derive-03", "idea": "A check in a lower layer only makes a fault rarer; the full check is at the ends, in code that knows the data."},
  {"id": "repl-07", "idea": "Leaderless stores compare their copies with Merkle trees and repair the ranges that differ."}
 ],
 "warmup": {
  "q": "A job unpacks 1,000 files on 64 cores. Core 59 returns 0 for `pow(1.1, 53)` and the right value for each other input. A file with size 0 is skipped as empty. What does the job print?",
  "options": ["It stops with an arithmetic error on core 59",
              "`unpacked 999 files, exit code 0, no errors logged`",
              "`unpacked 1000 files`, because the size does not change the unpack",
              "A warning for file 59, and exit code 1"],
  "answer": 1,
  "why": "On the test Mac, the demo printed `unpacked 999 files, exit code 0, no errors logged`. From the view of the job, each step worked. Only the audit line, 1,000 files in and 999 out, found the gap. Meta found the real bug in this shape in 2021."
 },
 "sections": [
  {"h": "Wrong answers raise no error", "body": S0, "figure": FIG0,
   "refs": [{"title": "Dixit et al.: Silent Data Corruptions at Scale (2021)", "url": DIXIT, "kind": "read"}],
   "try": {"title": "A core that gets one number wrong", "minutes": 3,
    "steps": ["Read `MercurialCoreDemo.kt`. Core 59 returns 0 for `pow(1.1, 53)` only.",
              "Predict what the job prints, and what the audit prints.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Find the line that a code review flags. There is none: the bug is in the core."],
    "code": kt(D + "MercurialCoreDemo.kt", "sfz.derive.l05.demo.MercurialCoreDemoKt"),
    "expect": "```text\njob: unpacked 999 files, exit code 0, no errors logged\naudit: 1000 files in, 999 files out, 1 missing\n  file 59: level 53, unpacked on core 59\npow(1.1, 53) on a good core = 156, on core 59 = 0\n```\n\nThe job reports success, because each of its steps ran. Only the count at the end sees the gap, and it points at one core and one input. The numbers of the demo are made for teaching; the mechanism is the one of the paper."}},
  {"h": "Rebuild the view, compare each key", "body": S1, "figure": FIG1,
   "try": {"title": "Find five silent bugs", "minutes": 3,
    "steps": ["Read `AuditDemo.kt`: one run with no fault, then one run for each bug.",
              "Predict which bug the totals miss, and which bug changes the most accounts.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Look at the column `merkle comparisons`. The next part explains it."],
    "code": kt(D + "AuditDemo.kt", "sfz.derive.l05.demo.AuditDemoKt"),
    "expect": "```text\nfault                                   accounts off   total drift   totals match   merkle comparisons\nno fault                                            0             0            yes                    1\ndrop every 1,000th record                           5        -12056             NO                   85\nredeliver offsets 10..12 after a crash              3          8420             NO                   53\nflip bit 20 of acct-123                             1       1048576             NO                   21\ntwo flips that cancel in the total                  2             0            yes                   39\ntruncate cents from offset 2,500                  497        -44780             NO                 1599\n```\n\nThe totals miss the two flips that cancel. The cut cents change 497 of 500 accounts, so the Merkle walk visits most of the tree: 1,599 comparisons."}},
  {"h": "A tree of hashes finds the bad range", "body": S2, "figure": FIG2,
   "try": {"title": "Count the comparisons", "minutes": 3,
    "steps": ["Predict the comparisons for 1 bad account in 4,096 ranges, and for 3 in 1,024.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Explain why `ranges found` is below `bad accounts` for 100 accounts."],
    "code": kt(D + "MerkleDemo.kt", "sfz.derive.l05.demo.MerkleDemoKt"),
    "expect": "```text\nbad accounts   leaves   ranges found   comparisons   a range-by-range scan\n           1      256              1            17                   256\n           3      256              3            43                   256\n          10      256             10           101                   256\n         100      256             80           369                   256\n           1     1024              1            21                  1024\n           3     1024              3            53                  1024\n          10     1024             10           147                  1024\n         100     1024             93           717                  1024\n           1     4096              1            25                  4096\n           3     4096              3            65                  4096\n          10     4096             10           185                  4096\n         100     4096             97          1137                  4096\n```\n\nOne bad account in 4,096 ranges costs 1 + 2 × 12 = 25. With 100 bad accounts, some accounts share a range, so the walk finds fewer ranges than accounts."}},
  {"h": "A hash chain and a published head", "body": S3, "figure": FIG3,
   "refs": [{"title": "How Certificate Transparency works", "url": CT, "kind": "read"},
            {"title": "InfoQ: AWS to discontinue Amazon QLDB", "url": QLDB, "kind": "read"}],
   "try": {"title": "Three attacks on a chained log", "minutes": 3,
    "steps": ["Read `ChainDemo.kt`: a chain of 1,000 postings, its head kept as published, and three attacks.",
              "Predict `verify()` and `verify(published)` for each attack. `null` means that it found nothing.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Mark the attack that looks like disk damage, and the two that need a person."],
    "code": kt(D + "ChainDemo.kt", "sfz.derive.l05.demo.ChainDemoKt"),
    "expect": "```text\npublished head: f51e37f4efa835a8...\nedit entry 412 in place:          verify() = 412, verify(published) = 412\nedit 412 and recompute the rest:  verify() = null, verify(published) = 1000\ndrop the last 100 entries:        verify() = null, verify(published) = 900\n```\n\nThe edit in place is what disk damage looks like, and the self-check finds it at entry 412. The rewrite and the cut need a person who controls the log, and only the head published before the attack finds them."}},
  {"h": "Check data where it arrives", "body": S4, "figure": FIG4,
   "refs": [{"title": "dbt: data tests", "url": DBT_TESTS, "kind": "docs"},
            {"title": "dbt: model contracts", "url": DBT_CONTRACTS, "kind": "docs"},
            {"title": "Open Data Contract Standard (ODCS)", "url": ODCS, "kind": "docs"}],
   "try": {"title": "Check a settlement file", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. Predict which of the three checks returns a row.",
              "Decide which failed check must stop the file before the bank gets it."],
    "code": TRY4,
    "expect": "```text\n payout_id | count\n-----------+-------\n p-2       |     2\n(1 row)\n\n payout_id | merchant_id | amount_cents | currency | settled_on\n-----------+-------------+--------------+----------+------------\n(0 rows)\n\n file_total | ledger_total\n------------+--------------\n     228040 |       174040\n(1 row)\n```\n\nThe payout `p-2` is in the file two times, so the file total is 540.00 over the ledger. The unique check and the reconciliation must each stop the file. The range check passes: each amount is in range, so it cannot see a payout sent two times."}}
 ],
 "analogy": "Picture the café notebook and the whiteboard of the lesson on write-ahead logging. The notebook holds each sale, and the whiteboard by the till shows the balance of each card, copied from the notebook. Each night a second clerk rebuilds a new board from the notebook. The clerk compares it line by line with the board by the till: that is the audit. The grand total at the bottom is the alarm, and two lines wrong in opposite ways keep the same total.\n\nFor a thick notebook, each page has a total, and each group of pages has a total of totals. Compare the big totals first, and open only the pages whose totals differ: the Merkle tree. Each page also carries a stamp made from the page before it. The owner phones the last stamp to the accountant each evening: the published head. The picture breaks at the clerk: a stamp shows that a page changed, not that the clerk wrote the right sale.",
 "in_your_world": "Find the views that your service keeps from a log or a queue: balances, counters, search indexes, caches. For each, ask whether a job can rebuild it and compare it. If the builder reads the clock or calls a service, put that input into the event. Add a cheap total as an alarm each minute, a nightly key-by-key audit, and a reconciliation before each file that leaves the company.",
 "mistake": "The usual mistake is to trust the totals: \"the sum of balances equals the sum of postings, so the view is right\". Two errors of opposite sign keep the total, and a total cannot say which key is wrong. Use the total as an alarm, and rebuild and compare each key as the audit.",
 "worked": {
  "title": "Check a three-entry hash chain by hand",
  "steps": [
   {"say": "Entry 0 links to a start hash of 32 zero bytes. Its hash covers that link and its payload. The values are real SHA-256 values from the test Mac, cut to 12 hex digits.", "lang": "text",
    "code": "prev0 = 000000000000...\nhash0 = sha256(prev0 + \"0,acct-007,1250\") = 86ec641e662d..."},
   {"say": "Each later entry stores the hash before it as `prev`. The last hash is the head, and it goes to the auditors.", "lang": "text",
    "code": "hash1 = sha256(hash0 + \"1,acct-123,-400\") = 868b50f834cd...\nhash2 = sha256(hash1 + \"2,acct-007,9999\") = 1fe40a4c193a...\npublished head = 1fe40a4c193a..."},
   {"say": "Somebody edits entry 1 from -400 to -40 and leaves the hashes. The verifier computes the hash of entry 1 again and compares it.", "lang": "text",
    "code": "sha256(hash0 + \"1,acct-123,-40\") = e9b57bd3945e...\nstored hash1                      = 868b50f834cd...   -> mismatch: verify() = 1"},
   {"say": "An insider edits entry 1 and computes hash1 and hash2 again, so each link checks out.", "lang": "text",
    "code": "hash1' = e9b57bd3945e...   prev of entry 2 = hash1'\nhash2' = 37f55def423f...   verify() = null"},
   {"say": "The published head catches it. The head of the chain is now hash2', and the auditors hold the old head.", "lang": "text",
    "code": "head 37f55def423f... != published 1fe40a4c193a...   -> verify(published) = 3"}
  ]
 },
 "lab": {
  "title": "Audit a view: rebuild it, compare it with a Merkle tree, chain its log",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/derive/l05/Audit.kt", f"{lab}/main/kotlin/sfz/derive/l05/Merkle.kt",
            f"{lab}/main/kotlin/sfz/derive/l05/HashChain.kt", f"{lab}/main/kotlin/sfz/derive/l05/Ledger.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 19 tests ran and 19 failed. `Ledger.kt` is given: the log, the live consumer and its faults.",
   "In `Audit.kt`, write `recompute` and `diff`. Run `AuditTest`: its 8 tests pass.",
   "In `Merkle.kt`, write `buildInternalNodes` and `compare`. Run `MerkleTest`: its 6 tests pass. The 21-comparison test fails if the walk goes below equal nodes.",
   "In `HashChain.kt`, write `append` and `verify`. Run `HashChainTest`: its 5 tests pass.",
   "Run all the tests again: 19 pass."
  ],
  "hints": [
   "`recompute`: `for (p in log) view[p.account] = (view[p.account] ?: 0L) + p.cents`, with `view` a `sortedMapOf`.",
   "`compare`: a local recursive `visit(node)` that counts, returns on equal hashes, records `node - leaves` at a leaf, and else visits `2 * node` and `2 * node + 1`. Compare arrays with `contentEquals`.",
   "`verify`: keep `expectedPrev`, starting at `GENESIS`. Check the link, then the hash, then move on. Compare the head with `publishedHead` after the loop."
  ],
  "done_when": "All 19 tests in `AuditTest`, `MerkleTest` and `HashChainTest` pass."
 },
 "drill": {
  "title": "Write the Merkle walk",
  "minutes": 5,
  "prompt": "Close the lab. Write `compare` for two Merkle trees stored as arrays. The root is at 1, and the children of node i are at 2i and 2i + 1. Count each comparison. Then compare your code with the answer.",
  "answer": {"lang": "kotlin", "title": "Merkle.kt (the answer)", "src": solution_compare(), "file": MERKLE_SOLUTION}
 },
 "recap": [
  "Hardware and code can compute a wrong value with no error, so a job that exits with 0 still needs a check at the end.",
  "A log that never changes lets a job rebuild each view and compare it key by key. A total is only an alarm, and it misses errors that cancel.",
  "A Merkle tree compares two big views with hashes: one bad range of 1,024 costs 21 comparisons, then rows of one range.",
  "A hash chain finds an edit in place alone. A head published outside the reach of the owner also finds a rewrite or a cut.",
  "Check data where it crosses between teams, hardest before a file that you cannot call back, and stop the batch when a check fails."
 ],
 "quiz": [
  {"q": "Each hour, a job checks that the sum of all balances equals the sum of all postings. Which bug passes that check?",
   "options": ["A consumer that drops one posting",
               "A consumer that applies a redelivered posting again",
               "Two flipped bits that move one balance up by 16 and another down by 16",
               "A change that cuts the cents off amounts"],
   "answer": 2,
   "why": "Dropped, doubled and cut amounts each change the total. Two errors of opposite sign keep it. In the lab run, the two flips were the only bug that the totals missed."},
  {"q": "Two views are compared with Merkle trees of 4,096 ranges, and one key differs. How many comparisons does the walk make?",
   "options": ["12", "25", "64", "4,096"],
   "answer": 1,
   "why": "4,096 is 2^12, so the tree has 12 levels under the root: 1 + 2 × 12 = 25. The demo printed 25 on the test Mac. 12 forgets that both children are compared on each level."},
  {"q": "An insider edits entry 412 and computes the hash of each later entry again. What catches it?",
   "options": ["A new walk of the chain from entry 0",
               "The CRC of entry 412 on disk",
               "The head that the auditors got before the edit",
               "Nothing can catch it"],
   "answer": 2,
   "why": "After the rewrite, each link checks out, so `verify()` returns null. The head is now different from the head that the auditors hold, so `verify(published)` returns 1000. The CRC checks bytes on disk, and the insider wrote new, valid bytes."},
  {"q": "Meta found a core that returned 0 for `Int(1.1^53)`. Which layer catches it?",
   "options": ["ECC memory", "The TCP checksum", "A count of files in against files out at the end", "TLS on the connection to the database"],
   "answer": 2,
   "from": "derive-03",
   "why": "ECC, TCP checksums and TLS check that bytes stay as they were. The core computed a wrong number, and each byte of that number was stored and sent correctly. Only a check at the end, in code that knows what the output must be, sees it."},
  {"q": "A producer team starts to send amounts in whole euros in place of cents. The schema says `amount: integer`. Which check catches it first?",
   "options": ["The schema check", "A range check on the amount, with a sane minimum and maximum",
               "A unique check on the payout ID", "A hash chain on the topic"],
   "answer": 1,
   "why": "Euros and cents are both integers, so the schema passes. A range check, or a reconciliation against the ledger, sees amounts 100 times too small. A unique check and a hash chain do not look at the value."}
 ],
 "terms": [
  {"term": "Silent data corruption", "plain": "Hardware that computes or stores a wrong value and raises no error."},
  {"term": "Audit (of a view)", "plain": "Rebuild the view from the log and compare it with the live view, key by key."},
  {"term": "Reconciliation", "plain": "Compare totals or counts of two systems: a cheap alarm that errors of opposite sign can pass."},
  {"term": "Merkle tree", "plain": "A tree of hashes over key ranges. Equal roots mean equal data, and different roots lead to the range that differs."},
  {"term": "Hash chain", "plain": "A log where each entry stores the hash of the entry before it, so an edit of history breaks a link."},
  {"term": "Published head", "plain": "The hash of the newest entry, kept where the owner of the log cannot change it."},
  {"term": "Data contract", "plain": "A machine-checked promise of a producer: schema, units, allowed values, freshness and owner."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the team needs an audit job when \"the database keeps transactions safe, the disks keep copies, and Kafka checks each record\". Explain what those promise, what they do not, and what the audit adds.",
  "answer": "Each of those protects bytes against one fault in one place. A transaction is all or nothing, a copy survives a dead disk, and a record check catches a damaged record. None of them checks that the number we wrote is the right number. A consumer that applies a posting two times writes a valid, copied, checked wrong balance. A CPU core can compute a wrong value with no error, as Meta found. The audit replays the log into a new view and compares it with the live view, account by account, while the log still holds what we need for the repair. A Merkle tree makes the compare cheap across machines, and a hash chain with a published head shows that nobody rewrote the log."
 },
 "deeper": {
  "minutes": 10,
  "body": "Compute two times. For a calculation that moves money, compute it on two different machines and compare the results. A defective core is rare, so two cores that agree on a wrong answer are rarer still.\n\nTransparency logs stay cheap because each log has one writer and many checkers. Monitors download the new entries, and anyone who saw two signed tree heads can ask for a consistency proof. RFC 9162 defines version 2.0 of Certificate Transparency.\n\nReads are events too. If a fraud decision depends on what a model saw, log its inputs, the model version and the score with the request ID. Then an audit can rebuild the decision as well as the balance. The lesson \"Doing the right thing: bias, privacy, consent and the law\" shows why a person who wants to challenge a decision needs that record."
 },
 "sources": [
  {"title": "Dixit et al.: Silent Data Corruptions at Scale (arXiv, 2021)", "url": DIXIT},
  {"title": "How Certificate Transparency works", "url": CT},
  {"title": "InfoQ: AWS to discontinue Amazon QLDB (July 2024)", "url": QLDB},
  {"title": "dbt: data tests", "url": DBT_TESTS},
  {"title": "Open Data Contract Standard (ODCS)", "url": ODCS}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/derive05_stage.py)
from derive05_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/derive-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
