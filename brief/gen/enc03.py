"""Lesson enc-03, the page of the film "The telephone number that goes away" (brief/FILM.md). Run: python3 brief/gen/enc03.py

The running example is the one of the film: the row of Edith at Fernpay. The lab uses the payouts of the course (labs/flow).
Each output is from a run with PostgreSQL 18.7 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/enc-03), or from arithmetic, or from
a source that the text names. EXPECT comes from the log of the boxes (brief/runs/enc-03/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import enc03_figs as F
from enc03_parts import ANALOGY, sections
from enc03_stage import STAGE

LAB = "labs/flow/src"
PG = "https://www.postgresql.org/docs/18/"
SEC = "https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf"
STRIPE = "https://stripe.com/blog/online-migrations"
JACKSON = "https://github.com/FasterXML/jackson/blob/main/jackson3/MIGRATING_TO_JACKSON_3.md"
PARALLEL = "https://martinfowler.com/bliki/ParallelChange.html"
TOGGLE = "https://martinfowler.com/articles/feature-toggles.html"
RUNS = ROOT / "brief/runs/enc-03"


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


TRIES = {
 "start": {"title": "Make the customers, and lose a number", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes.", "The box makes 500,000 customers. Half of them have a phone number. It deletes an older table with the name `customers` in this test database.",
            "`SaveDemo old` is the old program. Guess its last output, and then run the box. For Kotlin, write `SaveDemoKt`."],
  "code": sh("""
docker compose -f env/postgres.yml up -d --wait
q() {
  docker compose -f env/postgres.yml exec -T db \\
    psql -U sfz "$@"
}
q -q <<'SQL'
SET client_min_messages = warning;
DROP TABLE IF EXISTS customers, switches;
CREATE TABLE customers (
  id bigint PRIMARY KEY, name text NOT NULL,
  settings jsonb NOT NULL);
INSERT INTO customers
SELECT g, 'Customer ' || g,
  CASE g % 2 WHEN 1
    THEN '{"lang": "en", "text": "normal"}'::jsonb
    ELSE jsonb_build_object(
      'lang', 'en', 'text', 'normal', 'phone',
      '01632 960' || lpad((g % 1000)::text, 3, '0'))
  END
FROM generate_series(1, 500000) g;
SQL
save() {
  ./gradlew -q :flow:demo -Pargs="$1" \\
    -Pmain=sfz.enc.l03.demo.SaveDemo
}
save "old"
""")},
 "copies": {"title": "Update six copies, one after the other", "minutes": 2,
  "steps": ["`CopiesDemo` plays with 10,000 phone numbers in memory. Each change goes to one of six copies by chance.", "Calculate the numbers for 3 of 6 first: 1/2, 1/4 and 1/32 stay.", "Run the box. Which row is the most dangerous one?"],
  "code": sh("""
./gradlew -q :flow:demo \\
  -Pmain=sfz.enc.l03.demo.CopiesDemo
""")},
 "field": {"title": "Three ways to save, and two at one moment", "minutes": 4,
  "steps": ["`field` is the command for one field, and `keep` is the tree. Guess what stays.", "With `two`, two programs work at the same moment: one sets the letters to large, and the other one sets the language to French. With `keep`, both read before one writes. With `field`, two connections send their commands together.", "The last command shows the trap with `NULL`. `\\pset null` makes an empty value visible."],
  "code": sh("""
save "field"
save "keep"
save "keep two"
save "field two"
q <<'SQL'
\\pset null '(null)'
SELECT jsonb_set(settings, '{text}', NULL) AS result
FROM customers WHERE id = 42;
SQL
""")},
 "add": {"title": "Three changes of the form", "minutes": 3,
  "steps": ["The file number tells you if PostgreSQL wrote a new file for the table.", "`\\set file` gives a query the short name `file`, and `:file` runs it. `\\timing on` shows the time of each command. `\\pset tuples_only on` leaves out the heads of the tables.", "Guess: which of the three commands writes the full table again?", "The last query shows the empty place of three customers."],
  "code": sh("""
