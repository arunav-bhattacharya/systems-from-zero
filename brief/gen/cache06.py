"""Lesson cache-06, the page of the film "One copy ends, and 5,000 phones ask" (brief/FILM.md). Run: python3 brief/gen/cache06.py

The running example is the one of the film: the page of concert 7 in a shop for tickets. The lab uses the merchants of the course (labs/redis).
Each output is from a run with Redis 8.10.3 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/cache-06), or from arithmetic, or from a
source that the text names. EXPECT comes from the log of the boxes (brief/runs/cache-06/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import cache06_figs as F
from cache06_parts import ANALOGY, sections
from cache06_stage import STAGE

LAB = "labs/redis/src"
RD = "https://redis.io/docs/latest/commands/"
COHERENCE = "https://docs.oracle.com/en/middleware/fusion-middleware/coherence/14.1.2/develop-applications/caching-data-sources.html"
XFETCH = "https://cseweb.ucsd.edu/~avattani/papers/cache_stampede.pdf"
SPRING = "https://docs.spring.io/spring-framework/reference/integration/cache/annotations.html"
CAFFEINE = "https://github.com/ben-manes/caffeine/wiki/Population"
NGINX = "https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache_lock"
RUNS = ROOT / "brief/runs/cache-06"
HEAVY = round(float(re.search(r"100 at a time, no limit\n.*\nlatency average = ([\d.]+) ms", (RUNS / "heavy.log").read_text())[1]) / 1000)


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


COUNT = '''count="
local h, o = {}, {}
for i = 1, 10000 do
  local m = math.floor(redis.call('TTL', ARGV[1] .. i) / 60)
  h[m] = (h[m] or 0) + 1
end
for m = 0, 70 do
  if h[m] then o[#o + 1] = 'minute ' .. m .. ': ' .. h[m] end
end
return o"'''

TRIES = {
 "start": {"title": "Start Redis, and watch a value end", "minutes": 3,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on.", "Run the box. The first line starts Redis, and waits until it is ready.", "Guess the two answers of `GET`. Keep this terminal open for all boxes."],
  "code": sh("""
docker compose -f env/redis.yml up -d --wait
r() {
  docker compose -f env/redis.yml exec -T redis \\
    redis-cli --no-raw "$@" < /dev/null
}
r SET greeting hello EX 2
r GET greeting
sleep 3
r GET greeting
""")},
 "page": {"title": "Four reads of one page", "minutes": 4,
  "steps": ["`PageDemo` is the program of this part. The database is a stand-in that waits for 200 ms. Redis is real.", "Guess the four times, and the count of questions.", "Look at the page and its end in Redis. For Kotlin, write `PageDemoKt`."],
  "code": sh("""
./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.PageDemo
r GET concert:7
r TTL concert:7
""")},
 "plain": {"title": "Break it with a hundred phones", "minutes": 4,
  "steps": ["`SaleDemo` deletes the copy, and then all phones ask at the same moment. `plain` means: no protection. Then come the phones and the servers.", "Guess the questions for 100 phones and one server, and then for 5,000 phones and four servers.", "For Kotlin, write `SaleDemoKt`."],
  "code": sh("""
sale() {
  ./gradlew -q :redis:demo -Pargs="$1" \\
    -Pmain=sfz.cache.l06.demo.SaleDemo
}
sale "plain 100 1"
sale "plain 5000 4"
""")},
 "server": {"title": "One load in each server", "minutes": 3,
  "steps": ["`server` means: a list in each server. Guess the count for one server and for four.", "Look at the slowest answer: is it one load, or more?"],
  "code": sh("""
sale "server 100 1"
sale "server 5000 4"
""")},
 "lock": {"title": "Be two servers, and then four", "minutes": 5,
  "steps": ["Guess the answer of each line before you run the box.", "After `sleep 5`, server 3 is too late. What does `DELEX` say to it, and who has the lock?", "The last line runs the shop with the list and the lock."],
  "code": sh("""
