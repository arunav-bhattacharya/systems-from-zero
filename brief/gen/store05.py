"""Lesson store-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store05.py

The running example: card payments with ids such as `auth:2`, PENDING when the bank says yes and CAPTURED when the
money moves, the keys of the lab (labs/internals/src/test/kotlin/sfz/store/l05/LsmTest.kt). Each number and each
output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs
are listed in brief/retrofit/store-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :internals:demo -Pmain={main}"


def kt(path, main=None, lines=None):
    """A Kotlin file of the lab, read from disk. lines: (first, last), 1-based, for an excerpt."""
    src = read(path)
    if lines:
        src = "\n".join(src.splitlines()[lines[0] - 1:lines[1]]) + "\n"
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": src, "file": path}
    if main:
        c["run"] = demo(main)
    return c


def code(lang, title, src):
    """Commands that the learner types: they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


BLOOM_DEMO = f"{lab}/demo/kotlin/sfz/store/l05/demo/BloomDemo.kt"
LSM_SOLUTION = f"{lab}/solution/kotlin/sfz/store/l05/LsmStore.kt"
RDB = "https://github.com/facebook/rocksdb/wiki/"
CAS = "https://cassandra.apache.org/doc/5.0/cassandra/managing/operating/compaction/"
MYROCKS = "https://www.vldb.org/pvldb/vol13/p3217-matsunobu.pdf"

# ------------------------------------------------------------------ part 1
S0 = """Insert keys in random order into a B+tree, and each insert dirties its own page. The box below measures it in PostgreSQL 18.7.

The B+tree of the lesson "B+trees" changes data in place. An insert finds its leaf, changes that 8 KB page in memory, and later writes the full page back. Keys in time order all land on the rightmost leaf, so one page takes many inserts before its write. Random keys land on a different leaf each time.

The box fills two tables with 1,000,000 rows each. One has `uuidv7()` keys, which start with the time. The other has `gen_random_uuid()` keys, which are random. After a `CHECKPOINT`, it inserts 10,000 more rows into each table. Three runs on the test Mac gave this:

- Time-ordered keys: 105 dirty pages and 1.55 MB of write-ahead log in each run.
- Random keys: 4,238 to 4,319 dirty pages and 26.3 to 26.6 MB of log.

Most of the random log is whole pages. After a checkpoint, the first change to a page copies the full page into the log. The lesson "Write-ahead logging and crash recovery" explains why. The new rows hold 24 bytes of data each, about 240 KB in all. So the random inserts write over 100 bytes of log for each byte that they keep. That ratio is the write amplification.

The fix is to sort in memory first. An LSM tree, the log-structured merge tree of O'Neil and three colleagues (1996), puts each write into a sorted map in memory, the memtable. When the memtable is full, it goes to disk in key order as one file, in one sequential write. That file is an SSTable, a sorted string table, and it never changes after the write.

Next action: run the box, and write which insert you expect to log more, and by how much."""


def leaves(ordered):
    def draw(s, x, y):
        s.card(x + 100, y, 120, 34, "root", "stone")
        for i in range(5):
            hot = i == 4 or not ordered
            s.card(x + 4 + i * 63, y + 52, 58, 34, "leaf", "lilac" if hot else "stone")
        if ordered:
            s.line(x + 220, y + 26, x + 289, y + 48, "ln", True)
            s.card(x + 40, y + 98, 240, 30, "few pages dirty", "stone")
        else:
            for i in range(5):
                s.line(x + 160, y + 36, x + 33 + i * 63, y + 48, "ln", True)
            s.card(x + 40, y + 98, 240, 30, "a page dirty per insert", "acc")
    return draw


L0 = ("Two versions of one index. With time-ordered keys, each new key goes to the rightmost leaf, so one page takes "
      "the inserts. With random keys, the inserts go to each leaf of the index, so each insert dirties a page.")
V0 = [("Time-ordered keys (uuidv7)", leaves(True)), ("Random keys (gen_random_uuid)", leaves(False))]
FIG0 = figure(
    "Random keys dirty a leaf page for each insert",
    "Where 10,000 new keys land in a B+tree index of about 4,900 pages. A card is one 8 KB page.",
    compare(L0, 132, *V0), compare(L0, 132, *V0, wide=False),
    "Runs of the box on the test Mac: 105 dirty pages for ordered keys, 4,238 to 4,319 for random keys.")

