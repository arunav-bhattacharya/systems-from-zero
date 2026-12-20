"""Lesson store-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store08.py

Four questions that a sorted index cannot answer: a word in a name, a stretch of time that never stops growing, a box
on a map, and the nearest meaning. Each number and each output in the text comes from a run on the test Mac (Apple M2
Max): OpenSearch 3.9.0 (Lucene 10.5.1), TimescaleDB 2.31.0 on PostgreSQL 18.6, PostgreSQL 18.7, and pgvector 0.8.7 on
PostgreSQL 18, all in Docker. Facts that no run gives name their source. The runs are listed in brief/retrofit/store-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/nosql/src"


def code(lang, title, src):
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
PGV = "https://github.com/pgvector/pgvector/tree/v0.8.7"

# ------------------------------------------------------------------ part 1
S0 = """Search words with an inverted index: a list of the documents for each word. A sorted index on `name` cannot find a word in the middle of a name.

The support team finds shops by whatever a caller says: "the Northwind bike place". A B+tree keeps whole names in order, so `WHERE lower(name) LIKE '%bike%'` reads each name.

An inverted index turns the data round. Each thing that you search is a document, here the name of one shop. When a document arrives, an analyzer cuts the text into tokens, here words in lower case. For each token, the index keeps a posting list: the documents that hold it, and how often. A query goes through the same analyzer and merges one posting list for each word. The cost follows the length of those lists, not the number of shops.

Then it ranks the matches with BM25. OpenSearch explains each score with the formula and its numbers. For one word in one document, the score is idf times a tf part:

1. idf: a rare word counts more. "northwind" is in 2 of the 5 names, so idf is 0.875.
2. tf part: `freq / (freq + k1 * (1 - b + b * dl / avgdl))`, with k1 1.2 and b 0.75. A second match adds less than the first, and a long name counts less.

So Northwind Coffee, 2 tokens, scores 0.506. Northwind Bikes, with 7 tokens, gets 0.313 for the same word.

Two rules come with it. Use the same analyzer to index and to search: the `standard` analyzer keeps `bikes` apart from `bike`, and the `english` one stems both to `bike`. For typos, `fuzziness` accepts words one or two edits away: `nrthwind` still finds both Northwinds.

New documents go in like the keys of the lesson "LSM trees, SSTables and Bloom filters". Lucene, the library inside OpenSearch, buffers them in memory. A refresh writes them as a new segment that never changes, and only then can a search find them. On the test Mac the index reported `refresh_interval` `1s` as the default.

PostgreSQL has an inverted index too, GIN. The compare block below runs the same search in it.

Next action: run the box, and predict the order of the three matches."""


def inv_wide():
    s = Svg(700, 262, "An inverted index for five shop names. The token northwind points to M-0042 and M-0043. bikes points to "
                      "M-0042 once and M-0045 twice. bike points to M-0042 and M-0044. coffee points to M-0043.")
    rows = [("northwind", "M-0042, M-0043", "acc"), ("bikes", "M-0042 (1), M-0045 (2)", "lilac"),
            ("bike", "M-0042, M-0044", "lilac"), ("coffee", "M-0043", "lilac")]
    s.text(170, 22, "token", "cap mute")
    s.text(470, 22, "posting list", "cap mute")
    for i, (t, p, h) in enumerate(rows):
        y = 36 + i * 56
        s.card(80, y, 180, 40, t, h)
        s.card(330, y, 280, 40, p, "stone")
        s.line(264, y + 20, 326, y + 20, "ln", True)
    return s.svg()


def inv_phone():
    s = Svg(340, 262, "An inverted index: northwind points to M-0042 and M-0043; bikes to M-0042 and M-0045; bike to M-0042 "
                      "and M-0044; coffee to M-0043.")
    rows = [("northwind", "42, 43", "acc"), ("bikes", "42 (1), 45 (2)", "lilac"),
            ("bike", "42, 44", "lilac"), ("coffee", "43", "lilac")]
    s.text(70, 22, "token", "cap sm mute")
    s.text(256, 22, "shops M-00..", "cap sm mute")
    for i, (t, p, h) in enumerate(rows):
        y = 36 + i * 56
        s.card(4, y, 132, 40, t, h)
        s.card(176, y, 160, 40, p, "stone")
        s.line(140, y + 20, 172, y + 20, "ln", True)
    return s.svg()


FIG0 = figure(
    "Each word points to the names that hold it",
    "Four posting lists of the index for the five shop names, with the standard analyzer.",
    inv_wide(), inv_phone(),
    "Tokens from the `_analyze` call of the box on the test Mac. The numbers in brackets are how often the word occurs.")

TRY0 = code("bash", "from the labs folder", r"""
# 1. what the standard analyzer does to a merchant name, then the english one
curl -s 'localhost:9200/_analyze?filter_path=tokens.token' -H 'Content-Type: application/json' \
  -d '{ "analyzer": "standard", "text": "Northwind Bikes, bike repairs and spare parts" }'; echo
curl -s 'localhost:9200/_analyze?filter_path=tokens.token' -H 'Content-Type: application/json' \
  -d '{ "analyzer": "english", "text": "Northwind Bikes, bike repairs and spare parts" }'; echo

# 2. a search: ids and BM25 scores, best first
curl -s 'localhost:9200/merchants/_search?filter_path=hits.hits._id,hits.hits._score' -H 'Content-Type: application/json' \
  -d '{ "query": { "match": { "name": "northwind bikes" } } }'; echo

# 3. a typo: no token matches "nrthwind" exactly, but one edit away does
curl -s 'localhost:9200/merchants/_search?filter_path=hits.hits._id,hits.hits._score' -H 'Content-Type: application/json' \
  -d '{ "query": { "match": { "name": { "query": "nrthwind", "fuzziness": "AUTO" } } } }'; echo

