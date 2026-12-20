"""Lesson shard-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard01.py

The running example: the card payments of 500 shops (`M-0000` to `M-0499`) on 8 shards, the seeded data of
the lab (labs/sim/src/main/kotlin/sfz/shard/l01/Workload.kt and the three demos). Each number comes from a run
of the demos on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/shard-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/shard/l01/demo/"
NOTION = "https://www.notion.com/blog/sharding-postgres-at-notion"
RESHARD = "https://www.notion.com/blog/the-great-re-shard"
AWS = "https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_use_bulkhead.html"
MONGO_KEY = "https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/"

# ------------------------------------------------------------------ part 1
S0 = """Split the rows over machines when one machine runs out of disk or of write speed. A copy does not help with either limit.

The lesson "One leader, many followers" gave the payments table one leader and some followers. The leader takes each write and sends it to each follower. Three followers serve three times as many reads. But each copy stores every row, and each copy applies every write. If the leader cannot keep up with the inserts, its followers cannot either.

So cut the rows into parts, and put each part on a different machine. Each part is a shard. Each row belongs to exactly one shard. With 8 shards, each machine stores about one eighth of the rows and takes about one eighth of the writes. Products give shards other names: partition, range, chunk, region or tablet.

Sharding does not replace replication. Each shard has its own leader and followers. So one machine, a node, holds several shards. It leads some of them and follows others.

A sharded store keeps two maps:

1. Partition key to shard. The partition key is the field that decides where a row lives, such as the shop id. This lesson is about this map.
2. Shard to nodes. The lesson "Rebalancing and request routing" is about this map.

The first map must also spread the work. A split is skewed when some shards get more rows or more requests than others. One shard with far more load than the rest is a hot spot. Skew eats the gain. Say one shard of 8 takes half the writes. That shard is full when the cluster does only twice the work of one machine.

Sharding has costs. A query that needs rows from several shards asks several machines. A change to rows on two shards needs a protocol across machines, the subject of the lesson on two-phase commit. And a new partition key later means a move of each row.

Next action: do the box below on paper, then read the answer."""

def nodes(shards):
    def draw(s, x, y):
        s.card(x + 90, y, 140, 34, "payment code", "sky")
        xs = [x, x + 116, x + 232]
        for i, cx in enumerate(xs):
            hue = "acc" if shards and i == 1 else "lilac"
            s.card(cx, y + 80, 88, 48, f"node {i + 1}", hue, sub=f"shard {i}" if shards else "every row")
        if shards:
            for cx in xs:
                s.line(x + 160, y + 36, cx + 44, y + 76, "ln", True)
        else:
            s.line(x + 140, y + 36, x + 50, y + 76, "ln", True)
            s.line(x + 90, y + 104, x + 112, y + 104, "ln", True)
            s.line(x + 206, y + 104, x + 228, y + 104, "ln", True)
    return draw

L0 = ("Two versions of three nodes. With three copies, the payment code writes to node 1, the leader, and node 1 "
      "passes each write to node 2, which passes it to node 3, so each node stores every row. With three shards, "
      "the payment code sends each write to the one node that holds its shard, so each node stores one third.")
V0 = [("Three copies", nodes(False)), ("Three shards", nodes(True))]
FIG0 = figure(
    "A copy holds every row; a shard holds a third",
    "Where the writes of one payments table go. An arrow is a write.",
    compare(L0, 132, *V0), compare(L0, 132, *V0, wide=False),
    "With copies, each node applies each write. With shards, each write goes to one node, and each shard still has its own copies (not drawn).")

# ------------------------------------------------------------------ part 2 (the video "range-vs-hash" sits here)
S1 = """Give each shard one unbroken stretch of sorted keys, and a range scan reads one shard. But a key that grows with time sends each new row to the last shard.

That scheme is key-range sharding. The router is the code that sends each request to its shard. It keeps the sorted list of boundaries: 7 strings for 8 shards. To place a key, it runs a binary search over the boundaries. 100,000 shards need 17 comparisons.

