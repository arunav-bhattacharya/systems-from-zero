"""Lesson shard-01, the page of the film "One server has all the work" (brief/FILM.md). Run: python3 brief/gen/shard01.py

The running example is the one of the film: the payments of Fernpay, twelve cards, and the large shop 42. The lab is a model in Kotlin (labs/sim, package
sfz.shard.l01). Each output is from a run with PostgreSQL 18.7 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/shard-01: cards.log, load.log, ask.log,
move.log, one.log), or from arithmetic, or from a source that the text names. EXPECT comes from the log of the boxes (brief/runs/shard-01/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import shard01_parts as T
import shard01_figs as F
from fig2 import bars, figure
from shard01_stage import STAGE

LAB = "labs/sim/src"
PG = "https://www.postgresql.org/docs/18/"
NOTION = "https://www.notion.com/blog/sharding-postgres-at-notion"
SHOPIFY = "https://shopify.engineering/mysql-database-shard-balancing-terabyte-scale"
AWS = "https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_use_bulkhead.html"
MONGO = "https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/"
RUNS = ROOT / "brief/runs/shard-01"

# ---------------------------------------------------------------- the numbers, read from the logs
log = lambda n: (RUNS / n).read_text()
load, one, move = log("load.log"), log("one.log"), log("move.log")
for n in ("load", "one", "move", "cards", "ask"): assert log(n + ".log").rstrip().endswith(f"== end of {n}.sh"), n
comma = lambda x: f"{int(str(x).replace(',', '')):,}"
test = load[load.index("== 2 "):load.index("== 3 ")]
dsaved, dwait = re.search(r"days: today, 15,000.*?saved ([\d,]+).*?, ([\d,]+) still", test).groups()
ysaved, ywait = re.search(r"days: year, 15,000.*?saved ([\d,]+).*?, ([\d,]+) still", test).groups()
sale = load[load.index("== 4 "):]
shared = re.findall(r"by_list,.*?middle wait ([\d.]+) ms, 99", sale, re.S); own = re.findall(r"by_own,.*?\n  5 +\S+ +\d+ +(\d+).*?middle wait ([\d.]+) ms, 99", sale, re.S)
big = [comma(x) for x in re.findall(r"^big, .*saved ([\d,]+)", one, re.M)]
copyrows = comma(re.search(r"its copy: (\d+) new", one)[1]); assert f"server 1: {copyrows.replace(',', '')} new" in one
dele, drop = re.findall(r"^Time: ([\d.]+) ms", one, re.M)
monthdb = re.search(r"^\d+\|(\d+ MB)", one, re.M)[1]; monthfile = f"{int(re.search(r'^(\d{6,})$', one, re.M)[1]) / 1e6:.1f}"
VAL = {"COPYROWS": copyrows, "DROPMS": drop, "DELMS": dele, "YWAIT": ywait, "DSAVED": dsaved, "DWAIT": dwait, "SHARED": shared[0], "OWNBUSY": own[0][0], "OWNWAIT": own[0][1],
       "MOVES": re.search(r"^(\d+) seconds", move, re.M)[1], "MOVESUM": comma(re.search(r"by_list 2000000 payments, (\d+)", move)[1]),
       "P1A": big[0], "P1B": big[1], "P2A": big[2], "P2B": big[3], "P4A": big[4], "P4B": big[5], "MONTHDB": monthdb, "MONTHFILE": monthfile}
print(VAL, "small shops, shared:", shared, "own:", own)
for k in range(8):
    b = getattr(T, f"P{k}")
    for a, v in VAL.items(): b = re.sub(rf"\b{a}\b", v, b)
    setattr(T, f"P{k}", b)
num = lambda x: int(x.replace(",", ""))
B = [(f"{p} processor{'s' if p > 1 else ''}", num(big[i]), big[i], "mint") for p, i in ((1, 0), (2, 2), (4, 4))]
LB = "Bar chart of the payments that one server saves in a second: " + ", ".join(f"{n} {t}" for n, _, t, _ in B) + "."
ONE = figure("One larger server goes a long way", "Saved payments in one second, on one server with 2,000,000 payments.", bars(B, B[2][1], LB, 2), bars(B, B[2][1], LB, 2, wide=False), "From part 2 of `one.log`, the first run of each. Each payment is one new row, and the disk is quick.")


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


DRILL = """fun rangeShard(
  boundaries: List<String>, key: String): Int {
  var lo = 0
  var hi = boundaries.size
  while (lo < hi) {
    val mid = (lo + hi) ushr 1
    // a key that is equal goes right
    if (boundaries[mid] <= key) lo = mid + 1
    else hi = mid
  }
  return lo // boundaries at or below the key
}