# 4. why did M-0043 score what it did?
curl -s 'localhost:9200/merchants/_explain/M-0043' -H 'Content-Type: application/json' \
  -d '{ "query": { "match": { "name": "northwind" } } }' | python3 -m json.tool
""")

EXP0 = """The `_explain` JSON is trimmed to its numbers:

```text
{"tokens":[{"token":"northwind"},{"token":"bikes"},{"token":"bike"},{"token":"repairs"},{"token":"and"},{"token":"spare"},{"token":"parts"}]}
{"tokens":[{"token":"northwind"},{"token":"bike"},{"token":"bike"},{"token":"repair"},{"token":"spare"},{"token":"part"}]}
{"hits":{"hits":[{"_id":"M-0042","_score":0.62533486},{"_id":"M-0043","_score":0.5064695},{"_id":"M-0045","_score":0.4883092}]}}
{"hits":{"hits":[{"_id":"M-0043","_score":0.44316083},{"_id":"M-0042","_score":0.27358398}]}}
    "value": 0.5064695,  "description": "score(freq=1.0), computed as boost * idf * tf from:"
    "value": 0.87546873, "description": "idf, computed as log(1 + (N - n + 0.5) / (n + 0.5)) from:"   n = 2, N = 5
    "value": 0.57851243, "description": "tf, computed as freq / (freq + k1 * (1 - b + b * dl / avgdl)) from:"
                         freq = 1.0, k1 = 1.2, b = 0.75, dl = 2.0, avgdl = 4.2
```

Three runs gave the same output. M-0042 holds both words, so it comes first. M-0043, 2 tokens, beats M-0045, which says "bikes" twice in 6 tokens. The lab must return these scores."""

# ------------------------------------------------------------------ part 2
S1 = """Cut a time series into chunks of time, keep summaries, and drop old chunks whole. A query for one hour then opens one chunk.

Each tap of a card waits for a yes from the bank, and the program records the wait in milliseconds. A stream of points, each with a time, is a time series. At 2,000 taps a second, that is 172,800,000 points a day. New points arrive only at the current time, and old points matter only as summaries.

One table with a B+tree on `time` finds a stretch of time. The trouble is retention, the rule that drops data after a fixed time. A `DELETE` of one old day is 172,800,000 row deletes, and each one leaves a dead row version for VACUUM.

TimescaleDB, an extension of PostgreSQL, makes a hypertable: one table to you, and a chunk, a small table, for each stretch of time. The box loads one day for three shops, 259,200 rows, with one chunk for each hour. On the test Mac:

1. `show_chunks` lists 24 chunks.
2. The plan for 09:00 to 10:00 scans one chunk. The other 23 are not in the plan.
3. `drop_chunks` for the time before 18:00 drops 18 chunks, and 64,800 rows stay. It deletes tables, not rows.

Keep summaries with `time_bucket`: the count, the sum and the maximum for each bucket. Keep sums and counts, because they add up, and averages do not. Bucket A has 99 waits with a sum of 9,900 ms. Bucket B has 1 wait of 900 ms. The true average is 10,800 / 100 = 108 ms. The average of the two averages is 500 ms.

A continuous aggregate is a materialized view that TimescaleDB keeps fresh as new rows arrive. In the box, it holds 72 hourly rows, 24 hours for 3 shops. After the drop, those rows still count all 259,200 points.

Next action: run the box, and predict how many chunks the 09:00 query opens."""


def chunks_wide():
    s = Svg(700, 214, "Twenty-four chunks, one for each hour of the day. The query for 09:00 opens only chunk 09. "
                      "drop_chunks removes chunks 00 to 17; chunks 18 to 23 stay.")
    for h in range(24):
        r, c = divmod(h, 12)
        x, y = 26 + c * 55, 30 + r * 70
        hue = "acc" if h == 9 else ("lilac" if h >= 18 else "stone")
        s.card(x, y, 48, 44, f"{h:02d}", hue)
    s.text(350, 176, "query 09:00 to 10:00: 1 chunk; 00 to 17 dropped later; 18 to 23 kept", "cap mute")
    return s.svg()


def chunks_phone():
    s = Svg(340, 300, "Twenty-four hourly chunks. The query for 09:00 opens only chunk 09. Chunks 00 to 17 are dropped "
                      "later, and 18 to 23 stay.")
    for h in range(24):
        r, c = divmod(h, 6)
        x, y = 20 + c * 52, 14 + r * 60
        hue = "acc" if h == 9 else ("lilac" if h >= 18 else "stone")
        s.card(x, y, 46, 44, f"{h:02d}", hue)
    s.text(170, 268, "09: the one chunk of the query", "cap sm mute")
    s.text(170, 288, "18 to 23: kept after drop_chunks", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "A query for 09:00 opens 1 chunk of 24",
    "The hypertable `auth_latency` of the box: one chunk for each hour of one day.",
    chunks_wide(), chunks_phone(),
    "Plan and `drop_chunks` from the box on the test Mac (TimescaleDB 2.31.0). The name of the chunk in the plan is different on your machine.")

TRY1 = code("sql", "in psql", r"""
-- 1. one table to you, 24 chunks underneath: one per hour of data
SELECT count(*) AS chunks FROM show_chunks('auth_latency');

-- 2. a question about 09:00 to 10:00 only opens the chunk that holds that hour
EXPLAIN (COSTS OFF)
SELECT avg(latency_ms) FROM auth_latency
WHERE time >= '2026-11-07 09:00+00' AND time < '2026-11-07 10:00+00';

