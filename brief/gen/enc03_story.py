#!/usr/bin/env python3
"""The story video of enc-03, "Data outlives code: rolling upgrades and migrations": writes content/story/enc-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/enc03_stage.py): the same river, the same two
bridges, the same people and the same objects, and it plays alone.

The plan:
- The place: your town crosses the river on one old bridge, and the traffic never stops. The old bridge is the column amount of the table payouts, in euros; the new bridge is amount_minor, in cents.
- The people: Nina, the engineer, plans the change (you, with your migration). Ben drives with the old map (a v1 instance), and Ivy drives with the new map (a v2 instance).
- The stake: during the change both maps are on the road. One wrong step strands Ben with an error, or quietly writes a wrong amount, or erases a field.
- Steps 1 to 3 (part 1): two versions on one bridge; a sequence diagram of a rolling upgrade (v2 writes a row, v1 reads it one second later; forward and backward compatibility); a constant default (0.4 to 0.6 ms, the same file) against a volatile default (525 to 534 ms, a new file of 65 MB).
- Steps 4 to 6 (part 2): Ben reads the settings card into his old class and writes it back, and the language is gone; RolloutDemo: 41.2% lost at 90% v2, 1 - p^5; the tree update loses 0.0%, jsonb_set.
- Steps 7 to 9 (part 3): Knight Capital: one server of eight kept the old code, a reused flag ran Power Peg, more than $460 million in about 45 minutes; the fix that made it worse, 97 emails, the $12 million fine; a type change in place: refund 2 reads as 40 cents with no error.
- Steps 10 to 14 (part 4): a rename strands v1 (42703); expand (ADD COLUMN, v2 writes both columns in one statement); the backfill truck and IS DISTINCT FROM; a sequence diagram of payout 4 of the lab test (a stale row and the shadow read); switch the writes (NOT VALID, VALIDATE), contract last, Stripe's four steps.
- Steps 15 to 17 (part 5): a sequence diagram of the lock queue (A holds 8 s, B waits with ACCESS EXCLUSIVE, C waits behind B); the measured waits (ALTER 7.00 to 7.02 s, SELECT 6.01 to 6.06 s); lock_timeout = '2s' fails after 2.00 s and frees the reads.
- Steps 18 and 19: how to do it on your own computer; the return.
- The first fix that fails: change the bridge in place in one night (a rename, or a type change). Ben's insert fails with an undefined column error, or his 40 euros become 40 cents with no error.
- The turn: build the new bridge beside the old one (expand), let both maps work, copy the values after the last old map is gone (backfill), check with a shadow read, and take the old bridge down last (contract). Close the bridge only with a time limit.
- The real thing: the psql boxes (ADD COLUMN with two defaults, the refunds, the lock queue), RolloutDemo and its output, Payouts.kt (PayoutsV2.save, Migration.backfillBatch, prepareSwitchWrites, contract), ExpandContractTest, the Flyway files of the worked example, in code panels.
- The cost or the limit: one change becomes several releases and a backfill that can run for hours; the team must know what each version touches, and the database does not enforce the order; even a fast ALTER blocks each read while it waits for its lock.
- The return: the new bridge carries all the traffic, and the old one is gone. In your code, look for code that reads a whole JSON document into a class and writes it back, for each ALTER TABLE with no lock_timeout, and for a drop in the same release as the code change.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from enc03_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/flow/src"
LESSON = json.loads((ROOT / "content/lessons/enc-03.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + t.get("code", {}).get("run", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/enc/l03/Payouts.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/enc/l03/ExpandContractTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box5": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the measured runs of the lesson (brief/retrofit/enc-03.md, "Measured facts")
    "note": (ROOT / "brief/retrofit/enc-03.md").read_text().replace("`", ""),
    "task": "cd labs",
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


B_O, I_O, T_N = "bo", "io", "tn"
BASE = ["oldb", "ben", "ivy", "bar", "nina"]
NEW = BASE + ["newb"]
DOC_OK = {"doc": {"title": "settings", "rows": [{"label": "id"}, {"label": "name"}, {"label": "status"}]}}
DOC_LANG = {"doc": {"title": "settings", "rows": [{"label": "id"}, {"label": "name"}, {"label": "status"},
                                                  {"label": "lang", "mark": "ok"}]}}
DOC_GONE = {"doc": {"title": "settings", "rows": [{"label": "id"}, {"label": "name"}, {"label": "status"},
                                                  {"label": "lang", "mark": "bad"}]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the settings card of one shop (a JSON document in a jsonb column), in the place of the hourglass
things["doc"] = {"kind": "Form", "at": [-4, -13], "phone": None, "name": "Shop settings", "opts": DOC_OK["doc"]}

slots = dict(STAGE["slots"])
slots["left"] = {"wide": [-215, 100], "phone": [0, 98]}
slots["right"] = {"wide": [218, -72], "phone": [0, 129]}

SEQ_ROLL = seq(["Balancer", "Ivy, v2", "Ben, v1", "payouts"], [
    {"from": "Balancer", "to": "Ivy, v2", "label": "start v2 #1"},
    {"from": "Ivy, v2", "to": "Balancer", "label": "health check: ok", "kind": "reply"},
    {"from": "Balancer", "to": "Ben, v1", "label": "stop v1 #1"},
    {"from": "Balancer", "to": "Ivy, v2", "label": "a payout"},
    {"from": "Ivy, v2", "to": "payouts", "label": "write the row"},
    {"from": "Balancer", "to": "Ben, v1", "label": "1 s later"},
    {"from": "Ben, v1", "to": "payouts", "label": "read the same row"},
], label="A rolling upgrade: v2 starts, v1 stops, and v1 reads a row that v2 wrote one second before")

SEQ_STALE = seq(["Ivy", "Ben, v1", "payouts", "Backfill"], [
    {"from": "Ivy", "to": "payouts", "label": "v2: 5.00 and 500"},
    {"from": "Ben, v1", "to": "payouts", "label": "amount = 6.00"},
    {"from": "payouts", "to": "payouts", "label": "minor: 500"},
    {"from": "Ivy", "to": "payouts", "label": "v3: read both"},
    {"from": "payouts", "to": "Ivy", "label": "600 and 500", "kind": "reply"},
    {"from": "Ivy", "to": "Ivy", "label": "mismatch +1"},
    {"from": "Backfill", "to": "payouts", "label": "500 to 600"},
], label="Payout 4 of the lab test: v1 changes the old column, the new column goes stale, the shadow read counts it")

SEQ_LOCK = seq(["Session A", "Session B", "Session C", "payouts"], [
    {"from": "Session A", "to": "payouts", "label": "BEGIN; SELECT"},
    {"from": "Session A", "to": "Session A", "label": "pg_sleep(8)"},
    {"from": "Session B", "to": "payouts", "label": "ALTER: waits"},
    {"from": "Session C", "to": "payouts", "label": "SELECT: waits"},
    {"from": "Session A", "to": "payouts", "label": "COMMIT"},
    {"from": "payouts", "to": "Session B", "label": "lock, after 7 s", "kind": "reply"},
    {"from": "payouts", "to": "Session C", "label": "rows, after 6 s", "kind": "reply"},
], label="The lock queue: A holds the table, B waits for the strong lock, and C waits behind B")

STORY = {
    "slug": "enc-03", "lesson": "enc-03", "section": 0,
    "title": "Two maps on one bridge: rolling upgrades and migrations",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: two versions at once, over old rows
        {"part": 0, "title": "Nina must replace the bridge while traffic runs",
         "chips": ["A column in use: `amount`", "Old and new code at once", "A wrong step strands a driver"],
         "show": BASE,
         "beats": [
             {"say": "Your town crosses the river on one old bridge. Nina, the engineer, must replace it, and the traffic never stops.",
              "mark": ["oldb"]},
             {"say": "Ben drives with an old map, and Ivy drives with a new map. Both maps are on the road at once.",
              "mark": ["ben", "ivy"], "move": [[B_O, "req", 0], [I_O, "req", 500]]},
             {"say": "In the code, the old bridge is the column `amount` of the table `payouts`. It holds each payment to a shop, in euros.",
              "voice": "In the code, the old bridge is the column amount of the table payouts. It holds each payment to a shop, in euros.",
              "mark": ["oldb"], "notes": [["top", "old bridge: the column amount", "sand"]]},
             {"say": "Ben and Ivy are two versions of the payout program: v1 and v2.",
              "voice": "Ben and Ivy are two versions of the payout program: version one and version two.",
              "mark": ["ben", "ivy"], "notes": [["top", "the drivers: two versions", "sand"]]},
             {"say": "One wrong step strands a driver, or quietly writes a wrong amount. So when do the two maps meet?",
              "mark": ["nina"], "notes": [["top", "both maps on one bridge", "danger"]]},
         ]},
        {"part": 0, "title": "A rolling upgrade runs v1 and v2 together",
         "chips": ["Six instances behind a balancer", "v2 writes, v1 reads 1 s later", "Rollback: the same overlap"],
         "flat": {"svg": SEQ_ROLL},
         "beats": [
             {"say": "The payout program runs as six instances behind a load balancer. An instance is one copy of the program that runs.",
              "n": 0, "hi": ["p:Balancer"]},
             {"say": "A rolling upgrade starts one v2 instance and waits for its health check. Then it stops one v1 instance.",
              "voice": "A rolling upgrade starts one instance of version two and waits for its health check. Then it stops one instance of version one.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "It does this six times, so for some minutes both versions run. Ivy, on v2, writes a row.",
              "voice": "It does this six times, so for some minutes both versions run. Ivy, on version two, writes a row.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "One second later, Ben, on v1, reads the same row. Old code reads new rows: that is forward compatibility.",
              "voice": "One second later, Ben, on version one, reads the same row. Old code reads new rows: that is forward compatibility.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "New code also reads old rows, because each row keeps the shape that wrote it. That is backward compatibility.",
              "n": 7, "hi": ["p:payouts"]},
             {"say": "A canary release, a nightly batch job and a rollback make the overlap longer. A rollback is an upgrade in the other direction.",
              "n": 7},
         ]},
        {"part": 0, "title": "A constant default is instant; a volatile one rewrites",
         "chips": ["`ADD COLUMN` with a default", "0.4 to 0.6 ms against 525 to 534 ms", "No default changes a meaning"],
         "show": BASE,
         "code": {"title": "psql, 1,000,000 rows", "lines": cut("box1",
             " file  | size",
             " 17602 | 56 MB",
             "ALTER TABLE payouts ADD COLUMN currency",
             "  text NOT NULL DEFAULT 'EUR';",
             "Time: 0.642 ms",
             "...DEFAULT clock_timestamp();",
             "Time: 525.429 ms",
             " 17611 | 65 MB")},
         "beats": [
             {"say": "Nina starts small, with one new lane: a new column. The table has 1,000,000 rows, in a file of 56 MB.",
              "voice": "Nina starts small, with one new lane: a new column. The table has one million rows, in a file of fifty-six megabytes.",
              "mark": ["oldb"], "line": [0, 1], "notes": [["top", "1,000,000 rows, 56 MB", "plain"]]},
             {"say": "The first new column gets a constant default, the text `'EUR'`. Make a guess: does PostgreSQL write a new file?",
              "voice": "The first new column gets a constant default, the text E U R. Make a guess: does Postgres write a new file?",
              "mark": ["oldb"], "line": [2, 3]},
             {"say": "No, in three runs it took 0.4 to 0.6 ms, and the file stayed the same. PostgreSQL keeps the default in the metadata.",
              "voice": "No, in three runs it took zero point four to zero point six milliseconds, and the file stayed the same. Postgres keeps the default in the metadata.",
              "mark": ["oldb"], "line": [4], "notes": [["top", "constant: 0.4 to 0.6 ms", "mint"]]},
             {"say": "The second column gets a volatile default, `clock_timestamp()`. A volatile value changes on each call.",
              "voice": "The second column gets a volatile default, clock timestamp. A volatile value changes on each call.",
              "mark": ["oldb"], "line": [5]},
             {"say": "It took 525 to 534 ms, and the table moved to a new file of 65 MB. No default can turn euros into cents.",
              "voice": "It took five hundred twenty-five to five hundred thirty-four milliseconds, and the table got a new file of sixty-five megabytes. No default can turn euros into cents.",
              "mark": ["oldb"], "line": [6, 7], "notes": [["top", "volatile: a new file", "danger"]]},
         ]},
        # ================= part 2: old code saves a record back
        {"part": 1, "title": "Ben saves the settings back and drops the language",
         "chips": ["A v1 data class, read and written back", "An unknown field is ignored", "The language is gone, no log"],
         "show": BASE + ["doc"], "set": DOC_OK,
         "code": {"title": "RolloutDemo.kt, v1", "lines": cut("box2",
             "data class CustomerV1(val id: Int,",
             "  val name: String, val status: String)",
             "...FAIL_ON_UNKNOWN_PROPERTIES)",
             "fun dataClassTouch(stored: String,",
             "    status: String): String =",
             "  mapper.writeValueAsString(",
             "    mapper.readValue<CustomerV1>(stored)",
             "      .copy(status = status))")},
         "beats": [
             {"say": "Each shop also has a settings card: an id, a name and a status. In the code, it is a JSON document in a `jsonb` column.",
              "voice": "Each shop also has a settings card: an id, a name and a status. In the code, it is a J S O N document in a J S O N B column.",
              "mark": ["doc"], "notes": [["top", "settings card: a JSON document", "sand"]]},
             {"say": "Ivy, on v2, knows a new field: the language of the shop. She sets it to German.",
              "voice": "Ivy, on version two, knows a new field: the language of the shop. She sets it to German.",
              "mark": ["ivy"], "set": DOC_LANG, "move": [[I_O, "req", 0]], "notes": [["right", "Ivy sets the language", "plain"]]},
             {"say": "Then Ben, on v1, changes the status of that shop. His old class has no field for the language.",
              "voice": "Then Ben, on version one, changes the status of that shop. His old class has no field for the language.",
              "mark": ["ben"], "set": DOC_LANG, "line": [0, 1], "move": [[B_O, "req", 0]]},
             {"say": "The mapper ignores the unknown field, so the read passes. Ben copies the class with the new status and writes it back.",
              "mark": ["ben"], "set": DOC_LANG, "line": [2, 3, 4, 5, 6, 7]},
             {"say": "The class had no language, so the card has none now. The language is gone, and nothing logs it.",
              "mark": ["doc"], "set": DOC_GONE, "notes": [["top", "language gone, no log", "danger"]]},
         ]},
        {"part": 1, "title": "At 90% on v2, 41% of languages vanish",
         "chips": ["`RolloutDemo`: 1,000 shops", "Loss follows 1 - p^5", "41.2% lost at 90% v2"],
         "show": BASE + ["doc"], "set": DOC_GONE,
         "code": {"title": "Output of RolloutDemo", "lines": cut("box2",
             "v2 share   lost, data class   lost, tree",
             "     10%              100.0%          0.0%",
             "     50%               96.5%          0.0%",
             "     90%               41.2%          0.0%",
             "     99%                4.9%          0.0%",
             "    100%                0.0%          0.0%")},
         "beats": [
             {"say": "How much is lost? A shop sets its language on v2, and then it gets 5 status updates, each on a random instance.",
              "voice": "How much is lost? A shop sets its language on version two, and then it gets five status updates, each on a random instance.",
              "mark": ["doc"], "move": [[I_O, "req", 0], [B_O, "req", 600], [I_O, "req", 1200]]},
             {"say": "The language stays only if all 5 updates go to v2. With a share p of v2, that is p to the power of 5.",
              "voice": "The language stays only if all five updates go to version two. With a share p of version two, that is p to the power of five.",
              "mark": ["ivy"], "notes": [["top", "it stays with chance p^5", "plain"]]},
             {"say": "Make a guess: with 90% of the instances on v2, what share of the languages is lost?",
              "voice": "Make a guess: with ninety percent of the instances on version two, what share of the languages is lost?",
              "mark": ["ben"], "line": [0]},
             {"say": "The demo ran 1,000 shops. At 90% it lost 41.2%, and at 50% it lost 96.5%.",
              "voice": "The demo ran one thousand shops. At ninety percent it lost forty-one point two percent, and at fifty percent it lost ninety-six point five percent.",
              "mark": ["doc"], "line": [2, 3], "notes": [["top", "lost at 90% v2: 41.2%", "danger"]]},
             {"say": "The formula gives 41.0% and 96.9%. Two runs gave the same numbers, because the demo uses a fixed seed.",
              "voice": "The formula gives forty-one percent and ninety-six point nine percent. Two runs gave the same numbers, because the demo uses a fixed seed.",
              "mark": ["doc"], "line": [3]},
         ]},
        {"part": 1, "title": "Change one field, and keep the rest",
         "chips": ["Read a tree, put one field", "0.0% lost at each share", "Caches lose fields the same way"],
         "show": BASE + ["doc"], "set": DOC_LANG,
         "code": {"title": "RolloutDemo.kt, the tree", "lines": cut("box2 text",
             "fun treeTouch(stored: String,",
             "    status: String): String =",
             "  mapper.writeValueAsString(",
             "    (mapper.readTree(stored) as ObjectNode)",
             "      .put(\"status\", status))",
             "jsonb_set(doc, '{status}', '\"active\"')")},
         "beats": [
             {"say": "So Ben changes only the status, and he keeps the rest. He reads the card as a tree of fields, with no class.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "move": [[B_O, "req", 0]]},
             {"say": "He sets one field in the tree and writes the full tree back. The language stays on the card.",
              "mark": ["doc"], "line": [4], "notes": [["top", "language kept", "mint"]]},
             {"say": "With the tree code, the demo lost 0.0% at each share. A cache of whole v1 objects loses new fields too.",
              "voice": "With the tree code, the demo lost zero percent at each share. A cache of whole version one objects loses new fields too.",
              "mark": ["doc"], "notes": [["top", "tree code: 0.0% lost", "mint"]]},
             {"say": "In SQL, `jsonb_set` changes one key in the database. The code never holds the full document.",
              "voice": "In S Q L, J S O N B set changes one key in the database. The code never holds the full document.",
              "mark": ["doc"], "line": [5]},
             {"say": "Protobuf keeps unknown fields for you. But what if a field keeps its name and gets a new meaning?",
              "mark": ["nina"]},
         ]},
        # ================= part 3: Knight Capital, and a type change in place
        {"part": 2, "title": "One server of eight kept the old map",
         "chips": ["A reused flag", "Seven servers on RLP, one on Power Peg", "$460 million in about 45 minutes"],
         "show": BASE,
         "beats": [
             {"say": "In 2012, a stock firm, Knight Capital, sent orders to the exchanges from eight servers.",
              "voice": "In twenty twelve, a stock firm, Knight Capital, sent orders to the exchanges from eight servers.",
              "mark": ["oldb"], "notes": [["top", "Knight Capital: 8 servers", "plain"]]},
             {"say": "New code for a new program, RLP, reused a flag. Years before, the same flag switched on old code, Power Peg.",
              "voice": "New code for a new program, R L P, reused a flag. Years before, the same flag switched on old code, Power Peg.",
              "mark": ["ivy"], "notes": [["right", "the flag: now RLP", "plain"]]},
             {"say": "A technician did not copy the new code to one of the eight servers, and no second person checked. Like Ben, that server kept the old map.",
              "mark": ["ben"], "notes": [["left", "the flag: still Power Peg", "danger"]]},
             {"say": "On the first of August, orders came with the flag set. Seven servers ran the new code, and the eighth ran Power Peg.",
              "mark": ["ben"], "move": [[I_O, "req", 0], [B_O, "req", 400], [B_O, "req", 900], [B_O, "req", 1400]]},
             {"say": "It sent orders without end: 4 million executions for 212 orders. Knight lost more than $460 million in about 45 minutes.",
              "voice": "It sent orders without end: four million executions for two hundred twelve orders. Knight lost more than four hundred sixty million dollars in about forty-five minutes.",
              "mark": ["ben"], "move": [[B_O, "req", 0], [B_O, "req", 500], [B_O, "req", 1000]],
              "notes": [["top", "over $460 million lost", "danger"]]},
         ]},
        {"part": 2, "title": "A reused flag is a reused field number",
         "chips": ["The fix made it worse", "97 emails that nobody read", "Old code is still a reader"],
         "show": BASE,
         "beats": [
             {"say": "In one try to fix it, Knight removed the new code from the seven good servers. Then those servers ran Power Peg too.",
              "mark": ["ivy"], "notes": [["top", "the first fix fails", "danger"]]},
             {"say": "Before the market opened, 97 automatic emails said \"Power Peg disabled\". They were not alerts, and staff did not read them.",
              "voice": "Before the market opened, ninety-seven automatic emails said Power Peg disabled. They were not alerts, and staff did not read them.",
              "mark": ["bar"]},
             {"say": "The SEC, the market regulator of the United States, fined Knight $12 million.",
              "voice": "The S E C, the market regulator of the United States, fined Knight twelve million dollars.",
              "mark": ["nina"]},
             {"say": "Three points carry over to your code. A staged install is a fleet of mixed versions, and a reused flag is a reused field number.",
              "mark": ["ben", "ivy"], "notes": [["top", "new meaning, new name", "mint"]]},
             {"say": "And old code that can still run is a reader. You must stay compatible with it.",
              "mark": ["ben"]},
         ]},
        {"part": 2, "title": "A type change in place turns euros into cents",
         "chips": ["`ALTER COLUMN amount TYPE bigint`", "v1 still inserts 40.00", "40 euros stored as 40 cents"],
         "show": BASE,
         "code": {"title": "psql, the refunds", "lines": cut("box3",
             "CREATE TABLE refunds (id bigint PRIMARY KEY,",
             "INSERT INTO refunds VALUES (1, 40.00);",
             "ALTER TABLE refunds ALTER COLUMN amount",
             "  TYPE bigint USING (amount * 100)::bigint;",
             "INSERT INTO refunds VALUES (2, 40.00);",
             " id | amount",
             "  1 |   4000",
             "  2 |     40")},
         "beats": [
             {"say": "A table has the same trap. A refund of 40 euros sits in the table `refunds`.",
              "voice": "A table has the same trap. A refund of forty euros sits in the table refunds.",
              "mark": ["oldb"], "line": [0, 1]},
             {"say": "The migration of v2 changes the column in place, from euros to cents: each value times 100.",
              "voice": "The migration of version two changes the column in place, from euros to cents: each value times one hundred.",
              "mark": ["oldb"], "line": [2, 3], "notes": [["top", "same column, now cents", "plain"]]},
             {"say": "Then Ben, still on v1, inserts a refund of 40.00, as he always does. Make a guess: what does the table store?",
              "voice": "Then Ben, still on version one, inserts a refund of forty euros, as he always does. Make a guess: what does the table store?",
              "mark": ["ben"], "line": [4], "move": [[B_O, "req", 0]]},
             {"say": "Row 1 shows 4000 cents. Row 2 shows 40, which now means 40 cents.",
              "voice": "Row one shows four thousand cents. Row two shows forty, which now means forty cents.",
              "mark": ["oldb"], "line": [5, 6, 7], "notes": [["top", "refund 2: 40 cents", "danger"]]},
             {"say": "No statement failed, and no error came. So how can Nina change a bridge with no closed day?",
              "mark": ["nina"]},
         ]},
        # ================= part 4: expand, migrate, contract
        {"part": 3, "title": "A rename in one night strands Ben",
         "chips": ["`RENAME COLUMN amount`", "v1 insert: SQLSTATE 42703", "Downtime grows with the table"],
         "show": BASE,
         "code": {"title": "ExpandContractTest.kt", "lines": cut("test text",
             "ALTER TABLE payouts RENAME COLUMN amount",
             "  TO amount_minor",
             "assertThatThrownBy {",
             "  PayoutsV1.save(conn, 1, \"m\", 4000) }",
             "...sqlState).isEqualTo(\"42703\")",
             "...of relation ... does not exist")},
         "beats": [
             {"say": "Nina wants a new column, `amount_minor`: a whole number of cents. The plain way renames and converts the column in one night.",
              "voice": "Nina wants a new column, amount minor: a whole number of cents. The plain way renames and converts the column in one night.",
              "mark": ["oldb"], "line": [0, 1]},
             {"say": "The next morning, Ben, on v1, saves a payout with the old column name. It fails with an undefined column error.",
              "voice": "The next morning, Ben, on version one, saves a payout with the old column name. It fails with an undefined column error.",
              "mark": ["ben"], "line": [2, 3, 4, 5], "move": [[B_O, "req", 0]], "set": {"bar": {"open": False}},
              "notes": [["left", "undefined column: 42703", "danger"]]},
             {"say": "To stop the program first costs downtime, and the downtime grows with the table.",
              "mark": ["bar"], "set": {"bar": {"open": False}}},
             {"say": "Stripe wrote that at one second for each object, one hundred million objects take more than three years.",
              "mark": ["oldb"], "set": {"bar": {"open": False}}, "notes": [["top", "100 million objects: 3+ years", "plain"]]},
             {"say": "So Nina builds the new bridge beside the old one, and nobody stops.",
              "mark": ["newb"], "add": ["newb"]},
         ]},
        {"part": 3, "title": "Expand: the new bridge stands beside the old",
         "chips": ["`ADD COLUMN amount_minor bigint`", "v2 writes both columns", "v1 never names the new one"],
         "show": NEW,
         "code": {"title": "Payouts.kt", "lines": cut("sol",
             "ALTER TABLE payouts",
             "  ADD COLUMN amount_minor bigint",
             "INSERT INTO payouts (id, merchant, amount,",
             "  amount_minor) VALUES (?, ?, ?, ?)",
             "ON CONFLICT (id) DO UPDATE SET",
             "  amount = excluded.amount,",
             "  amount_minor = excluded.amount_minor")},
         "beats": [
             {"say": "Step one is the expand step. Nina adds the column `amount_minor` with no default, so only the metadata changes.",
              "voice": "Step one is the expand step. Nina adds the column amount minor with no default, so only the metadata changes.",
              "mark": ["newb"], "line": [0, 1], "notes": [["top", "expand: ADD COLUMN", "mint"]]},
             {"say": "The inserts of Ben do not name the new column, so they still work. His old map still finds the old bridge.",
              "mark": ["ben"], "move": [[B_O, "req", 0]]},
             {"say": "Step two: Ivy deploys v2. It writes both columns in one statement, and it still reads the old column.",
              "voice": "Step two: Ivy deploys version two. It writes both columns in one statement, and it still reads the old column.",
              "mark": ["ivy"], "line": [2, 3], "move": [[I_O, "req", 0]]},
             {"say": "One statement means that the two columns never disagree after a write of v2.",
              "voice": "One statement means that the two columns never disagree after a write of version two.",
              "mark": ["ivy"], "line": [4, 5, 6]},
             {"say": "Now the new bridge gets each new row. But who brings the old rows across?",
              "mark": ["newb"]},
         ]},
        {"part": 3, "title": "The truck copies old rows after v1 stops",
         "chips": ["`Migration.backfillBatch`", "Small batches, empty or different rows", "Too early leaves stale rows"],
         "show": NEW + ["truck"],
         "code": {"title": "Payouts.kt, the backfill", "lines": cut("sol",
             "UPDATE payouts SET amount_minor =",
             "  round(amount * 100)::bigint",
             "WHERE id IN (SELECT id FROM payouts",
             "  WHERE amount_minor IS DISTINCT FROM",
             "    round(amount * 100)::bigint",
             "  ORDER BY id LIMIT ?)")},
         "beats": [
             {"say": "Step three is the backfill. A truck copies each old value across, times 100, in small batches.",
              "voice": "Step three is the backfill. A truck copies each old value across, times one hundred, in small batches.",
              "mark": ["truck"], "line": [0, 1], "move": [[T_N, "write", 0], [T_N, "write", 800]],
              "notes": [["top", "the truck: the backfill", "sand"]]},
             {"say": "Each batch is one short transaction, so its row locks stay few, and the service runs on.",
              "mark": ["truck"], "line": [5], "move": [[T_N, "write", 0]]},
             {"say": "A batch takes the rows where the new value is empty or different. `IS DISTINCT FROM` is true for both.",
              "voice": "A batch takes the rows where the new value is empty or different. Is distinct from is true for both.",
              "mark": ["newb"], "line": [2, 3, 4]},
             {"say": "Ben can still change the old column of a row that Ivy wrote. So the truck waits until the last v1 instance stops.",
              "voice": "Ben can still change the old column of a row that Ivy wrote. So the truck waits until the last old instance stops.",
              "mark": ["ben"], "move": [[B_O, "req", 0]], "notes": [["left", "v1 still writes amount", "danger"]]},
             {"say": "Make a guess: what goes wrong with a row if the truck starts too early?",
              "mark": ["truck"]},
         ]},
        {"part": 3, "title": "A shadow read catches the stale row",
         "chips": ["Payout 4 of the lab test", "v1 changes only `amount`", "v3 counts each difference"],
         "flat": {"svg": SEQ_STALE},
         "beats": [
             {"say": "Here is payout 4 of the lab test. Ivy, on v2, writes 5 euros to both columns: 5.00 and 500 cents.",
              "voice": "Here is payout four of the lab test. Ivy, on version two, writes five euros to both columns: five euros and five hundred cents.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then Ben, on v1, changes the amount to 6.00. He does not know the new column, so it stays at 500.",
              "voice": "Then Ben, on version one, changes the amount to six euros. He does not know the new column, so it stays at five hundred.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Now the two bridges disagree. A backfill that ran before this write never sees it, and the row is stale.",
              "n": 3, "hi": ["m2"]},
             {"say": "Step four: Ivy deploys v3, which reads the new column and checks the old one. That check is a shadow read, and it counts each difference.",
              "voice": "Step four: Ivy deploys version three, which reads the new column and checks the old one. That check is a shadow read, and it counts each difference.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "A later backfill fixes the row, because its query finds different rows, and not only empty ones.",
              "voice": "A later backfill fixes the row, because its query finds different rows, and not only empty ones.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 3, "title": "Switch the writes, then take the old bridge down",
         "chips": ["`NOT VALID`, then `VALIDATE`", "Contract: `DROP COLUMN amount` last", "A drop too early breaks v3"],
         "show": NEW,
         "code": {"title": "Payouts.kt, the last migrations", "lines": cut("sol",
             "ALTER TABLE payouts ALTER COLUMN amount",
             "  DROP NOT NULL",
             "ADD CONSTRAINT payouts_amount_minor_not_null",
             "  NOT NULL amount_minor NOT VALID",
             "VALIDATE CONSTRAINT",
             "  payouts_amount_minor_not_null",
             "ALTER TABLE payouts DROP COLUMN amount")},
         "beats": [
             {"say": "Step five: Nina lets the old column be empty, and she makes the new column required. Then v4 writes only `amount_minor`.",
              "voice": "Step five: Nina lets the old column be empty, and she makes the new column required. Then version four writes only amount minor.",
              "mark": ["newb"], "line": [0, 1, 2, 3]},
             {"say": "The new rule goes in as `NOT VALID`. A second command checks the old rows later, with a weak lock, so reads and writes go on.",
              "voice": "The new rule goes in as not valid. A second command checks the old rows later, with a weak lock, so reads and writes go on.",
              "mark": ["newb"], "line": [2, 3, 4, 5]},
             {"say": "Last comes the contract step. When no version in use names `amount`, Nina drops it, and the old bridge comes down.",
              "voice": "Last comes the contract step. When no version in use names the old column, Nina drops it, and the old bridge comes down.",
              "mark": ["nina"], "dim": ["oldb", "ben"], "line": [6], "notes": [["top", "contract: drop it last", "mint"]]},
             {"say": "The usual mistake is a drop in the same release as v4. Each write of an old instance then fails, and a rollback is no longer possible.",
              "voice": "The usual mistake is a drop in the same release as version four. Each write of an old instance then fails, and a rollback is no longer possible.",
              "mark": ["ivy"], "line": [6], "notes": [["top", "drop one release later", "danger"]]},
             {"say": "In 2017, Stripe moved its subscriptions in four steps: dual writes, reads, writes, then removal of old data.",
              "voice": "In twenty seventeen, Stripe moved its subscriptions in four steps: dual writes, reads, writes, then removal of old data.",
              "mark": ["nina"]},
         ]},
        # ================= part 5: the lock queue
        {"part": 4, "title": "Even an instant ALTER waits for its lock",
         "chips": ["`ACCESS EXCLUSIVE` for each `ALTER`", "B waits for A, C waits for B", "A plain read stops"],
         "flat": {"svg": SEQ_LOCK},
         "beats": [
             {"say": "Each `ALTER TABLE` needs the bridge alone. In PostgreSQL, it takes the strongest lock, `ACCESS EXCLUSIVE`.",
              "voice": "Each alter table needs the bridge alone. In Postgres, it takes the strongest lock, access exclusive.",
              "n": 0, "hi": ["p:payouts"]},
             {"say": "Session A opens a transaction and reads the table. It stays open for 8 seconds, like a slow truck on the bridge.",
              "voice": "Session A opens a transaction and reads the table. It stays open for eight seconds, like a slow truck on the bridge.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "One second later, session B runs the fast `ADD COLUMN`. It waits for A.",
              "voice": "One second later, session B runs the fast add column. It waits for A.",
              "n": 3, "hi": ["m2"]},
             {"say": "Then session C wants only to read row 42. Make a guess: does C wait?",
              "voice": "Then session C wants only to read row forty-two. Make a guess: does C wait?",
              "n": 4, "hi": ["m3"]},
             {"say": "Yes: A and C need only a weak lock, but B asked first. PostgreSQL gives locks in order.",
              "voice": "Yes: A and C need only a weak lock, but B asked first. Postgres gives locks in order.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
         ]},
        {"part": 4, "title": "A plain read waited six seconds behind the ALTER",
         "chips": ["`pg_stat_activity`: wait type `Lock`", "ALTER 7.00 to 7.02 s", "SELECT 6.01 to 6.06 s"],
         "show": NEW + ["glass"], "set": {"bar": {"open": False}},
         "code": {"title": "psql, three sessions", "lines": cut("box5",
             " pid | state  |  wait   |",
             " 273 | active | Timeout | SELECT pg_sleep...",
             " 282 | active | Lock    | ALTER TABLE...",
             " 297 | active | Lock    | SELECT amount...",
             "Time: 7017.145 ms",
             "Time: 6060.156 ms")},
         "beats": [
             {"say": "Back at the river. The crew needs the bridge alone for less than 1 ms, so the bar comes down.",
              "voice": "Back at the river. The crew needs the bridge alone for less than one millisecond, so the bar comes down.",
              "mark": ["bar"], "notes": [["top", "the crew: the ALTER", "sand"]]},
             {"say": "But a slow truck holds the bridge for 8 seconds, so the crew waits.",
              "voice": "But a slow truck holds the bridge for eight seconds, so the crew waits.",
              "mark": ["glass"], "line": [1], "notes": [["top", "session A: 8 s", "plain"]]},
             {"say": "Ben only wants to cross, and he waits behind the crew. The view `pg_stat_activity` shows B and C with the wait type `Lock`.",
              "voice": "Ben only wants to cross, and he waits behind the crew. The view P G stat activity shows B and C with the wait type lock.",
              "mark": ["ben"], "line": [0, 2, 3], "move": [[B_O, "req", 0]]},
             {"say": "In three runs, the ALTER took 7.00 to 7.02 seconds. The plain read took 6.01 to 6.06 seconds.",
              "voice": "In three runs, the alter took seven to seven point zero two seconds. The plain read took six point zero one to six point zero six seconds.",
              "mark": ["ben"], "line": [4, 5], "notes": [["top", "the read waited 6 s", "danger"]]},
             {"say": "Without session A, the same kind of ALTER took less than 1 ms. The wait for the lock stops each read, and not the work.",
              "voice": "Without session A, the same kind of alter took less than one millisecond. The wait for the lock stops each read, and not the work.",
              "mark": ["bar"]},
         ]},
        {"part": 4, "title": "A two-second lock timeout frees the queue",
         "chips": ["`SET lock_timeout = '2s'`", "The ALTER fails after 2.00 s", "Several releases, hours of backfill"],
         "show": NEW + ["glass"], "set": {"bar": {"open": False}},
         "code": {"title": "psql, then a Flyway file", "lines": cut("text box5 worked",
             "SET lock_timeout = '2s';",
             "ALTER TABLE payouts",
             "  ADD COLUMN fee_minor bigint;",
             "ERROR:  canceling statement due to",
             "  lock timeout",
             "-- V3__payouts_expand.sql",
             "SET LOCAL lock_timeout = '5s';")},
         "beats": [
             {"say": "So the crew sets a time limit. In the code, `SET lock_timeout = '2s'` runs before the ALTER.",
              "voice": "So the crew sets a time limit. In the code, set lock timeout to two seconds runs before the alter.",
              "mark": ["bar"], "line": [0, 1, 2]},
             {"say": "In each of three runs, the ALTER failed after 2.00 seconds: the lock timeout canceled it.",
              "voice": "In each of three runs, the alter failed after two seconds: the lock timeout canceled it.",
              "mark": ["glass"], "line": [3, 4], "notes": [["top", "it fails after 2.00 s", "mint"]]},
             {"say": "The crew steps back, and the reads behind it go on. The migration can retry later.",
              "mark": ["ben"], "set": {"bar": {"open": True}}, "remove": ["glass"], "move": [[B_O, "req", 0], [I_O, "req", 400]]},
             {"say": "In a Flyway file, `SET LOCAL` keeps the timeout inside the transaction of the migration.",
              "voice": "In a Flyway file, set local keeps the timeout inside the transaction of the migration.",
              "mark": ["nina"], "set": {"bar": {"open": True}}, "remove": ["glass"], "line": [5, 6]},
             {"say": "The method has a cost: several releases, and a backfill that can run for hours. The database does not enforce the order.",
              "mark": ["nina"], "set": {"bar": {"open": True}}, "remove": ["glass"],
              "notes": [["top", "the team keeps the order", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "12 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box1 box2",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "./gradlew :flow:test --tests 'sfz.enc.l03.*'",
             "12 completed, 12 failed",
             "flow/src/main/kotlin/sfz/enc/l03/FieldLoss.kt",
             "flow/src/main/kotlin/sfz/enc/l03/Payouts.kt",
             "./gradlew :flow:test --tests 'sfz.enc.l03.*'",
             "ExpandContract 6, FieldLoss 6, 0 failures",
             "./gradlew -q :flow:demo",
             "  -Pmain=sfz.enc.l03.demo.RolloutDemoKt",
             "     90%               41.2%          0.0%")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker.",
              "line": [0, 1]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 12 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all twelve tests failed at first.",
              "line": [2, 3]},
             {"say": "Write the tree update in `FieldLoss.kt`. Then write the expand, the dual write, the backfill and the contract in `Payouts.kt`.",
              "voice": "Write the tree update in field loss dot K T. Then write the expand, the dual write, the backfill and the contract in payouts dot K T.",
              "line": [4, 5]},
             {"say": "Run the tests again. With the reference answer, all 12 passed: 6 for field loss and 6 for expand and contract.",
              "voice": "Run the tests again. With the reference answer, all twelve passed: six for field loss and six for expand and contract.",
              "line": [6, 7]},
             {"say": "Last, run the rollout demo, and find the loss at 90%: 41.2%.",
              "voice": "Last, run the rollout demo, and find the loss at ninety percent: forty-one point two percent.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The new bridge carries all the traffic",
         "chips": ["Expand, migrate, contract", "A lock timeout on each `ALTER`", "A drop in the same release"],
         "show": NEW, "links": {B_O: "hide", I_O: "hide"},
         "code": {"title": "Flyway, worked example", "lines": cut("worked",
             "-- V3__payouts_expand.sql",
             "SET LOCAL lock_timeout = '5s';",
             "ALTER TABLE payouts ADD COLUMN amount_minor",
             "-- V7__payouts_contract.sql",
             "SET LOCAL lock_timeout = '5s';",
             "ALTER TABLE payouts DROP COLUMN amount;")},
         "beats": [
             {"say": "Months later, the new bridge carries all the traffic, and the old bridge is gone. No driver got an error, and each amount is correct.",
              "mark": ["newb"], "dim": ["oldb"], "notes": [["top", "the new bridge: amount_minor", "mint"]]},
             {"say": "Before each migration, ask which version in use reads or writes each column that it changes.",
              "mark": ["nina"], "dim": ["oldb"]},
             {"say": "In your code, look for a read of a JSON document into a class, with a write back.",
              "voice": "In your code, look for a read of a J S O N document into a class, with a write back.",
              "mark": ["ben"], "dim": ["oldb"]},
             {"say": "Look for each `ALTER TABLE` on a busy table with no lock timeout.",
              "voice": "Look for each alter table on a busy table with no lock timeout.",
              "mark": ["bar"], "dim": ["oldb"], "line": [0, 1, 2]},
             {"say": "And ship each drop one release after the last code that names the column.",
              "mark": ["newb"], "dim": ["oldb"], "line": [3, 4, 5], "notes": [["top", "drop one release later", "mint"]]},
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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "rolling", "meaning"}:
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
    out = ROOT / "content/story/enc-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