The strength is the range scan. Keys stay sorted inside a shard, and neighbour keys share a shard. Make the key the shop id, then the time, then the payment id: `M-0042#09:15:03#pay-81701`. Then the day of shop `M-0042` is one run of keys on one shard.

Where do the boundaries go? The store cuts them from the data. It sorts a sample of keys and cuts it into equal runs. The demo cuts 8 shards from 20,000 morning payments, so each shard holds 2,500 of them.

Now the afternoon starts. Each new payment has a later time than each stored payment. With the time first in the key, each new key sorts past the last boundary. On the test Mac, the demo counted `[0, 0, 0, 0, 0, 0, 0, 10000]`: all 10,000 afternoon payments on shard 7.

A split does not help. The store splits the busy shard, and the upper half is the new last shard, which takes each insert. The MongoDB manual says it directly. If the shard key value always increases, all new inserts go to the chunk with `maxKey` as its upper bound. The manual suggests hashed sharding for such a key.

This bug hides in tests. A bulk load of old payments spreads well, because the boundaries fit it. Live traffic is the problem, because each payment is the newest.

The fix is to put something before the time. With the shop first, the 10,000 afternoon payments landed 1,178 to 1,329 on each shard. The price is the other question. "Each payment from 14:00 to 14:05" was one shard, and now it asks all 8. The first field of the key decides where new rows land, so choose it from the query that must be cheap.

Next action: run the box, and guess the eight counts of each key first."""

FIG1 = figure(
    "All 10,000 new payments land on the last range",
    "Afternoon inserts per shard, out of 10,000, for two keys on the same 8 range shards.",
    bars([("Time first: shard 7", 10000, "10,000", "lilac"), ("Time first: shards 0 to 6", 0, "0 each", "lilac"),
          ("Shop first: busiest", 1329, "1,329", "mint"), ("Shop first: quietest", 1178, "1,178", "mint")],
         10000, "Bar chart. With the time first in the key, shard 7 gets all 10,000 afternoon inserts and shards 0 to 6 "
                "get 0 each. With the shop first, the busiest shard gets 1,329 and the quietest 1,178.", 0, ref=(1250, "even share 1,250")),
    bars([("Time first: shard 7", 10000, "10,000", "lilac"), ("Time first: 0 to 6", 0, "0 each", "lilac"),
          ("Shop first: busiest", 1329, "1,329", "mint"), ("Shop first: quietest", 1178, "1,178", "mint")],
         10000, "Bar chart. Time first: shard 7 gets all 10,000 inserts, the other shards 0. Shop first: 1,329 on "
                "the busiest shard and 1,178 on the quietest.", 0, wide=False),
    "Run of `RangeShardsDemo` on the test Mac. The data is seeded, so each run gives the same counts.")

# ------------------------------------------------------------------ part 3
S2 = """Hash the key, take the remainder after a division by the shard count, and new rows spread over all shards. A range over the partition key then asks each shard, and one busy key still stays on one shard.

A hash function turns a string into a number that looks random. The same string always gives the same number. The lab uses the first 8 bytes of MD5. `pay-20000` gives a remainder of 3 after a division by 8, so it lives on shard 3. Its neighbour `pay-20001` lives on shard 7. That scheme is hash sharding, written `hash mod N`.

The hash must give the same number in each process, on each machine, on each day. If not, a payment that you store today is lost tomorrow. Java's `String.hashCode()` is stable but mixes badly. On the test Mac, `pay-1`, `pay-2` and `pay-3` gave 106441804, 106441805 and 106441806: three numbers in a row.

With the time and the payment id hashed, the 10,000 afternoon payments landed 1,202 to 1,299 on each shard. The range scan is gone. "Each payment from 14:00 to 14:05" asks all 8 shards, because nothing tells the router which shards to skip.

Cassandra and DynamoDB get part of it back with a key in two parts, as the lesson on wide-column stores showed. The first part is hashed and picks the shard. The second part sorts the rows inside one partition. Hash the shop, and sort by time. Then the day of `M-0042` is one sorted run on shard 7.

A hash spreads keys, not requests. Each row with the same partition key lands on the same shard.