-- 3. downsample: M-0042's latency in 5-minute buckets, 09:00 to 09:30
SELECT time_bucket('5 minutes', time) AS bucket, count(*) AS n,
       round(avg(latency_ms)::numeric, 1) AS avg_ms, round(max(latency_ms)::numeric) AS max_ms
FROM auth_latency
WHERE merchant_id = 'M-0042' AND time >= '2026-11-07 09:00+00' AND time < '2026-11-07 09:30+00'
GROUP BY bucket ORDER BY bucket;

-- 4. a continuous aggregate: hourly summaries per merchant, kept by TimescaleDB
CREATE MATERIALIZED VIEW latency_hourly WITH (timescaledb.continuous) AS
SELECT time_bucket('1 hour', time) AS bucket, merchant_id,
       count(*) AS n, sum(latency_ms) AS sum_ms, max(latency_ms) AS max_ms
FROM auth_latency GROUP BY bucket, merchant_id;
SELECT count(*) AS hourly_rows FROM latency_hourly;

-- 5. retention: drop the raw chunks from before 18:00; the hourly summaries stay
SELECT count(*) AS chunks_dropped FROM drop_chunks('auth_latency', older_than => TIMESTAMPTZ '2026-11-07 18:00+00');
SELECT count(*) AS raw_rows FROM auth_latency;
SELECT count(*) AS hourly_rows, sum(n) AS points_summarised FROM latency_hourly;
""")

EXP1 = """```text
 chunks
--------
     24

             QUERY PLAN
-------------------------------------
 Aggregate
   ->  Seq Scan on _hyper_1_10_chunk

         bucket         |  n  | avg_ms | max_ms
------------------------+-----+--------+--------
 2026-11-07 09:00:00+00 | 300 |  114.5 |   1270
 2026-11-07 09:05:00+00 | 300 |  110.1 |   1432
 2026-11-07 09:10:00+00 | 300 |  117.9 |   1315
 2026-11-07 09:15:00+00 | 300 |  131.7 |   1368
 2026-11-07 09:20:00+00 | 300 |  114.4 |   1357
 2026-11-07 09:25:00+00 | 300 |  127.0 |   1467

NOTICE:  refreshing continuous aggregate "latency_hourly"
CREATE MATERIALIZED VIEW
 hourly_rows
-------------
          72

 chunks_dropped
----------------
             18

 raw_rows
----------
    64800

 hourly_rows | points_summarised
-------------+-------------------
          72 |            259200
```

The data has a fixed seed, so your numbers are the same. Only the name of the chunk is different."""

# ------------------------------------------------------------------ part 3
S2 = """Index places on a map with an R-tree, GiST in PostgreSQL. A B+tree on `(lat, lon)` sorts one direction, and a map has two.

A shop in Amsterdam reports a skimmer on its card reader. The company checks each card reader in a box around the shop, about 11 km by 10 km. The box makes 1,000,000 readers spread over Europe.

A B+tree on `(lat, lon)` sorts by latitude, and by longitude only among equal latitudes: the rule of column order from "Indexes and reading EXPLAIN". The latitudes of the box are one run of the index. On the map, that run is a band across all of Europe: 4,098 entries for 11 readers in the box.

A geohash puts two directions into one string. It halves the range of longitudes and writes one bit for the half. Then it does the same for latitude, in turns, and each 5 bits make one character. Dam Square is `u173z`, a cell about 4.9 km high and 3 km wide. Near points mostly share a prefix, so a B+tree on the geohash finds a cell as a prefix range.

 The catch is the edges: the corners of the box are `u173t` and `u17d0`. So a search reads the cell and its neighbours.

An R-tree groups in place of sorting. Each node keeps the smallest rectangle around each entry below it. A search goes into each child whose rectangle overlaps the box. PostgreSQL builds an R-tree with GiST, a balanced tree that is a template for index types. On the test Mac, three runs gave the same pages:

- The box through the B+tree read 22 pages, and through GiST 8.
- The 5 readers nearest to Dam Square took 12 GiST pages, in 0.13 to 0.17 ms.
- With no index, the same query read all 8,334 table pages, in 122 to 131 ms.

H3, from Uber, covers the globe with hexagons at 16 resolutions. Resolution 0 has 122 cells, 110 hexagons and 12 pentagons. Each step splits a cell into 7, so a cell of resolution 9 is about 0.105 km². A count per cell is then a `GROUP BY` on one number column.

Next action: run the box, and predict the pages of the box through each index."""

GEO = [("box, B+tree (lat, lon)", 22, "22", "stone"), ("box, GiST", 8, "8", "lilac"),
       ("nearest 5, GiST", 12, "12", "lilac")]
GEOL = ("Pages read: 22 for the box through the B+tree on latitude and longitude, 8 through GiST, and 12 for the five "
        "nearest readers through GiST.")
FIG2 = figure(
    "GiST reads 8 pages for the box; the B+tree 22",
    "Pages for each query on 1,000,000 card readers. Shorter is better.",
    bars(GEO, 22, GEOL, 1), bars(GEO, 22, GEOL, 1, wide=False),
    "The box on the test Mac, PostgreSQL 18.7, three runs with the same counts. The nearest 5 with no index read 8,334 pages.")

TRY2 = code("postgresql", "psql", r"""
DROP TABLE IF EXISTS terminals;
CREATE TABLE terminals (id int PRIMARY KEY, lat float8, lon float8, pos point);
SELECT setseed(0.7);
-- 1,000,000 card terminals spread over Europe: latitude 36 to 60, longitude -10 to 30
INSERT INTO terminals
  SELECT g, lat, lon, point(lon, lat)        -- a point is (x, y): longitude first
  FROM (SELECT g, 36 + random() * 24 AS lat, -10 + random() * 40 AS lon
        FROM generate_series(1, 1000000) g) s;
