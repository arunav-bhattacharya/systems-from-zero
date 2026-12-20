#!/usr/bin/env python3
"""The story video of store-08, "Indexes for text, time and vectors": writes content/story/store-08.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store08_stage.py): the same support desk, the
same person and the same objects (the road atlas, its street index, the tear-off pad), and it plays alone.

The plan:
- The place: the support desk of your payments company. Callers describe shops, times, places and complaints in their own words. A road atlas stands at the back of the desk.
- The people: Ivy answers the telephone at the support desk. The callers stay without names.
- The stake: one sorted index (a B+tree) fits none of the four questions. A name search reads each name, a drop of one old day deletes 172,800,000 rows, a box on the map reads a band across Europe, and a vector search with a filter returns 4 rows of 10 with no error.
- Steps 1 to 5 (part 1, words): the sorted list fails for bike in the middle of a name; the street index at the back of the atlas is an inverted index (analyzer, tokens, posting lists); the merge of posting lists in InvertedIndex.search; BM25 ranks 0.625, 0.506, 0.488 (idf 0.875, k1 1.2, b 0.75); the same analyzer on both sides, fuzziness, a refresh each second, GIN in PostgreSQL.
- Steps 6 to 9 (part 2, time): 2,000 card taps a second; a DELETE of one day is the first fix that fails; the atlas breaks, so a tear-off pad with one sheet an hour (a hypertable and its chunks): 24 chunks, 1 in the plan for 09:00; drop_chunks tears off 18 sheets and 64,800 rows stay; keep sums and counts (108 ms, not 500), a continuous aggregate of 72 rows, TimeSeries.rollup.
- Steps 10 to 12 (part 3, map): a skimmer in Amsterdam; the B+tree on (lat, lon) reads a band, 4,098 entries for 11 readers; a geohash (u173z) and its edges (u173t, u17d0); pages inside pages, an R-tree in GiST: 8 pages against 22, the nearest 5 in 12 pages, no index 8,334 pages in 122 to 131 ms; H3 hexagons.
- Steps 13 to 16 (part 4, meaning): a complaint with no exact word; vectors and the exact search (2,138 pages, 7.5 to 7.9 ms); the drive to a friend in another city, an HNSW graph (m 16, beam 40) and GraphIndex.search; recall 0.940 to 0.955 at 10, 1.000 at 40; a sequence diagram of the filter after the walk: 4.0 rows, then an iterative scan: 10.0; DiskANN for a billion vectors.
- The first fix that fails: one sorted index (a B+tree) for each question; for old data, a DELETE of the rows.
- The turn: the right index for the shape of the question: a street index for words, sheets of a pad for time, pages inside pages for a map, roads in layers for meaning.
- The real thing: the OpenSearch _analyze, _search and _explain output, the TimescaleDB psql box, the GiST plans, the pgvector box, and InvertedIndex.kt, TimeSeries.kt and VectorSearch.kt of the lab, in code panels.
- The cost or the limit: the atlas breaks at time; a geohash misses at the edges of a cell; HNSW can miss a neighbour (recall under 1 at a small beam), and a filter after the walk returns fewer rows with no error; a search cluster is a copy that falls behind.
- How to do it: the lab command with no Docker, 14 of 17 tests fail, the three files, then all 17 pass.
- The return: the caller of the complaint gets all 10 matches. In your code, look for each vector search with a filter, and count the rows that come back.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store08_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
LESSON = json.loads((ROOT / "content/lessons/store-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "inv": (LAB / "solution/kotlin/sfz/store/l08/InvertedIndex.kt").read_text(),
    "ts": (LAB / "solution/kotlin/sfz/store/l08/TimeSeries.kt").read_text(),
    "vec": (LAB / "solution/kotlin/sfz/store/l08/VectorSearch.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "compare": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + "\n".join(LESSON["lab"]["files"]),
}


def cut(where, *lines, width=44, most=8):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
        if len(l) > width:
            raise SystemExit(f"line over {width} characters: {l!r}")
    if len(lines) > most:
        raise SystemExit(f"panel of {len(lines)} lines")
    return list(lines)


IX, XA, IP = "ix", "xa", "ip"
BASE = ["atlas", "index", "pad", "ivy", "phone"]
ROWS = ["bike", "bikes", "coffee"]
START = {"index": {"rows": ROWS, "hot": None}, "pad": {"label": "09:00", "sheets": 24, "torn": 0, "hot": False},
         "atlas": {"grid": True, "box": False, "band": False, "boxes": False, "pin": False, "route": 0},
         "phone": {"state": "down"}}
TORN = dict(START, pad={"label": "18:00", "sheets": 6, "torn": 3, "hot": False})

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the telephone on which the callers reach Ivy
things["phone"] = {"kind": "Telephone", "at": [11, -4], "phone": None, "name": "Caller", "opts": {"state": "down"}}

SEQ_FILTER = seq(["Ivy", "HNSW walk", "WHERE filter"], [
    {"from": "Ivy", "to": "HNSW walk", "label": "LIMIT 10, beam of 40"},
    {"from": "HNSW walk", "to": "WHERE filter", "label": "the 40 nearest"},
    {"from": "WHERE filter", "to": "Ivy", "label": "4.0 rows", "kind": "reply"},
    {"from": "Ivy", "to": "HNSW walk", "label": "iterative_scan on"},
    {"from": "HNSW walk", "to": "WHERE filter", "label": "walk on, more rows"},
    {"from": "WHERE filter", "to": "Ivy", "label": "10.0 rows", "kind": "reply"},
], label="A filter after the HNSW walk: 4.0 rows of 10; with an iterative scan, 10.0")

STORY = {
    "slug": "store-08", "lesson": "store-08", "section": 0,
    "title": "Four questions, four shapes of index: words, time, maps and meaning",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -172]},
        "left": {"wide": [-218, -72], "phone": [0, 184]},
        "right": {"wide": [218, -72], "phone": [0, 215]},
    },
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: words, an inverted index
        {"part": 0, "title": "Callers use their own words, and one index fails",
         "chips": ["`LIKE '%bike%'` on a B+tree", "Each name is read", "Four shapes of question"],
         "show": BASE, "set": START, "links": {IP: "hide"},
         "beats": [
             {"say": "This is the support desk of your payments company. Ivy answers the telephone, and a road atlas stands behind her.",
              "mark": ["ivy"], "set": {"phone": {"state": "ring"}}, "notes": [["top", "the support desk", "sand"]]},
             {"say": "Callers never give an id. They describe a shop, a time, a place or a complaint in their own words.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}},
             {"say": "The first caller says: the Northwind bike place. The word bike is in the middle of the name.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}, "notes": [["top", "\"the Northwind bike place\"", "plain"]]},
             {"say": "A B+tree keeps whole names in order. So a search for bike in the middle reads each name.",
              "voice": "A B plus tree keeps whole names in order. So a search for bike in the middle reads each name.",
              "mark": ["ivy"], "set": {"phone": {"state": "up"}}, "notes": [["top", "LIKE '%bike%': each name", "danger"]]},
             {"say": "One sorted index fits none of the four questions. Each shape of question needs its own index.",
              "mark": ["atlas"], "notes": [["top", "one shape, one index", "mint"]]},
         ]},
        {"part": 0, "title": "The street index lists each word once",
         "chips": ["An analyzer cuts tokens", "Each token: a posting list", "Two analyzers never meet"],
         "show": BASE, "set": START, "links": {IP: "hide"},
         "code": {"title": "_analyze, standard analyzer", "lines": cut("box0",
             "{\"token\":\"northwind\"},",
             "{\"token\":\"bikes\"},",
             "{\"token\":\"bike\"},",
             "{\"token\":\"repairs\"},",
             "{\"token\":\"and\"},",
             "{\"token\":\"spare\"},",
             "{\"token\":\"parts\"}")},
         "beats": [
             {"say": "So Ivy opens the street index at the back of her atlas. Each street name is there once, with its pages.",
              "mark": ["index"], "set": {"index": {"rows": ROWS, "hot": 0}}, "move": [[IX, "req", 0], [IX, "back", 1200, "back"]],
              "notes": [["left", "each word: its shops", "sand"]]},
             {"say": "In the code, that is an inverted index. Each shop name is a document, and each word points to the documents that hold it.",
              "mark": ["index"], "set": {"index": {"rows": ROWS, "hot": 0}}, "notes": [["left", "the inverted index", "sand"]]},
             {"say": "First, an analyzer cuts the text into tokens. Here a token is one word in lower case.",
              "mark": ["index"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "Northwind Bikes, bike repairs and spare parts gives seven tokens. For each token, the index keeps a posting list.",
              "mark": ["index"], "line": [1, 2]},
             {"say": "A posting list is the list of the documents with that token, and how often each one has it.",
              "mark": ["index"], "notes": [["left", "token: a posting list", "plain"]]},
         ]},
        {"part": 0, "title": "A search merges a few short lists",
         "chips": ["`InvertedIndex.add` and `search`", "One posting list for each word", "Long lists cost more"],
         "show": BASE, "set": START, "links": {IP: "hide"},
         "code": {"title": "InvertedIndex.kt", "lines": cut("inv",
             "val tokens = tokenize(text)",
             "lengths[docId] = tokens.size",
             "tokens.groupingBy { it }.eachCount()...",
             "for (term in tokenize(query)) {",
             "  val idf = idf(term)",
             "  for (p in postingList(term)) {",
             "    scores.merge(p.docId, ...",
             "}")},
         "beats": [
             {"say": "When a shop arrives, the code cuts its name into tokens and counts each one.",
              "mark": ["index"], "line": [0, 1, 2]},
             {"say": "A query goes through the same analyzer. Then the code walks one posting list for each word of the query.",
              "mark": ["index"], "line": [3, 5], "move": [[IX, "req", 0], [IX, "back", 1200, "back"]]},
             {"say": "It adds a score to each shop on those lists. A shop with no word of the query is never touched.",
              "mark": ["index"], "line": [6]},
             {"say": "So the cost follows the length of those lists, not the number of shops.",
              "mark": ["index"], "notes": [["left", "cost: the list lengths", "mint"]]},
             {"say": "Three shops match. Make a guess: which one comes first?",
              "mark": ["ivy"]},
         ]},
        {"part": 0, "title": "BM25 puts rare words and short names first",
         "chips": ["BM25: idf times a tf part", "0.625, 0.506, 0.488", "A long name ranks lower"],
         "show": BASE, "set": START, "links": {IP: "hide"},
         "code": {"title": "OpenSearch _search, _explain", "lines": cut("box0",
             "\"_id\":\"M-0042\",\"_score\":0.62533486",
             "\"_id\":\"M-0043\",\"_score\":0.5064695",
             "\"_id\":\"M-0045\",\"_score\":0.4883092",
             "\"value\": 0.87546873, \"description\": \"idf...",
             "freq = 1.0, k1 = 1.2, b = 0.75...")},
         "beats": [
             {"say": "OpenSearch ranks the matches with a formula named BM25. Northwind Bikes holds both words, so it comes first with 0.625.",
              "voice": "Open Search ranks the matches with a formula named B M twenty-five. Northwind Bikes holds both words, so it comes first with zero point six two five.",
              "mark": ["index"], "line": [0], "notes": [["left", "BM25: the rank", "plain"]]},
             {"say": "For one word, the score is idf times a tf part, and a rare word counts more. Northwind is in 2 of 5 names, so its idf is 0.875.",
              "voice": "For one word, the score is I D F times a T F part, and a rare word counts more. Northwind is in two of five names, so its I D F is zero point eight seven five.",
              "mark": ["index"], "line": [3]},
             {"say": "The tf part has k1 1.2 and b 0.75. A second match adds less than the first, and a long name counts less.",
              "voice": "The T F part has K one, one point two, and B, zero point seven five. A second match adds less than the first, and a long name counts less.",
              "mark": ["index"], "line": [4]},
             {"say": "So Northwind Coffee, 2 tokens, scores 0.506. The third shop says bikes twice in 6 tokens, and gets only 0.488.",
              "voice": "So Northwind Coffee, two tokens, scores zero point five zero six. The third shop says bikes twice in six tokens, and gets only zero point four eight eight.",
              "mark": ["index"], "line": [1, 2], "notes": [["left", "short name wins: 0.506", "mint"]]},
         ]},
        {"part": 0, "title": "One analyzer for both sides, and a refresh",
         "chips": ["`standard` or `english`", "`fuzziness`: one or two edits", "New shops wait for a refresh"],
         "show": BASE, "set": START, "links": {IP: "hide"},
         "code": {"title": "_analyze english; a typo", "lines": cut("box0",
             "{\"token\":\"northwind\"},",
             "{\"token\":\"bike\"},",
             "{\"token\":\"bike\"},",
             "{\"token\":\"repair\"},",
             "\"query\": \"nrthwind\", \"fuzziness\": \"AUTO\"",
             "\"_id\":\"M-0043\",\"_score\":0.44316083",
             "\"_id\":\"M-0042\",\"_score\":0.27358398")},
         "beats": [
             {"say": "Use the same analyzer to index and to search. The standard analyzer keeps bikes apart from bike.",
              "mark": ["index"], "set": {"index": {"rows": ROWS, "hot": 1}}, "notes": [["left", "same analyzer, both sides", "danger"]]},
             {"say": "The english analyzer stems both words to bike. Then bikes meets bike.",
              "voice": "The English analyzer stems both words to bike. Then bikes meets bike.",
              "mark": ["index"], "line": [1, 2]},
             {"say": "For typos, fuzziness accepts a word one or two edits away. So nrthwind still finds both Northwind shops.",
              "voice": "For typos, fuzziness accepts a word one or two edits away. So N R T H wind still finds both Northwind shops.",
              "mark": ["phone"], "line": [4, 5, 6]},
             {"say": "Lucene, the library inside OpenSearch, keeps new shops in memory. A refresh writes them as a new segment, by default each second.",
              "voice": "Lucene, the library inside Open Search, keeps new shops in memory. A refresh writes them as a new segment, by default each second.",
              "mark": ["index"], "notes": [["left", "refresh_interval: 1s", "plain"]]},
             {"say": "PostgreSQL has an inverted index too, named GIN. Then the next caller asks about the waits for the bank.",
              "voice": "Postgres has an inverted index too, named gin. Then the next caller asks about the waits for the bank.",
              "mark": ["pad"], "links": {IP: "solid"}, "notes": [["left", "GIN: rank 0.1878", "plain"]]},
         ]},
        # ================= part 2: time, chunks
        {"part": 1, "title": "Card taps pile up, and a DELETE hurts",
         "chips": ["2,000 taps a second", "172,800,000 points a day", "A `DELETE` leaves dead rows"],
         "show": BASE, "set": START, "links": {XA: "hide"},
         "beats": [
             {"say": "Each tap of a card waits for a yes from the bank. The program records each wait in milliseconds.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}, "notes": [["top", "one wait per card tap", "plain"]]},
             {"say": "A stream of points, each with a time, is a time series. At 2,000 taps a second, that is 172,800,000 points a day.",
              "voice": "A stream of points, each with a time, is a time series. At two thousand taps a second, that is one hundred seventy-two million, eight hundred thousand points a day.",
              "mark": ["ivy"], "notes": [["top", "172,800,000 points a day", "plain"]]},
             {"say": "New points arrive only at the current time. Old points matter only as summaries.",
              "mark": ["ivy"]},
             {"say": "The first fix is one table with a B+tree on time. It finds a stretch of time, and that part works.",
              "voice": "The first fix is one table with a B plus tree on time. It finds a stretch of time, and that part works.",
              "mark": ["ivy"], "notes": [["top", "one table, B+tree on time", "plain"]]},
             {"say": "But a DELETE of one old day is 172,800,000 row deletes. Each one leaves a dead row version for VACUUM.",
              "voice": "But a delete of one old day is one hundred seventy-two million, eight hundred thousand row deletes. Each one leaves a dead row version for vacuum.",
              "mark": ["ivy"], "notes": [["top", "first fix fails: DELETE", "danger"]]},
         ]},
        {"part": 1, "title": "One sheet an hour; a query opens one",
         "chips": ["A hypertable with hourly chunks", "`show_chunks`: 24", "The atlas breaks at time"],
         "show": BASE, "set": START, "links": {XA: "hide"},
         "code": {"title": "psql, TimescaleDB", "lines": cut("box1",
             "SELECT count(*) AS chunks FROM ...",
             "     24",
             "WHERE time >= '2026-11-07 09:00+00' ...",
             " Aggregate",
             "   ->  Seq Scan on _hyper_1_10_chunk")},
         "beats": [
             {"say": "The atlas fails here. An atlas never grows, and this data grows each second.",
              "mark": ["atlas"], "notes": [["top", "the atlas breaks here", "danger"]]},
             {"say": "So Ivy keeps a tear-off pad, with one sheet for each hour of the day.",
              "mark": ["pad"], "notes": [["right", "one sheet: one hour", "sand"]]},
             {"say": "In the code, TimescaleDB makes a hypertable: one table to you, with one small table for each hour. Each small table is a chunk.",
              "voice": "In the code, Timescale D B makes a hypertable: one table to you, with one small table for each hour. Each small table is a chunk.",
              "mark": ["pad"], "line": [0, 1], "notes": [["right", "a sheet: a chunk", "sand"]]},
             {"say": "One day for three shops is 259,200 rows, and show_chunks lists 24 chunks. How many does a question about 09:00 open?",
              "voice": "One day for three shops is two hundred fifty-nine thousand, two hundred rows, and show chunks lists twenty-four chunks. How many does a question about nine in the morning open?",
              "mark": ["pad"], "line": [1]},
             {"say": "The plan scans one chunk. The other 23 are not in the plan at all.",
              "voice": "The plan scans one chunk. The other twenty-three are not in the plan at all.",
              "mark": ["pad"], "line": [2, 3, 4], "set": {"pad": {"label": "09:00", "sheets": 24, "torn": 0, "hot": True}},
              "move": [[IP, "req", 0], [IP, "back", 1200, "back"]], "notes": [["right", "1 chunk of 24", "mint"]]},
         ]},
        {"part": 1, "title": "Old sheets go whole, not row by row",
         "chips": ["`drop_chunks` before 18:00", "18 chunks dropped", "Old summaries must stay"],
         "show": BASE, "set": START, "links": {XA: "hide"},
         "code": {"title": "psql, TimescaleDB", "lines": cut("box1",
             "SELECT count(*) AS chunks_dropped FROM...",
             "...drop_chunks('auth_latency', ...",
             "             18",
             "SELECT count(*) AS raw_rows FROM ...",
             "    64800")},
         "beats": [
             {"say": "Retention is the rule that drops data after a fixed time. Here, the rule drops each hour before six in the evening.",
              "mark": ["pad"], "notes": [["right", "retention: drop old hours", "plain"]]},
             {"say": "Ivy tears off eighteen sheets whole. The function drop_chunks drops eighteen chunks.",
              "voice": "Ivy tears off eighteen sheets whole. The function drop chunks drops eighteen chunks.",
              "mark": ["pad"], "line": [0, 1, 2], "set": {"pad": {"label": "18:00", "sheets": 6, "torn": 3, "hot": False}},
              "notes": [["right", "drop_chunks: 18 chunks", "mint"]]},
             {"say": "It deletes tables, not rows. So no dead row is left for VACUUM.",
              "voice": "It deletes tables, not rows. So no dead row is left for vacuum.",
              "mark": ["pad"], "set": {"pad": {"label": "18:00", "sheets": 6, "torn": 3}}},
             {"say": "After the drop, 64,800 rows stay: the last six hours. But the summaries of the old hours must stay too.",
              "voice": "After the drop, sixty-four thousand, eight hundred rows stay: the last six hours. But the summaries of the old hours must stay too.",
              "mark": ["pad"], "line": [3, 4], "set": {"pad": {"label": "18:00", "sheets": 6, "torn": 3}},
              "notes": [["right", "64,800 rows stay", "plain"]]},
         ]},
        {"part": 1, "title": "Keep sums and counts, because averages do not add",
         "chips": ["`time_bucket` and `rollup`", "72 hourly rows, 259,200 points", "Average of averages: 500, not 108"],
         "show": BASE, "set": TORN, "links": {XA: "hide"},
         "code": {"title": "TimeSeries.kt", "lines": cut("ts",
             "fun rollup(buckets: List<Bucket>, ...",
             "  buckets.groupBy { bucketStart(...",
             "    Bucket(",
             "      start,",
             "      count = inBucket.sumOf { it.count },",
             "      ...",
             "      sum = inBucket.sumOf { it.sum },")},
         "beats": [
             {"say": "For each bucket of time, keep the count, the sum and the maximum. Bucket A has 99 waits with a sum of 9,900 milliseconds.",
              "voice": "For each bucket of time, keep the count, the sum and the maximum. Bucket A has ninety-nine waits with a sum of nine thousand, nine hundred milliseconds.",
              "mark": ["pad"], "notes": [["right", "A: 99 waits, 9,900 ms", "plain"]]},
             {"say": "Bucket B has 1 wait of 900 milliseconds. Make a guess: what is the true average?",
              "voice": "Bucket B has one wait of nine hundred milliseconds. Make a guess: what is the true average?",
              "mark": ["pad"], "notes": [["right", "B: 1 wait, 900 ms", "plain"]]},
             {"say": "The true average is 10,800 divided by 100, so 108 milliseconds. The average of the two averages is 500.",
              "voice": "The true average is ten thousand, eight hundred divided by one hundred, so one hundred eight milliseconds. The average of the two averages is five hundred.",
              "mark": ["pad"], "notes": [["right", "108 ms, not 500", "danger"]]},
             {"say": "So the lab adds counts and sums when it rolls narrow buckets into wide ones.",
              "mark": ["pad"], "line": [4, 6]},
             {"say": "A continuous aggregate keeps these summaries fresh. It holds 72 hourly rows, and they still count all 259,200 points after the drop.",
              "voice": "A continuous aggregate keeps these summaries fresh. It holds seventy-two hourly rows, and they still count all two hundred fifty-nine thousand, two hundred points after the drop.",
              "mark": ["pad"], "notes": [["right", "72 rows, 259,200 points", "mint"]]},
         ]},
        # ================= part 3: a map, GiST
        {"part": 2, "title": "A sorted index reads a band across Europe",
         "chips": ["B+tree on `(lat, lon)`", "11 readers in the box", "4,098 entries read"],
         "show": BASE, "set": TORN, "links": {IP: "hide"},
         "code": {"title": "EXPLAIN, the B+tree", "lines": cut("box2",
             "WHERE lat BETWEEN 52.30 AND 52.40 AND...",
             "Buffers: shared hit=3 read=19",
             "Index Only Scan using terminals_lat_lon",
             "(actual rows=11.00 loops=1)",
             " in_band",
             "    4098")},
         "beats": [
             {"say": "Now a shop in Amsterdam reports a skimmer on its card reader. Ivy must check each card reader near the shop.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}, "atlas": {"grid": True, "pin": True}}},
             {"say": "She draws a box around the shop, about eleven kilometres by ten. The company has one million readers across Europe.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "pin": True, "box": True}}, "line": [0],
              "notes": [["top", "about 11 by 10 km", "plain"]]},
             {"say": "A B+tree on latitude, then longitude, sorts one direction. A map has two.",
              "voice": "A B plus tree on latitude, then longitude, sorts one direction. A map has two.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "pin": True, "box": True}}, "line": [2]},
             {"say": "The latitudes of the box are one run of the index. On the map, that run is a band across all of Europe.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "box": True, "band": True}},
              "notes": [["top", "one run: a band", "danger"]]},
             {"say": "The band holds 4,098 entries, for 11 readers in the box. The B+tree read 22 pages.",
              "voice": "The band holds four thousand ninety-eight entries, for eleven readers in the box. The B plus tree read twenty-two pages.",
              "mark": ["atlas"], "line": [1, 3, 4, 5], "set": {"atlas": {"grid": True, "box": True, "band": True}},
              "notes": [["top", "4,098 entries for 11", "danger"]]},
         ]},
        {"part": 2, "title": "A geohash folds two directions into one string",
         "chips": ["Dam Square: `u173z`", "A cell of 4.9 km by 3 km", "Corners `u173t` and `u17d0`"],
         "show": BASE, "set": TORN, "links": {IP: "hide"},
         "code": {"title": "the worked example, Kotlin", "lines": cut("worked",
             "if (v >= mid) { bits = bits or 1; ...",
             "lonTurn = !lonTurn",
             "geohash(52.373, 4.893, 5)   // \"u173z\"",
             "geohash(52.30, 4.80, 5)     // \"u173t\"...",
             "geohash(52.40, 4.95, 5)     // \"u17d0\"...")},
         "beats": [
             {"say": "One fix keeps the B+tree: a geohash. It halves the range of longitudes, and writes one bit for the half.",
              "voice": "One fix keeps the B plus tree: a geohash. It halves the range of longitudes, and writes one bit for the half.",
              "mark": ["atlas"], "line": [0], "set": {"atlas": {"grid": True, "pin": True}}},
             {"say": "Then it does the same for latitude, in turns. Each five bits make one character.",
              "mark": ["atlas"], "line": [1], "set": {"atlas": {"grid": True, "pin": True}}},
             {"say": "Dam Square is u173z, a cell about 4.9 kilometres high and 3 wide. Near points mostly share a prefix.",
              "voice": "Dam Square is U one seven three Z, a cell about four point nine kilometres high and three wide. Near points mostly share a prefix.",
              "mark": ["atlas"], "line": [2], "set": {"atlas": {"grid": True, "pin": True}}, "notes": [["top", "Dam Square: u173z", "plain"]]},
             {"say": "But the corners of the box are u173t and u17d0. So a search also reads the neighbour cells.",
              "voice": "But the corners of the box are U one seven three T and U one seven D zero. So a search also reads the neighbour cells.",
              "mark": ["atlas"], "line": [3, 4], "set": {"atlas": {"grid": True, "box": True}}, "notes": [["top", "edges: read the neighbours", "danger"]]},
         ]},
        {"part": 2, "title": "Pages inside pages: 8 reads, not 22",
         "chips": ["GiST: an R-tree of rectangles", "GiST 8 pages, B+tree 22", "No index: 8,334 pages"],
         "callout": ["insight", "Rule", "Index a map by areas, not by one sorted direction."],
         "show": BASE, "set": TORN, "links": {IP: "hide"},
         "code": {"title": "EXPLAIN, GiST", "lines": cut("box2",
             "Buffers: shared hit=1 read=7",
             "->  Index Only Scan using terminals_pos...",
             " Limit (actual rows=5.00 loops=1)",
             "   Buffers: shared hit=12",
             "   Buffers: shared hit=8334",
             "         ->  Seq Scan on terminals...")},
         "beats": [
             {"say": "Ivy turns to the atlas. A region page holds the city pages, and she opens only the pages that overlap the box.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "box": True, "boxes": True}}, "notes": [["top", "pages inside pages", "sand"]]},
             {"say": "In the code, that is an R-tree. Each node keeps the smallest rectangle around each entry below it.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "box": True, "boxes": True}}, "notes": [["top", "an R-tree: rectangles", "sand"]]},
             {"say": "PostgreSQL builds it with GiST, a balanced tree that is a template for index types. The box read 8 pages, and the B+tree 22.",
              "voice": "Postgres builds it with gist, a balanced tree that is a template for index types. The box read eight pages, and the B plus tree twenty-two.",
              "mark": ["atlas"], "line": [0, 1], "set": {"atlas": {"grid": True, "box": True, "boxes": True}},
              "notes": [["top", "GiST 8 pages, B+tree 22", "mint"]]},
             {"say": "The five nearest readers took 12 pages, in 0.13 to 0.17 milliseconds.",
              "voice": "The five nearest readers took twelve pages, in zero point one three to zero point one seven milliseconds.",
              "mark": ["atlas"], "line": [2, 3], "set": {"atlas": {"grid": True, "pin": True, "boxes": True}}},
             {"say": "With no index, the same query read all 8,334 pages of the table. It took 122 to 131 milliseconds.",
              "voice": "With no index, the same query read all eight thousand three hundred thirty-four pages of the table. It took one hundred twenty-two to one hundred thirty-one milliseconds.",
              "mark": ["atlas"], "line": [4, 5], "notes": [["top", "no index: 8,334 pages", "danger"]]},
         ]},
        # ================= part 4: meaning, HNSW
        {"part": 3, "title": "A complaint has no word to look up",
         "chips": ["Text to a vector", "`<->`, `<=>`, `<#>`", "Exact: 2,138 pages, 7.5 to 7.9 ms"],
         "show": BASE, "set": TORN, "links": {IP: "hide"},
         "code": {"title": "EXPLAIN, exact search", "lines": cut("box3",
             "...ORDER BY embedding <-> (SELECT ...",
             " Limit (actual rows=10.00 loops=1)",
             "   Buffers: shared hit=2138",
             "...Parallel Seq Scan on items...",
             " Execution Time: 7.883 ms")},
         "beats": [
             {"say": "The last caller says: charged twice for one bike rental. Ivy wants past complaints with the same meaning.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}, "notes": [["top", "\"charged twice\"", "plain"]]},
             {"say": "One old complaint says: duplicate charge, scooter hire. It shares no word with the new one.",
              "mark": ["index"], "set": {"index": {"rows": ROWS, "bad": 0}}, "notes": [["left", "no shared word", "danger"]]},
             {"say": "A model turns each text into a vector, a list of a few hundred to a few thousand numbers. Texts with similar meanings land close together.",
              "mark": ["ivy"], "notes": [["top", "close meaning: close vector", "plain"]]},
             {"say": "pgvector, an extension of PostgreSQL, measures the distance. The arrow operator is the straight line.",
              "voice": "P G vector, an extension of Postgres, measures the distance. The arrow operator is the straight line.",
              "mark": ["ivy"], "line": [0]},
             {"say": "The exact search measures each of 100,000 vectors. It read 2,138 pages, in 7.5 to 7.9 milliseconds.",
              "voice": "The exact search measures each of one hundred thousand vectors. It read two thousand one hundred thirty-eight pages, in seven point five to seven point nine milliseconds.",
              "mark": ["ivy"], "line": [2, 3, 4], "notes": [["top", "exact: 2,138 pages", "plain"]]},
         ]},
        {"part": 3, "title": "Motorway, main road, streets: the HNSW walk",
         "chips": ["HNSW: layers of links", "16 links; beam 64, then 40", "It can miss a neighbour"],
         "show": BASE, "set": TORN, "links": {IP: "hide"},
         "code": {"title": "VectorSearch.kt", "lines": cut("vec",
             "while (candidates.isNotEmpty()) {",
             "  val c = candidates.poll()",
             "  if (best.size >= ef && c.distance >...",
             "  for (next in links[c.id]) {",
             "    if (!visited.add(next)) continue",
             "    val n = dist(next)",
             "    if (best.size > ef) best.poll()...",
             "return best.sortedWith(closestFirst)...")},
         "beats": [
             {"say": "A B+tree has one order. In hundreds of dimensions, the rectangles of an R-tree overlap almost each query.",
              "voice": "A B plus tree has one order. In hundreds of dimensions, the rectangles of an R tree overlap almost each query.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True}}},
             {"say": "So Ivy drives as to a friend in another city. First the motorway, then a main road, then the streets.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "route": 1}}, "notes": [["top", "motorway, road, streets", "sand"]]},
             {"say": "In the code, that is an HNSW graph. Each vector links to some near neighbours, in layers, and the top layer has long links.",
              "voice": "In the code, that is an H N S W graph. Each vector links to some near neighbours, in layers, and the top layer has long links.",
              "mark": ["atlas"], "set": {"atlas": {"grid": True, "route": 2}}, "notes": [["top", "HNSW: layers of links", "sand"]]},
             {"say": "A search moves to any closer neighbour, and drops a layer when none is closer.",
              "mark": ["atlas"], "line": [0, 1, 3, 4, 5], "set": {"atlas": {"grid": True, "route": 3}}},
             {"say": "In the bottom layer it keeps a beam of the best vectors so far. The pgvector defaults are sixteen links, a beam of sixty-four to build, and forty to search.",
              "voice": "In the bottom layer it keeps a beam of the best vectors so far. The P G vector defaults are sixteen links, a beam of sixty-four to build, and forty to search.",
              "mark": ["atlas"], "line": [2, 6, 7], "set": {"atlas": {"grid": True, "route": 3}}, "notes": [["top", "m 16, ef_search 40", "plain"]]},
         ]},
        {"part": 3, "title": "Fast, and a small beam misses a few",
         "chips": ["0.33 to 0.38 ms a query", "Recall 1.000 at beam 40", "Beam 10: recall 0.940 to 0.955"],
         "show": BASE, "set": dict(TORN, atlas={"grid": True, "route": 3}), "links": {IP: "hide"},
         "code": {"title": "pgvector, first build", "lines": cut("box3",
             "Time: 4204.969 ms (00:04.205)",
             "   Buffers: shared hit=667",
             " Execution Time: 0.334 ms",
             " ef_search | recall_at_10",
             " 10        |        0.940",
             " 40        |        1.000",
             " 200       |        1.000")},
         "beats": [
             {"say": "In three builds on the test Mac, the build took 4.2 to 4.3 seconds. The index was 41 megabytes for 17 megabytes of vectors.",
              "voice": "In three builds on the test Mac, the build took four point two to four point three seconds. The index was forty-one megabytes for seventeen megabytes of vectors.",
              "mark": ["atlas"], "line": [0]},
             {"say": "A query read 632 to 793 pages. It took 0.33 to 0.38 milliseconds, against about 8 for the exact search.",
              "voice": "A query read six hundred thirty-two to seven hundred ninety-three pages. It took zero point three three to zero point three eight milliseconds, against about eight for the exact search.",
              "mark": ["atlas"], "line": [1, 2], "notes": [["top", "0.33 to 0.38 ms", "mint"]]},
             {"say": "But the walk can miss. Recall is the share of the true top ten that came back.",
              "mark": ["atlas"], "line": [3]},
             {"say": "With a beam of 10, recall was 0.940 to 0.955. With 40 and 200, it was 1.000.",
              "voice": "With a beam of ten, recall was zero point nine four zero to zero point nine five five. With forty and two hundred, it was one.",
              "mark": ["atlas"], "line": [4, 5, 6], "notes": [["top", "recall 1.000 at beam 40", "mint"]]},
             {"say": "So the beam is the price of speed. Then Ivy adds a filter, and something stranger happens.",
              "mark": ["ivy"]},
         ]},
        {"part": 3, "title": "A filter after the walk returns four rows",
         "chips": ["`WHERE id % 11 = 0`", "`LIMIT 10` gives 4.0 rows", "No error, no warning"],
         "flat": {"svg": SEQ_FILTER},
         "beats": [
             {"say": "Ivy wants only the complaints of one kind: about one row in eleven. She asks for ten.",
              "n": 1, "hi": ["m0"]},
             {"say": "pgvector 0.8.7 applies the WHERE clause after the walk. The walk hands over the forty nearest vectors of its beam.",
              "voice": "P G vector zero point eight point seven applies the where clause after the walk. The walk hands over the forty nearest vectors of its beam.",
              "n": 2, "hi": ["m1"]},
             {"say": "The filter keeps about one in eleven. Make a guess: how many rows come back?",
              "n": 2, "hi": ["p:WHERE filter"]},
             {"say": "On average, 4.0 rows came back, not 10. Nothing fails, and nothing warns.",
              "voice": "On average, four rows came back, not ten. Nothing fails, and nothing warns.",
              "n": 3, "hi": ["m2"]},
             {"say": "With hnsw.iterative_scan set to relaxed or strict order, the scan walks on. Then 10.0 rows came back.",
              "voice": "With H N S W iterative scan set to relaxed or strict order, the scan walks on. Then ten rows came back.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
         ]},
        {"part": 3, "title": "Count the rows, and turn on iterative scans",
         "chips": ["`hnsw.iterative_scan`", "4.0 rows, then 10.0", "pgvector 1.0.0: on by default"],
         "show": BASE, "set": dict(TORN, atlas={"grid": True, "route": 3}), "links": {IP: "hide"},
         "code": {"title": "pgvector, the filter", "lines": cut("box3",
             "SET hnsw.iterative_scan = relaxed_order;",
             " iterative_scan | avg_rows_back",
             " off            |           4.0",
             " relaxed_order  |          10.0",
             " strict_order   |          10.0")},
         "beats": [
             {"say": "The setting is one line. Ivy turns it on, and the walk goes on until ten rows pass the filter.",
              "mark": ["atlas"], "line": [0], "notes": [["top", "iterative scan: on", "mint"]]},
             {"say": "The output shows 4.0 rows with the setting off, and 10.0 with each of the two orders.",
              "voice": "The output shows four rows with the setting off, and ten with each of the two orders.",
              "mark": ["atlas"], "line": [1, 2, 3, 4]},
             {"say": "Version 1.0.0 of pgvector sets iterative scans on by default for HNSW. Check your version.",
              "voice": "Version one point zero point zero of P G vector sets iterative scans on by default for H N S W. Check your version.",
              "mark": ["ivy"], "notes": [["top", "1.0.0: on by default", "plain"]]},
             {"say": "At a billion vectors, the graph does not fit in memory. The DiskANN paper keeps it on an SSD.",
              "voice": "At a billion vectors, the graph does not fit in memory. The Disk A N N paper keeps it on an S S D.",
              "mark": ["atlas"]},
             {"say": "One machine with 64 gigabytes of memory served more than 5,000 queries a second, under 3 milliseconds each.",
              "voice": "One machine with sixty-four gigabytes of memory served more than five thousand queries a second, under three milliseconds each.",
              "mark": ["atlas"], "notes": [["top", "DiskANN: on an SSD", "plain"]]},
         ]},
        # ================= the lab and the return
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "14 of 17 tests fail first", "The test checks exact scores"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.store.l08.*'",
             "labs/nosql/src/main/kotlin/sfz/store/l08/InvertedIndex.kt",
             "labs/nosql/src/main/kotlin/sfz/store/l08/TimeSeries.kt",
             "labs/nosql/src/main/kotlin/sfz/store/l08/VectorSearch.kt",
             "./gradlew :nosql:test --tests 'sfz.store.l08.*'", width=60, most=14)}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, 14 of the 17 tests failed at first.",
              "voice": "On the test Mac, fourteen of the seventeen tests failed at first.",
              "line": [1]},
             {"say": "In InvertedIndex.kt, write add and search. The test checks the BM25 scores of OpenSearch.",
              "voice": "In inverted index dot K T, write add and search. The test checks the B M twenty-five scores of Open Search.",
              "line": [2]},
             {"say": "In TimeSeries.kt, write downsample and rollup, with counts and sums. In VectorSearch.kt, write the exact search, then the beam search.",
              "voice": "In time series dot K T, write downsample and rollup, with counts and sums. In vector search dot K T, write the exact search, then the beam search.",
              "line": [3, 4]},
             {"say": "Run the tests again. All 17 pass.",
              "voice": "Run the tests again. All seventeen pass.",
              "line": [5]},
         ]},
        {"part": 3, "title": "Back at the desk, the caller gets all ten",
         "chips": ["Start inside PostgreSQL", "Measure with `EXPLAIN (ANALYZE)`", "A filter with no row count"],
         "show": BASE, "set": dict(TORN, atlas={"grid": True, "route": 3}, index={"rows": ROWS, "hot": 0}),
         "links": {IP: "solid"},
         "beats": [
             {"say": "Back at the support desk, the caller of the complaint hears ten matches, not four.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}, "notes": [["top", "all 10 matches", "mint"]]},
             {"say": "Words got the street index, and time got the pad. The map got pages inside pages, and meaning got the roads.",
              "mark": ["atlas"], "move": [[IX, "req", 0], [IX, "back", 1000, "back"], [IP, "req", 1600], [IP, "back", 2600, "back"]]},
             {"say": "Start inside PostgreSQL: full-text search with GIN, TimescaleDB, GiST and pgvector. Measure each one with EXPLAIN ANALYZE.",
              "voice": "Start inside Postgres: full text search with gin, Timescale D B, gist and P G vector. Measure each one with explain analyze.",
              "mark": ["ivy"], "notes": [["top", "start inside PostgreSQL", "plain"]]},
             {"say": "A separate search cluster is a copy that falls behind. It needs a feed from the system of record.",
              "mark": ["index"], "notes": [["left", "a copy falls behind", "danger"]]},
             {"say": "In your code, look for each vector search with a filter. Count the rows that come back, and set the iterative scan.",
              "mark": ["ivy"], "notes": [["top", "count the rows", "sand"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "evening", "posting", "meaning", "something"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
                elif len(sent.split()) > 20:
                    print(f"NOTE step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            if re.search(r"[À-ÿ]", t):
                bad.append(f"step {s + 1} beat {b + 1}: an accented letter")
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
    out = ROOT / "content/story/store-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