TRY0 = code("postgresql", "psql", r"""
CREATE TABLE ledger_v7 (id uuid PRIMARY KEY, amount_cents bigint);
CREATE TABLE ledger_v4 (id uuid PRIMARY KEY, amount_cents bigint);
INSERT INTO ledger_v7 SELECT uuidv7(), g FROM generate_series(1, 1000000) g;
INSERT INTO ledger_v4 SELECT gen_random_uuid(), g FROM generate_series(1, 1000000) g;

CHECKPOINT;
EXPLAIN (ANALYZE, WAL, COSTS OFF, TIMING OFF)
  INSERT INTO ledger_v7 SELECT uuidv7(), g FROM generate_series(1, 10000) g;
CHECKPOINT;
EXPLAIN (ANALYZE, WAL, COSTS OFF, TIMING OFF)
  INSERT INTO ledger_v4 SELECT gen_random_uuid(), g FROM generate_series(1, 10000) g;
""")

# ------------------------------------------------------------------ part 2 (the video "lsm-tree" sits here)
S1 = """Read the memtable first, then the SSTables from the newest to the oldest, and stop at the first one that knows the key.

Take the payment `auth:2`. The bank says yes, and the store writes PENDING. A flush puts it in SSTable 1. The money moves, and the store writes CAPTURED, which a second flush puts in SSTable 2. Now the disk holds two versions, and neither file changed. Only the order of the files says which version is current.

A read of `auth:2` asks the memtable, then SSTable 2. SSTable 2 answers CAPTURED, and the read stops. SSTable 1 is never asked.

A delete cannot change an old file either. It writes a tombstone, a record that says "this key is deleted". If the first file that knows a key holds a tombstone, the answer is "not found". The read must stop there, or an old file returns the deleted value.

One file costs one read. An SSTable is records in key order, in blocks. A sparse index holds only the first key of each block. In the lab, a block is 16 records, so 1,000 records need 63 index entries, and the test counts exactly one read for each lookup.

The count of files is the problem. A key that only the oldest of 20 SSTables holds costs 19 useless block reads first. The number of disk reads for one lookup is the read amplification.

Cassandra 5.0.9, in the box, is an LSM tree that you can watch. It keeps each column as a cell with its own timestamp, so a read can merge cells from more than one file.

Next action: run the box, and write which SSTables each traced read touches before you read the trace."""

FIG1 = figure(
    "The newest file that knows the key answers",
    "The messages of one read of `auth:2`, from the top to the bottom.",
    sequence("Sequence: the read asks the memtable for auth:2 and gets nothing. It asks SSTable 2, which answers CAPTURED. "
             "SSTable 1, with the old PENDING, is never asked.",
             [("Read", "sky"), ("Memtable", "butter"), ("SSTable 2", "lilac"), ("SSTable 1", "lilac")],
             [("call", 0, 1, "get auth:2"), ("reply", 1, 0, "not here"), ("call", 0, 2, "get auth:2"),
              ("reply*", 2, 0, "CAPTURED"), ("note", 3, ("never asked", "not asked"), "stone", ("holds the old PENDING", "old PENDING"))]),
    sequence("Sequence: the read asks the memtable, then SSTable 2, which answers CAPTURED. SSTable 1 is never asked.",
             [("Read", "sky"), (("Memtable", "Mem"), "butter"), (("SSTable 2", "SST 2"), "lilac"), (("SSTable 1", "SST 1"), "lilac")],
             [("call", 0, 1, "get auth:2"), ("reply", 1, 0, "not here"), ("call", 0, 2, "get auth:2"),
              ("reply*", 2, 0, "CAPTURED"), ("note", 3, ("never asked", "not asked"), "stone", ("holds the old PENDING", "old PENDING"))], wide=False),
    "The order of `LsmStore.get` in the lab. A tombstone in SSTable 2 stops the read in the same place, with \"not found\".")

TRY1 = code("bash", "a shell in the Cassandra container", r"""
cqlsh -e "CREATE KEYSPACE lsm WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};
          CREATE TABLE lsm.auths (id int PRIMARY KEY, status text);"
for i in $(seq 1 1000); do echo "INSERT INTO lsm.auths (id, status) VALUES ($i, 'AUTHORIZED');"; done > /tmp/load.cql
cqlsh -f /tmp/load.cql
nodetool tablestats lsm.auths | grep -E 'SSTable count|Memtable cell count'
nodetool flush lsm auths
nodetool tablestats lsm.auths | grep -E 'SSTable count|Memtable cell count'
ls /var/lib/cassandra/data/lsm/auths-*/

for i in $(seq 1 100); do echo "UPDATE lsm.auths SET status = 'CAPTURED' WHERE id = $i;"; done > /tmp/upd.cql
cqlsh -f /tmp/upd.cql
nodetool flush lsm auths
cqlsh -e "TRACING ON; SELECT * FROM lsm.auths WHERE id = 7; SELECT * FROM lsm.auths WHERE id = 700;" \
  | grep -E 'Merging|Bloom|Partition index|live rows'
""")