q <<'SQL'
\\set file 'SELECT pg_relation_filenode(\\'customers\\');'
\\pset tuples_only on
:file
\\timing on
ALTER TABLE customers ADD COLUMN phone text;
\\timing off
:file
\\timing on
ALTER TABLE customers ADD COLUMN seen timestamptz
  DEFAULT clock_timestamp();
ALTER TABLE customers DROP COLUMN seen;
\\timing off
:file
\\pset tuples_only off
SELECT id, settings->>'phone' AS in_settings, phone
FROM customers WHERE id IN (42, 43, 44) ORDER BY id;
SQL
""")},
 "line": {"title": "Three connections, one line", "minutes": 4,
  "steps": ["`report` is a transaction of eight seconds. The `&` starts it beside the next commands, and `wait` waits for all of them. Your terminal also shows numbers of these jobs.", "`-c` runs one command, and all `-c` of one `q` use the same connection. `-At` prints only the values.", "First, `ALTER` comes at second 1 and the reader at second 2. Guess both times.",
            "Then the same with a limit. What happens to `ALTER`, and how long does the reader wait?"],
  "code": sh("""
report() {
  q -q -c "BEGIN; SELECT count(*) FROM customers;
    SELECT pg_sleep(8); COMMIT" > /dev/null
}
change() {
  q -c "SET lock_timeout = '$1'" -c '\\timing on' \\
    -c "ALTER TABLE customers ADD COLUMN note text"
}
reader() {
  q -At -c '\\timing on' \\
    -c "SELECT 'the reader' FROM customers WHERE id = 42"
}
report &
sleep 1; change 0 &
sleep 1; reader
wait
q -c "ALTER TABLE customers DROP COLUMN note"
report &
sleep 1; change 2s &
sleep 1; reader
wait
""")},
 "fill": {"title": "Write both, fill, count", "minutes": 4,
  "steps": ["Customer 43 adds a number, and the new program writes both places.", "`-f -` reads the commands from the text below it. `DO` runs a small program inside the database. `PERFORM pg_sleep(0.1)` is its pause.", "Guess the first count. Half of the customers have a number, and one of them is in both places.", "The loop has 100 parts. After its first run, an old copy saves a number for customer 44. What is the count now?", "The second run finds only what is different."],
  "code": sh("""
different() {
  q -At -c "SELECT count(*) || ' rows are different'
    FROM customers
    WHERE phone IS DISTINCT FROM settings->>'phone'"
}
fill() {
  q -c '\\timing on' -f - <<'SQL'
DO $$ BEGIN
  FOR part IN 0..99 LOOP
    UPDATE customers SET phone = settings->>'phone'
    WHERE id > part * 5000
      AND id <= (part + 1) * 5000
      AND phone IS DISTINCT FROM settings->>'phone';
    COMMIT;
    PERFORM pg_sleep(0.1);
  END LOOP;
END $$;
SQL
}
q <<'SQL'
UPDATE customers
SET settings = jsonb_set(
      settings, '{phone}', '"01632 960777"'),
    phone = '01632 960777'
WHERE id = 43;
SQL
different
fill
different
q <<'SQL'
UPDATE customers SET settings = jsonb_set(
  settings, '{phone}', '"01632 960666"')
WHERE id = 44;
SQL
different
fill
different
""")},
 "switch": {"title": "On, off, and away", "minutes": 4,
  "steps": ["`SwitchDemo` starts six copies that look at one row every five seconds. Guess the time of the last copy.", "Then customer 43 gets a new number, only in the column. What does the switch show after \"off\"?", "`settings ? 'phone'` asks if the field is there, and `settings - 'phone'` gives the document without it.", "The loop takes the field out of each document. The last lines delete the tables and stop PostgreSQL."],
  "code": sh("""
