# cache-03 Core data types and their encodings (format 2)

Generator: `brief/gen/cache03.py`. Record: `content/lessons/cache-03.json`. Old record (format 1): book voice, opening and
closing, 5 sections, a stepper, an aside, flashcards. Pairs track: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,423 words of prose (298, 334, 289, 228, 274). Same 5 subjects in the same order. Part 2 (index 1) keeps the
  subject of the video `redis-encodings`: listpack, the 129th member, skip list, one-way switch.
- New keys: `format`, `before` (cache-02, cache-01), one figure for each part, `analogy`, `in_your_world`, `mistake`.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 2, the aside of part 3.
- Part 3: the Valkey 9.1.3 and Redis 7.2.4 runs are gone (images not pinned in `labs/env`, not pulled). Valkey's 8.1
  table stays as a sourced fact. New measured fact: 100,000 values as fields of small hashes cost 9 bytes each.
- Part 4: new measured facts on doubles (2^53 + 1 stored as 9007199254740992; 0.1 + 0.2).
- Part 5: new measured fact, a PING from a second client during SMEMBERS waited 47.6 to 55.5 ms.
- Analogy: the cloakroom (sql-03). A few coats on one chair = listpack; the rail sorted by the last digit of the ticket
  = hash table, the same picture the course already uses for a hash table. The café owner's notebook of the old text is
  out: a notebook is the log in this course (rule 7).
- Minutes: 60, an estimate: 1,423 words at 130 a minute (10.9), try boxes 22, lab 5 steps 15, quiz 5, drill 4, video
  `redis-encodings` 4.9.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Pick the type | A hash changes one field in one command | Compare | Q3: the same status change in two versions (JSON string with GET and SET, hash with one HSET). Q1, Q2 no. The five types are a table in the text |
| 2 Encodings | The 129th member makes the key ten times bigger | Chart (bars) | Q1: six MEMORY USAGE numbers as the set grows |
| 3 Fixed cost per key | A tiny key costs 55 bytes, a hash field 9 | Chart (bars) | Q1: three bytes-per-value numbers |
| 4 Ranks and ties | REV flips the tie, and the third place is rank 2 | Compare | Q3: the same four shops, low to high and with REV; the tie flips. Q1 no (scores are labels, not the point) |
| 5 Big key | A PING waited 51 ms behind one SMEMBERS | Sequence | Q4: report job, Redis, checkout pod in turns; PONG comes only after the SMEMBERS reply |

No isometric scene: question 6 is not the first "yes" for any part. figshot: 0 problems; wide and phone, light and dark
looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-03 on 127.0.0.1:55736)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-cache-03/out-*.txt`.

| Fact | Runs |
|---|---|
| Box 1 output (incl. HSET 0, SADD 2, WRONGTYPE) | one run, as in expect |
| Box 2: int, embstr, listpack; board 1076 listpack, 10872 skiplist after 129; still skiplist after ZREM; 65-byte member gives skiplist; CONFIG 128 / 64 | one run; three more runs 129th member: 11096, 11088, 10720 |
| Curve 16..256 members (figure 2) | 530, 786, 1072, 10956, 14892, 18388 for 64..256 |
| Hash `payment:43` 3 fields | listpack 80 B; hashtable 218 B (CONFIG SET hash-max-listpack-entries 0, then reset to 512) |
| CONFIG GET limits | hash 512/64, set-intset 512, set-listpack 128/64, zset 128/64, list -2 |
| Box 3 script (keycost.sh) | three runs: 55 / 78 / 9 each time. Earlier variants: TTL 84, 84, 78; hash field 10 |
| Box 4 output, doubles | as in expect; ZADD 9007199254740993 stores 9007199254740992; ZINCRBY 0.2 on 0.1 gives 0.30000000000000004 |
| Box 5 (three runs) | MEMORY USAGE 37277592; slow log SMEMBERS 49,963..62,036 µs (two per run: mine and the docker one), DEL 42,255..49,963 µs, EVALs 716,402..834,474 µs; UNLINK absent |
| PING during SMEMBERS | `pingwait.py` (raw sockets, PING 3 ms after SMEMBERS): 55.5, 51.0, 47.6 ms; alone 0.26..0.28 ms |
| `--bigkeys`, SSCAN cursor | ran once, work as the text says |
| Worked example | 300 BINs skiplist 25,844 B; 100 BINs listpack 727 B; trim after each ZINCRBY keeps 100 members, listpack 727 B |
| Compare, worked, drill code | compiled with javac and kotlinc against Jedis 8.0.2 and run on port 55736: top 3 m-cora 7, m-bert 5, m-anna 5; zrevrankWithScore of m-zed null |
| Lab | `solutionTest sfz.cache.l03.*`: 14 tests, 0 failures (8 + 6). `test` (stubs): 14 tests, 14 failed |

## Sourced, not run (read now)

- Sorted set = skip list + hash table, O(log N) add and rank, equal scores in lexicographic order: Redis docs, sorted sets.
- UNLINK frees memory in another thread, DEL blocks: Redis docs, UNLINK.
- Valkey 8.1: 64-byte buckets, up to seven entries, two memory reads in place of four, about 20 bytes saved per key;
  needs incremental rehashing, SCAN, random sampling: Valkey blog "A new hash table".

## Removed claims (no run and no source read now)

- Redis 7.2.4 75/108 and Valkey 9.1.3 46/66 bytes per key (images not pinned, not pulled).
- Twitter study (153 clusters, 38-byte keys, 230-byte values) and Memcached 56 bytes per item.
- Rehash details: old and new table side by side, no resize during a snapshot.
- `embstr` cut-off depends on key length; ziplist names as aliases; Redis 8.6 memory cut; 8.10 `HIMPORT`.
- ZRANGE REV since 6.2, ZREVRANGE deprecated, WITHSCORE since 7.2 (not read now).
- Quicklist "up to 8 KB" listpacks (CONFIG gives -2 only; meaning not read now).
- `bio_lazy_free` thread name.

## Wrong lines of the old video `redis-encodings`

- "a ranked list of shops, 128 of them, in 1,305 bytes." Now 1,076 (box) or 1,072 bytes.
- "Now it takes 10,813." Now 10,720 to 11,096.
- "One more item, eight times the memory." Now about ten times.
- "On the lab server, the whole thing took 215." Now 218. "77 bytes as a listpack, against 215": now 80 and 218.
- "Three shops: a listpack of 68 bytes." Now 52 bytes for three members (key `three`).
- "After 124 more shops ... still one block, 1,305 bytes." Now 1,076.
- "That's where the bytes went: 10,813 of them." Same as above.
- "It stays a skip list, at 10,741 bytes." Not measured in that form.
- "Picture a café owner who keeps her regulars on one notebook page." and the notebook / box of cards / list on the wall
  lines: the lesson now uses the cloakroom (a notebook is the log in this course).

## Checks

- `python3 site/validate.py content/lessons/cache-03.json`: 0 errors, 1 warning (the info line).
- `node site/figshot.cjs cache-03`: 0 problems.

## Not tested

- The page in the site build. The second-terminal SMEMBERS of box 5 ran through `docker compose -p cache-03 ... exec -T`.
- The lab steps 2 to 4 with a half-done stub.