// never negative, the same in each program
fun hashShard(key: String, shards: Int) =
  Math.floorMod(stableHash(key),
    shards.toLong()).toInt()
"""

TRIES = {
 "start": {"title": "Four servers that do not know each other", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, and use these commands only here.",
            "`-f` names the file that describes the servers. `up -d --wait` starts them in the background, and waits until all are ready. At the first start, each one makes its empty tables and the payments of the test.",
            "`TRUNCATE` empties the table `by_date` of this lab, so that you can run the box again. Never use it on a real table.",
            "Then one payment goes to server 1, and one goes to server 4. Guess what server 1 knows about payment 6001."],
  "code": sh(r"""
db() {
  docker compose -f env/postgres-shards.yml "$@"
}
on() (
  n=$1; shift
  [ -t 0 ] && exec < /dev/null
  db exec -T server$n psql -U sfz "$@"
)
db up -d --wait
for n in 1 2 3 4; do
  on $n -q -c "TRUNCATE by_date"
done
on 1 -c "INSERT INTO by_date
  VALUES (2001, 42, 1, 50, '2026-03-03')"
on 4 -c "INSERT INTO by_date
  VALUES (6001, 12, 2, 50, '2026-10-05')"
on 1 -c "SELECT * FROM by_date WHERE id = 6001"
on 4 -c "SELECT * FROM by_date WHERE id = 6001"
""")},
 "choose": {"title": "A month goes in, and a server comes out", "minutes": 3,
  "steps": ["`server_for` is the function of the program, now in the shell. `$1` is the month. `$(( ... ))` calculates with whole numbers.",
            "Guess the server of June before you run the box.",
            "Then payment 6002 goes to the server that the function gives for October."],
  "code": sh(r"""
server_for() {
  echo $(( ($1 - 1) / 3 + 1 ))
}
for month in 1 3 4 6 10 12; do
  echo "month $month: server $(server_for $month)"
done
N=$(server_for 10)
on $N -c "INSERT INTO by_date
  VALUES (6002, 42, 3, 50, '2026-10-05')"
on $N -At -c "SELECT count(*) FROM by_date"
""")},
 "date": {"title": "A green test, and then the payments of today", "minutes": 4,
  "steps": ["`test_year` has 200,000 payments of a full year, and `test_today` has 10,000 payments of 5 October. They are the same on each server.",
            "`extract(quarter FROM paid_at)` gives the quarter of the year, 1 to 4. This is the same as (month - 1) / 3 + 1.",
            "`fill` plays the program: from a test table, each server takes only its own payments. `$1` is the table, `$2` the rule for the server, and `$3` the test table.",
            "`count` prints the number of payments on each server: `$1` is the table, and `$2` the condition. A payment number above 300,000 is from today.",
            "Guess the four counts for the year, and the four counts for today. If you run this box again, you get an error for duplicate keys. Then begin again with box 1, which empties the table."],
  "code": sh(r"""
fill() {
  for n in 1 2 3 4; do
    on $n -q -c "INSERT INTO $1
      SELECT * FROM $3 WHERE $2 = $n"
  done
}
count() {
  for n in 1 2 3 4; do
    echo "server $n: $(on $n -At -c \
      "SELECT count(*) FROM $1 WHERE $2")"
  done
}
DATE="extract(quarter FROM paid_at)"
echo "a full year"
fill by_date "$DATE" test_year
count by_date "id BETWEEN 10001 AND 210000"
echo "only today"
fill by_date "$DATE" test_today
count by_date "id > 300000"
""")},
 "hash": {"title": "Mix, divide, and pay one invoice two times", "minutes": 5,
  "steps": ["`hash()` is a function in the database of this lab. It gives the first two bytes of the MD5 as a number. `%` gives what is left after the division.",
            "`TRUNCATE` empties the table `by_hash` of this lab.",
            "Then the 10,000 payments of today go to the four servers. Guess the counts.",
            "At the end, two payments for the same invoice come in: 6013 and 6014. `server_of` asks for their servers. Guess if a server refuses one of them."],
  "code": sh(r"""