r SET lock:concert:7 server-3 NX PX 5000
r SET lock:concert:7 server-1 NX PX 5000
r GET lock:concert:7
sleep 5
r SET lock:concert:7 server-1 NX PX 5000
r DELEX lock:concert:7 IFEQ server-3
r GET lock:concert:7
r DELEX lock:concert:7 IFEQ server-1
sale "lock 5000 4"
""")},
 "ends": {"title": "Load early, spread the ends, keep nothing", "minutes": 5,
  "steps": ["`early` puts a copy with 8 seconds left into Redis, and then the phones come. Who waits for the database?", "The first `EVAL` writes two kinds of entries, `same:` and `spread:`. The next two count the entries that end in each minute.", "The last lines are the three cases of concert 999. The last `EVAL` cleans up."],
  "code": sh("""
sale "early 5000 4"
r EVAL "
for i = 1, 10000 do
  local e = math.random(3240, 3959)
  redis.call('SET', 'same:' .. i, 'x', 'EX', 3600)
  redis.call('SET', 'spread:' .. i, 'x', 'EX', e)
end" 0
""" + COUNT + """
r EVAL "$count" 0 same:
r EVAL "$count" 0 spread:
r GET concert:999
r SET concert:999 "<no such concert>" EX 60
r GET concert:999
r EVAL "
for i = 1, 10000 do
  redis.call('DEL', 'same:' .. i, 'spread:' .. i)
end" 0
""")},
 "write": {"title": "Change the price", "minutes": 3,
  "steps": ["The first lines play two changes that arrive in the wrong order, with `SET`. Which price stays?", "Then the same with `DEL`. What does the next phone find?", "The last line stops Redis. Your data of other lessons stays."],
  "code": sh("""
