# Notes: cache-06 "A cache stampede"

Film: "One copy ends, and 5,000 phones ask", 27 steps. Page: `brief/gen/cache06.py`, 7 parts. Person: David. Developer: Victor.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- "Nine minutes" is "ten seconds". Measured: 5,000 requests, 100 connections, 200 ms for each question. The last phone has its page after 10.3 to 10.4 s. The first copy is in Redis after 0.2 s, and a phone that comes at 0.3 s gets it at once.
- The stampede ends when the line for a connection is empty. The requests in this line do not look into Redis again. If they look again after the wait, only 100 questions are left (page, part 3).
- Phones that give up after 5 s and ask again do not make it longer. 2,600 of 5,000 gave up, and their second try took less than 0.1 s. But the database still worked on all 5,000 questions.
- Can it last for minutes? We did not get this. With a real calculation in PostgreSQL (0.2 s alone, 2 processors, 100 at a time, each one stopped after 5 s), 91 of 2,300 questions still ended in two minutes. The first one puts the page into the cache. So the film does not say it.
- The coffee pot comes in steps 3 to 5, before the software, and not in step 9.
- The story showed the old page for ten more seconds to the others, and also a load before the end. Both answer one question (who waits at eight?). The film has only the load before the end, with the same lock. The old page after the end is in "deeper" as `stale-while-revalidate`.
- "One request by chance" before the end is now "the one that gets the lock". The way by chance (XFetch) is in "deeper", with its numbers.
- New: the small question for the free tickets (step 2), the second look with the lock in the hand (step 15), the slow server and the name in the lock (step 17), the price that changes and the five ways (steps 21 and 22). The concept list gives the five ways to this lesson.
- The first read takes about 209 to 216 ms, and not 132: all demos have the same database of 200 ms now.
- "4 in place of 5,000" is measured, and the step from 4 to 1 is shown as small.
- The interactive box of the story is not made. It needs a new kind of figure. `SaleDemo` does the same in the terminal.
- New programs in `labs/redis/src/demo` (Java and Kotlin): `PageDemo` and `SaleDemo`. The older demos `CacheAsideDemo` and `StampedeDemo` stay, and no page uses them now.

## For the drawer
- David is `cu8-campus`. His clock shows eight. The counter on his phone goes to 10 seconds.
- The opening has a new panel, and not the wall socket: a hall from above, one line of people with empty cups in many bends, to one small machine. The cure is one large pot with a closed ring of cups. It is another drawing than the kitchen of steps 3 to 5, and the line there is short and straight.
- "Line" is only the queue of waiting people or requests. What a server writes down stands in a "list".
- Steps 3 to 5: one kitchen, the same ten people, one machine. In step 5 the note is yellow, and the lock of steps 14 to 18 has the same yellow note.
- Three counters of the film: questions to the database 5,000, 4, 1. They come again in step 23 on one scale.
- Red: questions that are for nothing, the line. Green: one load, a copy that is there. Blue: the line of code or the part of a command that the voice explains.
- The line for a connection (steps 6 and 11) is the same drawing: 5,000 as a block of dots, 100 places at the database, 25 for each server.
- Step 6: the bars are from `measure.log`, "all wait", run 1: 400 to 500 in each second.
- Step 11: the moments are from the same run. The back of the line to Redis is the idea of the picture.
- Step 17, and the table on the page: server 3 is slow, server 1 is next, server 2 is the third. In the log the numbers are others (the first one is server 1), because all three try. The order and the times are the same.
- Step 21: 45 to 48 euros. The small replay has two changes, 48 and then 50.
- Free tickets never stand in Redis, in no picture.
- Typed commands: step 8 `PageDemo`, step 9 `SET ... EX 3600`, step 10 `SaleDemo`, step 14 the lock. All others appear.
- Terminal lines: copy them from `demos.log` and `lock.log`.

## Check of the words
Fresh reader: 30 findings, 30 repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), Redis 8.10.3 in Docker with 2 processors, 1 January 2027. Scripts and logs are in `brief/runs/cache-06/`. The database of the demos is a stand-in: 200 ms, 25 connections for each server.