on 1 -c "SELECT id, hash(id::text),
    hash(id::text) % 4 AS left_over,
    hash(id::text) % 4 + 1 AS server
  FROM generate_series(6001, 6004) AS id"
for n in 1 2 3 4; do
  on $n -q -c "TRUNCATE by_hash"
done
HASH="hash(id::text) % 4 + 1"
fill by_hash "$HASH" test_today
count by_hash "id > 300000"
server_of() {
  on 1 -At -c "SELECT hash('$1') % 4 + 1"
}
for id in 6013 6014; do
  N=$(server_of $id)
  echo "payment $id: server $N"
  on $N -c "INSERT INTO by_hash
    VALUES ($id, 42, 1007, 50, '2026-10-05')"
done
""")},
 "shop": {"title": "One shop, one server", "minutes": 4,
  "steps": ["`TRUNCATE` empties the table `by_shop` of this lab. Then the year and today go to the servers, by the hash of the shop.",
            "`count` asks all four servers for shop 42. Guess the four numbers.",
            "Then the two payments for invoice 1007 come again. An error is right here.",
            "At the end, the question of the bank goes to all four servers. `tee /dev/stderr` shows the four answers and also sends them on, and `paste` and `bc` add them up."],
  "code": sh(r"""
for n in 1 2 3 4; do
  on $n -q -c "TRUNCATE by_shop"
done
SHOP="hash(shop_id::text) % 4 + 1"
fill by_shop "$SHOP" test_year
fill by_shop "$SHOP" test_today
count by_shop "shop_id = 42"
N=$(server_of 42)
for id in 6013 6014; do
  on $N -c "INSERT INTO by_shop
    VALUES ($id, 42, 1007, 50, '2026-10-05')"
done
echo "the bank: 3 March, all shops"
for n in 1 2 3 4; do
  on $n -At -c "SELECT sum(amount) FROM by_shop
    WHERE paid_at = '2026-03-03'"
done | tee /dev/stderr | paste -s -d + - | bc
""")},
 "list": {"title": "A list makes the work equal", "minutes": 5,
  "steps": ["First count the payments of today by the hash of the shop. Look at server 1.",
            "`DROP TABLE IF EXISTS` deletes an old list of this lab, and gives no error if there is none. The block `DO` goes through the shops, the largest first, and gives each one to the server with the least work.",
            "`mktemp` makes an empty file for the list. `COPY ... TO STDOUT` writes the list into it, and each server reads it from there.",
            "`TRUNCATE` empties the table `by_list`. Guess the four counts with the list."],
  "code": sh(r"""
echo "by the hash of the shop"
count by_shop "id > 300000"
for n in 1 2 3 4; do
  on $n -q <<'SQL'
SET client_min_messages = warning;
DROP TABLE IF EXISTS shop_list;
CREATE TABLE shop_list (
  shop_id int PRIMARY KEY, server int NOT NULL);
TRUNCATE by_list;
SQL
done
on 1 -q <<'SQL'
DO $$
DECLARE
  shop record;
  work float8[] := '{0,0,0,0}';
  best int;
BEGIN
  FOR shop IN SELECT id, share FROM shop_sizes
      ORDER BY share DESC, id LOOP
    best := array_position(work,
      (SELECT min(w) FROM unnest(work) w));
    INSERT INTO shop_list VALUES (shop.id, best);
    work[best] := work[best] + shop.share;
  END LOOP;
END $$;
SQL
LIST=$(mktemp)
on 1 -c "COPY shop_list TO STDOUT" > $LIST
for n in 2 3 4; do
  on $n -q -c "COPY shop_list FROM STDIN" < $LIST
done
on 1 -c "SELECT * FROM shop_list
  WHERE shop_id IN (42, 2, 3, 4, 5)
  ORDER BY server, shop_id"
echo "by the list"
fill by_list "(SELECT server FROM shop_list l
  WHERE l.shop_id = test_today.shop_id)" \
  test_today
count by_list "id > 300000"
""")},
 "move": {"title": "Move the old payments, and compare", "minutes": 4,
  "steps": ["The 10,000 payments of today are at the right place already, from box 6. Now each server sends its old payments to the server of their shop. `|` gives the rows of one server directly to the next one.",
            "`total` prints the number and the sum of all payments on the four servers. `-F ' '` puts a space between two values, and `awk` adds them up.",
            "The line `WRONG` counts the payments that are not on the server of their shop. Guess all three lines before you run the box.",
            "`TRUNCATE` empties `by_date` only if both totals are equal and nothing is at a wrong place. In real life, make a backup before this step. To run this box again, begin with the boxes 1, 3 and 6."],
  "code": sh(r"""