./gradlew -q :flow:demo \\
  -Pmain=sfz.enc.l03.demo.SwitchDemo
q <<'SQL'
UPDATE customers SET phone = '01632 960888' WHERE id = 43;
SELECT settings->>'phone' AS off, phone AS on
FROM customers WHERE id = 43;
DO $$ BEGIN
  FOR part IN 0..99 LOOP
    UPDATE customers SET settings = settings - 'phone'
    WHERE id > part * 5000
      AND id <= (part + 1) * 5000
      AND settings ? 'phone';
    COMMIT;
    PERFORM pg_sleep(0.1);
  END LOOP;
END $$;
SELECT id, settings, phone
FROM customers WHERE id IN (42, 43) ORDER BY id;
DROP TABLE customers, switches;
SQL
docker compose -f env/postgres.yml down
""")},
}
AFTER = {
 "start": "The program read two fields, so it writes only two.",
 "copies": "The first row is the worst one: five of six copies are old. But also with one old copy, each new change takes some numbers. Only the last row is safe.",
 "field": "With `two`, the tree keeps the phone and loses the large letters. One command for each field keeps all three. The last result is `(null)`, and not a document.",
 "add": "The first `ALTER` keeps the file. The second one writes a new file, because each row gets its own time. `DROP COLUMN` is an entry again. Your file numbers and times are different.",
 "line": "`lock_timeout = 0` means: no limit. Then `ALTER` waits for seven seconds, and the reader for six. With a limit of two seconds, `ALTER` stops with an error, and the reader waits for about one second. The order of the outputs can change, and your times can be a bit shorter, because each `q` needs about 0.1 s to start.",
 "fill": "The first count is 250,000. After the loop it is 0. The late save of the old copy makes one row different, and its column is not empty. The second loop repairs it, because it looks for differences, and not for empty places.",
 "switch": "All copies see the change in about five seconds or less. The old place has 960777, and the new one 960888: this is why the switch goes out in the same release. At the end, the numbers are only in the column.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u: {"title": t, "url": u, "kind": "docs"}
R = lambda t, u: {"title": t, "url": u, "kind": "read"}
REFS = {
 "json": [D("PostgreSQL 18: JSON types", PG + "datatype-json.html"), D("Jackson 3: what changed, unknown fields", JACKSON)],
 "set": [D("PostgreSQL 18: JSON functions, jsonb_set", PG + "functions-json.html")],
 "alter": [D("PostgreSQL 18: ALTER TABLE, Notes", PG + "sql-altertable.html"), R("Parallel change, by Danilo Sato", PARALLEL)],
 "lock": [D("PostgreSQL 18: Explicit locking", PG + "explicit-locking.html"), D("PostgreSQL 18: lock_timeout", PG + "runtime-config-client.html#GUC-LOCK-TIMEOUT")],
 "update": [R("Stripe: Online migrations at scale", STRIPE), D("PostgreSQL 18: IS DISTINCT FROM", PG + "functions-comparison.html")],
 "flag": [R("The order of the SEC on Knight Capital", SEC), R("Feature toggles, by Pete Hodgson", TOGGLE)],
}
FIGS = {"lost": F.LOST, "gone": F.GONE, "field": F.FIELD, "five": F.FIVE, "line": F.LINE, "fill": F.FILL, "knight": F.KNIGHT}

L = {
 "id": "enc-03",
 "format": 2,
 "title": "Data outlives code: rolling upgrades and migrations",
 "film": "enc-03",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "An app saves a phone number, and the next day it is gone. No program reports an error. An old program wrote the record back without a field that it does not know.",
 "goal": "By the end, you can let an old and a new program write the same data with no loss. You can move data to a new place in five steps, each with a way back. You can also add a column to a busy table with a short, limited wait.",
 "before": [
  {"id": "enc-02", "idea": "Forward compatible means that an old program can read new data. Backward compatible means that a new program can read old data."},
  {"id": "sql-09", "idea": "A `jsonb` column keeps a document with named fields, and PostgreSQL can read and change one field."},
  {"id": "os-05", "idea": "A lock lets one program work, and the others wait until it is free."}
 ],
 "warmup": {
  "q": "Six copies of a program change one after the other. Now three are new and three are old. An old copy deletes a new field each time it saves. Each customer makes two changes, and each change goes to a random copy. What share of the new fields is gone?",
  "options": ["A quarter", "A half", "Three quarters", "None, because the new copies wrote the field"],
  "answer": 2,
  "why": "The field stays only if a new copy gets both changes: 1/2 x 1/2 = 1/4. So three quarters are gone. The demo with 10,000 customers lost 74.7%."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "Each service with more than one copy has an old and a new program side by side in each release. So ask two questions before a release. What does the old program do with the new data, also when it writes? And what happens if we take the old program again tomorrow?\n\nSearch for code that loads a full record into a class and saves the full class. Look at each `ALTER TABLE` in your migrations: does it have a `lock_timeout`? And look at your list of switches: who takes the old ones out?",
 "mistake": "The usual mistake is a test with only the new program. In the test environment, all copies change at once, so nobody sees what an old one does with the new field. Start one old copy and one new copy on the same database. Save with the new one, then with the old one, and then look at the row. Do this for the way back too.",
 "worked": {
  "title": "The five steps for a column with amounts",
  "steps": [
   {"say": "The lab moves `amount` (euros, 40.00) to `amount_minor` (cents, 4000). Step 1 is a small migration. `SET LOCAL` limits the wait only in this transaction. If it fails, the release stops, and you try again.", "lang": "sql",
    "code": "BEGIN;\nSET LOCAL lock_timeout = '2s';\nALTER TABLE payouts\n  ADD COLUMN amount_minor bigint;\nCOMMIT;"},
   {"say": "Step 2 is a release that writes both columns. Step 3 fills the old rows in parts, after the last old copy is gone. This is a job of its own. Run it again until it changes 0 rows. For a large table, go by the key, as in the box of part 6.", "lang": "sql",
    "code": "UPDATE payouts\nSET amount_minor =\n  round(amount * 100)::bigint\nWHERE id IN (\n  SELECT id FROM payouts\n  WHERE amount_minor\n    IS DISTINCT FROM\n    round(amount * 100)::bigint\n  ORDER BY id LIMIT 5000);"},
   {"say": "Step 4 reads the new column behind a switch. For some days, the program also reads the old one and counts each difference. This is called a shadow read.", "lang": "", "code": ""},
   {"say": "Before a program can write only the new column, the old one must allow an empty value. The new one gets its rule in two steps: first for new rows, and then for the old ones with a weaker lock. From here, the first program cannot come back: it does not fill `amount_minor`.", "lang": "sql",
    "code": "SET lock_timeout = '2s';\nALTER TABLE payouts\n  ALTER COLUMN amount\n  DROP NOT NULL;\nALTER TABLE payouts\n  ADD CONSTRAINT\n  amount_minor_there\n  NOT NULL amount_minor NOT VALID;\nALTER TABLE payouts\n  VALIDATE CONSTRAINT\n  amount_minor_there;"},
   {"say": "Step 5 comes one release after the last program that names `amount`. Set the limit again, because this `ALTER` needs the table alone too.", "lang": "sql",
    "code": "BEGIN;\nSET LOCAL lock_timeout = '2s';\nALTER TABLE payouts\n  DROP COLUMN amount;\nCOMMIT;"}
  ]
 },
 "lab": {
  "title": "Measure the lost fields, then move a live table with expand and contract",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/kotlin/sfz/enc/l03/FieldLoss.kt", f"{LAB}/main/kotlin/sfz/enc/l03/Payouts.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, all 12 fail. In the lab, `v1` is the old program, and `v2` to `v4` are newer ones.",
   "In `FieldLoss.kt`, write `PreservingCodec`: read a tree, put the status, and write the tree back.",
   "Write `RollingUpgrade.lossRate`. Then the six tests of `FieldLossTest` pass. With a share p of new copies and 5 changes, the loss is 1 - p^5.",
   "In `Payouts.kt`, write `Migration.expand`, `PayoutsV2.save`, `Migration.backfillBatch` and `Migration.contract`. A backfill is the filling of the old rows.",
   "Run all 12 tests. `ExpandContractTest` sends requests to two programs in each step."
  ],
  "hints": [
   "`mapper.readTree(stored) as ObjectNode` gives a tree that you can change. `put(\"status\", newStatus)` returns the same tree.",
   "Call `Random` in the same order in each run. If not, the same seed gives other numbers.",
   "The filling also repairs wrong rows: `amount_minor IS DISTINCT FROM round(amount * 100)::bigint` is true for an empty place and for an old value."
  ],
  "done_when": "All 12 tests in `FieldLossTest` and `ExpandContractTest` pass."
 },
 "drill": {
  "title": "Keep what you do not know, from memory",
  "minutes": 3,
  "prompt": "Close the lab. Write `keep(stored, field, value)`: it changes one field of a JSON text and keeps all others. Then check: does your code name a class with a fixed list of fields?",
  "answer": {"lang": "java", "src": "String keep(String stored,\n    String field, String value)\n    throws JsonProcessingException {\n  // all fields, also unknown ones\n  ObjectNode s =\n    (ObjectNode) json.readTree(stored);\n  s.put(field, value);\n  return json.writeValueAsString(s);\n}\n",
             "alt": {"lang": "kotlin", "src": "fun keep(stored: String,\n    field: String,\n    value: String): String {\n  // all fields, also unknown ones\n  val s =\n    mapper.readTree(stored) as ObjectNode\n  s.put(field, value)\n  return mapper.writeValueAsString(s)\n}\n"}}
 },
 "recap": [
  "In each release, old and new programs write the same data, for minutes or for days.",
  "An old program that writes a full record back deletes each field that it does not know. Change only your own field, or keep the unknown ones in a tree.",
  "Expand and contract: add the new place, write both, fill, read the new one, and take the old one away last.",
  "Fill in parts of 5,000 rows, and count the rows that are different, not only the empty ones.",
  "An `ALTER TABLE` that waits stops all readers behind it. So set `lock_timeout`, and try again.",
  "A switch brings you back in seconds, as long as both places are written. Take old switches out, and give a new meaning a new name."
 ],
 "quiz": [
  {"q": "The new program saves the field `phone`. Then an old program reads the document into a class without this field, ignores unknown fields, changes the letters, and writes the class back. What is in the database?",
   "options": ["The new letters and the phone", "The old document, because the old program stops with an error", "The new letters and no phone", "The phone, but the old letters"],
   "answer": 2,
   "why": "The class has no place for the phone, so the program cannot write it back. No error comes. With `jsonb_set` or a tree, the phone stays."},
  {"q": "A new column is filled from the old one while one old copy still runs. Then you count the empty places, and the answer is 0. What can still be wrong?",
   "options": ["Nothing: each row has a value", "Some rows can have an old value, because the old copy wrote only the old place", "The old copy cannot read the table any more", "The new column has each value two times"],
   "answer": 1,
   "why": "An old copy knows only the old place. A row that it changes after the filling has two different values, and the new one is not empty. So count with `IS DISTINCT FROM`, and fill after the last old copy is gone."},
  {"q": "A report has a table open for 30 seconds. At second 5, you send `ALTER TABLE ... ADD COLUMN`, with `lock_timeout = '3s'`. A reader comes at second 6. How long does this reader wait?",
   "options": ["Not at all, because a reader fits with the report", "About 2 seconds", "About 24 seconds", "Until you try the `ALTER` again"],
   "answer": 1,
   "why": "The reader stands behind the `ALTER`. At second 8, the `ALTER` gives up, and the reader goes in: 8 - 6 = 2 seconds. Without the limit, it waits until the report ends: 24 seconds."},
  {"q": "All copies write only the new place since yesterday. Today, you see a fault and set the switch back to the old place. What do people see?",
   "options": ["All is as before, because the old place is still there", "An error for each customer", "Old values for each customer who changed something since yesterday", "The new values, because the switch does nothing"],
   "answer": 2,
   "why": "The old place is there, but nobody writes it since yesterday. So the switch is a quick way back only as long as both places are written."},
  {"q": "The lesson on schemas that evolve showed that the Java library of Protobuf keeps unknown fields. An old program reads a record with a new field, changes another field, and writes it with this library. What happens to the new field?",
   "options": ["It is gone, as with the small class", "It stays, because the library writes the unknown field back", "The program stops with an error", "It gets the value 0"],
   "answer": 1,
   "why": "The normal parser keeps an unknown field with its number, and writes it back. It works like the tree of this lesson. A parser that drops unknown fields works like the small class.",
   "from": "enc-02"}
 ],
 "terms": [
  {"term": "Release", "plain": "A team puts a new program into use."},
  {"term": "Rolling update", "plain": "The copies of a program change one after the other. In this time, old and new ones run side by side."},
  {"term": "Rollback", "plain": "The team takes the old program again."},
  {"term": "Expand and contract", "plain": "Add the new place, let both work, and take the old one away last. Also called parallel change."},
  {"term": "Backfill", "plain": "To fill the new place for the old rows, in small parts."},
  {"term": "Feature flag", "plain": "A switch outside the program. It says which of two ways the program takes."},
  {"term": "lock_timeout", "plain": "A setting of PostgreSQL. A command that waits longer for a lock stops with an error."},
  {"term": "Shadow read", "plain": "The program reads both places, uses one, and counts each difference."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to give the column `amount` the new name `amount_minor` and multiply it by 100, in the same release as the new program. Explain what goes wrong, and your way.",
  "answer": "In the release, old and new copies run side by side. After the new name, each old copy that uses `amount` gets an error. If the name stays and only the meaning changes, it is worse: an old copy saves 40, and now this means 40 cents. And a way back is not possible. I add a second column. A new program writes both. When the last old copy is gone, I fill the old rows in parts and count the different ones. Then the program reads the new column behind a switch. When nobody uses the old column, I delete it. Each `ALTER` gets a `lock_timeout`."
 },
 "deeper": {
  "minutes": 6,
  "body": "Stripe moved hundreds of millions of objects in this way, and wrote about it in 2017. Its four steps are: write both places, read the new one, write only the new one, and remove the old data. It compared old and new reads for a time before it trusted the new ones.\n\nSometimes an old program uses `INSERT INTO customers VALUES (...)` with no names of columns. In PostgreSQL, it still works with a new column at the end, because missing values get the default. A `SELECT *` is less safe: a program that counts on the number or the order of the columns can stop. So name the columns.\n\nA tool for migrations can run the files when the first new copy starts. Then an `ALTER TABLE ... DROP COLUMN` of this release runs while all other copies are still old. This is why the last step needs a release of its own.\n\nThe order of the SEC on Knight Capital has more causes than the switch. In 2005, the company moved the part of the program that counted the filled shares, and did not test Power Peg again. Before the market opened, a system sent 97 emails with the text \"Power Peg disabled\", and nobody acted on them. In the morning, the staff took the new program away from the seven good servers, and this made it worse."
 },
 "sources": [
  {"title": "SEC: order on Knight Capital Americas LLC, release 34-70694", "url": SEC},
  {"title": "Stripe: Online migrations at scale", "url": STRIPE},
  {"title": "PostgreSQL 18: ALTER TABLE", "url": PG + "sql-altertable.html"},
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "Parallel change, by Danilo Sato", "url": PARALLEL}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/enc-03.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