The demo makes a Black Friday afternoon, where `M-0042` takes each fifth payment. With the shop as the partition key, shard 7 got 3,094 of the 10,000 payments. The other shards got 823 to 1,136. More shards do not help, because the busy shop stays on one shard. The lesson on consistent hashing and hot keys splits one busy key.

Real stores seldom use `hash mod N` alone, because most keys move when N changes. The lesson on rebalancing counts that move.

Next action: run the box, and find the line where `M-0042` lands."""

FIG2 = figure(
    "One busy shop puts 3,094 payments on shard 7",
    "Inserts per shard on two afternoons, out of 10,000, with `md5(key) mod 8`.",
    bars([("Busy shop: shard 7", 3094, "3,094", "lilac"), ("Busy shop: busiest other", 1136, "1,136", "lilac"),
          ("Busy shop: quietest", 823, "823", "lilac"), ("Time hashed: busiest", 1299, "1,299", "mint"),
          ("Time hashed: quietest", 1202, "1,202", "mint")],
         3200, "Bar chart. On Black Friday, with the shop as the partition key, shard 7 gets 3,094 inserts, the busiest "
               "other shard 1,136 and the quietest 823. With the time and id hashed, the shards get 1,202 to 1,299.", 0,
         ref=(1250, "even share 1,250")),
    bars([("Busy shop: shard 7", 3094, "3,094", "lilac"), ("Busy shop: next", 1136, "1,136", "lilac"),
          ("Busy shop: quietest", 823, "823", "lilac"), ("Time hashed: top", 1299, "1,299", "mint"),
          ("Time hashed: low", 1202, "1,202", "mint")],
         3200, "Bar chart. Black Friday by shop: 3,094 on shard 7, 1,136 on the next shard, 823 on the quietest. Time "
               "hashed: 1,202 to 1,299.", 0, wide=False),
    "Run of `HashShardsDemo` on the test Mac. On Black Friday, shop `M-0042` takes each fifth payment.")

# ------------------------------------------------------------------ part 4
S3 = """Put the rows of each customer on one shard, or a group of customers in one cell. Then one customer cannot hurt the others. Place the big customers by size, not by hash.

A tenant is a customer whose data the app keeps apart from the data of other customers. Here each shop is a tenant. Almost each request is about one shop: its payments, its refunds, its balance. So the shop id is the partition key.

Notion did this with PostgreSQL. It used the workspace id as the partition key, and made 480 logical shards on 32 databases, 15 for each. Each logical shard is a schema. The post says that 480 has many divisors, so the shards stay even on 32, 40 or 48 hosts.

Later, some databases passed 90% CPU at peak traffic. Notion moved to 96 machines with 5 schemas each, and the peak fell to about 20%. The count of 480 did not change.

A tenant shard gives a wall between customers. A slow report of one shop slows its own shard. You can restore, export or delete one shop alone.

A cell takes the idea past the database. AWS calls it a cell-based architecture: isolated copies of the full workload, each with a subset of the requests and no shared state. A thin router maps each partition key to a cell. AWS gives the arithmetic: with 10 cells, a failure such as a bad deploy leaves 90% of the requests unaffected. Its guidance also says: give each cell a maximum size, grow by adding cells, and deploy to one cell at a time.

Tenants are not equal. The demo sizes 1,000 shops on a Zipf curve: the k-th biggest sends 1/k of the biggest. `T-0001` sends 2,672 payments a second, 13.4% of all. With a hash, it shares cell 6 with 97 other shops, and that cell carries 3,573 payments a second. A bad deploy to cell 6 hits 17.9% of the payments. Placement by size gives `T-0001` a cell alone, and the other 9 cells carry 1,923 to 1,926 each.

A tenant too big for one shard must split inside itself, with the keys of the parts above.