CREATE INDEX terminals_lat_lon ON terminals (lat, lon);
CREATE INDEX terminals_pos ON terminals USING gist (pos);
VACUUM ANALYZE terminals;
SET max_parallel_workers_per_gather = 0;

-- 1. a box around Amsterdam, through the B+tree, then through GiST
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT count(*) FROM terminals
WHERE lat BETWEEN 52.30 AND 52.40 AND lon BETWEEN 4.80 AND 4.95;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT count(*) FROM terminals WHERE pos <@ box(point(4.80, 52.30), point(4.95, 52.40));
SELECT count(*) AS in_band FROM terminals WHERE lat BETWEEN 52.30 AND 52.40;

-- 2. the five terminals nearest to Dam Square, with GiST and without any index
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id FROM terminals ORDER BY pos <-> point(4.893, 52.373) LIMIT 5;
SET enable_indexscan = off;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id FROM terminals ORDER BY pos <-> point(4.893, 52.373) LIMIT 5;
RESET ALL;
""")

EXP2 = """`Heap Fetches`, `Index Searches` and the planning lines are trimmed. Your hit and read split can be different.

```postgresql
 Aggregate (actual rows=1.00 loops=1)
   Buffers: shared hit=3 read=19
   ->  Index Only Scan using terminals_lat_lon on terminals (actual rows=11.00 loops=1)
         Index Cond: ((lat >= '52.3'::double precision) AND (lat <= '52.4'::double precision) AND (lon >= '4.8'::double precision) AND (lon <= '4.95'::double precision))

 Aggregate (actual rows=1.00 loops=1)
   Buffers: shared hit=1 read=7
   ->  Index Only Scan using terminals_pos on terminals (actual rows=11.00 loops=1)
         Index Cond: (pos <@ '(4.95,52.4),(4.8,52.3)'::box)

 in_band
---------
    4098

 Limit (actual rows=5.00 loops=1)
   Buffers: shared hit=12
   ->  Index Scan using terminals_pos on terminals (actual rows=5.00 loops=1)
         Order By: (pos <-> '(4.893,52.373)'::point)

 Limit (actual rows=5.00 loops=1)
   Buffers: shared hit=8334
   ->  Sort (actual rows=5.00 loops=1)
         Sort Key: ((pos <-> '(4.893,52.373)'::point))
         Sort Method: top-N heapsort  Memory: 25kB
         ->  Seq Scan on terminals (actual rows=1000000.00 loops=1)
```

The seed makes the data, and so the counts, the same on each machine."""

# ------------------------------------------------------------------ part 4 (the video "hnsw-search" sits here)
S3 = """Find the nearest meaning with an HNSW graph: walk from vector to closer vector. It is fast, and it can miss.

Support wants past complaints that mean "charged twice for one bike rental", such as "duplicate charge, scooter hire". A model turns each text into a vector of a few hundred to a few thousand numbers. Texts with similar meanings land close together. pgvector, an extension of PostgreSQL, measures the distance with `<->` (straight line), `<=>` (cosine) or `<#>` (inner product).

The exact search measures each vector. The box has 100,000 vectors of 32 numbers: 2,138 pages, 7.5 to 7.9 ms on the test Mac. A B+tree has one order, and the rectangles of an R-tree overlap almost each query in hundreds of dimensions.

HNSW, from a 2016 paper by Malkov and Yashunin, links each vector to some near neighbours, in layers. A few vectors are in the top layer with long links, and each vector is in the bottom layer. A search starts at the top, moves to any closer neighbour, and drops a layer when none is closer. In the bottom layer it keeps a beam, the `ef_search` best vectors so far. The pgvector defaults are 16 links (`m`), a beam of 64 to build and a beam of 40 to search.

In three builds on the test Mac:

1. The build took 4.2 to 4.3 s. The index was 41 MB for 17 MB of vectors.
2. A query read 632 to 793 pages, in 0.33 to 0.38 ms.
3. Recall, the share of the true top 10 that came back, was 0.940 to 0.955 at `ef_search` 10, and 1.000 at 40 and 200.

Filters are the trap. pgvector 0.8.7 applies a WHERE clause after the walk. With a filter that keeps 1 row in 11, `LIMIT 10` gave 4.0 rows on average, as the pgvector README predicts. Nothing fails. With `hnsw.iterative_scan` set to `strict_order` or `relaxed_order`, the scan walks on, and gave 10.0. The changelog says that pgvector 1.0.0 turns iterative scans on by default for HNSW.

At a billion vectors, the graph does not fit in memory. The DiskANN paper keeps the graph on an SSD. One machine with 64 GB of memory served more than 5,000 queries a second, under 3 ms each.

Next action: run the box, and predict the rows that come back with the filter."""

FLT = [("iterative_scan = off", 4.0, "4.0", "stone"), ("strict_order", 10.0, "10.0", "lilac"),
       ("relaxed_order", 10.0, "10.0", "lilac")]
FLTL = ("Rows that came back for LIMIT 10 with a filter that keeps 1 row in 11: 4.0 with iterative scans off, and 10.0 "
        "with strict or relaxed order.")
FIG3 = figure(
    "With a filter, 4 of the 10 rows came back",
    "Average rows for `LIMIT 10` over 20 queries, with a filter that keeps 1 row in 11. Longer is better.",
    bars(FLT, 10, FLTL, 0), bars(FLT, 10, FLTL, 0, wide=False),
    "The box on the test Mac, pgvector 0.8.7, three builds with the same averages. `ef_search` is 40.")

TRY3 = code("sql", "in psql", r"""
-- 1. exact search: compare query 1 with every one of the 100,000 vectors
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT id FROM items ORDER BY embedding <-> (SELECT embedding FROM queries WHERE id = 1) LIMIT 10;