OLD="id < 300000"
for from in 1 2 3 4; do
  for to in 1 2 3 4; do
    on $from -c "COPY (SELECT p.* FROM by_date p
        JOIN shop_list USING (shop_id)
        WHERE server = $to AND $OLD) TO STDOUT" |
      on $to -q -c "COPY by_list FROM STDIN"
  done
done
total() {
  for n in 1 2 3 4; do
    on $n -At -F ' ' -c "SELECT count(*), sum(amount)
      FROM $1"
  done | awk '{ n += $1; s += $2 }
    END { print n " payments, " s " dollars" }'
}
BEFORE=$(total by_date); echo "old: $BEFORE"
AFTER=$(total by_list); echo "new: $AFTER"
WRONG=$(for n in 1 2 3 4; do
  on $n -At -c "SELECT count(*) FROM by_list
    JOIN shop_list USING (shop_id)
    WHERE server <> $n"
done | awk '{ n += $1 } END { print n }')
echo "at a wrong place: $WRONG"
if [ "$BEFORE $WRONG" = "$AFTER 0" ]; then
  for n in 1 2 3 4; do
    on $n -q -c "TRUNCATE by_date"
  done
  echo "equal: the old tables are empty"
fi
""")},
 "month": {"title": "A table for each month, in one server", "minutes": 4,
  "steps": ["This box needs only server 1. `DROP TABLE IF EXISTS` deletes the table `months` of an earlier run.",
            "`PARTITION BY RANGE` makes one table that has a table for each month inside. `\\gexec` runs each line that the `SELECT` before it prints.",
            "`EXPLAIN` shows the plan of a question and does not run it. Guess how many months PostgreSQL reads for 3 March.",
            "`DROP TABLE` deletes the month of October 2025 for ever, and `\\timing on` prints the time. Then the rule for the invoice gives an error, and this is right.",
            "The last line, `down -v`, stops the four servers of this lab and deletes them with all their data."],
  "code": sh(r"""
on 1 -q <<'SQL'
SET client_min_messages = warning;
DROP TABLE IF EXISTS months;
CREATE TABLE months (LIKE test_year)
  PARTITION BY RANGE (paid_at);
SELECT format('CREATE TABLE %I PARTITION OF months
  FOR VALUES FROM (%L) TO (%L)',
  'm_' || to_char(d, 'YYYY_MM'),
  d::date, (d + interval '1 month')::date)
FROM generate_series(timestamp '2025-10-01',
  '2026-09-01', '1 month') d \gexec
INSERT INTO months SELECT * FROM test_year;
SQL
on 1 -At -c "EXPLAIN (COSTS OFF)
  SELECT * FROM months
  WHERE paid_at = '2026-03-03'"
on 1 -At -c "SELECT count(*) FROM months"
on 1 -c '\timing on' -c "DROP TABLE m_2025_10"
on 1 -At -c "SELECT count(*) FROM months"
on 1 -c "ALTER TABLE months
  ADD UNIQUE (shop_id, invoice)"
