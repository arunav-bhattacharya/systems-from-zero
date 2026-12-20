#!/usr/bin/env python3
"""The story video of model-08, "Graph stores with Neo4j": writes content/story/model-08.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/model08_stage.py): the same fraud room, the same pinboard, the same
people, and it plays alone.

The plan:
- The place: the fraud room of your payment service at 09:12. The team flags account A-3101 and wants each account that shares a phone or a device with it, up to three steps away.
- The people: Leo keeps the links in a table (account_identifier). Mia keeps a pinboard: a photo for each account, phone and device, and a string for each link.
- The stake: in the table, each step costs two index lookups and a self join, and the planner guesses worse at each join. A walk with no bound pulls innocent customers into the ring.
- Steps 1 to 3 (part 1): the flagged account; the table pays two lookups and a self join per step (the recursive CTE, 8 accounts); the pinboard follows a string, and Neo4j reads the next record (Expand(All) with no index); the fan-out stays.
- Steps 4 to 6 (part 2): a photo is a node, a string is a relationship with a type, a direction and properties; Cypher draws the pattern; direction matters; CREATE and MERGE; a fact about three things needs a node; GQL of 2024.
- Steps 7 to 9 (part 3): the quantified path pattern {1,3}; 2, 2, then 14 paths, 8 accounts; the kiosk at step 3; a money cycle of 3 to 6 transfers, 7 rows for 2 cycles; the old * syntax.
- Steps 10 to 13 (part 4): with no index, the start reads each account (44 hits); the list by the door, a uniqueness constraint, finds the start (19 hits, a sequence of the plan); the kiosk is a supernode, and three ways out; a graph is a second copy, not the ledger.
- Steps 14 and 15: how to do it on your own computer; the return.
- The first fix that fails: a walk with no bound and no filter. At step 3, one kiosk brings in four more customers, and 2 paths become 14.
- The turn: the list by the door finds the first photo, and each walk gets a bound and a filter for the busy node.
- The real thing: the Cypher queries of the boxes and their output, the PROFILE plans, the recursive CTE, and ring.cypher and money-cycles.cypher of the lab, in code panels.
- The cost or the limit: the fan-out stays in both designs; the database sees only the strings that the walk follows; a GROUP BY report fits a table, not a graph.
- The return: the next morning A-3101 is flagged again, and the walk has a bound and skips the kiosk. In your code, look for a walk with no upper bound and a start with no constraint.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model08_stage import STAGE          # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m08")
LESSON = json.loads((ROOT / "content/lessons/model-08.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "lab": "\n".join(f.read_text() for f in sorted((LAB / "solution/resources/sfz/model/l08").glob("*.cypher"))),
    "test": (LAB / "test/kotlin/sfz/model/l08/FraudGraphTest.kt").read_text(),
    **{f"box{i + 1}": _try_text(i) for i in range(4)},
    "compare": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"] + "\n" + LESSON["compare"]["note"],
    "worked": "\n".join(s["say"] + "\n" + s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.out"):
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


BASE = ["s", "p", "d", "a2", "x", "a3", "k", "list", "table", "leo", "mia"]
STEP1 = [["sp", "req", 0], ["sd", "req", 0], ["pa", "req", 700], ["da", "req", 700]]

things = json.loads(json.dumps(STAGE["things"]))

SEQ_PLAN = seq(["List by the door", "A-3101", "P-0177, D-77", "A-3102"], [
    {"from": "List by the door", "to": "A-3101", "label": "index seek: 2 hits"},
    {"from": "A-3101", "to": "P-0177, D-77", "label": "Expand(All): 5 hits"},
    {"from": "P-0177, D-77", "to": "A-3102", "label": "Expand(All): 6 hits"},
    {"from": "A-3102", "to": "A-3101", "label": "Filter: 2 rows out", "kind": "reply"},
], label="The plan of one step, read from the bottom up: an index seek, two expands along USES, a filter")

STORY = {
    "slug": "model-08", "lesson": "model-08", "section": 0,
    "title": "A finger on one photo: walks through a graph store",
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
        # ================= part 1: two lookups per step in a table, one string on the board
        {"part": 0, "title": "At 09:12, the fraud team flags one account",
         "chips": ["Flagged: `A-3101`", "Shared phones and devices", "Up to three steps away"],
         "show": BASE,
         "beats": [
             {"say": "This is the fraud room of your payment service. At 09:12, the team flags account `A-3101`.",
              "voice": "This is the fraud room of your payment service. At nine twelve, the team flags account A three thousand one hundred one.",
              "mark": ["s"], "notes": [["top", "flagged at 09:12", "sand"]]},
             {"say": "People who cheat together often share phones. So which accounts share a phone or a device with it?",
              "mark": ["p", "d"]},
             {"say": "The team also wants the accounts behind those accounts, up to three steps away.",
              "mark": ["a2", "a3"], "notes": [["top", "up to three steps", "sand"]]},
             {"say": "Leo keeps the links in a table. Mia keeps a pinboard of photos and strings.",
              "mark": ["leo", "mia"], "notes": [["left", "Leo: a table", "sand"], ["right", "Mia: a pinboard", "sand"]]},
         ]},
        {"part": 0, "title": "In a table, each step costs two lookups",
         "chips": ["`account_identifier`, two indexes", "A self join per step", "Each join guesses worse"],
         "show": BASE,
         "code": {"title": "PostgreSQL: the recursive CTE", "lines": cut("compare",
             "WITH RECURSIVE ring(account_id, steps,",
             "  SELECT 'A-3101'::text, 0, ARRAY['A-3101']",
             "UNION ALL",
             "JOIN account_identifier a ON a.account_id",
             "  = r.account_id",
             "JOIN account_identifier b ON b.identifier_id",
             "  = a.identifier_id",
             "WHERE r.steps < 3")},
         "beats": [
             {"say": "Leo's table has one row for each link: this account used this device or phone. Each column has an index.",
              "mark": ["table"], "notes": [["left", "one row per link", "plain"]]},
             {"say": "One step crosses the table two times. First, the index on the account gives the identifiers of the account.",
              "mark": ["table"], "line": [3, 4], "notes": [["left", "lookup 1: my phones", "plain"]]},
             {"say": "Then the index on the identifier gives the other accounts of each identifier. That is a join of the table with itself.",
              "mark": ["table"], "line": [5, 6], "notes": [["left", "lookup 2: their accounts", "plain"]]},
             {"say": "Three steps are six joins, and the planner must guess the rows of each join. Each join makes the guess worse.",
              "mark": ["leo"], "line": [7], "notes": [["left", "six joins, worse guesses", "danger"]]},
             {"say": "Leo writes the walk as a recursive query. On PostgreSQL eighteen, it returned eight accounts.",
              "mark": ["leo"], "line": [0, 1, 2], "notes": [["left", "8 accounts", "plain"]]},
         ]},
        {"part": 0, "title": "On the pinboard, a finger follows the strings",
         "chips": ["A step reads the next record", "`Expand(All)` uses no index", "The fan-out stays"],
         "show": BASE,
         "code": {"title": "in cypher-shell", "lines": cut("box1",
             "MATCH (f:Account {id: 'A-3101'})",
             "  -[:USES]->(x)<-[:USES]-(other:Account)",
             "RETURN other.id AS account, x.id AS via;",
             "| \"A-3102\" | \"P-0177\" |",
             "| \"A-3102\" | \"D-77\"   |",
             "2 rows")},
         "beats": [
             {"say": "Mia's pinboard has a photo for each account and each phone. A string goes from each account to each of its phones.",
              "mark": ["mia"], "notes": [["right", "a photo per thing", "sand"]]},
             {"say": "To take one step, Mia puts a finger on the flagged photo and follows its strings. She never searches the board.",
              "mark": ["s"], "move": [["sp", "req", 0], ["sd", "req", 0]]},
             {"say": "Neo4j stores each node with its relationships, so a step reads the next record. This query takes one step.",
              "voice": "Neo four J stores each node with its relationships, so a step reads the next record. This query takes one step.",
              "mark": ["s"], "line": [0, 1, 2], "move": STEP1},
             {"say": "It returns two rows: one account, reached through one phone and through one device.",
              "voice": "It returns two rows: account A three thousand one hundred two, reached through one phone and through one device.",
              "mark": ["a2"], "line": [3, 4, 5], "notes": [["top", "1 account, 2 paths", "plain"]]},
             {"say": "In the plan, an index finds only the start. The two steps that follow the strings use no index.",
              "mark": ["p", "d"], "notes": [["top", "the steps: no index", "mint"]]},
             {"say": "But the fan-out stays: both designs pay for each path that they explore. A graph changes the price of one step.",
              "mark": ["mia"], "notes": [["top", "each path still costs", "danger"]]},
         ]},
        # ================= part 2: the photo, the string, and the drawing of a query
        {"part": 1, "title": "A photo is a node, a string a relationship",
         "chips": ["Labels and properties", "A type and a direction", "`MATCH (a)-[:USES]->(x)`"],
         "show": BASE,
         "code": {"title": "in cypher-shell", "lines": cut("box2",
             "MATCH (a:Account {id: 'A-1001'})",
             "  -[:USES]->(x)",
             "RETURN labels(x)[0] AS kind, x.id AS id",
             "| \"Device\" | \"D-11\"    |",
             "| \"Device\" | \"D-KIOSK\" |",
             "| \"Phone\"  | \"P-0111\"  |")},
         "beats": [
             {"say": "On the board, a photo is a node: an account, a device or a phone. A node has labels, such as Account, and properties, such as its id.",
              "voice": "On the board, a photo is a node: an account, a device or a phone. A node has labels and properties, such as its ID.",
              "mark": ["s", "p"], "notes": [["top", "a photo: a node", "sand"]]},
             {"say": "A string is a relationship. It joins exactly two nodes, and it has one type, such as USES, and a direction.",
              "voice": "A string is a relationship. It joins exactly two nodes, and it has one type, such as uses, and a direction.",
              "mark": ["s", "p"], "move": [["sp", "req", 0]], "notes": [["top", "a string: a relationship", "sand"]]},
             {"say": "This shape is the property graph. Cypher draws it in text: round brackets are nodes, and an arrow is a relationship.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "`MATCH` finds each place where the drawing fits. Here it finds the three identifiers that one customer uses.",
              "voice": "Match finds each place where the drawing fits. Here it finds the three identifiers that one customer uses.",
              "mark": ["k"], "line": [2, 3, 4, 5], "notes": [["top", "two devices, one phone", "plain"]]},
         ]},
        {"part": 1, "title": "A string can carry an amount and a direction",
         "chips": ["`t.amountMinor >= 90000`", "Three large transfers", "The arrow decides the sender"],
         "show": BASE,
         "code": {"title": "in cypher-shell", "lines": cut("box2",
             "MATCH (from:Account)-[t:TRANSFERRED_TO]->",
             "  (to:Account)",
             "WHERE t.amountMinor >= 90000",
             "| \"A-3101\" | \"A-3103\" | 95000       |",
             "| \"A-3103\" | \"A-3104\" | 94000       |",
             "| \"A-3104\" | \"A-3101\" | 93000       |",
             "<-[t:TRANSFERRED_TO]-(sender)",
             "| \"A-2002\" | 1500        |")},
         "beats": [
             {"say": "A relationship has properties too. A transfer string carries the amount in cents.",
              "mark": ["s"], "line": [0, 1]},
             {"say": "Mia asks for each transfer of nine hundred or more. Make a guess: what do the three answers have in common?",
              "mark": ["mia"], "line": [2]},
             {"say": "The first transfer is nine hundred fifty, from the flagged account. The three transfers form a ring, back to the start.",
              "mark": ["s", "a3"], "line": [3, 4, 5], "notes": [["top", "three transfers: a ring", "danger"]]},
             {"say": "Direction matters: with the arrow turned round, the query finds who paid an account. Only two accounts paid that one.",
              "mark": ["mia"], "line": [6, 7], "notes": [["top", "the arrow: who paid", "plain"]]},
         ]},
        {"part": 1, "title": "CREATE writes a pattern, MERGE finds or creates",
         "chips": ["`CREATE` and `MERGE`", "One login sent two times: 1 link", "GQL: an ISO standard of 2024"],
         "show": BASE,
         "code": {"title": "in cypher-shell", "lines": cut("box2 worked",
             "CREATE (a)-[t:TRANSFERRED_TO",
             "  {amountMinor: 2500}]->(b)",
             "Created 1 relationship, set 1 property",
             "MERGE (a:Account {id: $accountId})",
             "MERGE (d:Device {id: $deviceId})",
             "MERGE (a)-[u:USES]->(d)",
             "// links: 1")},
         "beats": [
             {"say": "`CREATE` writes a pattern. Mia adds one transfer, and Neo4j reports one new relationship.",
              "voice": "Create writes a pattern. Mia adds one transfer, and Neo four J reports one new relationship.",
              "mark": ["mia"], "line": [0, 1, 2]},
             {"say": "`MERGE` finds a pattern, or creates it when it is missing. The same login, sent two times, gave one link.",
              "voice": "Merge finds a pattern, or creates it when it is absent. The same login, sent two times, gave one link.",
              "mark": ["s", "d"], "line": [3, 4, 5, 6], "move": [["sd", "req", 0]], "notes": [["top", "two sends, one link", "mint"]]},
             {"say": "A relationship joins exactly two nodes. So a fact about three things, such as a card at a shop through one reader, needs its own node.",
              "voice": "A relationship joins exactly two nodes. So a fact about three things, such as a card, a shop and a reader, needs a node.",
              "mark": ["x"], "notes": [["top", "three things: one node", "plain"]]},
             {"say": "A new label needs no migration. Add card nodes, and each old query still runs.",
              "mark": ["mia"]},
             {"say": "G Q L, the standard graph language, came out in twenty twenty-four. Cypher supports most of its mandatory features.",
              "mark": ["mia"], "notes": [["top", "GQL: ISO, 2024", "sand"]]},
         ]},
        # ================= part 3: the repeated step, and the kiosk at step 3
        {"part": 2, "title": "One step, repeated one to three times",
         "chips": ["A quantified path pattern", "`{1,3}` after the step", "`x` becomes a list"],
         "show": BASE,
         "code": {"title": "Neo4j: the walk of up to three steps", "lines": cut("compare",
             "MATCH (start:Account {id: 'A-3101'})",
             "  ((:Account)-[:USES]->(x)<-[:USES]-",
             "    (:Account)){1,3}",
             "  (other:Account)",
             "WHERE other <> start",
             "RETURN other.id AS account,",
             "  min(size(x)) AS steps")},
         "beats": [
             {"say": "Now Mia repeats the step. Cypher puts one step in brackets, then the number of repeats: one to three.",
              "mark": ["mia"], "line": [1, 2], "notes": [["top", "the step, then {1,3}", "plain"]]},
             {"say": "In the code, this is a quantified path pattern. The start fills the first account of the first repeat.",
              "mark": ["s"], "line": [0, 1]},
             {"say": "The name `x` inside the brackets becomes a list, with one entry for each repeat. So its size is the number of steps.",
              "voice": "The name X inside the brackets becomes a list, with one entry for each repeat. So its size is the number of steps.",
              "mark": ["p", "d"], "line": [5, 6]},
             {"say": "Leo's recursive query needs a start row, two joins, a path array and a counter. Cypher draws one step and says how often.",
              "mark": ["leo"], "notes": [["left", "same walk, less text", "plain"]]},
         ]},
        {"part": 2, "title": "At step three, two paths become fourteen",
         "chips": ["2, 2, then 14 paths", "8 accounts, as in SQL", "One store kiosk"],
         "show": BASE,
         "code": {"title": "in cypher-shell, query 1", "lines": cut("box3",
             "RETURN size(x) AS steps, count(*) AS paths,",
             "  count(DISTINCT other) AS accounts",
             "| steps | paths | accounts |",
             "| 1     | 2     | 1        |",
             "| 2     | 2     | 1        |",
             "| 3     | 14    | 6        |")},
         "beats": [
             {"say": "Mia counts the paths at each step. Step one reaches one account along two paths, through a phone and a device.",
              "mark": ["a2"], "line": [0, 1, 3], "move": STEP1, "notes": [["top", "step 1: 2 paths", "plain"]]},
             {"say": "Step two reaches one more account, again along two paths. Make a guess: how many paths does step three give?",
              "mark": ["a3"], "line": [4], "move": [["ax", "req", 0], ["xa", "req", 700]], "notes": [["top", "step 2: 2 paths", "plain"]]},
             {"say": "Step three gives fourteen paths to six accounts.",
              "mark": ["k"], "line": [5], "move": [["ak", "heavy", 0]], "notes": [["top", "step 3: 14 paths", "danger"]]},
             {"say": "The third account also used a store kiosk, and four other customers signed in at that kiosk.",
              "mark": ["k"], "move": [["ak", "heavy", 0]], "notes": [["right", "4 more customers", "danger"]]},
             {"say": "The walk returns eight accounts, the same eight as Leo's recursive query. Neither design stops the kiosk.",
              "mark": ["leo", "mia"], "notes": [["top", "8 accounts in both", "plain"]]},
         ]},
        {"part": 2, "title": "Money that comes back is a cycle",
         "chips": ["3 to 6 transfers back to the start", "7 rows for 2 cycles", "Old syntax: `*3..6`"],
         "show": BASE,
         "code": {"title": "in cypher-shell, and money-cycles.cypher", "lines": cut("box3 lab text",
             "MATCH p = (a:Account)",
             "  -[:TRANSFERRED_TO]->{3,6}(a)",
             "[\"A-3101\", \"A-3103\", \"A-3104\", \"A-3101\"]",
             "[\"A-3103\", \"A-3104\", \"A-3101\", \"A-3103\"]",
             "[\"A-3104\", \"A-3101\", \"A-3103\", \"A-3104\"]",
             "WHERE all(n IN nodes(p) WHERE a.id <= n.id)",
             "-[:TRANSFERRED_TO*3..6]->")},
         "beats": [
             {"say": "When the repeated piece is one relationship, the count goes on the relationship. Here: three to six transfers that end at the start.",
              "mark": ["s"], "line": [0, 1]},
             {"say": "In one match, Cypher never follows one relationship two times, also in the other direction.",
              "mark": ["mia"], "line": [1]},
             {"say": "The query returned seven rows for two cycles. A cycle has no first node, so each account starts one copy.",
              "mark": ["s", "a3"], "line": [2, 3, 4], "notes": [["top", "7 rows, 2 cycles", "danger"]]},
             {"say": "The lab keeps the copy that starts at the smallest id.",
              "voice": "The lab keeps the copy that starts at the smallest ID.",
              "mark": ["mia"], "line": [5], "notes": [["top", "one copy per cycle", "mint"]]},
             {"say": "Older code writes the repeat with a star. It still runs, but it is not standard, and it takes no filter inside the repeat.",
              "mark": ["leo"], "line": [6]},
         ]},
        # ================= part 4: the list by the door, and the busy kiosk
        {"part": 3, "title": "With no index, the start reads each account",
         "chips": ["`PROFILE`: rows and hits", "`NodeByLabelScan`: 14 hits", "44 hits in all"],
         "show": BASE,
         "code": {"title": "PROFILE, read from the bottom up", "lines": cut("box4",
             "PROFILE MATCH (f:Account {id: 'A-3101'})",
             "+Expand(All)     | (f)-[anon_0:USES]->(x)",
             "|    2 |       5 |",
             "+Filter          | f.id = $autostring_0",
             "|    1 |      13 |",
             "+NodeByLabelScan | f:Account",
             "|   13 |      14 |",
             "Total database accesses: 44")},
         "beats": [
             {"say": "Where does each walk start? `PROFILE` runs the query and shows each step of its plan, with its rows and its database hits.",
              "voice": "Where does each walk start? Profile runs the query and shows each step of its plan, with its rows and its database hits.",
              "mark": ["mia"], "line": [0]},
             {"say": "Read the plan from the bottom up. With no index, it reads each account node: fourteen hits.",
              "mark": ["s", "a2", "a3"], "line": [5, 6], "notes": [["top", "a scan: 14 hits", "danger"]]},
             {"say": "Then a filter checks the id of each one: thirteen more hits. Only then does the walk start.",
              "voice": "Then a filter checks the ID of each one: thirteen more hits. Only then does the walk start.",
              "mark": ["s"], "line": [3, 4]},
             {"say": "The query cost forty-four hits in all. On ten million accounts, the scan grows with the accounts.",
              "mark": ["s"], "line": [7], "notes": [["top", "44 hits in all", "danger"]]},
         ]},
        {"part": 3, "title": "The list by the door finds the first photo",
         "chips": ["A uniqueness constraint", "`NodeUniqueIndexSeek`: 2 hits", "19 hits in all"],
         "flat": {"svg": SEQ_PLAN},
         "code": {"title": "the constraint, then PROFILE", "lines": cut("box4 lab",
             "CREATE CONSTRAINT account_id IF NOT EXISTS",
             "FOR (a:Account) REQUIRE a.id IS UNIQUE",
             "+NodeUniqueIndexSeek | UNIQUE f:Account(id)",
             "|    1 |       2 | account_id: 1 |",
             "Total database accesses: 19")},
         "beats": [
             {"say": "Mia hangs a list by the door, and it says where each photo hangs. In the code, the list is an index.",
              "n": 0, "hi": ["p:List by the door"], "line": [0, 1]},
             {"say": "A uniqueness constraint on the account id builds that index. Now the plan starts with an index seek: two hits.",
              "voice": "A uniqueness constraint on the account ID builds that index. Now the plan starts with an index seek: two hits.",
              "n": 1, "hi": ["m0"], "line": [2, 3]},
             {"say": "Then the walk follows the strings out of the flagged photo, to its phone and its device: five hits.",
              "n": 2, "hi": ["m1"]},
             {"say": "Then it follows the strings back in, to the other account: six hits. The two steps cost the same as before.",
              "n": 3, "hi": ["m2"]},
             {"say": "A filter drops the way back, and two rows come out. The query cost nineteen hits in all, not forty-four.",
              "n": 4, "hi": ["m3"], "line": [4]},
             {"say": "Mia uses the list one time, to find the first photo. After that, the strings do the work.",
              "n": 4, "hi": ["p:List by the door", "m0"]},
         ]},
        {"part": 3, "title": "One busy kiosk floods each walk",
         "chips": ["`D-KIOSK`: 5 accounts", "A supernode", "Filter it, cap it, or drop it"],
         "show": BASE,
         "code": {"title": "in cypher-shell, and ring.cypher", "lines": cut("box4 lab text",
             "MATCH (x)<-[:USES]-(a:Account)",
             "| \"Device\" | \"D-KIOSK\" | 5        |",
             "| \"Device\" | \"D-81\"    | 3        |",
             "| \"Device\" | \"D-43\"    | 2        |",
             "(x WHERE NOT coalesce(x.kind, '')",
             "  IN $skipKinds)",
             "WHERE COUNT { (x)<-[:USES]-() } < 50")},
         "beats": [
             {"say": "Mia asks which identifiers the most accounts share. The store kiosk links five accounts, more than any other.",
              "mark": ["k"], "line": [0, 1, 2, 3], "notes": [["right", "the kiosk: 5 accounts", "danger"]]},
             {"say": "A real kiosk, an office network or a test card can link fifty thousand accounts. Each walk through it brings in each one.",
              "mark": ["k"], "move": [["ak", "heavy", 0]], "notes": [["right", "up to 50,000 accounts", "danger"]]},
             {"say": "Such a node is a supernode. Here the pinboard breaks: Mia sees each string, and a walk sees only the strings that it follows.",
              "mark": ["mia"], "notes": [["top", "a supernode", "danger"]]},
             {"say": "The first way out: filter it inside the pattern by a property. The lab skips each device of the kind store kiosk.",
              "mark": ["k"], "line": [4, 5], "notes": [["right", "skip the kiosk", "mint"]]},
             {"say": "The second way: cap the number of accounts of an identifier. The third way: do not store an identifier that thousands share.",
              "mark": ["x"], "line": [6], "notes": [["top", "cap it, or drop it", "mint"]]},
             {"say": "With the kiosk skipped, the ring of the flagged account is four accounts within three steps.",
              "mark": ["s"], "move": [["sp", "req", 0], ["sd", "req", 0], ["pa", "req", 700], ["da", "req", 700], ["ax", "req", 1400], ["xa", "req", 1400]],
              "notes": [["top", "4 accounts, no kiosk", "mint"]]},
         ]},
        {"part": 3, "title": "A graph is a second copy, not the ledger",
         "chips": ["Totals per shop: a `GROUP BY`", "The ledger stays in SQL", "The graph is fed from events"],
         "show": BASE,
         "beats": [
             {"say": "Know when a graph is the wrong store. Total payments per shop per day visit each transfer and follow nothing.",
              "mark": ["mia"], "notes": [["top", "follows nothing: a table", "danger"]]},
             {"say": "That report is a group-by query on a table. Leo's table answers it well.",
              "mark": ["table"], "notes": [["left", "GROUP BY on a table", "mint"]]},
             {"say": "The ledger stays in the payments database. The graph is a second copy, fed from it through events.",
              "mark": ["leo", "mia"], "notes": [["top", "the graph: a copy", "plain"]]},
             {"say": "So first write the questions. If each one is one or two steps of a known shape, a table with two indexes is enough.",
              "mark": ["table"]},
             {"say": "Paths of unknown length, rings and cycles fit a graph.",
              "mark": ["s", "a3"], "move": [["ax", "req", 0], ["xa", "req", 0]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker, cypher-shell and Gradle", "1 test passes, 8 fail, then 9 pass", "Four Cypher files"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4",
             "cd labs",
             "docker compose -f env/neo4j.yml up -d --wait",
             "docker compose -f env/neo4j.yml exec neo4j cypher-shell",
             "  -f /sfz/nosql-11-fraud.cypher",
             "docker compose -f env/neo4j.yml exec neo4j cypher-shell",
             "docker compose -f env/neo4j.yml down -v",
             "./gradlew :nosql:test --tests 'sfz.model.l08.*'",
             "1 test passed (it checks the seed graph) and 8 failed.",
             "nosql/src/main/resources/sfz/model/l08/schema.cypher",
             "nosql/src/main/resources/sfz/model/l08/ring.cypher",
             "nosql/src/main/resources/sfz/model/l08/money-cycles.cypher",
             "./gradlew :nosql:test --tests 'sfz.model.l08.*'",
             "All 9 tests in FraudGraphTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer: from the `labs` folder, start Neo4j with Docker. On the test Mac, it took twenty-one seconds.",
              "voice": "Now do it on your own computer: from the labs folder, start Neo four J with Docker. On the test Mac, it took twenty-one seconds.",
              "line": [0, 1]},
             {"say": "Load the fraud graph, then open cypher-shell and run the boxes. Stop Neo4j when you are done.",
              "voice": "Load the fraud graph, then open the Cypher shell and run the boxes. Stop Neo four J when you are done.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests with Gradle, while Docker runs. At first, one test passed and eight failed.",
              "line": [6, 7]},
             {"say": "Each exercise is one Cypher file: the constraint, the suspicious pairs, the ring and the money cycles.",
              "line": [8, 9, 10]},
             {"say": "A plan test checks that the ring starts with an index seek. When you are done, all nine tests pass.",
              "line": [11, 12]},
         ]},
        {"part": 3, "title": "Next morning, the walk has a bound",
         "chips": ["A constraint on the start", "A bound: `{1,3}`", "A filter on the kiosk"],
         "show": BASE,
         "code": {"title": "What to look for", "lines": cut("lab",
             "REQUIRE a.id IS UNIQUE",
             "(:Account)){1,3}",
             "(x WHERE NOT coalesce(x.kind, '')",
             "  IN $skipKinds)")},
         "beats": [
             {"say": "The next morning, the team flags the same account again. The list by the door finds its photo at once.",
              "mark": ["list"], "line": [0], "move": [["ls", "msg", 0]], "notes": [["top", "an index seek", "mint"]]},
             {"say": "Mia's walk has a bound of three steps, and it skips the kiosk. The ring is four accounts.",
              "mark": ["s"], "line": [1, 2, 3], "move": [["sp", "req", 0], ["sd", "req", 0], ["pa", "req", 700], ["da", "req", 700]],
              "notes": [["top", "a bound and a filter", "mint"]]},
             {"say": "In your code, look for a walk with no upper bound. It runs fast in a test graph and pulls in thousands in production.",
              "mark": ["k"], "notes": [["top", "which walk has no bound?", "sand"]]},
             {"say": "Give each start node a uniqueness constraint, and filter or cap the busy identifiers inside the pattern.",
              "mark": ["list", "k"]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    # nouns: the ring of accounts, the drawing of a pattern
    ok_ing = {"morning", "nothing", "thing", "string", "ring", "drawing"}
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
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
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
    out = ROOT / "content/story/model-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
