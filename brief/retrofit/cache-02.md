# cache-02 Inside an in-memory store: how Redis executes commands (format 2)

Generator: `brief/gen/cache02.py`. Record: `content/lessons/cache-02.json`. Old record: format 1, 5 sections with an
opening, a closing, a stepper (the event loop with three clients), an aside and flashcards.

## What changed

- 5 parts, 1,787 words of prose, same order and subjects. The video `redis-event-loop` stays at section 1
  ("One thread runs each command to its end").
- Pairs track (`content/course.json`): Java and Kotlin twins and a `compare` stay. The compare is the same Lettuce code
  as before (Java futures, Kotlin coroutines), now run. `SlowScriptProbe.java` in the lab stays as it is.
- New keys: `format`, `before` (cache-01, store-03, os-11), `analogy`, `in_your_world`, `mistake`, figures.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the aside "cache or database".
- Worked example: the Lettuce step with 8,000 coroutines (about 230 ms) is gone (not run); the race and the INCR fix were run.
- Lab: same files, 8 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 65, an estimate: prose 13.7, try boxes 20, lab 15, quiz 5, drill 5, video 6 (5:30).

## Analogy

The post office of sql-10, now with one clerk for all windows: one thread that serves the connections in turn (the brief's
picture for this idea; txn-06 already calls it "the post office of the lesson on how Redis executes commands"). In sql-10
and store-14 the same post office has one clerk for each window (PostgreSQL); the two lessons contrast the two designs in
one scene.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Memory | A disk database in RAM spent 77% on bookkeeping | Chart (bars) | Q1: five instruction shares to compare (source figure) |
| 2 Event loop | The loop runs each command to its end, in turn | Sequence | Q4: two clients, the kernel and the loop in turns; order matters (named in the brief) |
| 3 Threads | I/O threads move bytes; the main thread runs | Flow | Q5: four loop steps, with the thread that can do each |
| 4 RESP | none | no figure | The bytes are a code block and the reply types a table |
| 5 Clients | GET then SET from 8 threads kept 1 count in 5 | Chart (bars) | Q1: two counters to compare |

No isometric scene: no part has a first "yes" on question 6. `figshot.cjs cache-02`: 0 problems, light and dark looked at.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3 (12 CPUs), Redis 8.10.3 (`env/redis.yml`, project `cache-02`, port 55735,
`down -v` after), Jedis 8.0.2, Lettuce 7.9.0.

| Fact | Run |
|---|---|
| Try 1 output (PONG ... WRONGTYPE), `multiplexing_api:epoll`, `os:Linux 6.12.76-linuxkit aarch64` | redis-cli |
| GET round trip from Java: 229, 250, 243 µs | scratch Jedis program, 20,000 GETs, three runs |
| GET on the thread: 0.26, 0.29, 0.29 µs (`usec_per_call`) | `redis-benchmark -t get -n 200000 -c 1`, three runs |
| Script of 3000: GET waited 2.78, 2.79, 2.78 s after a 0.3 s head start | try 2, three runs |
| Script of 7000: BUSY message after 4.78 s; SCRIPT KILL `OK`; ERR message | try 2 |
| `busy-reply-threshold` 5000, `slowlog-log-slower-than` 10000, `io-threads` 1, `lazyfree-lazy-user-del` no | CONFIG GET |
| Six threads; `io_thd_1..3` with `--io-threads 4`; immutable-config error | try 3 |
| RespDemo bytes, `*4` then `%2`, `$-1` then `_`, HELLO reply 688 and 689 bytes | Java and Kotlin RespDemo copies |
| ClientsDemo lines (`resp=3 ... jedis 8.0.2`, `Lettuce 7.9.0.RELEASE/1d7b2b2`) | Java and Kotlin ClientsDemo copies |
| Jedis pool max 8 | `new ConnectionPoolConfig().getMaxTotal()` |
| Race: 1,644, 1,639, 1,612; INCR 8000 three times | worked example in Java (scratch copy) |
| Compare: `approved 1` (Java), `approved 2` (Kotlin) | scratch copies |
| Lab: stubs 8 tests, 8 failed; solution 8 of 8 pass | `:redis:test` and `:redis:solutionTest --tests 'sfz.cache.l02.*'` |

The demos connect to `localhost:6379`. To keep to my port, I ran copies in scratch with only the port changed to 55735,
compiled against the demo classpath of `:redis`. The demos themselves did not run through `./gradlew :redis:demo`.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Shore: buffer manager 34.6%, locking 16.3%, latching 14.2%, logging 11.9%, useful work about 1/60 of 1.73M instructions; 640 to 12,700 TPS, about 20 times | Harizopoulos et al., SIGMOD 2008 (PDF text) |
| "mostly single threaded"; 3 I/O threads on 4 cores, 7 on 8; threading off by default; DEL blocks, UNLINK frees in the background | redis.conf for 8.10 |
| RESP2 standard since 2.0; RESP3 opt-in since 6.0 with HELLO; first bytes; from Redis 7 both protocols call all core commands | Redis protocol spec |
| BSD up to 7.2; Redis 8 under RSALv2, SSPLv1 or AGPLv3 | Redis licenses page |

## Removed claims

| Claim | Reason |
|---|---|
| Valkey: launched eight days after the March 2024 change, fork of 7.2.4, now 9.1.3; Valkey 8 at 1.2M requests a second | Sources not read |
| Redis 8 I/O threads up to 112% more throughput | Source not read |
| Dragonfly shards and its 2.1 license | Source not read |
| A script that loops on `redis.call('TIME')` runs 5 s | Not run |
| A pipelined batch runs back to back in one pass | Not run, no source |
| DDIA 2nd edition chapter 4 cites the paper | Book not read |
| Lettuce: 8,000 coroutines in about 230 ms | Not run |
| Old numbers: GET 214 µs, 0.5 µs on the thread, race 1,611 / 1,654 / 1,628 | Replaced by new runs |

## Spoken lines of the video `redis-event-loop` (section 1) that are now wrong

- "On the lab server, a GET costs the thread about half a microsecond." The run gave 0.26 to 0.29 µs.
- "One 1.5-second command costs as much as three million GETs." At 0.3 µs it is about five million.
- "After 8,000 calls it printed 1,611." The new runs printed 1,612 to 1,644 (the same story, another number).
- "B finally gets its half a microsecond of work" repeats the first number.

## Checks

- `python3 site/validate.py content/lessons/cache-02.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-02`: 0 problems.
- Lab solution tests: 8 of 8 pass.

## Not tested

- `./gradlew :redis:demo` for the two demos (port 6379; scratch copies on 55735 ran instead).
- The Kotlin twin of the worked race (the Java version ran).
- I/O threads under load, and Redis on a Linux host without Docker.
- The site build and the page.