# ------------------------------------------------------------------ part 3
S2 = """Give each SSTable a Bloom filter of 10 bits for each key. Then a read skips about 99% of the files that lack its key.

A Bloom filter is an array of m bits, all 0, and k hash functions. To add a key, set the k bits that its hashes pick. To check a key, read the same k bits. One bit at 0 means that the key was never added, so the read skips the file. All bits at 1 means "maybe": the key is there, or other keys set those bits.

A wrong "maybe" is a false positive, and it costs one wasted block read. A wrong "no" never occurs, so the filter never hides data.

For n keys in m bits, the false positive rate is about (1 − e^(−kn/m))^k. It is lowest when k is about 0.69 times the bits for each key. The demo of the box measures it with 100,000 payment ids and 1,000,000 ids that it never added. On the test Mac, 10 bits for each key and 7 hashes gave 0.81%, and the formula gives 0.82%. Each 2 more bits cut the rate by about 2.5 times.

Other stores agree. The RocksDB wiki gives 1% at 9.9 bits for each key and 0.1% at 15.5. Cassandra 5.0.9 uses `bloom_filter_fp_chance = 0.01` by default. In the box of the part above, its filter file for 1,000 keys was 1,264 bytes, about 10 bits for each key.

A filter answers one question only: is this exact key here? A range query, such as "the payments of card 4242 today", cannot use it. It opens each file whose key range overlaps. Also, you cannot remove a key from a Bloom filter. An SSTable never changes, so it never needs to.

Next action: run the demo, and write the rate that you expect at 10 bits for each key."""

BL = [("2 bits/key", 39.24, "39.24%", "lilac"), ("4 bits/key", 14.74, "14.74%", "lilac"), ("6 bits/key", 5.62, "5.62%", "lilac"),
      ("8 bits/key", 2.16, "2.16%", "lilac"), ("10 bits/key", 0.81, "0.81%", "lilac"), ("16 bits/key", 0.04, "0.04%", "lilac")]
BLL = ("False positive rate of a Bloom filter by bits for each key: 2 bits 39.24%, 4 bits 14.74%, 6 bits 5.62%, "
       "8 bits 2.16%, 10 bits 0.81%, 16 bits 0.04%.")
FIG2 = figure(
    "10 bits a key give about 1% false positives",
    "The measured false positive rate for 1,000,000 absent ids, by the bits for each key. Shorter is better.",
    bars(BL, 40, BLL, 4), bars(BL, 40, BLL, 4, wide=False),
    "`BloomDemo` on the test Mac, three runs with the same result. 12 bits gave 0.31%. With 1,000,000 keys, the rates stay the same.")

TRY2 = code("bash", "terminal, in labs/", f"""
{demo("sfz.store.l05.demo.BloomDemoKt")}
{demo("sfz.store.l05.demo.BloomDemoKt")} -Pargs=1000000
""")

# ------------------------------------------------------------------ part 4
S3 = """Merge SSTables in the background, keep the newest version of each key, and delete the inputs. That job is compaction.

With no compaction, each flush adds a file. Reads check more files, and each old version and each deleted key still takes disk space. The disk bytes for each byte of live data is the space amplification.

A merge works like the merge of sorted card piles. Read the files in key order at the same time, take the smallest key, keep its newest version, and write new files. A tombstone can go only when no older file can still hold its key. If it goes earlier, the old value returns.

The way to choose the files is the main setting of an LSM tree:

1. Leveled compaction, the default of RocksDB. Level 0 holds the flushed files. When it has 4 files, they merge into level 1. Each lower level is one sorted run, in files of 64 MB, and each level is 10 times bigger than the one above. A read checks at most one file for each level. The price is writes: the RocksDB wiki says that the write amplification is often larger than 10.
2. Size-tiered compaction, the default of a Cassandra 5.0.9 table. It waits for 4 files of a similar size and merges them into one. Each byte gets fewer rewrites, but a key can sit in more files, so reads check more of them.

Cassandra 5.0 also has the Unified Compaction Strategy (UCS). Its docs recommend it for most workloads. They show the two ways as two ends of one dial. `T4` is tiered with a fan factor of 4, and `L10` is leveled with 10. `T4` is the default of UCS.

Cassandra keeps a tombstone for `gc_grace_seconds`, 864,000 seconds (10 days) on the test Mac. Another copy of the row can miss the delete. Then a repair copies the old row back. The docs call such an object a zombie.

Next action: run the box, and write if the tombstone of id 500 survives `nodetool compact`."""