db down -v
""")},
}
AFTER = {
 "start": "Server 1 answers `(0 rows)`, and this is no error. It does not know that there are three other servers. So a program that asks the wrong server believes that the payment does not exist.",
 "choose": "June is month 6: 5 / 3 is 1, plus 1 is server 2. The last number is 2: payments 6001 and 6002 are both on server 4.",
 "date": "In the test with the full year, all four are nearly equal. Then all 10,000 payments of today go to server 4.",
 "hash": "The four counts are nearly equal. But both payments of invoice 1007 are saved: server 4 and server 1 each see only one of them.",
 "shop": "Only server 1 has payments of shop 42. It saves payment 6013, and refuses 6014. For the bank, all four servers must answer, and the last line is the sum.",
 "list": "By the hash, server 1 has the most payments, because shop 42 lives there. With the list, all four are nearly equal. Shop 5 goes to server 4, because shop 4 is the smallest of the first four.",
 "move": "The number and the sum are equal, and no payment is at a wrong place. The 210,003 payments are 200,000 of the year, 10,000 of today, and three of the boxes 1 and 2. So each row that `TRUNCATE` deletes was compared before.",
 "month": "The plan names only one month. The month of October goes away with one command. The rule for the invoice is not possible, because it does not contain `paid_at`. Your time is different.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", log("boxes.log"))[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
REFS = {
 "repl": [D("PostgreSQL 18: High availability, load balancing, and replication", PG + "high-availability.html")],
 "notion": [D("Notion: Herding elephants, lessons learned from sharding Postgres at Notion", NOTION, "read")],
 "range": [D("MongoDB manual: choose a shard key", MONGO), D("PostgreSQL 18: Table partitioning", PG + "ddl-partitioning.html")],
 "hash": [D("PostgreSQL 18: Binary string functions, md5", PG + "functions-binarystring.html"), D("MongoDB manual: hashed sharding", "https://www.mongodb.com/docs/manual/core/hashed-sharding/")],
 "key": [D("MongoDB manual: choose a shard key", MONGO)],
 "cell": [D("AWS Well-Architected REL10-BP03: use bulkhead architectures", AWS), D("Shopify: Shard balancing, moving shops between databases", SHOPIFY, "read")],
 "move": [D("Notion: Herding elephants, lessons learned from sharding Postgres at Notion", NOTION, "read"), D("Shopify: Shard balancing, moving shops between databases", SHOPIFY, "read")],
 "month": [D("PostgreSQL 18: Table partitioning", PG + "ddl-partitioning.html")],
}
FIGS = {"all": F.ALL, "cut": F.CUT, "test": F.TEST, "twice": F.TWICE, "ten": F.TEN, "list": F.LIST, "move": F.MOVE, "one": ONE}

L = {
 "id": "shard-01",
 "format": 2,
 "title": "Splitting data: key ranges, hashes and tenants",
 "film": "shard-01",
 "terminal": {"dir": "labs"},
 "minutes": 80,
 "lead": "Alice splits the payments over four servers, three months for each. The disks are equal. But each new payment has the date of today, so one server gets all of them.",
 "goal": "By the end, you can split the same rows by date, by hash and by customer. You can say which questions need one server and which need all. And you can find the value that sends all new rows to one place.",
 "before": [
  {"id": "found-05", "idea": "A larger computer is scale up. More computers are scale out, and each of them has its own disk and memory."},
  {"id": "model-02", "idea": "First write down the questions of the app. Then choose the key that answers most of them."},
  {"id": "repl-01", "idea": "One database takes all changes, and its copies follow. Each copy has all rows."}
 ],
 "warmup": {
  "q": "Payments of a full year are on four servers, three months on each. Today is 5 October, and 10,000 new payments come in. How many go to the busiest server?",
  "options": ["About 2,500, because each server has one quarter of the year", "About 5,000, because people ask for old payments too", "All 10,000, because each new payment has the date of today", "You cannot say, because payments come by chance"],
  "answer": 2,
  "why": "The date chooses the server, and all new payments have the same date. In the box of part 3, the four counts are 0, 0, 0 and 10,000. The old payments are spread well, and this is why nobody sees the fault."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "Take the busiest table of your app, and write down its ten most frequent questions. Which value do most of them name: a customer, a user, a device? This is your best idea for a shard key.\n\nThen ask where the rows of today go with this key. If they all go to one place, take another value. Do this also when you do not split now: the answer tells you which value must be in each question.",
 "mistake": "The usual mistake is a split by time or by a number that counts up, tested with old data. The old rows are spread well, and the first real day sends all new rows to one server. So run the test with new rows, in the amount of your busiest hour, and look at the work of each server.",
 "compare": {
  "title": "Three ways to split the payments",
  "head": ["Shard key", "New payments", "Easy", "Hard"],
  "rows": [["Date, by range", "all to one server", "one day, one month", "one payment, one invoice"],
           ["Payment number, by hash", "equal", "one payment by its number", "all questions about a shop or a day"],
           ["Shop, by hash", "nearly equal, but not with a large shop", "all questions about one shop", "one day of all shops"],
           ["Shop, by a list", "equal", "all questions about one shop, and a move of one shop", "the list must be the same in all programs"]],
  "note": "No line is the best one for each app. Choose with your own questions."
 },
 "worked": {
  "title": "From a payment to its server, by hand",
  "steps": [
   {"say": "Payment 6006 belongs to shop 42, and it came on 5 October. By date: month 10, minus 1, divided by 3, plus 1.", "lang": "text", "code": "10 - 1 = 9\n9 / 3  = 3\n3 + 1  = server 4"},
   {"say": "By the hash of the payment number: the hash of 6006 is 37,306. The last two digits are enough: 06 = 1 x 4 + 2.", "lang": "text", "code": "37306 % 4 = 2\n2 + 1     = server 3"},
   {"say": "By the hash of the shop: the hash of 42 is 41,424, and 24 = 6 x 4. So nothing is left.", "lang": "text", "code": "41424 % 4 = 0\n0 + 1     = server 1"},
   {"say": "The same payment has three places. Now ask for all payments of shop 42. Only the last rule gives you one server.", "lang": "text", "code": "by date        4 servers\nby payment     4 servers\nby shop        server 1"}
  ]
 },
 "lab": {
  "title": "Build a range router and a hash router, then place the customers",
  "minutes": 15,
  "needs": [],
  "files": [f"{LAB}/main/kotlin/sfz/shard/l01/Sharding.kt", f"{LAB}/main/kotlin/sfz/shard/l01/Tenants.kt", f"{LAB}/main/kotlin/sfz/shard/l01/Workload.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.shard.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. Before your work, all 16 fail. In the code, a shop is a `merchant` or a `Tenant`, and the servers are shards with numbers from 0.",
   "In `Sharding.kt`, write `RangeSharding.shardOf`: how many boundaries are at or below the key? Use a binary search. Then write `shardsForRange`.",
   "Write `RangeSharding.fromSample` and `HashSharding.shardOf`. One test expects `[0, 0, 0, 0, 0, 0, 0, 10000]`: all payments of the afternoon go to the last shard.",
   "In `Tenants.kt`, write `TenantPlacement.bySize`. It gives each very large shop a cell of its own, and places the others by their size. Run the tests until all 16 pass."
  ],
  "hints": [
   "Binary search: `lo = 0`, `hi = boundaries.size`. While `lo < hi`, if `boundaries[mid] <= key`, set `lo = mid + 1`, else `hi = mid`. Return `lo`.",
   "`Math.floorMod(stableHash(key), shardCount.toLong()).toInt()`. The hash can be negative, and then `%` gives a negative shard.",
   "`bySize`: sort by the payments in a second, the largest first, then by the id. Each shop at or over `dedicatedAt` gets a cell alone. Each other one goes to the shared cell with the least work."
  ],
  "done_when": "All 16 tests in `ShardingTest` and `TenantsTest` pass."
 },
 "drill": {
  "title": "Both routers with the lab closed",
  "minutes": 4,
  "prompt": "Close the lab. Write `rangeShard(boundaries, key)` with a binary search. A key that is equal to a boundary goes to the shard on its right. Then write `hashShard(key, shards)`. Name one question that each one makes easy.",
  "answer": {"lang": "kotlin", "title": "Sharding.kt", "src": DRILL}
 },
 "recap": [
  "A copy has all rows and makes all changes. Only a split gives each server less data and fewer new rows.",
  "The program chooses the server from the shard key. The servers do not know each other.",
  "By date, one server answers for 3 March, and one server gets all payments of today.",
  "By the hash of the payment number, new payments are equal. But most questions need all servers, and the rule for an invoice does not work any more.",
  "Nine of the ten questions name a shop, so the shop is the right shard key for this app.",
  "A hash makes the number of the shops equal, and not their work. A list can place a large shop, or give it a server of its own."
 ],
 "quiz": [
  {"q": "In MongoDB, a table of payments is split by range on `createdAt` over 6 shards. Where do new payments go?",
   "options": ["To all 6 shards in turn", "To the shard with the last range", "To no shard, because MongoDB refuses a value that only grows", "To all shards, because MongoDB hashes each shard key"],
   "answer": 1,
   "why": "The manual says it: if the shard key always increases, all new rows go to the range with `MaxKey` as its upper end. MongoDB can move old ranges to other shards, but the next payment is again the newest one."},
  {"q": "Payments are split by the hash of the shop. Which question must go to all servers?",
   "options": ["Was invoice 1007 of shop 42 paid already?", "The last payment of shop 42", "All payments of all shops from 14:00 to 14:05", "The sum of shop 42 in March"],
   "answer": 2,
   "why": "This question does not name a shop, so the program cannot choose a server. The other three name shop 42, and all rows of this shop are on one server.",
   "from": "model-05"},
  {"q": "Payments are split by the hash of the shop. One shop makes 20 of 100 payments. You go from 8 servers to 64. What does the busiest server get, compared with the average?",
   "options": ["About the same as the average", "Still 1.6 times the average", "About 12.8 times the average", "Less, because the payments of this shop go to the new servers too"],
   "answer": 2,
   "why": "All payments of this shop stay on one server, so it still gets at least 20 of 100. The average falls from 100 : 8 = 12.5 to 100 : 64, about 1.56. So 20 : 12.5 = 1.6 grows to 20 : 1.56, about 12.8."},
  {"q": "One database cannot save all new payments. The team adds three copies. What happens with the new payments?",
   "options": ["The four servers together save four times more", "Nothing gets better, because each copy makes each change too", "The disk of the first server fills more slowly", "Each server gets one quarter of them"],
   "answer": 1,
   "why": "A copy has all rows and follows all changes. It helps with questions, and when a computer breaks. Only a split gives each server fewer new payments.",
   "from": "repl-01"},
  {"q": "All tests of a split were green. On the first real day, one server gets all the work. What was the most probable fault in the test?",
   "options": ["It had too few servers", "It had too many shops", "Its hash was too short", "It loaded the payments of a full year at one time"],
   "answer": 3,
   "why": "With days of a full year, a split by date gives each server about one quarter. With payments of today, one server gets all. Test with rows as they come in real life."}
 ],
 "terms": [
  {"term": "Shard", "plain": "The rows of one server, after a table is cut over many servers. Each row is in one shard only. Also: partition."},
  {"term": "Shard key", "plain": "The value of a row that chooses its shard, for example the shop. Also: partition key."},
  {"term": "Split by range", "plain": "Each shard has all values from here to there, in order. Neighbours live together."},
  {"term": "Split by hash", "plain": "A hash of the shard key chooses the shard. Neighbours live far apart."},
  {"term": "mod", "plain": "What is left after a division. 30 mod 4 is 2, because 28 is 7 times 4."},
  {"term": "Skew and hot spot", "plain": "Skew: some shards get more rows or more work than others. A hot spot is the shard with far too much."},
  {"term": "Tenant", "plain": "A customer whose data the app keeps apart from the data of the others. Here, a shop."},
  {"term": "Cell", "plain": "A full set of programs and databases for some customers, apart from all others."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"We split our orders by month over twelve servers. Then each server has one twelfth of the work.\" Explain in some sentences why this is wrong, and what you ask before you choose another way.",
  "answer": "Each server has about one twelfth of the rows, but not of the work. People order today, so all new orders go to the server of this month, and eleven servers have nearly nothing to do. A test with the orders of a full year does not show it, because there, all months come at the same time. I ask which questions the app has, and which value is in most of them. If most questions name a customer, I split by the customer, and I look if one customer is much larger than the others. But first I ask if one larger server is enough."
 },
 "deeper": {
  "minutes": 6,
  "body": "Many teams make more shards than servers. Notion has 480 of them on 32 databases, 15 on each. The number of the workspace gives the shard, and this rule never changes. Only the place of a shard changes, when a new server comes. The number 480 can be divided by 32, 40 and 48. So the servers stay equal.\n\nWho gives a payment its number, when four servers save payments? Four normal databases that each count 1, 2, 3 give the same number four times. So the program makes the number before it chooses the server, for example a UUID. Or each server counts in steps of four: 1, 5, 9 on server 1, and 2, 6, 10 on server 2.\n\nMongoDB, Cassandra, DynamoDB and the extension Citus for PostgreSQL do the work of the program in this lesson. They know the servers, send each question to the right ones, and move shards. But you still choose the shard key, and it has the same effects there."
 },
 "sources": [
  {"title": "Notion: Herding elephants, lessons learned from sharding Postgres at Notion", "url": NOTION},
  {"title": "Shopify: Shard balancing, moving shops between databases", "url": SHOPIFY},
  {"title": "AWS Well-Architected Framework, REL10-BP03: use bulkhead architectures", "url": AWS},
  {"title": "MongoDB manual: choose a shard key", "url": MONGO},
  {"title": "Designing Data-Intensive Applications, 2nd edition, chapter 7 (Kleppmann and Riccomini)", "url": "https://dataintensive.net/"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/shard-01.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