Next action: run the box, and count the shops in the cell of `T-0001`."""

FIG3 = figure(
    "By hash, the biggest shop's cell carries 3,573",
    "Payments a second per cell, for 1,000 shops on 10 cells. 20,000 a second in all.",
    bars([("Hash: cell 6, T-0001 + 97", 3573, "3,573", "lilac"), ("Hash: quietest cell", 980, "980", "lilac"),
          ("Size: cell 0, T-0001 alone", 2672, "2,672", "mint"), ("Size: busiest shared", 1926, "1,926", "mint"),
          ("Size: quietest shared", 1923, "1,923", "mint")],
         3700, "Bar chart. Placed by hash, the cell of T-0001 and 97 other shops carries 3,573 payments a second and "
               "the quietest cell 980. Placed by size, T-0001 alone carries 2,672, and the shared cells 1,923 to 1,926.", 0,
         ref=(2000, "even share 2,000")),
    bars([("Hash: cell 6", 3573, "3,573", "lilac"), ("Hash: quietest", 980, "980", "lilac"),
          ("Size: T-0001 alone", 2672, "2,672", "mint"), ("Size: busiest shared", 1926, "1,926", "mint"),
          ("Size: quietest shared", 1923, "1,923", "mint")],
         3700, "Bar chart. By hash: 3,573 in the cell of T-0001, 980 in the quietest. By size: 2,672 for T-0001 "
               "alone, 1,923 to 1,926 in the shared cells.", 0, wide=False),
    "Run of `TenantCellsDemo` on the test Mac. A shop over 2,000 payments a second gets a cell alone.")

# ------------------------------------------------------------------ the record
RANGE_OUT = """key = time first, for example 0000050400000#pay-20000
  afternoon inserts per shard: [0, 0, 0, 0, 0, 0, 0, 10000]
  shards holding 14:00 to 14:05:  [7]
  shards holding M-0042's day:    [0, 1, 2, 3, 4, 5, 6, 7]
key = merchant first, for example M-0364#0000050400000#pay-20000
  afternoon inserts per shard: [1251, 1329, 1240, 1235, 1211, 1278, 1178, 1278]
  shards holding 14:00 to 14:05:  [0, 1, 2, 3, 4, 5, 6, 7]
  shards holding M-0042's day:    [0]"""
HASH_OUT = """partition key = time + id
  normal afternoon, inserts per shard: [1248, 1223, 1202, 1229, 1277, 1264, 1299, 1258]
  Black Friday,     inserts per shard: [1248, 1223, 1202, 1229, 1277, 1264, 1299, 1258]
  shards holding 14:00 to 14:05:  [0, 1, 2, 3, 4, 5, 6, 7]
  shards holding M-0042's day:    [0, 1, 2, 3, 4, 5, 6, 7]
partition key = merchant
  normal afternoon, inserts per shard: [1173, 1307, 1397, 1195, 1167, 1379, 1024, 1358]
  Black Friday,     inserts per shard: [927, 1028, 1136, 969, 940, 1083, 823, 3094]
  shards holding 14:00 to 14:05:  [0, 1, 2, 3, 4, 5, 6, 7]
  shards holding M-0042's day:    [7]
String.hashCode() of pay-1, pay-2, pay-3: [106441804, 106441805, 106441806]"""
CELL_OUT = """T-0001 alone sends 2672 payments a second, 13.4% of all
hash of tenant id
  payments a second per cell: [1457, 1337, 1286, 1914, 2205, 980, 3573, 2739, 2921, 1588]
  T-0001 is in cell 6 with 97 other merchants
  a bad deploy to cell 6 hits 17.9% of payments; to the quietest cell, 4.9%
size-aware
  payments a second per cell: [2672, 1926, 1926, 1926, 1926, 1923, 1926, 1926, 1926, 1923]
  T-0001 is in cell 0 with 0 other merchants
  a bad deploy to cell 0 hits 13.4% of payments; to the quietest cell, 9.6%"""