| Fact | Log |
|---|---|
| First read 209 to 216 ms, the next ones 0.3 to 2.1 ms (up to 2.7 ms in `boxes.log`) | `demos.log`, PageDemo |
| 100 phones, one server: 100 questions, 0.83 to 0.85 s. With a list: 1 question. Four servers: 4. With the lock: 1 | `demos.log`, five runs each |
| 5,000 phones, four servers: 5,000 questions, 10.3 s in five runs. List: 4, 0.23 to 0.31 s. Lock: 1, 0.28 to 0.35 s. Before the end: 1, 0.28 to 0.30 s (the line at Redis). In earlier runs with closed connections to Redis, the count without protection was 2,833 to 5,000, because some phones came late. So the demo opens the connections first | `demos.log` |
| Second by second, phones that give up, the look after the line | `measure.log` |
| The server with the lock dies: the next one gets it after 5.0 s | `measure.log` |
| With the free lock and no second look: 2 loads, with it: 1 | `measure.log` |
| A loader of 6 s with a lock of 5 s: `DEL` 3 loads, `DELEX ... IFEQ` 2 loads | `measure.log` |
| All commands of redis-cli; 10,000 ends: one minute, or about 830 in each of twelve | `lock.log`, `boxes.log` |
| PostgreSQL 18: 5,000 questions of 200 ms, 100 at a time: 488 in a second, so about 10 s. A calculation of 0.2 s: 21 s with 100 at a time | `heavy.log` |
| The question for the free tickets: 0.04 ms alone; 5,000 with 100 connections in 0.13 to 0.16 s (31,000 to 38,000 in a second) | `free.log` |
| XFetch: 30.8, 2.7 and 1.6 loads at each end | `extra.log` |
| The boxes of the page, in one console | `boxes.log` |
| The lab tests with the solution: 15 of 15. Without it: 15 of 15 fail | `tests.log` |

Calculated: 50 rounds x 200 ms = 10 s; 10,000 / 60 = 167 in a second; 830 / 60 = 14 in a second; the average times with 95 and 99 hits.

Examples: the names, the prices, the mail at seven, the coffee times.

## From documentation, not measured
| Fact | Source |
|---|---|
| `SET` with `NX` and an end is a simple lock; delete it only with a compare of the value | [Redis, SET](https://redis.io/docs/latest/commands/set/) |
| `DELEX` since Redis 8.4.0 | [Redis, DELEX](https://redis.io/docs/latest/commands/delex/), and the server itself |
| Caffeine: the function runs at most one time for each key | [Caffeine, source of Cache.java](https://github.com/ben-manes/caffeine/blob/master/caffeine/src/main/java/com/github/benmanes/caffeine/cache/Cache.java) |
| Spring: `sync = true` | [Spring, cache annotations](https://docs.spring.io/spring-framework/reference/integration/cache/annotations.html) |
| nginx: `proxy_cache_lock`, normally off | [nginx, proxy module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) |
| Read-through, write-through, write-behind, refresh-ahead | [Coherence](https://docs.oracle.com/en/middleware/fusion-middleware/coherence/14.1.2/develop-applications/caching-data-sources.html) |
| The old page while one request loads | [RFC 5861](https://www.rfc-editor.org/rfc/rfc5861.html) |
| `HOTKEYS` since Redis 8.6.0 (also run here, `hot.log`) | [Redis, HOTKEYS](https://redis.io/docs/latest/commands/hotkeys/) |

## To run
- The voice of the film and of the diagram. The page has the sound of the older diagram with 5 steps, and the new one has 7.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| cache | known from found-01 | 1 | 1 |
| Redis, key | known from cache-02 | 2, 7 | 1, 2 |
| connection pool | known from net-07 | 6 | 1 |
| end of a key (TTL) | known from cache-05 | 9 | 1, 2 |
| hit ratio | known from store-03 | 8 | 2 |
| lock | known from os-05 | 14 | 5 |
| one command after the other | known from cache-02 | 14 | 5 |
| negative caching | known from net-09 | 20 | 6 |
| ask the cache first (cache-aside) | new | 7, 8 | 2 |
| stampede | new | 10, 11 | 3 |
| one loads, the others wait (single-flight) | new | 12, 13 | 4 |
| lock in Redis with an end and a name | new here, for saving work | 14, 15, 16, 17 | 5 |
| load again before the end | new | 18 | 6 |
| ends at different times (jitter for a TTL) | new | 19 | 6 |
| who loads and who writes (five patterns) | new | 21, 22 | 7 |