def levels(leveled):
    def draw(s, x, y):
        if leveled:
            s.card(x + 10, y, 300, 34, "level 1: one sorted run", "lilac")
            s.card(x + 10, y + 46, 300, 34, "level 2: one run, 10 times bigger", "lilac")
            s.card(x + 10, y + 96, 300, 34, "a read checks 1 file per level", "stone")
        else:
            for row in range(2):
                for i in range(4):
                    s.card(x + 10 + i * 76, y + row * 46, 66, 34, "file", "lilac")
            s.card(x + 10, y + 96, 300, 34, "a read checks each file", "acc")
    return draw


L3 = ("Two versions of one store. Leveled compaction keeps each level as one sorted run, so a read checks one file for "
      "each level. Size-tiered compaction keeps groups of files of a similar size, so a read checks each file.")
V3 = [("Leveled (RocksDB default)", levels(True)), ("Size-tiered (Cassandra default)", levels(False))]
FIG3 = figure(
    "Tiered compaction writes less, reads more",
    "Where the files of one store live after many flushes. A card is one SSTable.",
    compare(L3, 132, *V3), compare(L3, 132, *V3, wide=False),
    "From the RocksDB wiki (Leveled Compaction) and the Cassandra 5.0 docs (UCS). Leveled pays with rewrites, often more than 10.")

TRY3 = code("bash", "a shell in the Cassandra container", r"""
cqlsh -e "DELETE FROM lsm.auths WHERE id = 500;"
nodetool flush lsm auths
cd /var/lib/cassandra/data/lsm/auths-*/
ls *Data.db
/opt/cassandra/tools/bin/sstabledump nb-3-big-Data.db -k 500

nodetool compact lsm auths
ls *Data.db
/opt/cassandra/tools/bin/sstabledump nb-4-big-Data.db -k 500 | grep -E 'key|deletion_info'
cqlsh -e "SELECT * FROM lsm.auths WHERE id = 500;"
""")

# ------------------------------------------------------------------ part 5
S4 = """Choose an LSM tree for many writes that you read back by key, and a B+tree for many reads and range scans.

The RUM conjecture (Athanassoulis and colleagues, 2016) names three costs: read, update and memory. A design that limits two of them pays with the third. A B+tree limits reads to a few pages, and it pays with a page write for each random insert and with part-empty pages. An LSM tree makes writes sequential, and it pays with reads across files and with dead versions until compaction.

The best evidence is from Facebook. It moved its main MySQL user database, UDB, from InnoDB to MyRocks, MySQL on RocksDB. The paper of Matsunobu, Dong and Lee (VLDB 2020) gives these results:

- The migration ended in August 2017.
- The same data took 62.3% less space than in compressed InnoDB.
- Bytes written to flash storage went down by 75%.
- UDB needed less than half the servers.

The paper also says where InnoDB lost. Fragmentation wasted 25 to 30% of the space. Compression put each 16 KB page into a fixed slot, often 8 KB, so a page that compressed to 5 KB still took 8 KB.

That is not proof that an LSM tree is always faster. UDB was heavy on writes, and its data did not fit in memory. A short benchmark of an empty store has nothing to compact, so it flatters the LSM tree. Range scans merge each level, and a Bloom filter cannot help them. Test your own mix for long enough that compaction starts.

Large values add one more choice. Compaction copies values with their keys. WiscKey (Lu and colleagues, FAST 2016) keeps only keys and pointers in the tree and puts values in a separate log. Its paper reports loads 2.5 to 111 times faster than LevelDB, and random lookups 1.6 to 14 times faster. RocksDB has the idea as BlobDB, with the options `enable_blob_files` and `min_blob_size`.

Next action: name one table of your services that takes many writes, and say which design fits it."""