L = {
 "id": "shard-01",
 "format": 2,
 "title": "Splitting data: key ranges, hashes and tenants",
 "minutes": 50,
 "goal": "By the end, you can place rows on shards by key range and by hash, and say what each one gives up. You can also find a key that sends each new row to one shard, and give a big customer a cell alone.",
 "before": [
  {"id": "repl-01", "idea": "The leader takes each write and sends it to each follower, so each copy stores every row."},
  {"id": "found-05", "idea": "In a shared-nothing system, each machine has its own disk and memory, and the machines talk only over the network."}
 ],
 "warmup": {
  "q": "8 range shards are cut from 20,000 morning payments, with the payment time first in the key, so each shard holds 2,500 of them. Then 10,000 afternoon payments arrive. How many land on the busiest shard?",
  "options": ["About 1,250, because the morning split was even",
              "About 2,500, because the last shards are a little busier",
              "All 10,000, because each new key is later than each boundary",
              "It changes from run to run, because the times are random"],
  "answer": 2,
  "why": "On the test Mac, `RangeShardsDemo` counted `[0, 0, 0, 0, 0, 0, 0, 10000]`. Each afternoon time is later than each morning time, so each new key sorts past the last boundary onto shard 7. The data is seeded, so the count is the same in each run."
 },
 "sections": [
  {"h": "Copies cannot shrink the data", "body": S0, "figure": FIG0,
   "try": {"title": "Count what one machine stores", "minutes": 3,
    "steps": ["Take a payments table of 3 TB that takes 20,000 inserts a second. One machine stores 4 TB and writes 8,000 inserts a second.",
              "Write what each machine stores and writes with one leader and 3 followers.",
              "Write the same for 8 shards, each with its own leader. Then say which plan fits."],
    "expect": "With 3 followers, each of the 4 machines stores 3 TB and applies 20,000 inserts a second. That is over the limit of 8,000. With 8 shards, each leader stores about 375 GB and takes about 2,500 inserts a second. Only the shards fit. Each shard still needs its own followers for reads and for failover."}},
  {"h": "Key ranges pile new rows on one shard", "body": S1, "figure": FIG1,
   "refs": [{"title": "MongoDB manual: choose a shard key (monotonically changing keys)", "url": MONGO_KEY, "kind": "docs"}],
   "try": {"title": "Cut ranges, then insert the afternoon", "minutes": 3,
    "steps": ["Read `RangeShardsDemo.kt`. It cuts 8 range shards from 20,000 morning keys, then adds 10,000 afternoon payments.",
              "Guess the eight afternoon counts for the key with the time first, and for the key with the shop first.",
              "Run it from the `labs` folder with the command of the box. No Docker is needed."],
    "code": kt(D + "RangeShardsDemo.kt", "sfz.shard.l01.demo.RangeShardsDemoKt"),
    "expect": "```text\n" + RANGE_OUT + "\n```\n\nThe time-first key puts each new payment on shard 7, and 14:00 to 14:05 is one shard. The shop-first key spreads the inserts, keeps the day of `M-0042` on shard 0, and sends 14:00 to 14:05 to all 8 shards."}},
  {"h": "A hash spreads keys, not requests", "body": S2, "figure": FIG2,
   "refs": [{"title": "MongoDB manual: hashed sharding", "url": "https://www.mongodb.com/docs/manual/core/hashed-sharding/", "kind": "docs"}],
   "try": {"title": "Hash the payments, then add Black Friday", "minutes": 3,
    "steps": ["Read `HashShardsDemo.kt`. Each shard is `md5(key) mod 8`, for two partition keys: time plus id, and the shop alone.",
              "Guess how many of the 10,000 Black Friday payments land on the shard of `M-0042`.",
              "Run it from the `labs` folder, and read the last line with `String.hashCode()`."],
    "code": kt(D + "HashShardsDemo.kt", "sfz.shard.l01.demo.HashShardsDemoKt"),
    "expect": "```text\n" + HASH_OUT + "\n```\n\nTime plus id spreads both afternoons, and each range asks all 8 shards. By shop, the day of `M-0042` is shard 7 alone, and on Black Friday shard 7 takes 3,094 inserts."}},
  {"h": "A shard or a cell for each customer", "body": S3, "figure": FIG3,
   "refs": [{"title": "Notion: Herding elephants, lessons learned from sharding Postgres at Notion", "url": NOTION, "kind": "read"},
            {"title": "Notion: The Great Re-shard", "url": RESHARD, "kind": "read"},
            {"title": "AWS Well-Architected REL10-BP03: use bulkhead architectures", "url": AWS, "kind": "docs"}],
   "try": {"title": "Place 1,000 shops on 10 cells", "minutes": 3,
    "steps": ["Read `TenantCellsDemo.kt`. It sizes 1,000 shops on a Zipf curve, 20,000 payments a second in all.",
              "It places them on 10 cells by a hash of the id, then by size. Guess how many shops share the cell of `T-0001` by hash.",
              "Run it from the `labs` folder."],
    "code": kt(D + "TenantCellsDemo.kt", "sfz.shard.l01.demo.TenantCellsDemoKt"),
    "expect": "```text\n" + CELL_OUT + "\n```\n\nBy hash, 97 shops share the cell of `T-0001`, and a bad deploy there hits 17.9% of the payments. By size, `T-0001` is alone and a bad deploy to its cell hits 13.4%, its own share."}}
 ],
 "analogy": "Key ranges are the supermarket of the lesson on the data model families. Each aisle holds one stretch of products in shelf order, so \"all the pasta\" is one aisle. Now shelve the products by the day they arrive, and each delivery goes to the last aisle.\n\nHash shards are the coat rail of the lesson on Redis Cluster. The ticket picks the hook, so the coats spread. A coach party that hangs 40 coats on one ticket still fills one hook.\n\nThe picture breaks at the move. A clerk carries a coat in a second, and a store copies the rows of a shard over the network.",
 "in_your_world": "Look at the ids of your busiest table. A UUIDv7, a MongoDB ObjectId, a sequence and a `created_at` all put the time first. On range shards, each new row then goes to one shard. If a cloud store shows one hot partition while the others idle, check the first field of the key. Before a split, write the main queries of the app with their rates. Choose the key from the query that must be cheap.",
 "mistake": "The usual mistake is a time-first key on range shards, tested with a bulk load of old rows. The load spreads well, because the boundaries fit it, and the first live day sends each insert to the last shard. Test with live-shaped traffic: new keys, at the rate of the busiest hour. Put the shop, the user or a hash before the time.",
 "worked": {
  "title": "Choose a partition key for the payments table",
  "steps": [
   {"say": "Start from the queries of the app and their rates at the busiest hour, not from the table. The rates below are an example.", "lang": "text",
    "code": "Q1  store a new payment                    20,000 / s\nQ2  get a payment by its id                30,000 / s\nQ3  the payments of one shop for a day        300 / s\nQ4  each payment of the last 5 minutes      1 / min   (a fraud report)"},
   {"say": "Try the creation time as a range key. Q4 reads one shard, but Q1 sends each insert to the last shard. Reject it.", "lang": "text",
    "code": "key = created_at (range)\nQ1  each insert on the last shard     rejected\nQ4  1 shard"},
   {"say": "Try the payment id, hashed, on 16 shards. Q1 and Q2 spread. Q3 asks each shard: 300 a second times 16 is 4,800 shard requests a second.", "lang": "text",
    "code": "key = hash(payment_id)\nQ1  spread, 1 shard each\nQ2  1 shard\nQ3  16 shards each = 4,800 shard requests / s\nQ4  16 shards, once a minute"},
   {"say": "Try the shop id, hashed, with the time as the sorted second part. Q3 is one partition. Q2 needs the shop too, so put the shard into the payment id, or keep a small lookup table. Check the biggest shop against the write limit of one shard.", "lang": "text",
    "code": "key = (hash(merchant_id), created_at, payment_id)\nQ1  spread, except a shop that is a hot key alone\nQ2  1 shard, through the shard in the id\nQ3  1 partition, in time order\nQ4  16 shards, once a minute"}
  ]
 },
 "lab": {
  "title": "Build a range router and a hash router, then place tenants",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/shard/l01/Sharding.kt", f"{lab}/main/kotlin/sfz/shard/l01/Tenants.kt",
            f"{lab}/main/kotlin/sfz/shard/l01/Workload.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.shard.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 16 tests failed with `NotImplementedError`.",
   "In `Sharding.kt`, write `RangeSharding.shardOf` as a binary search, then `shardsForRange`.",
   "Write `RangeSharding.fromSample` and `HashSharding.shardOf`. The test `time-ordered keys send every new payment to the last range` expects `[0, 0, 0, 0, 0, 0, 0, 10000]`.",
   "In `Tenants.kt`, write `TenantPlacement.bySize`. Run the tests again."
  ],
  "hints": [
   "Binary search: `lo = 0`, `hi = boundaries.size`. While `lo < hi`, if `boundaries[mid] <= key`, set `lo = mid + 1`, else `hi = mid`. Return `lo`.",
   "`Math.floorMod(stableHash(key), shardCount.toLong()).toInt()`. The hash can be negative, and `%` then gives a negative shard.",
   "`bySize`: sort by rate, biggest first, then by id. Give each tenant at or over `dedicatedAt` a cell alone, and put each other tenant on the shared cell with the lowest load."
  ],
  "done_when": "All 16 tests in `ShardingTest` and `TenantsTest` pass."
 },
 "drill": {
  "title": "Both routers from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `rangeShard(boundaries, key)`, a binary search where a key equal to a boundary goes to the shard on its right. Then write `hashShard(key, shards)` with a stable 64-bit hash. Name one query that each one makes cheap.",
  "answer": {"lang": "kotlin", "src": "fun rangeShard(boundaries: List<String>, key: String): Int {\n    var lo = 0\n    var hi = boundaries.size\n    while (lo < hi) {\n        val mid = (lo + hi) ushr 1\n        if (boundaries[mid] <= key) lo = mid + 1 else hi = mid // equal goes right\n    }\n    return lo // the number of boundaries <= key\n}\n\nfun hashShard(key: String, shards: Int): Int =\n    Math.floorMod(stableHash(key), shards.toLong()).toInt() // the same in each process, never negative\n\n// range: a scan over neighbour keys reads one shard\n// hash:  inserts spread whatever the key looks like\n"}
 },
 "recap": [
  "A copy stores every row and applies every write, so only a split into shards makes the data and the writes on one machine smaller.",
  "Key ranges keep neighbour keys on one shard, and a key that grows with time sends all 10,000 new rows to the last shard.",
  "A hash spreads the keys and gives up the range scan, and one busy key still puts 3,094 of 10,000 rows on one shard.",
  "A shard or a cell for each group of tenants puts a wall between customers, and the big tenants need a place by size."
 ],
 "quiz": [
  {"q": "A MongoDB collection is sharded by range on `createdAt` over 6 shards. Where do the new payments go?",
   "options": ["Over all 6 shards, after the balancer runs", "To the chunk with `maxKey` as its upper bound",
               "Nowhere, because MongoDB refuses a key that only grows", "Over all shards, because MongoDB hashes each shard key"],
   "answer": 1,
   "why": "The MongoDB manual says that with an always increasing shard key, all new inserts go to the chunk with `maxKey` as its upper bound. The balancer can move old chunks, but each new payment still lands in the newest range. MongoDB hashes only a hashed shard key."},
  {"q": "A Cassandra table has `PRIMARY KEY ((merchant_id), created_at)`. Which query asks each node?",
   "options": ["The payments of `M-0042` since 09:00", "The newest payment of `M-0042`",
               "Each payment from 14:00 to 14:05, for all shops", "The count of the payments of `M-0042` today"],
   "answer": 2,
   "why": "The shop id is hashed and picks the node. The time only sorts the rows inside one partition. A time range across all shops touches each partition, and the partitions are on each node.",
   "from": "model-05"},
  {"q": "Payments are hash-sharded by shop, and one shop sends 20% of all writes. You go from 8 shards to 64. What does the busiest shard carry compared with the average?",
   "options": ["About the same share as the average, so the skew is gone", "Still 1.6 times the average",
               "About 12.8 times the average", "Less, because the writes of one shop split over the new shards"],
   "answer": 2,
   "why": "One partition key lands on one shard, so that shard keeps at least 20%. The average share falls from 1/8 to 1/64. So the ratio goes from 0.2 / 0.125 = 1.6 to 0.2 / 0.0156, about 12.8."},
  {"q": "A team adds 3 followers to a leader that cannot keep up with its inserts. What changes?",
   "options": ["The insert rate grows by 4 times", "Nothing for the inserts: each follower applies each write too",
               "The disk of the leader fills more slowly", "The inserts spread over the 4 machines"],
   "answer": 1,
   "why": "Each follower applies each write of the leader, and each stores every row. Followers serve reads. Only a split into shards cuts the writes and the data on one machine.",
   "from": "repl-01"},
  {"q": "By hash, the biggest of 1,000 shops shares its cell with 97 others. What does placement by size do in the demo?",
   "options": ["It puts the biggest shop in a cell alone and spreads the rest evenly", "It moves the 97 other shops to one cell",
               "It splits the biggest shop over all 10 cells", "It keeps the hash, and adds an eleventh cell"],
   "answer": 0,
   "why": "`bySize` gives each shop at or over 2,000 payments a second a cell alone. Then it puts the other shops, biggest first, on the shared cell with the lowest load. The 9 shared cells carried 1,923 to 1,926 payments a second."}
 ],
 "terms": [
  {"term": "Shard", "plain": "One part of a dataset that is split over machines. Each row is in exactly one shard. Also partition, range, chunk or tablet."},
  {"term": "Partition key", "plain": "The field or fields of a row that decide its shard, such as the shop id."},
  {"term": "Key-range sharding", "plain": "Keys stay sorted, and each shard holds one stretch of them, between two boundaries."},
  {"term": "Hash sharding", "plain": "A hash of the key picks the shard, so neighbour keys land far apart."},
  {"term": "Skew and hot spot", "plain": "Skew: some shards get more rows or requests than others. A hot spot: one shard with far more load than the rest."},
  {"term": "Tenant", "plain": "A customer whose data the app keeps apart from the data of other customers."},
  {"term": "Cell", "plain": "An isolated copy of the full app and its storage for a subset of the tenants, behind a thin router."}
 ],
 "explain_back": {
  "prompt": "A teammate wants range shards on `created_at`, so that the report of last month reads one shard. Explain what occurs to new payments, suggest a key, and say what your key gives up.",
  "answer": "Each new payment has a later `created_at` than each stored row, so it sorts past the last boundary onto the last shard. One machine takes each insert, and a split only makes a new last shard. I suggest the shop id, hashed, as the partition key, with `created_at` as the sorted second part. New payments then spread, and the day of one shop is one sorted run on one shard. The key gives up a time range across all shops: the monthly report asks each shard. That report is rare, so it can run on a copy for analysis. Before we choose, we check the biggest shop against the write limit of one shard, because a hash does not split one busy key."
 },
 "deeper": {
  "minutes": 8,
  "body": "The MongoDB manual adds a detail about the hot range. When the chunk with `maxKey` splits, MongoDB puts the new `maxKey` chunk on a different shard. The hot spot moves, and it stays one shard.\n\nNotion's first post explains why it routes in its own code and not with the partitioning of PostgreSQL. It also explains why it chose 480 shards and not 512. The second post shows the move from 32 to 96 machines with no downtime.\n\nThe AWS guidance names two more anti-patterns: business logic in the router, and calls between cells. Each one joins the cells again, and a failure can then cross the wall.\n\nThe lesson \"Partitioning: consistent hashing and hot keys\" places the hash values on a ring, and splits one busy key into several."
 },
 "sources": [
  {"title": "Notion: Herding elephants, lessons learned from sharding Postgres at Notion", "url": NOTION},
  {"title": "Notion: The Great Re-shard", "url": RESHARD},
  {"title": "AWS Well-Architected Framework, REL10-BP03: use bulkhead architectures", "url": AWS},
  {"title": "MongoDB manual: choose a shard key", "url": MONGO_KEY},
  {"title": "Designing Data-Intensive Applications, 2nd edition, chapter 7 (Kleppmann and Riccomini)", "url": "https://dataintensive.net/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard01_stage.py)
from shard01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