-- the true top 10 of every query, by brute force (no index exists yet)
CREATE TEMP TABLE truth AS
SELECT q.id AS qid, i.id
FROM queries q CROSS JOIN LATERAL (SELECT id FROM items ORDER BY embedding <-> q.embedding LIMIT 10) i;

-- 2. build an HNSW index (pgvector's defaults: m = 16, ef_construction = 64)
\timing on
CREATE INDEX items_hnsw ON items USING hnsw (embedding vector_l2_ops);
\timing off

-- 3. the same query, through the index
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT id FROM items ORDER BY embedding <-> (SELECT embedding FROM queries WHERE id = 1) LIMIT 10;

-- 4. recall@10: what share of the true top 10 does the index find, at three beam widths?
CREATE TEMP VIEW recall AS
SELECT current_setting('hnsw.ef_search') AS ef_search, round(avg(found) / 10.0, 3) AS recall_at_10
FROM (SELECT q.id, count(t.id) AS found
      FROM queries q
      CROSS JOIN LATERAL (SELECT id FROM items ORDER BY embedding <-> q.embedding LIMIT 10) a
      LEFT JOIN truth t ON t.qid = q.id AND t.id = a.id
      GROUP BY q.id) r;
SET hnsw.ef_search = 10;  SELECT * FROM recall;
SET hnsw.ef_search = 40;  SELECT * FROM recall;
SET hnsw.ef_search = 200; SELECT * FROM recall;

-- 5. a filter that keeps about 1 item in 11, in every cluster: how many of 10 rows come back?
SET hnsw.ef_search = 40;
CREATE TEMP VIEW filtered AS
SELECT current_setting('hnsw.iterative_scan') AS iterative_scan, round(avg(n), 1) AS avg_rows_back
FROM queries q CROSS JOIN LATERAL
  (SELECT count(*) AS n FROM (SELECT id FROM items WHERE id % 11 = 0
                              ORDER BY embedding <-> q.embedding LIMIT 10) a) c;
SELECT * FROM filtered;
SET hnsw.iterative_scan = relaxed_order;
SELECT * FROM filtered;
SET hnsw.iterative_scan = strict_order;
SELECT * FROM filtered;
""")

EXP3 = """From the first of three builds. The `InitPlan` lines are trimmed:

```postgresql
 Limit (actual rows=10.00 loops=1)
   Buffers: shared hit=2138
   ->  Gather Merge (actual rows=10.00 loops=1)
         Workers Launched: 1
         ->  Sort (actual rows=7.50 loops=2)
               Sort Key: ((items.embedding <-> (InitPlan 1).col1))
               Sort Method: top-N heapsort  Memory: 25kB
               ->  Parallel Seq Scan on items (actual rows=50000.00 loops=2)
 Execution Time: 7.883 ms

SELECT 200
CREATE INDEX
Time: 4204.969 ms (00:04.205)

 Limit (actual rows=10.00 loops=1)
   Buffers: shared hit=667
   ->  Index Scan using items_hnsw on items (actual rows=10.00 loops=1)
         Order By: (embedding <-> (InitPlan 1).col1)
 Execution Time: 0.334 ms

 ef_search | recall_at_10
 10        |        0.940
 40        |        1.000
 200       |        1.000

 iterative_scan | avg_rows_back
 off            |           4.0
 relaxed_order  |          10.0
 strict_order   |          10.0
```

HNSW picks layers at random, so the pages and the recall at 10 move from build to build: 632 to 793 pages, 0.940 to 0.955. The recall at 40 and the 4.0 stayed the same."""

# ------------------------------------------------------------------ the record
L = {
 "id": "store-08",
 "format": 2,
 "title": "Indexes for text, time and vectors",
 "minutes": 65,
 "goal": "By the end, you can say why a sorted index answers only questions in its one order. For words, time, places and meaning, you can name the index that serves each one, how it works and what it costs.",
 "before": [
  {"id": "store-07", "idea": "A B+tree on two columns is sorted by the first column, and by the second only among equal first values."},
  {"id": "store-05", "idea": "An LSM tree collects new keys in memory, writes files that never change, and merges them later."}
 ],
 "warmup": {
  "q": "The shops table has a sorted index on `name`. A support worker searches `WHERE lower(name) LIKE '%nrthwind%'`, with a typo. What happens?",
  "options": ["The index finds Northwind Bikes", "Nothing is found, and the database reads each name to learn that",
              "Northwind Bikes is found and shown first", "The database refuses a search that does not give the first letters of the name"],
  "answer": 1,
  "why": "A sorted index keeps whole names in order, so it cannot find letters in the middle of a name. The database reads each row, and `nrthwind` is in no name."
 },
 "sections": [
  {"h": "Search words with an inverted index", "body": S0, "figure": FIG0,
   "refs": [{"title": "OpenSearch: Refresh Index API", "url": "https://docs.opensearch.org/latest/api-reference/index-apis/refresh/", "kind": "docs"},
            {"title": "PostgreSQL 18: GIN indexes", "url": PG + "gin.html", "kind": "docs"}],
   "try": {"title": "Analyze, search and explain", "minutes": 6,
    "steps": ["From the `labs` folder, start OpenSearch: `docker compose -f env/opensearch.yml up -d --wait`. It needs about 1.5 GB of memory.",
              "Load the five shops: `sh env/opensearch/nosql-12-merchants.sh`. It prints `{\"count\":5}`.",
              "Run the box in a terminal on your computer. Predict the tokens and the order of the matches first.",
              "Stop OpenSearch: `docker compose -f env/opensearch.yml down -v`."],
    "code": TRY0, "expect": EXP0}},
  {"h": "Cut time into chunks", "body": S1, "figure": FIG1,
   "refs": [{"title": "TimescaleDB: About continuous aggregates", "url": "https://docs.timescale.com/use-timescale/latest/continuous-aggregates/about-continuous-aggregates/", "kind": "docs"}],
   "try": {"title": "Skip chunks, roll up, forget", "minutes": 5,
    "steps": ["From the `labs` folder, start TimescaleDB: `docker compose -f env/timescale.yml up -d --wait`.",
              "Load one day: `docker compose -f env/timescale.yml exec tsdb psql -U sfz -f /sfz/nosql-12-latency.sql`. It takes about a second.",
              "Open psql: `docker compose -f env/timescale.yml exec tsdb psql -U sfz`. Run the box one statement at a time.",
              "Stop TimescaleDB: `docker compose -f env/timescale.yml down -v`."],
    "code": TRY1, "expect": EXP1}},
  {"h": "Index a map with GiST", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: GiST indexes", "url": PG + "gist.html", "kind": "docs"},
            {"title": "H3: Tables of cell statistics across resolutions", "url": "https://h3geo.org/docs/core-library/restable/", "kind": "docs"}],
   "try": {"title": "A box and the nearest five", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. It builds 1,000,000 card readers and two indexes in about 20 seconds.",
              "Drop the table with `DROP TABLE terminals;`. Then stop PostgreSQL: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY2, "expect": EXP2}},
  {"h": "Walk a graph to the nearest meaning", "body": S3, "figure": FIG3,
   "refs": [{"title": "pgvector 0.8.7 README", "url": PGV, "kind": "docs"},
            {"title": "Malkov and Yashunin, HNSW (2016)", "url": "https://arxiv.org/abs/1603.09320", "kind": "read"},
            {"title": "Subramanya et al., DiskANN (NeurIPS 2019)", "url": "https://papers.nips.cc/paper/2019/hash/09853c7fb1d3f8ee67a61b6bf4a7f8e6-Abstract.html", "kind": "read"}],
   "try": {"title": "Exact, HNSW, recall and a filter", "minutes": 6,
    "steps": ["From the `labs` folder, start pgvector: `docker compose -f env/pgvector.yml up -d --wait`.",
              "Make 100,000 vectors and 20 queries: `docker compose -f env/pgvector.yml exec pgv psql -U sfz -f /sfz/nosql-12-vectors.sql`.",
              "Open psql with `docker compose -f env/pgvector.yml exec pgv psql -U sfz`, and run the box.",
              "Stop it: `docker compose -f env/pgvector.yml down -v`."],
    "code": TRY3, "expect": EXP3}}
 ],
 "analogy": "Picture a road atlas. The street index at the back lists each street name with its page and square: an inverted index. The pages cover areas, and a page for a city sits inside the page for its region: an R-tree. To drive to a friend in another city, you take the motorway, then a main road, then the streets: the layers of HNSW. The picture breaks at time. An atlas does not grow each second, and a time series drops its oldest pages.",
 "in_your_world": "You meet this when a product asks for search, a dashboard of metrics, a map or \"similar items\". Start inside PostgreSQL with full-text search and GIN, TimescaleDB, GiST and pgvector, and measure with `EXPLAIN (ANALYZE)`. A separate search cluster or vector database is a copy that falls behind, and it needs a feed from the system of record.",
 "mistake": "The usual mistake is a vector search with a filter and no check of the row count. The pgvector of the box filters after the walk. So `LIMIT 10` returned 4.0 rows on average, with no error. Count the rows that come back, and set `hnsw.iterative_scan`.",
 "compare": {
  "title": "\"northwind bikes\" in PostgreSQL full-text search and in OpenSearch",
  "a": {"label": "PostgreSQL 18: GIN index", "lang": "sql", "title": "psql",
        "src": "-- a GIN index is an inverted index: one entry per lexeme, pointing at the rows\nCREATE INDEX merchants_name_fts ON merchants USING gin (to_tsvector('english', name));\n\nSELECT id, round(ts_rank(to_tsvector('english', name), q)::numeric, 4) AS rank\nFROM merchants, plainto_tsquery('english', 'northwind bikes') AS q\nWHERE to_tsvector('english', name) @@ q\nORDER BY rank DESC;\n\n--    id   |  rank\n-- --------+--------\n--  M-0042 | 0.1878"},
  "b": {"label": "OpenSearch 3.9: match query", "lang": "bash", "title": "curl",
        "src": "curl -s 'localhost:9200/merchants/_search?filter_path=hits.hits._id,hits.hits._score' \\\n  -H 'Content-Type: application/json' \\\n  -d '{ \"query\": { \"match\": { \"name\": \"northwind bikes\" } } }'\n\n# {\"hits\":{\"hits\":[{\"_id\":\"M-0042\",\"_score\":0.62533486},\n#   {\"_id\":\"M-0043\",\"_score\":0.5064695},{\"_id\":\"M-0045\",\"_score\":0.4883092}]}}"},
  "note": "Both outputs come from runs on the test Mac, over the same five names. `plainto_tsquery` needs each word, so PostgreSQL returns only M-0042. With `websearch_to_tsquery('english', 'northwind or bikes')` it returned four rows. `ts_rank` does not use the rarity of a word across the table. OpenSearch asks for any word, ranks by BM25, and has fuzzy matching. For a shop list in one PostgreSQL database, GIN is often enough."
 },
 "worked": {
  "title": "A geohash by hand, then in Kotlin",
  "steps": [
   {"say": "Start with Dam Square, latitude 52.373 and longitude 4.893. Each step halves a range and writes 1 for the upper half. Longitude goes first, then the two take turns.", "lang": "text",
    "code": "bit 1  lon 4.893  in [-180, 180]  mid 0   -> 1, keep [0, 180]\nbit 2  lat 52.373 in [-90, 90]    mid 0   -> 1, keep [0, 90]\nbit 3  lon        in [0, 180]     mid 90  -> 0, keep [0, 90]\nbit 4  lat        in [0, 90]      mid 45  -> 1, keep [45, 90]\nbit 5  lon        in [0, 90]      mid 45  -> 0, keep [0, 45]"},
   {"say": "Five bits make one character of a 32-letter alphabet with no a, i, l or o. So 11010, which is 26, is `u`.", "lang": "text",
    "code": "alphabet  0123456789bcdefghjkmnpqrstuvwxyz\n11010 = 26 -> u"},
   {"say": "The same steps in Kotlin. Each turn of the loop makes one bit, and each fifth bit closes a character.", "lang": "kotlin",
    "code": "fun geohash(lat: Double, lon: Double, chars: Int): String {\n    val base32 = \"0123456789bcdefghjkmnpqrstuvwxyz\"\n    val latRange = doubleArrayOf(-90.0, 90.0)\n    val lonRange = doubleArrayOf(-180.0, 180.0)\n    val out = StringBuilder()\n    var bits = 0\n    var nBits = 0\n    var lonTurn = true                                   // longitude first, then alternate\n    while (out.length < chars) {\n        val range = if (lonTurn) lonRange else latRange\n        val v = if (lonTurn) lon else lat\n        val mid = (range[0] + range[1]) / 2\n        bits = bits shl 1\n        if (v >= mid) { bits = bits or 1; range[0] = mid } else range[1] = mid\n        lonTurn = !lonTurn\n        if (++nBits == 5) { out.append(base32[bits]); bits = 0; nBits = 0 }   // 5 bits: one character\n    }\n    return out.toString()\n}\n\ngeohash(52.373, 4.893, 5)   // \"u173z\"\ngeohash(52.30, 4.80, 5)     // \"u173t\", one corner of the box\ngeohash(52.40, 4.95, 5)     // \"u17d0\", the other corner"},
   {"say": "The cell `u173z` covers latitudes 52.339 to 52.383 and longitudes 4.878 to 4.922. That is about 4.9 km high and 3.0 km wide at this latitude.", "lang": "text",
    "code": "u173z   lat 52.3389..52.3828   lon 4.8779..4.9219   about 4.9 km x 3.0 km"},
   {"say": "Store the geohash in a column with a B+tree, and ask for the cell as a prefix range. Near an edge, also search the 8 neighbour cells.", "lang": "sql",
    "code": "SELECT id FROM terminals WHERE geohash >= 'u173z' AND geohash < 'u1740';"}
  ]
 },
 "lab": {
  "title": "An inverted index, a downsampler and a graph search",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/store/l08/InvertedIndex.kt", f"{lab}/main/kotlin/sfz/store/l08/TimeSeries.kt", f"{lab}/main/kotlin/sfz/store/l08/VectorSearch.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.store.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. On the test Mac, 14 of the 17 tests failed.",
   "In `InvertedIndex.kt`, write `add` and `search`. The test checks the BM25 scores of the OpenSearch box.",
   "In `TimeSeries.kt`, write `downsample` and `rollup`. Add counts and sums, not averages.",
   "In `VectorSearch.kt`, write `ExactSearch.search`, then the beam search of `GraphIndex.search`.",
   "Run the tests again. All 17 pass."
  ],
  "hints": [
   "`add`: `tokens.groupingBy { it }.eachCount()` gives the term frequencies. For `search`, merge the parts into a `HashMap<String, Double>`.",
   "`downsample`: `points.groupBy { bucketStart(it.at, width) }`, then make one `Bucket` from each group. `rollup` adds counts and sums.",
   "Beam search: one `PriorityQueue` of candidates with `closestFirst`, and one of the best with `closestFirst.reversed()`. Count each `distance(...)` in `distanceCalls`."
  ],
  "done_when": "All 17 tests in `InvertedIndexTest`, `TimeSeriesTest` and `VectorSearchTest` pass."
 },
 "drill": {
  "title": "BM25 and a rollup by hand",
  "minutes": 5,
  "prompt": "Close the lab, and answer three questions. (a) Write the BM25 score of one word in one document, and say what idf, k1 and b do.\n\n(b) Two names hold \"northwind\" once. One has 2 tokens and one has 7, and the average is 4.2. Which ranks first?\n\n (c) Two buckets have (count 99, sum 9,900) and (count 1, sum 900). Give the hourly average, and the average of the averages. Compare your answers with the reference answers.",
  "answer": {"lang": "text", "title": "reference answers",
             "src": "(a) idf * freq / (freq + k1 * (1 - b + b * dl / avgdl))\n    idf = log(1 + (N - n + 0.5) / (n + 0.5)): a rare word counts more\n    k1 (1.2): each repeat of a word adds less\n    b (0.75): how much a long document loses for its length\n(b) the 2-token name: same freq and idf, a smaller denominator\n    0.506 against 0.313 with the numbers of the box\n(c) (9,900 + 900) / (99 + 1) = 108\n    the average of the averages: (100 + 900) / 2 = 500, which is wrong,\n    because it weighs one quiet bucket like 99 waits. Keep counts and sums.\n"}
 },
 "recap": [
  "An inverted index keeps a posting list for each word, and BM25 ranks the matches by rarity and length.",
  "A hypertable cuts time into chunks: a query opens only its chunks, and retention drops chunks whole.",
  "GiST groups near points under rectangles: 8 pages for the box, where the B+tree read 22.",
  "HNSW walks a graph and can miss, and pgvector 0.8.7 filters after the walk, so a filtered query can come back short."
 ],
 "quiz": [
  {"q": "The shop \"City Bike Rental\" does not come back for the search `bikes` in an index with the `standard` analyzer. Why?",
   "options": ["The index is out of date until the next merge of its segments", "BM25 gives a short name a score of zero",
               "The standard analyzer keeps `bikes` and `bike` as two tokens", "Fuzzy search is on"],
   "answer": 2,
   "why": "The standard analyzer does not stem. The `english` analyzer turns `bikes` and `bike` into one token, and then the search finds M-0044."},
  {"q": "You must keep 30 days of raw points. Why does a time-series store drop chunks and not run a `DELETE`?",
   "options": ["A chunk drop deletes whole tables, and a DELETE leaves a dead version for each row", "A DELETE is not allowed on a hypertable",
               "Dropped chunks move to a cheaper disk, and each query still reads them from there as before", "The continuous aggregate needs each raw row to stay"],
   "answer": 0,
   "why": "A DELETE removes the rows one at a time, and VACUUM must clean each dead version. `drop_chunks` removed 18 tables in the box."},
  {"q": "A table holds card readers across Europe, with a B+tree on `(lat, lon)`. What does a query for a 10 km box read?",
   "options": ["The readers in the box", "Each entry in the band of latitudes of the box, across the full map",
               "The full table, because an index on two columns needs a sequential scan for any range", "Only the root page"],
   "answer": 1,
   "why": "The index is sorted by latitude first, so the latitudes of the box are one band across the map. In the box, 4,098 entries for 11 readers.",
   "from": "store-07"},
  {"q": "A search over HNSW returns 94% of the true top 10. What do you change first?",
   "options": ["Drop the index and use an exact search for each query", "Rebuild the table", "Lower `m` to 4",
               "Raise `hnsw.ef_search`, the beam of the search"],
   "answer": 3,
   "why": "A larger beam explores more of the graph. In the box, `ef_search` 40 found each of the true top 10, for a little more work."},
  {"q": "`... WHERE merchant_id = 42 ORDER BY embedding <-> :q LIMIT 10` uses HNSW in pgvector 0.8.7. Few rows have merchant 42. What can occur?",
   "options": ["The query fails", "Fewer than 10 rows come back, with no warning",
               "PostgreSQL ignores the filter and returns rows of other merchants", "The index is rebuilt"],
   "answer": 1,
   "why": "pgvector filters after the walk of `ef_search` candidates. In the box, a filter that kept 1 row in 11 gave 4.0 rows. Iterative scans fix it."}
 ],
 "terms": [
  {"term": "Posting list", "plain": "The documents that hold one token, with how often each one holds it."},
  {"term": "BM25", "plain": "A score for a word in a document, from its rarity, its count and the length of the document."},
  {"term": "Hypertable and chunk", "plain": "A table that TimescaleDB splits into small tables, one for each stretch of time."},
  {"term": "Continuous aggregate", "plain": "A materialized view of summaries that TimescaleDB keeps fresh."},
  {"term": "GiST", "plain": "A balanced tree in PostgreSQL that is a template for index types, such as the R-tree."},
  {"term": "HNSW", "plain": "A graph of vectors in layers; a search walks to closer vectors."},
  {"term": "Recall", "plain": "The share of the true nearest neighbours that an approximate search returns."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why ordinary B+tree indexes cannot serve shop search, the skimmer map and \"similar complaints\". Explain what each needs, and what each special index costs.",
  "answer": "A B+tree keeps one order, so it serves equality, ranges and prefixes in that order. Shop search needs words in any place, typos and a rank. An inverted index keeps a posting list for each word, and BM25 ranks by rarity and length. New shops appear after a refresh. The map needs two directions at once. A B+tree on latitude and longitude walks a band across the map, and GiST groups near readers under rectangles. Similar complaints need nearest vectors in hundreds of dimensions. HNSW walks a graph, can miss, needs its graph in memory, and filters after the walk in pgvector 0.8.7. Each index is one more structure that each write updates."
 },
 "deeper": {
  "minutes": 10,
  "body": "Percentiles do not roll up like sums. You cannot combine the 99th percentiles of two buckets into the hour. Time-series systems keep a sketch that can merge, such as a histogram with fixed edges.\n\nA geohash traces a Z-shaped path that jumps at each cell edge. A Hilbert curve visits the cells so that each cell touches the next, and a box maps to fewer ranges of the key.\n\nIVF indexes group vectors around centres and scan only the nearest groups (`ivfflat.lists` and `ivfflat.probes` in pgvector). They build faster than HNSW and need more tuning for the same recall.\n\nThe lesson \"Materialized views and data cubes\" builds the summaries of the second part by hand."
 },
 "sources": [
  {"title": "pgvector 0.8.7 README", "url": PGV},
  {"title": "Malkov and Yashunin, Efficient and robust approximate nearest neighbor search using HNSW graphs (2016)", "url": "https://arxiv.org/abs/1603.09320"},
  {"title": "PostgreSQL 18: GiST indexes", "url": PG + "gist.html"},
  {"title": "Subramanya et al., DiskANN (NeurIPS 2019)", "url": "https://papers.nips.cc/paper/2019/hash/09853c7fb1d3f8ee67a61b6bf4a7f8e6-Abstract.html"},
  {"title": "TimescaleDB: About continuous aggregates", "url": "https://docs.timescale.com/use-timescale/latest/continuous-aggregates/about-continuous-aggregates/"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/store08_stage.py)
from store08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