r SET concert:7 "50 euros" EX 3600
r SET concert:7 "48 euros" EX 3600
r GET concert:7
r DEL concert:7
r DEL concert:7
r GET concert:7
docker compose -f env/redis.yml down
""")},
}
AFTER = {
 "start": "After two seconds, the value is gone. `(nil)` means: nothing.",
 "page": "The first read needs the database, and the others find the copy. Your times are different. The count is the same.",
 "plain": "Each phone is one question. With 25 connections, 100 questions are four rounds of 200 ms. Your second count can be a bit smaller than 5,000, when some phones ask Redis after the first copy is there.",
 "server": "One server makes one question, and four servers make four. All phones wait for about one load.",
 "lock": "`DELEX` answers 0 to server 3: this is not your lock. Then it answers 1 to server 1. The shop makes one question.",
 "ends": "With `early`, no phone waits for the database. Its time here is the line at Redis, because 5,000 phones ask at once. Then come the counts: one minute with 10,000 entries, or twelve minutes with about 830.",
 "write": "With `SET`, the old price 48 stays for an hour. With `DEL`, the place is empty, so the next phone loads the true price. The second `DEL` answers 0, because nothing was left.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip() + "\n```\n\n" + AFTER[k]
    n = [int(x) for x in re.findall(r"minute \d+: (\d+)", boxes[5])][1:]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]
    n = [878, 792]

D = lambda t, u: {"title": t, "url": u, "kind": "docs"}
REFS = {
 "ttl": [D("Redis: SET (EX, PX, NX)", RD + "set/"), D("Redis: TTL", RD + "ttl/")],
 "pool": [{"title": "Optimal probabilistic cache stampede prevention (VLDB 2015)", "url": XFETCH, "kind": "read"}],
 "single": [D("Caffeine: how the cache loads a value", CAFFEINE), D("Spring: @Cacheable with sync", SPRING), D("nginx: proxy_cache_lock", NGINX)],
 "lock": [D("Redis: SET, a simple lock", RD + "set/"), D("Redis: DELEX", RD + "delex/")],
 "early": [D("Redis: PTTL", RD + "pttl/"), D("Redis: EVAL", RD + "eval/")],
 "write": [D("Coherence: read-through, write-through, write-behind, refresh-ahead", COHERENCE)],
}
FIGS = {"way": F.WAY, "aside": F.ASIDE, "late": F.LATE, "wait": F.WAIT, "lock": F.LOCK, "spread": F.spread(max(n), min(n))}

DRILL_J = """V load(String key, Supplier<V> loader) {
    CompletableFuture<V> mine = new CompletableFuture<>();
    CompletableFuture<V> running = flights.putIfAbsent(key, mine);
    if (running != null) {             // not the first: wait
        try { return running.join(); }
        catch (CompletionException e) {
            throw e.getCause() instanceof RuntimeException r ? r : e;
        }
    }
    try {
        V value = loader.get();
        mine.complete(value);
        return value;
    } catch (RuntimeException | Error e) {
        mine.completeExceptionally(e);
        throw e;
    } finally {
        flights.remove(key, mine);     // the next miss loads again
    }
}
"""
DRILL_K = """fun load(key: String, loader: () -> V): V {
    val mine = CompletableFuture<V>()
    val running = flights.putIfAbsent(key, mine)
    if (running != null) {             // not the first: wait
        try { return running.join() }
        catch (e: CompletionException) { throw e.cause ?: e }
    }
    try {
        return loader().also { mine.complete(it) }
    } catch (e: Throwable) {
        mine.completeExceptionally(e)
        throw e
    } finally {
        flights.remove(key, mine)      // the next miss loads again
    }
}
"""

L = {
 "id": "cache-06",
 "format": 2,
 "title": "Caching patterns and stampedes",
 "film": "cache-06",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "A copy in the cache ends at eight o'clock, and 5,000 phones ask the database for the same page. One request can load it for all.",
 "goal": "By the end, you can put a cache in front of a slow database, with an end for each copy. You can let one request load for all, in one server and in many. You can also tell five ways to use a cache apart.",
 "before": [
  {"id": "cache-05", "idea": "A value in Redis can have an end (TTL). After this time, Redis answers as if it was never there."},
  {"id": "cache-01", "idea": "A cache keeps copies in a quick place, and the share of hits decides the average time of a read."},
  {"id": "net-07", "idea": "A pool keeps open connections, and the requests borrow them in turn."}
 ],
 "warmup": {
  "q": "The copy of a page in Redis has just ended. To load the page from the database takes 200 ms. In the same moment, 100 requests ask for it. Each one does this: ask Redis, and if nothing is there, ask the database. How many questions does the database get?",
  "options": ["1: the first request loads the page, and the others find it in Redis", "4: one for each server",
              "100: each request that finds nothing asks the database", "0: Redis loads a page again when it ends"],
  "answer": 2,
  "why": "All 100 ask Redis before the first page is loaded, so all find nothing. Nobody tells them that the first one loads already. In the test, the database got 100 questions. Redis never loads anything: your program does."
 },
 "sections": sections(FIGS, TRIES, REFS, str(HEAVY)),
 "analogy": ANALOGY,
 "in_your_world": "Look for the busiest keys of your app, and for their ends. Since version 8.6, Redis can count them: `HOTKEYS START METRICS 1 CPU COUNT 10` begins, `HOTKEYS GET` shows the ten keys with the most work, and `HOTKEYS STOP` ends it. With an older version, count the keys in the log of your app. In a Spring service, search for `@Cacheable` without `sync = true`. Then look at the graph of the database: a high, thin peak at each full hour often is a group of copies that end together.",
 "mistake": "The usual mistake is a test with one user. One phone misses, loads the page, and all is right. The fault needs many requests in the time of one load. So test the moment after the end, with at least a hundred equal requests at once, and count the questions to the database. The time alone does not show it, because a small test is quick in any case.",
 "compare": {
  "title": "The read of the lab, with a random end and a sign for nothing",
  "java": {"title": "MerchantCache.java", "src": """public Merchant get(String id) {
    String key = "merchant:" + id;
    String copy = redis.get(key);
    // a row, or the sign
    if (copy != null) {
        return MISSING.equals(copy)
            ? null : Merchant.decode(copy);
    }
    // the slow part
    Merchant m = repository.find(id);
    if (m == null) {
        redis.set(key, MISSING,
            SetParams.setParams().ex(60));
    } else {
        long end = jitteredTtl(3_600, 0.1, random);
        redis.set(key, m.encode(),
            SetParams.setParams().ex(end));
    }
    return m;
}"""},
  "kotlin": {"title": "MerchantCache.kt", "src": """fun get(id: String): Merchant? {
    val key = "merchant:$id"
    // a row, or the sign
    redis.get(key)?.let { copy ->
        return if (copy == MISSING) null
               else Merchant.decode(copy)
    }
    // the slow part
    val m = repository.find(id)
    if (m == null) {
        redis.set(key, MISSING,
            SetParams.setParams().ex(60))
    } else {
        val end = jitteredTtl(3_600, 0.1, random)
        redis.set(key, m.encode(),
            SetParams.setParams().ex(end))
    }
    return m
}"""},
  "note": "Both do the same: one `GET`, and after a miss one `SET` with an end. In Kotlin, the type `Merchant?` says that the answer can be nothing. Neither of them stops a stampede. In the lab, you put the list of part 4 in front of the slow part."
 },
 "worked": {
  "title": "A lock in Redis, line by line",
  "steps": [
   {"say": "Only a miss needs the lock. Each try gets a name of its own, with a random part. `set` gives back `null` when another server has the lock.", "lang": "java",
    "code": "String page = redis.get(\"concert:7\");\nif (page != null) return page;\nString me = \"server-3-\" + UUID.randomUUID();\nboolean mine = redis.set(\"lock:concert:7\", me,\n    SetParams.setParams().nx().px(5_000)) != null;",
    "alt_lang": "kotlin", "alt_code": "redis.get(\"concert:7\")?.let { return it }\nval me = \"server-3-${UUID.randomUUID()}\"\nval mine = redis.set(\"lock:concert:7\", me,\n    SetParams.setParams().nx().px(5_000)) != null"},
   {"say": "With the lock, look again. Then load, put, and delete the lock in `finally`, so also after an error. `valueEq(me)` is the `IFEQ` of the console.", "lang": "java",
    "code": "if (mine) {\n    try {\n        String again = redis.get(\"concert:7\");\n        return again != null ? again : loadAndPut();\n    } finally {\n        redis.delex(\"lock:concert:7\",\n            CompareCondition.valueEq(me));\n    }\n}",
    "alt_lang": "kotlin", "alt_code": "if (mine) {\n    try {\n        return redis.get(\"concert:7\") ?: loadAndPut()\n    } finally {\n        redis.delex(\"lock:concert:7\",\n            CompareCondition.valueEq(me))\n    }\n}"},
   {"say": "Without the lock, wait for 50 ms and look for the page. If it is not there, begin again with the lock. So a crashed server stops the others for 5 seconds at most.", "lang": "java",
    "code": "Thread.sleep(50);\npage = redis.get(\"concert:7\");\nif (page != null) return page;\n// not there: try to get the lock again",
    "alt_lang": "kotlin", "alt_code": "Thread.sleep(50)\nredis.get(\"concert:7\")?.let { return it }\n// not there: try to get the lock again"},
   {"say": "Put the list of each server in front of this. Then only one request of each server asks for the lock, and not all 5,000. A limit for the full wait is also needed in a real service, for the case that the database gives no answer. The complete program is `SaleDemo`.", "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "One load for all, then a cache with a random end",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/kotlin/sfz/cache/l06/SingleFlight.kt", f"{LAB}/main/java/sfz/cache/l06/MerchantCache.java"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, all 15 fail. The lab reads the details of shops, which it calls merchants.",
   "In `SingleFlight.kt`, write `load`: try `putIfAbsent`, then load or wait. Run `SingleFlightTest`.",
   "In `MerchantCache.java`, write `jitteredTtl` and `invalidate`. Run `JitteredTtlTest`.",
   "Write `get`: ask Redis, and after a miss go through `flights.load`. Inside, ask Redis again first.",
   "Run all 15 tests. The database of the tests is a stand-in that sleeps and counts its calls."
  ],
  "hints": [
   "`flights.putIfAbsent(key, mine)` gives back null if you are the first. In Kotlin: `val running = flights.putIfAbsent(key, mine) ?: return lead(...)`.",
   "`join()` packs the error of the first request into a `CompletionException`. Catch it and `throw e.cause ?: e`.",
   "Take the entry out in `finally` with `flights.remove(key, mine)`. With two values, it removes only your own entry.",
   "In Java, `flights.load(id, () -> { ... return m; })` works, because a Kotlin `() -> V` is a `Function0<V>`."
  ],
  "done_when": "All 15 tests in `sfz.cache.l06` pass."
 },
 "drill": {
  "title": "One loads, the others wait, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `load(key, loader)` with a `ConcurrentHashMap<String, CompletableFuture<V>>`. At one time, only one request loads a key. The others get its value or its error. Then compare. Which line makes sure that only one request is the first?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Cache-aside: ask the cache, load from the database after a miss, and put a copy with an end into the cache.",
  "A stampede: all requests that come in the time of one load ask the database. 5,000 phones made 5,000 questions.",
  "A list in each server makes one question for each server. With a lock in Redis (`SET ... NX PX`), the whole shop makes one.",
  "A lock needs an end, and each server deletes only its own. It saves work, and it does not guard money.",
  "Load before the end, give each copy a random end, and keep \"nothing\" for about a minute.",
  "After a change, write the database, and then delete the copy."
 ],
 "quiz": [
  {"q": "A cache uses write-behind with a delay of 5 seconds. Its computer crashes 3 seconds after 40 changes. What does the database have?",
   "options": ["All 40: a cache writes its changes before it stops", "None of the 40: only the cache had them", "Only the last one of the 40", "All 40, because write-behind writes both at once"],
   "answer": 1,
   "why": "With write-behind, the cache says OK at once and writes later. A crash stops the program in the middle, so nothing writes the 40 changes. To write both before the OK is write-through."},
  {"q": "An app has 20 servers, and each one lets one request load for all others in this server. A busy copy ends, and each server gets 100 requests at once. How many questions does the database get?",
   "options": ["2,000", "100", "1", "20"],
   "answer": 3,
   "why": "The list lives in the memory of one server. So each of the 20 servers loads one time. To get 1, the servers need something that all can see, such as a lock in Redis."},
  {"q": "Server 3 has the lock for 5 seconds, and its load takes 6. Then it sends `DELEX lock:concert:7 IFEQ` with its own name. Server 1 got the lock one second before. What happens?",
   "options": ["The answer is 0, and server 1 keeps the lock", "The lock of server 1 is deleted", "Redis waits until server 1 is ready", "Server 3 gets the lock back"],
   "answer": 0,
   "why": "`IFEQ` compares the value first. It is now the name of server 1, so nothing is deleted. A plain `DEL` deletes the lock of server 1, and then a third server begins to load."},
  {"q": "People ask for 50 concerts that do not exist, each 100 times in a second. The shop lets one request load for all, and it stores a sign for \"nothing\" with an end of 60 seconds. About how many questions does the database get in one minute?",
   "options": ["About 50", "About 300,000", "About 5,000", "0"],
   "answer": 0,
   "why": "For each of the 50, one request asks the database, and then the sign answers for 60 seconds. Without the sign, it is 50 x 100 x 60 = 300,000. It is not 0, because the sign ends, and a new concert must be seen."},
  {"q": "A restart loaded 50,000 copies in one minute, all with `EX 3600`. What extra work does Redis itself have one hour later?",
   "options": ["None: another thread deletes the ended keys", "It deletes 50,000 keys on the thread that also runs the commands, in many short rounds",
               "It throws 50,000 other keys out", "It stops all clients until the keys are gone"],
   "answer": 1,
   "why": "Keys that end together must also be deleted at about the same time, by the thread that answers the commands. Between the rounds, clients get their turn. A random end spreads the questions to the database, and also this work.",
   "from": "cache-05"}
 ],
 "terms": [
  {"term": "Cache-aside", "plain": "Your program asks the cache, loads from the database after a miss, and puts the copy into the cache."},
  {"term": "Hit and miss", "plain": "A read that finds its copy in the cache, and a read that does not."},
  {"term": "Cache stampede", "plain": "Many requests miss the same key at once, and each one loads it from the database."},
  {"term": "Single-flight", "plain": "In one program, only one request loads a key at one time. The others wait for its result."},
  {"term": "Lock in Redis", "plain": "A key with the name of its owner and an end. `SET ... NX` gives it to one server only."},
  {"term": "Jitter", "plain": "A random part of a time, so that many things do not happen together."},
  {"term": "Negative caching", "plain": "To store \"this does not exist\", for example for 60 seconds."},
  {"term": "Write-behind", "plain": "The cache says OK at once, and writes the database later."}
 ],
 "explain_back": {
  "prompt": "The database of a shop has a high peak at each full hour, one hour after each start of the servers. Explain the cause to a colleague, and two cures.",
  "answer": "At the start, the servers load all copies in about one minute, each with an end after 3,600 seconds. So all of them end together one hour later, and each reader in this minute goes to the database. For a busy page, it is worse: all requests that come in the time of one load ask the same question. First cure: a random end, for example between 54 and 66 minutes, so that the loads spread. Second cure: one request loads for all, with a list in each server, and with a lock in Redis if one load is very expensive."
 },
 "deeper": {
  "minutes": 6,
  "body": "You can also load before the end with no lock. Each reader throws dice. Far from the end, nearly nobody loads, and close to the end, the chance grows fast. This rule is called XFetch, from a paper of the year 2015.\n\nNext to the page, store how long the last load took (`delta`). Then each reader calculates:\n\n```text\nload now, if   now - delta * beta * ln(rand()) >= end\n```\n\n`rand()` is a random number from 0 to 1. So `-ln(rand())` is a positive number, often near 1 and seldom over 4. `beta` is normally 1, and a larger one loads earlier.\n\nThe program `XFetchDemo` plays ten hours with one busy key, on a clock that is not real. The key gets 10 reads in a second, and one load takes 3 seconds:\n\n| Rule | Loads at each end | Reads that found nothing |\n|---|---|---|\n| a plain end | 30.8 | 16,790 |\n| XFetch, beta 1 | 2.7 | 0 |\n| XFetch, beta 2 | 1.6 | 0 |\n\nSo XFetch does not give exactly one load, but it needs no lock. The plain number has a simple reason: 10 reads in a second x 3 seconds = 30 reads come in the time of one load.\n\nSome caches have the early load as a setting. In Coherence, it is called refresh-ahead: a read in the last part of the life of a copy starts a load in the background.\n\nA web cache can also give the old page for some seconds after its end, while one request loads the new one. In HTTP, the word for this is `stale-while-revalidate`."
 },
 "sources": [
  {"title": "Redis: SET", "url": RD + "set/"},
  {"title": "Spring: @Cacheable with sync", "url": SPRING},
  {"title": "Coherence: caching data sources", "url": COHERENCE},
  {"title": "RFC 5861: stale-while-revalidate", "url": "https://www.rfc-editor.org/rfc/rfc5861.html"},
  {"title": "Optimal probabilistic cache stampede prevention (VLDB 2015)", "url": XFETCH}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/cache-06.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