# ------------------------------------------------------------------ the record
L = {
 "id": "store-05",
 "format": 2,
 "title": "LSM trees, SSTables and Bloom filters",
 "minutes": 60,
 "goal": "By the end, you can follow a write, a read and a compaction through an LSM tree. You can size a Bloom filter, and say when an LSM tree beats a B+tree.",
 "before": [
  {"id": "store-04", "idea": "A B+tree changes its pages in place, and an insert dirties the leaf page where the key belongs."},
  {"id": "store-01", "idea": "An append to the end of one file is the cheapest write a disk does, but the file has no order."}
 ],
 "warmup": {
  "q": "After a `CHECKPOINT`, PostgreSQL inserts 10,000 rows into a table of 1,000,000 rows with a UUID primary key. Random keys write how much write-ahead log, compared with time-ordered keys?",
  "options": ["About the same amount, because the row count is the same",
              "About 2 times as much",
              "About 17 times as much",
              "About 1,000 times as much"],
  "answer": 2,
  "why": "On the test Mac, the time-ordered keys logged 1.55 MB and the random keys 26.3 to 26.6 MB, in three runs. Random keys dirty a leaf page for each insert, and the first change to a page after a checkpoint logs the full page."
 },
 "sections": [
  {"h": "Random keys cost a B+tree a page each", "body": S0, "figure": FIG0,
   "refs": [{"title": "O'Neil, Cheng, Gawlick, O'Neil: The Log-Structured Merge-Tree (1996)", "url": "https://www.cs.umb.edu/~poneil/lsmtree.pdf", "kind": "read"}],
   "try": {"title": "Count what random keys cost", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. The two big inserts take some seconds.",
              "Stop PostgreSQL before the next box: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY0,
    "expect": "```text\n Insert on ledger_v7 (actual rows=0.00 loops=1)\n   Buffers: shared hit=20354 read=2 dirtied=105 written=102\n   WAL: records=20038 fpi=3 bytes=1553069\n...\n Insert on ledger_v4 (actual rows=0.00 loops=1)\n   Buffers: shared hit=40175 dirtied=4238 written=87\n   WAL: records=20023 fpi=4151 bytes=26550385 buffers full=2743\n```\n\nThe output is trimmed. Each insert writes about 20,000 log records: one for each row and one for each index entry. The random keys log about 4,200 full-page images (`fpi`) and 17 times the bytes. Your counts can be a little different, but the ratio stays."}},
  {"h": "Read the newest file first", "body": S1, "figure": FIG1,
   "refs": [{"title": "RocksDB wiki: MemTable", "url": RDB + "MemTable", "kind": "docs"}],
   "try": {"title": "Watch Cassandra flush and read", "minutes": 6,
    "steps": ["From `labs`, start Cassandra: `docker compose -f env/cassandra.yml up -d --wait`. It takes about one minute.",
              "Open a shell in it: `docker compose -f env/cassandra.yml exec cassandra bash`.",
              "Run the first block, and read the SSTable count before and after `nodetool flush`.",
              "Run the second block. Keep Cassandra running for the box of compaction."],
    "code": TRY1,
    "expect": "```text\n\t\tSSTable count: 0\n\t\tOld SSTable count: 0\n\t\tMemtable cell count: 1000\n\t\tSSTable count: 1\n\t\tOld SSTable count: 0\n\t\tMemtable cell count: 0\nnb-1-big-CompressionInfo.db\nnb-1-big-Data.db\nnb-1-big-Digest.crc32\nnb-1-big-Filter.db\nnb-1-big-Index.db\nnb-1-big-Statistics.db\nnb-1-big-Summary.db\nnb-1-big-TOC.txt\n Merging memtable contents\n Partition index found for sstable 2, size = 0\n Partition index found for sstable 1, size = 0\n Read 1 live rows and 0 tombstone cells\n Merging memtable contents\n Bloom filter allows skipping sstable 2\n Partition index found for sstable 1, size = 0\n Read 1 live rows and 0 tombstone cells\n```\n\nThe trace columns are trimmed. `Filter.db` is the Bloom filter of the file. Id 7 is in SSTable 1 and, after its update, in SSTable 2, so its read merges the two. The Bloom filter of SSTable 2 rules out id 700, so only SSTable 1 is read."}},
  {"h": "A Bloom filter skips most files", "body": S2, "figure": FIG2,
   "refs": [{"title": "RocksDB wiki: RocksDB Bloom Filter", "url": RDB + "RocksDB-Bloom-Filter", "kind": "docs"}],
   "try": {"title": "Measure false positives", "minutes": 3,
    "steps": ["Write the rate that you expect at 10 bits for each key.",
              "From the `labs` folder, run the first line of the box.",
              "Run the second line, with 10 times the keys. Compare the rates."],
    "code": dict(TRY2, file=BLOOM_DEMO),
    "expect": "```text\nbits/key  hashes  filter size  measured FP  formula\n       2       1      24.4 KB       39.24%   39.35%\n       4       3      48.8 KB       14.74%   14.69%\n       6       4      73.2 KB        5.62%    5.61%\n       8       6      97.7 KB        2.16%    2.16%\n      10       7     122.1 KB        0.81%    0.82%\n      12       8     146.5 KB        0.31%    0.31%\n      16      11     195.3 KB        0.04%    0.05%\n```\n\nWith 1,000,000 keys, each filter is 10 times bigger, and 10 bits for each key gives 0.82%. The rate depends on the bits for each key, not on the count of keys."}},
  {"h": "Compaction merges files", "body": S3, "figure": FIG3,
   "refs": [{"title": "RocksDB wiki: Leveled Compaction", "url": RDB + "Leveled-Compaction", "kind": "docs"},
            {"title": "Cassandra 5.0: Unified Compaction Strategy", "url": CAS + "ucs.html", "kind": "docs"},
            {"title": "Cassandra 5.0: Tombstones", "url": CAS + "tombstones.html", "kind": "docs"}],
   "try": {"title": "Follow a tombstone", "minutes": 4,
    "steps": ["In the Cassandra shell of the box above, run the first block. It deletes id 500 and flushes.",
              "Write if the tombstone survives a full compaction. Then run the second block.",
              "Type `exit`, and from `labs` stop Cassandra: `docker compose -f env/cassandra.yml down -v`."],
    "code": TRY3,
    "expect": "The delete makes a third SSTable that holds only a tombstone for partition 500:\n\n```text\nnb-1-big-Data.db\nnb-2-big-Data.db\nnb-3-big-Data.db\n[\n  {\n    \"table kind\" : \"REGULAR\",\n    \"partition\" : {\n      \"key\" : [ \"500\" ],\n      \"position\" : 18,\n      \"deletion_info\" : { \"marked_deleted\" : \"2026-12-20T13:54:42.975655Z\", \"local_delete_time\" : \"2026-12-20T13:54:42Z\" }\n    },\n    \"rows\" : [ ]\n  }\n]\n```\n\nAfter the compaction, one file is left, and it still holds the tombstone:\n\n```text\nnb-4-big-Data.db\n      \"key\" : [ \"500\" ],\n      \"deletion_info\" : { \"marked_deleted\" : \"2026-12-20T13:54:42.975655Z\", \"local_delete_time\" : \"2026-12-20T13:54:42Z\" }\n```\n\nThe SELECT returns 0 rows. The tombstone stays until `gc_grace_seconds` ends. Your timestamps are different."}},
  {"h": "When an LSM tree wins", "body": S4,
   "no_figure": "The part gives a list of four sourced results and a rule. No relation between things needs a drawing, and the compare box below the parts shows the two write paths.",
   "refs": [{"title": "Matsunobu, Dong, Lee: MyRocks (PVLDB 13(12), 2020)", "url": MYROCKS, "kind": "read"},
            {"title": "Lu and colleagues: WiscKey (FAST 2016)", "url": "https://www.usenix.org/conference/fast16/technical-sessions/presentation/lu", "kind": "read"},
            {"title": "RocksDB wiki: BlobDB", "url": RDB + "BlobDB", "kind": "docs"},
            {"title": "Athanassoulis and colleagues: The RUM Conjecture (EDBT 2016)", "url": "https://openproceedings.org/2016/conf/edbt/paper-12.pdf", "kind": "read"}]}
 ],
 "analogy": "A clerk files payment forms. The B+tree is the supermarket of the lesson \"B+trees\": a walk to the right shelf for each item, slow for each form. So the clerk keeps the new forms in one pile on the desk, in order by number: the memtable. When the pile is full, the clerk binds it into a booklet and puts it on the shelf, newest in front: an SSTable. The clerk finds a form in the pile, or in the first booklet from the front that has it. The picture breaks at the Bloom filter: a real clerk cannot know that a booklet lacks a form without a look inside.",
 "in_your_world": "You meet LSM trees in Cassandra, ScyllaDB, RocksDB, and in Kafka Streams state stores, which use RocksDB. When a Cassandra read is slow, `nodetool tablestats` gives the SSTable count and the Bloom filter false ratio of the table. A tombstone warning in the Cassandra log means that a read scanned many deleted cells, a common result of a queue table in Cassandra.",
 "mistake": "The usual mistake is to use a table in an LSM store as a queue: insert a job, then delete it. Each delete is a tombstone, and a read of the oldest jobs scans each tombstone until compaction removes it, after `gc_grace_seconds`. Keep a queue in a store that removes data in place, or partition the jobs by time and drop old partitions.",
 "compare": {
  "title": "One random-key insert: B+tree and LSM tree",
  "a": {"label": "B+tree (PostgreSQL)", "lang": "text", "title": "update in place",
        "src": "1. go down the index to the leaf\n2. read the leaf: frequently a random read\n3. change the leaf in memory, mark it dirty\n4. log record; a full page image if this is the\n   first change of the page after a checkpoint\n5. later: write the full 8 KB page back\n\nwrite cost: about one page for each insert\nread cost:  one page for each level"},
  "b": {"label": "LSM tree (RocksDB)", "lang": "text", "title": "write out of place",
        "src": "1. append to the write-ahead log\n2. insert into the memtable (memory)\n3. later: flush 64 MB of sorted keys in one\n   sequential write\n4. later: compaction writes the key again at\n   each level\n\nwrite cost: sequential, several times over\nread cost:  memtable, then files newest first"},
  "note": "The B+tree pays at the insert, with a random page write. The LSM tree pays later, with compaction and with reads across files. 64 MB is the default memtable size of RocksDB (`write_buffer_size`)."
 },
 "worked": {
  "title": "Size the Bloom filters for 200 million payment ids",
  "steps": [
   {"say": "Start from the false positive rate p that you want. With the best number of hashes, the bits for each key are -ln(p) / (ln 2)^2.", "lang": "kotlin",
    "code": "import kotlin.math.ln\n\nfun bitsPerKey(p: Double) = -ln(p) / (ln(2.0) * ln(2.0))\n\nbitsPerKey(0.01)   // 9.59\nbitsPerKey(0.001)  // 14.38"},
   {"say": "Turn the bits into memory. The filters stay in memory, so this is a line in the memory budget.", "lang": "text",
    "code": "1%:   200,000,000 x  9.59 bits / 8 = 240 MB\n0.1%: 200,000,000 x 14.38 bits / 8 = 359 MB"},
   {"say": "Choose the number of hashes: about 0.69 times the bits for each key. More hashes cost CPU time on each lookup.", "lang": "text",
    "code": "k = 0.69 x 9.59  = 6.6, so 7 hashes for 1%\nk = 0.69 x 14.38 = 9.9, so 10 hashes for 0.1%"},
   {"say": "Compare with the run. The demo measured 0.81% with 10 bits and 7 hashes, so the formula holds.", "lang": "text",
    "code": "      10       7     122.1 KB        0.81%    0.82%"}
  ]
 },
 "lab": {
  "title": "Build an LSM store: memtable, SSTables and Bloom filters",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/store/l05/BloomFilter.kt", f"{lab}/main/kotlin/sfz/store/l05/SSTable.kt", f"{lab}/main/kotlin/sfz/store/l05/LsmStore.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 tests failed.",
   "Read the file format at the top of `SSTable.kt`, and the given parts of `BloomFilter.kt`.",
   "Write `BloomFilter.add` and `mightContain`. The 3 tests of `BloomFilterTest` pass.",
   "Write `SSTable.get`: the filter, then `blockFor`, then one read of the block, then a scan.",
   "Write `put`, `delete`, `get`, `flush` and `compact` in `LsmStore.kt`. All 13 tests pass."
  ],
  "hints": [
   "`memtable[key]` returns null for a tombstone and for a missing key. `memtable.containsKey(key)` tells them apart.",
   "In `SSTable.get`, a block ends where the next block starts, or at `dataEnd`. Fill one `ByteBuffer` of that size with `readFully`: the test counts that read.",
   "In `compact`, walk `tables.asReversed()` (oldest first) into one `TreeMap`, so newer values win. Drop the null values before the write."
  ],
  "done_when": "All 13 tests in `BloomFilterTest` and `LsmTest` pass."
 },
 "drill": {
  "title": "Write the read path and compaction",
  "minutes": 5,
  "prompt": "Close the lab. You have `memtable: TreeMap<String, ByteArray?>`, where null is a tombstone, and `tables: List<SSTable>`, newest first. `SSTable.get` returns `Value`, `Tombstone` or `Missing`. Write `get(key)`, `flush()` and `compact()`. Then say why `compact` can drop each tombstone here, and when a real store cannot.",
  "answer": kt(LSM_SOLUTION, lines=(69, 117))
 },
 "recap": [
  "Random keys make a B+tree dirty a page for each insert: about 4,300 pages for 10,000 rows on the test Mac.",
  "An LSM tree sorts writes in the memtable, flushes them as SSTables that never change, and reads the newest file first.",
  "A Bloom filter of 10 bits for each key lets a read skip about 99% of the files that lack the key.",
  "Compaction merges files and drops old versions; leveled compaction reads fewer files, and tiered compaction writes less.",
  "An LSM tree wins for many writes read back by key, and a B+tree wins for reads and ranges."
 ],
 "quiz": [
  {"q": "The memtable holds a tombstone for `auth:3`, and SSTable 1 holds `auth:3` = PENDING. What does a read of `auth:3` return?",
   "options": ["PENDING, from the only file that holds a value for the key, because the memtable holds none", "Not found, because the read stops at the tombstone",
               "An error, because two versions disagree", "PENDING after the next compaction"],
   "answer": 1,
   "why": "The first place that knows the key answers, and a tombstone is an answer: \"deleted\". A read that goes on to SSTable 1 brings a deleted payment back."},
  {"q": "A Bloom filter of an SSTable says \"maybe\" for `auth:777`. What is true?",
   "options": ["The key is in the file", "The key is in the file, or other keys set its bits",
               "The key was in the file at one time, and a later delete removed it from the file", "The filter must be rebuilt"],
   "answer": 1,
   "why": "All the bits of the key are 1. Either the key was added, or other keys set the same bits. The second case is a false positive, about 1% with 10 bits for each key."},
  {"q": "Why does a range query, such as the payments of one card today, get no help from Bloom filters?",
   "options": ["A filter answers only for one exact key", "Filters work only on the newest file",
               "A range query reads the memtable only", "Filters are off for range queries in RocksDB"],
   "answer": 0,
   "why": "A Bloom filter hashes one key. A range has no single key to hash, so the read opens each file whose key range overlaps."},
  {"q": "In the box, 10,000 random UUID inserts dirtied about 4,300 pages, and ordered ones 105. Why do the ordered keys dirty so few pages?",
   "options": ["PostgreSQL compresses ordered keys, so each page holds ten times as many entries", "Ordered keys skip the index",
               "Each new key goes to the rightmost leaf, so one page takes many inserts", "Ordered keys write no log"],
   "answer": 2,
   "why": "A B+tree keeps keys in order in its leaves. A key bigger than each key before it goes to the last leaf, so the inserts share a few pages until a split.",
   "from": "store-04"},
  {"q": "Cassandra keeps a tombstone for `gc_grace_seconds`, also through a compaction. Why?",
   "options": ["To make reads faster, because a read can skip each file that holds a tombstone", "A replica that missed the delete can bring the row back in a repair",
               "Tombstones are too small to matter", "The Bloom filter needs it"],
   "answer": 1,
   "why": "Another copy of the row can miss the delete. If the tombstone goes, a repair copies the old row back, and the docs call that a zombie."}
 ],
 "terms": [
  {"term": "LSM tree", "plain": "A store that sorts writes in memory and writes them to disk as sorted files that never change, then merges the files."},
  {"term": "Memtable", "plain": "The sorted map in memory that takes each new write."},
  {"term": "SSTable", "plain": "A sorted file of keys and values that never changes after its write."},
  {"term": "Tombstone", "plain": "A record that says that a key is deleted."},
  {"term": "Bloom filter", "plain": "A bit array that says \"definitely not here\" or \"maybe here\" for a key."},
  {"term": "Compaction", "plain": "The background merge of SSTables that keeps the newest version of each key."},
  {"term": "Write, read and space amplification", "plain": "Bytes written, reads made and disk bytes used, for each byte or lookup of live data."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why your payment events table runs on Cassandra and not on PostgreSQL. Explain what an LSM tree does with a write, what it costs on a read, and when PostgreSQL is the better choice.",
  "answer": "Cassandra puts each write into a sorted memtable and later flushes it as one sorted file, so a write never dirties a random page. A read checks the memtable and then the files from the newest, and a Bloom filter skips about 99% of the files that lack the key. Compaction merges the files in the background, so the file count stays small. The table takes many inserts and reads them back by key, so that fits. For reports with range scans and joins, or for a table with many reads and few writes, PostgreSQL with a B+tree is the better choice."
 },
 "deeper": {
  "minutes": 10,
  "body": "Which files make up the store? The lab trusts the file names on disk. A crash in the middle of a compaction can leave the new file and its inputs. RocksDB keeps a MANIFEST, a small log of changes to the set of live files, so a compaction takes effect all at once.\n\nThe memtable is lost in a crash, so each write first goes to a write-ahead log. The lab test `without a write-ahead log a crash loses the memtable but keeps the flushed tables` shows the gap. The lesson \"Write-ahead logging and crash recovery\" closes it.\n\nThe UCS page of the Cassandra 5.0 docs gives the full model of the dial, with the fan factor of each level."
 },
 "sources": [
  {"title": "O'Neil, Cheng, Gawlick, O'Neil: The Log-Structured Merge-Tree (LSM-Tree), Acta Informatica 1996", "url": "https://www.cs.umb.edu/~poneil/lsmtree.pdf"},
  {"title": "Matsunobu, Dong, Lee: MyRocks (PVLDB 13(12), 2020)", "url": MYROCKS},
  {"title": "Cassandra 5.0: Unified Compaction Strategy (UCS)", "url": CAS + "ucs.html"},
  {"title": "RocksDB wiki: RocksDB Bloom Filter", "url": RDB + "RocksDB-Bloom-Filter"},
  {"title": "Lu, Pillai, Arpaci-Dusseau, Arpaci-Dusseau: WiscKey (FAST 2016)", "url": "https://www.usenix.org/conference/fast16/technical-sessions/presentation/lu"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/store05_stage.py)
from store05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
