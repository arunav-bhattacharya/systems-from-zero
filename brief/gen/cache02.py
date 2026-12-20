"""Lesson cache-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache02.py

The running example: the payments service and its shared Redis, with the keys `payment:42`, `payment:43` and the counter
`auths:today`. Each number and each output comes from a run on the test Mac (Apple M2 Max, Docker engine 29.5.3,
Redis 8.10.3, Jedis 8.0.2, Lettuce 7.9.0) or from a source that the text names. The runs are listed in
brief/retrofit/cache-02.md. The cache track is a pairs track: each Java sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/redis.yml"
DOCS = "https://redis.io/docs/latest/"
PAPER = "https://faculty.cc.gatech.edu/~jarulraj/courses/4420-s19/papers/02-inmemory/hstore-lookingglass.pdf"
CONF = "https://raw.githubusercontent.com/redis/redis/8.10/redis.conf"
RESP = DOCS + "develop/reference/protocol-spec/"


def demo(name):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"labs/redis/src/demo/java/sfz/cache/l02/demo/{name}.java"
    k = f"labs/redis/src/demo/kotlin/sfz/cache/l02/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l02.demo.{name}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l02.demo.{name}Kt"}}


def text(title, src):
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """A store in memory is fast because it keeps data in plain structures and skips the machinery that disk databases run. RAM alone is not the reason.

The payments service of the lesson "Why caches work" runs as several copies. A card reader that gets no answer sends the payment again, and the retry can reach another copy. That copy must know fast if the payment was already charged. A `HashMap` in one copy cannot see the memory of another. So the copies need one shared map in memory, on the network.

Is such a store faster than a database that already has each page in memory? In 2008, Harizopoulos, Abadi, Madden and Stonebraker measured Shore, a database built for disks, with all its data in RAM. For one TPC-C order, they counted the CPU instructions of each part:

- The buffer manager, which finds pages in memory and holds them in place: 34.6%.
- Locks on records: 16.3%. Latches, short locks on one page: 14.2%. The log: 11.9%.
- The useful work of the order: about 1/60 of the total.

Shore did about 640 transactions a second. With those parts taken out, one thread did about 12,700, about 20 times faster. The lesson "The buffer pool" built the first of those parts.

An in-memory store keeps its data as plain structures, such as a hash table whose entries point straight at their values. If it uses the disk at all, it writes a log or a snapshot on the side, and reads never come from there. Redis is the best-known store built this way.

A key such as `payment:42` names a value, and the value has a type: string, hash, list, set, sorted set. `INCR auths:today` adds one on the server. `HINCRBY payment:43 amount 50` changes one field of a hash. A command that does not fit the type fails with `WRONGTYPE`.

The network decides the rest. On the test Mac, a `GET` from Java to Redis in Docker took 229 to 250 µs. Redis spent 0.26 to 0.29 µs of its thread on it. That is the ladder of "Why caches work": the round trip is the expensive rung.

Redis up to 7.2 used the BSD license. Redis 8 and later come under RSALv2, SSPLv1 or AGPLv3, and the labs pin `redis:8.10.3`.

Next action: start Redis, and predict what `TYPE payment:43` prints."""

SHORE = [("Buffer manager", 34.6, "34.6%", "sky"), ("Locking", 16.3, "16.3%", "sky"), ("Latching", 14.2, "14.2%", "sky"),
         ("Logging", 11.9, "11.9%", "sky"), ("Useful work", 1.7, "about 1/60", "mint")]
FIG0 = figure(
    "A disk database in RAM spent 77% on bookkeeping",
    "The share of CPU instructions for one TPC-C New Order in Shore, with all data in memory.",
    bars(SHORE, 40, "Bars: buffer manager 34.6% of instructions, locking 16.3%, latching 14.2%, logging 11.9%, useful work about one sixtieth.", 0),
    bars(SHORE, 40, "Bars: buffer manager 34.6%, locking 16.3%, latching 14.2%, logging 11.9%, useful work about 1/60.", 0, wide=False),
    "From Figure 1 of Harizopoulos et al., SIGMOD 2008, not a run of this course. The rest of the 1.73 million instructions went to other code.")

TRY0 = text("at the redis-cli prompt", """
PING
SET payment:42 approved
GET payment:42
INCR auths:today
INCR auths:today
HSET payment:43 status approved amount 1250 currency EUR
HINCRBY payment:43 amount 50
TYPE payment:43
GET payment:43
INFO server
""")

EXPECT0 = """On the test Mac, with a new server:

```text
PONG
OK
"approved"
(integer) 1
(integer) 2
(integer) 3
(integer) 1300
hash
(error) WRONGTYPE Operation against a key holding the wrong kind of value
```

The key `auths:today` did not exist, so Redis started from 0. `HINCRBY` worked out 1300 on the server. In the `INFO server` output, find `redis_version:8.10.3` and `multiplexing_api:epoll`: Redis watches its connections with epoll, a feature of Linux."""

# ------------------------------------------------------------------ part 2 (the video "redis-event-loop" sits here)
S1 = """One thread runs each command of each client, one after another, to its end. So each single command is atomic, and one slow command makes each client wait.

The obvious design gives each connection its own thread. It breaks in two places. Ten thousand connections need ten thousand threads, each with its own memory. Worse, two threads can touch the same key at once. Two `INCR auths:today` both read 41, both write 42, and one count is lost. To stop that, each key needs a lock, and each command pays for it.

Picture the post office of the lesson on JDBC, with one clerk for all windows. The clerk serves the first window, then the second, round the room, and ends each job before the next. With one pair of hands, two customers never take the same parcel, so the clerk locks nothing.

Redis works like that clerk. Its main thread never waits at one quiet connection. It asks the kernel, with the system call `epoll_wait`, which connections have bytes waiting, and sleeps until one does. This loop is the **event loop**:

1. Ask the kernel which connections have bytes waiting; sleep if none do.
2. For each ready client, read the bytes and cut them into complete commands.
3. Run each command against memory, to its end, and put the reply in the output buffer of that client.
4. Before the next sleep, send the waiting replies.

Commands from different clients never overlap. While `INCR auths:today` runs, nothing else reads or writes. So each command is **atomic**: no client ever sees it half done, and Redis needs no lock for that.

The price is the same fact. A command that takes 3 seconds holds the only thread for 3 seconds, and each other client waits, whatever key it wants. On the test Mac, a `GET` used about 0.3 µs of the thread. One second of a slow command costs as much as about three million `GET`s. The usual causes are commands whose cost grows with a key. Examples are `KEYS *`, `HGETALL` on a huge hash, `DEL` of a huge key and a long Lua script.

The picture breaks on speed. A clerk needs a minute for each customer, and Redis less than a microsecond. So the queues stay invisible until one slow request arrives.

Next action: run the box, and predict when `"approved"` appears."""


def loop_seq(wide):
    return sequence(
        "Sequence: client A sends INCR and client B sends GET. The kernel wakes the event loop with two ready connections. "
        "The loop runs INCR to its end, then GET, and sends both replies before it sleeps again.",
        [(("Client A", "A"), "sky"), (("Client B", "B"), "sky"), (("Kernel (epoll)", "Kernel"), "stone"), (("Event loop", "Loop"), "butter")],
        [("call", 0, 2, ("INCR auths:today", "INCR")), ("call", 1, 2, ("GET payment:42", "GET")),
         ("call*", 2, 3, ("2 connections ready", "2 ready")),
         ("note", 3, ("run INCR: 41 to 42", "INCR to 42"), "butter"),
         ("note", 3, ("run GET to its end", "run GET"), "butter"),
         ("reply", 3, 0, ":42"), ("reply", 3, 1, ("$8 approved", "approved"))], wide=wide)


FIG1 = figure(
    "The loop runs each command to its end, in turn",
    "One pass of the Redis event loop with two clients, from the top to the bottom.",
    loop_seq(True), loop_seq(False),
    "The four steps of the loop as the text names them. The replies wait in the output buffers until the end of the pass.")

TRY1 = sh("terminal 1", f"""
{DC} exec redis redis-cli EVAL "local stop = os.clock() + ARGV[1] / 1000 while os.clock() < stop do end return 1" 0 3000
""")

EXPECT1 = """The GET hangs, and prints `"approved"` just after terminal 1 prints `(integer) 1`. On the test Mac, with the GET sent 0.3 seconds after the script, three runs took 2.78 and 2.79 seconds. Another connection and another key made no difference.

With 7000, the GET does not wait to the end. At 5 seconds of script time, it fails:

```text
BUSY Redis is busy running a script. You can only call SCRIPT KILL or SHUTDOWN NOSAVE.
```

Five seconds is the default `busy-reply-threshold`. `SCRIPT KILL` prints `OK`, and terminal 1 gets `ERR Script killed by user with SCRIPT KILL...`. The kill works because the script wrote nothing."""

# ------------------------------------------------------------------ part 3
S2 = """Redis has several threads, and only the main thread runs commands. The other threads do slow chores and move bytes.

The `redis.conf` of Redis 8.10 says that Redis is "mostly single threaded". The box lists the threads of the lab server. On the test Mac it had six:

- `redis-server`, the main thread, the only one that runs commands.
- `bio_close_file`, `bio_aof` and `bio_lazy_free`: background threads that close files, write the append-only file to disk and free memory.
- Two `jemalloc_bg_thd`, which belong to jemalloc, the memory allocator inside Redis.

`UNLINK` of a huge key returns at once, and `bio_lazy_free` frees the memory. Plain `DEL` frees it on the main thread, while each client waits. On the lab server, `lazyfree-lazy-user-del` is `no`, so `DEL` keeps that behaviour. To save a snapshot, Redis forks a child process that writes the file, and the parent keeps serving clients.

For a small command, steps 2 and 4 of the loop often cost more than step 3. Reading, cutting and writing are system calls and copies. I/O threads do those steps for many connections in parallel, and the main thread still runs each command.

I/O threads are off by default: `io-threads` is 1, and the main thread does all the reading and writing. `redis.conf` says to use 3 I/O threads on 4 cores, and 7 on 8. A server started with `--io-threads 4` showed `io_thd_1`, `io_thd_2` and `io_thd_3` on the test Mac; the main thread counts as the first. You choose the number at the start: `CONFIG SET io-threads 2` failed with `can't set immutable config`.

I/O threads cannot run two commands at once, and they cannot make one command faster. They help a server that moves bytes for many small commands. They do nothing for one slow `HGETALL`. So when somebody says "add threads", first ask which step of the loop is busy.

Next action: run the box, and predict how many threads the default server has."""

FIG2 = figure(
    "I/O threads move bytes; the main thread runs",
    "The four steps of the event loop, and which threads can do each step.",
    flow("Flow in four steps: wait with epoll on the main thread, read and parse on the main or I/O threads, "
         "run on the main thread only, write on the main or I/O threads.",
         [("wait", "main thread", "stone"), ("read, parse", "I/O threads too", "sky"),
          ("run", "main thread only", "acc"), ("write", "I/O threads too", "sky")]),
    flow("Flow: wait with epoll on the main thread, read and parse on the main or I/O threads, run on the main thread only, "
         "write on the main or I/O threads.",
         [("wait", "epoll_wait on the main thread", "stone"), ("read and parse", "main thread or I/O threads", "sky"),
          ("run the command", "main thread only", "acc"), ("write the reply", "main thread or I/O threads", "sky")], wide=False),
    "From the THREADED I/O part of `redis.conf` for Redis 8.10. The thread names come from the box on the test Mac.")

TRY2 = sh("in the labs folder", f"""
{DC} exec redis sh -c 'for t in /proc/1/task/*; do cat $t/comm; done'

docker run --rm -d --name sfz-io4 -m 128m redis:8.10.3 redis-server --io-threads 4
docker exec sfz-io4 sh -c 'for t in /proc/1/task/*; do cat $t/comm; done'
docker exec sfz-io4 redis-cli CONFIG SET io-threads 2
docker rm -f sfz-io4
""")

EXPECT2 = """On the test Mac, the lab server listed six threads:

```text
redis-server
bio_close_file
bio_aof
bio_lazy_free
jemalloc_bg_thd
jemalloc_bg_thd
```

The server with `--io-threads 4` added `io_thd_1`, `io_thd_2` and `io_thd_3`. `CONFIG SET io-threads 2` printed `ERR CONFIG SET failed (possibly related to argument 'io-threads') - can't set immutable config`."""

# ------------------------------------------------------------------ part 4
S3 = """Each command travels as RESP, the Redis serialization protocol: an array of strings, each with its length in bytes first. So the server reads each piece without looking inside it.

A connection carries a stream of bytes with no markers. Two quick commands can arrive in one read, or half of one in a read. Lines of text break as soon as a value holds a space or a newline, and values hold JSON or any bytes. So RESP sends each length first:

```text
*2\\r\\n$3\\r\\nGET\\r\\n$10\\r\\npayment:42\\r\\n
```

Read it as an array (`*`) of 2 elements: a string of 3 bytes (`$3`), `GET`, and a string of 10 bytes, `payment:42`. `\\r\\n` ends each part. The first byte of a reply gives its type:

| First byte | Type | Example on the test Mac |
|---|---|---|
| `+` | short status | `+OK` |
| `-` | error | `-ERR value is not an integer or out of range` |
| `:` | integer | `:1` |
| `$` | string with its length | `$8`, then `approved`; `$-1` is no value |
| `*` | array | `*4` for the 4 items of a hash |

That is RESP2, the standard since Redis 2.0. Its gap: a hash comes back as a flat list, and the client must pair the items. RESP3, which Redis 6.0 added, has maps (`%`), sets (`~`), a null (`_`) and push messages. Each connection starts in RESP2 and changes when the client sends `HELLO 3`.

On the test Mac, `RespDemo` sent `HGETALL payment:45` before and after `HELLO 3`. Before, the reply started with `*4`, a flat array. After, it started with `%2`, a map of two pairs. A missing key was `$-1` before and `_` after. The reply to `HELLO 3` was a map of 688 or 689 bytes, by the id of the connection, with `version 8.10.3` and `proto 3`.

You rarely read RESP yourself. You need it when a proxy breaks the traffic, when a reply type surprises your code, or when you read a capture of network traffic.

Next action: run `RespDemo`, and predict the reply to `INCR payment:42`."""

EXPECT3 = """The lines of one run on the test Mac (`>` is sent, `<` is received):

```text
> *2\\r\\n$3\\r\\nGET\\r\\n$10\\r\\npayment:42\\r\\n
< $8\\r\\napproved\\r\\n
> *2\\r\\n$4\\r\\nINCR\\r\\n$10\\r\\npayment:42\\r\\n
< -ERR value is not an integer or out of range\\r\\n
> *2\\r\\n$7\\r\\nHGETALL\\r\\n$10\\r\\npayment:45\\r\\n
< *4\\r\\n$6\\r\\nstatus\\r\\n$8\\r\\napproved\\r\\n$6\\r\\namount\\r\\n$4\\r\\n1250\\r\\n
```

After `HELLO 3`, the same `HGETALL` came back as `%2\\r\\n...`, and `GET payment:404` as `_\\r\\n`. The first `INCR auths:today` printed `:1`, or more if you ran the first box."""

# ------------------------------------------------------------------ part 5
S4 = """A client library writes RESP for you. Jedis lends each call a connection from a pool and blocks; Lettuce lets many calls share one connection.

The first design is a pool. The library keeps a few connections open, and a call borrows one, sends one command, waits for the reply and gives it back. Each call blocks its thread for one round trip. On the test Mac, the pool of Jedis 8.0.2 held at most 8 connections by default (`ConnectionPoolConfig().getMaxTotal()`). So 200 threads share 8 connections in turns.

The second design multiplexes: all callers share one connection. Calls write their commands onto the same connection back to back. Redis answers the commands of one connection in order, so the library hands each reply to the next caller in its queue. Your code gets a future or a paused coroutine to wait on. That is Lettuce 7.9.0.

This track teaches with Jedis. One call is one command and one reply, so the code matches what you type at the `redis-cli` prompt. Lettuce comes in where it changes the picture: Kotlin coroutines, and many calls on one connection. Both libraries name their main class `RedisClient`, so in a file that uses both, write one with its package name.

`ClientsDemo` does the same `GET` through both libraries and reads `CLIENT LIST`. On the test Mac, both connections showed `resp=3`: both libraries sent `HELLO 3`. Both also sent their name and version.

Atomic means one command, not three. Eight threads that share one Jedis client and do `GET`, add one, `SET` lose counts. On the test Mac, 8,000 calls left 1,644, 1,639 and 1,612 in three runs. Between a `GET` and its `SET`, the loop ran the commands of other threads. With `INCR`, the read, the add and the write are one command, and each run printed 8000.

Next action: run `ClientsDemo`, and read the two lines of `CLIENT LIST`."""

RACE = [("GET, add, SET", 1632, "1,632", "peach"), ("INCR", 8000, "8,000", "mint")]
FIG4 = figure(
    "GET then SET from 8 threads kept 1 count in 5",
    "The counter after 8,000 calls from 8 threads that share one Jedis client: mean of three runs.",
    bars(RACE, 8000, "Bars: with GET, add one and SET, the counter ended at 1,632 of 8,000; with INCR at 8,000.", 0),
    bars(RACE, 8000, "Bars: GET, add, SET left 1,632 of 8,000; INCR left 8,000.", 0, wide=False),
    "Redis 8.10.3 in Docker on the test Mac, Jedis 8.0.2. Runs: 1,644, 1,639 and 1,612; INCR 8,000 each time.")

EXPECT4 = """On the test Mac both versions printed:

```text
Jedis   GET payment:42 -> approved
Lettuce GET payment:42 -> approved
resp=3 lib-name=jedis lib-ver=8.0.2
resp=3 lib-name=Lettuce lib-ver=7.9.0.RELEASE/1d7b2b2
```

On a Redis that many services share, `CLIENT LIST` shows which library and version each connection uses."""

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-02",
 "format": 2,
 "title": "Inside an in-memory store: how Redis executes commands",
 "minutes": 65,
 "goal": "By the end, you can say why a store in memory is fast, and follow how Redis runs each command on one thread. You can also predict when one slow command makes each client wait, and talk to Redis from Java and Kotlin.",
 "before": [
  {"id": "cache-01", "idea": "A cache keeps copies close by; the round trip to the store costs far more than the work inside it."},
  {"id": "store-03", "idea": "A buffer pool keeps pages in memory and pins them while a thread reads them."},
  {"id": "os-11", "idea": "With epoll, one thread asks the kernel which of many connections have bytes waiting."}
 ],
 "warmup": {
  "q": "A database built for disks gets all its data in RAM, so it never waits for the disk. Where do most of its CPU instructions go for one order?",
  "options": ["Waiting for the disk anyway", "The useful work of the order",
              "Bookkeeping built for disks: the buffer manager, locks, latches and the log", "Copies between the kernel and the program"],
  "answer": 2,
  "why": "Harizopoulos and colleagues measured Shore with all data in RAM: 34.6% buffer manager, 16.3% locking, 14.2% latching, 11.9% logging, and about 1/60 useful work. The first part starts there."
 },
 "sections": [
  {"h": "Memory skips the machinery of disks", "body": S0, "figure": FIG0,
   "refs": [{"title": "Harizopoulos et al., OLTP Through the Looking Glass, and What We Found There (SIGMOD 2008)", "url": PAPER, "kind": "read"},
            {"title": "Redis licenses", "url": "https://redis.io/legal/licenses/", "kind": "read"}],
   "try": {"title": "Start Redis and try five types", "minutes": 4,
    "steps": ["From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Open a prompt: `docker compose -f env/redis.yml exec redis redis-cli`.",
              "Type the commands one at a time. Before the last three, predict what `TYPE` says.",
              "Keep the server on for the rest of the lesson."],
    "code": TRY0, "expect": EXPECT0}},
  {"h": "One thread runs each command to its end", "body": S1, "figure": FIG1,
   "refs": [{"title": "Redis: Scripting with Lua", "url": DOCS + "develop/programmability/eval-intro/", "kind": "docs"},
            {"title": "Redis: Diagnosing latency issues", "url": DOCS + "operate/oss_and_stack/management/optimization/latency/", "kind": "docs"}],
   "try": {"title": "Freeze the server with one script", "minutes": 5,
    "steps": ["In terminal 2, type `docker compose -f env/redis.yml exec redis redis-cli GET payment:42`, and do not press Enter yet.",
              "In terminal 1, run the box. Switch to terminal 2 at once and press Enter.",
              "Run the box again with `7000` in place of `3000`, then the GET.",
              "When the GET fails, run `docker compose -f env/redis.yml exec redis redis-cli SCRIPT KILL`."],
    "code": TRY1, "expect": EXPECT1}},
  {"h": "More threads, and one runs commands", "body": S2, "figure": FIG2,
   "refs": [{"title": "redis.conf for Redis 8.10 (THREADED I/O)", "url": CONF, "kind": "docs"}],
   "try": {"title": "Count the threads of the server", "minutes": 4,
    "steps": ["List the threads of the lab server with the first command.",
              "Start a second server with four I/O threads, and list its threads.",
              "Try to change `io-threads` while it runs, then remove the server."],
    "code": TRY2, "expect": EXPECT2}},
  {"h": "Commands travel as RESP", "body": S3,
   "no_figure": "The bytes of one command and the reply types are code and a table in the text. A drawing of the same bytes adds nothing that the code block does not show.",
   "refs": [{"title": "Redis serialization protocol specification", "url": RESP, "kind": "docs"}],
   "try": {"title": "Talk RESP over a plain socket", "minutes": 4,
    "steps": ["Run `RespDemo` from the `labs` folder. It sends raw RESP to port 6379 and prints each byte.",
              "Before you look, predict the reply to `INCR payment:42`.",
              "Compare `HGETALL payment:45` before and after `HELLO 3`."],
    "code": demo("RespDemo"), "expect": EXPECT3}},
  {"h": "Jedis blocks, Lettuce shares one line", "body": S4, "figure": FIG4,
   "refs": [{"title": "Jedis v7 to v8 migration guide", "url": "https://redis.github.io/jedis/migration-guides/v7-to-v8/", "kind": "docs"},
            {"title": "Lettuce Kotlin API", "url": "https://redis.github.io/lettuce/user-guide/kotlin-api/", "kind": "docs"}],
   "try": {"title": "Ask the server who connected", "minutes": 3,
    "steps": ["Run `ClientsDemo` from the `labs` folder. The Java version uses Lettuce futures, the Kotlin version coroutines.",
              "Read the last two lines: the view of the server, from `CLIENT LIST`."],
    "code": demo("ClientsDemo"), "expect": EXPECT4}}
 ],
 "analogy": "Picture the post office of the lesson on JDBC, now with one clerk for all windows. The clerk serves the first window, then the second, round the room, and ends each job before the next. With one pair of hands, two customers never grab the same parcel, so the clerk locks nothing. The clerk is the main thread, the windows are the connections, and each job is a command. A customer who asks for four hundred parcels to be weighed makes each window wait.\n\nThe picture breaks on speed. A clerk needs a minute for each customer, and Redis less than a microsecond, so the queues stay invisible until one slow job arrives.",
 "in_your_world": "On a Redis that you can reach, run `SLOWLOG GET 10`. Each entry is a command that held the main thread longer than 10 ms, the default of `slowlog-log-slower-than`. Then search your code for `KEYS`, `HGETALL` on keys that grow, and `DEL` of big keys, and change them to `SCAN`, `HSCAN` and `UNLINK`.",
 "mistake": "The usual mistake is to read \"each command is atomic\" as \"my code is atomic\". A `GET`, a change in your code and a `SET` are three commands, and the loop runs other clients between them. On the test Mac, 8,000 such calls from 8 threads kept about 1,600. Use one command such as `INCR`, or a script.",
 "compare": {
  "title": "Two commands on one Lettuce connection, in Java and Kotlin",
  "java": {"title": "PaymentStatus.java", "src": """// Lettuce async: each call returns a RedisFuture at once
RedisClient client = RedisClient.create("redis://localhost:6379");
try (StatefulRedisConnection<String, String> conn = client.connect()) {
    RedisAsyncCommands<String, String> redis = conn.async();
    RedisFuture<String> status = redis.get("payment:42");
    RedisFuture<Long> auths = redis.incr("auths:today");
    // both commands are already on the connection; now wait for the replies
    System.out.println(status.get(1, TimeUnit.SECONDS) + " " + auths.get(1, TimeUnit.SECONDS));
} finally {
    client.shutdown();
}"""},
  "kotlin": {"title": "PaymentStatus.kt", "src": """// Lettuce coroutines: calls suspend instead of returning futures
@OptIn(ExperimentalLettuceCoroutinesApi::class)
suspend fun printStatus(client: RedisClient) {
    client.connect().use { conn ->
        val redis = conn.coroutines()
        coroutineScope {
            val status = async { redis.get("payment:42") }
            val auths = async { redis.incr("auths:today") }
            println("${status.await()} ${auths.await()}")
        }
    }
}"""},
  "note": "Both versions put two commands on one connection before they wait for a reply. Java uses futures; Kotlin uses coroutines with `async` and `await`, and needs `kotlinx-coroutines-reactive` and the annotation `@ExperimentalLettuceCoroutinesApi`. On the test Mac, after `DEL auths:today`, the Java version printed `approved 1` and the Kotlin version then `approved 2`. Jedis code looks the same in both languages, because it blocks."
 },
 "worked": {
  "title": "Count payments from eight threads without losing any",
  "steps": [
   {"say": "A nightly job counts the payments of the day in Redis. Eight threads share one Jedis `RedisClient`, and each one reads the counter, adds 1 and writes it back. Predict what it prints after 8,000 calls.",
    "lang": "java",
    "code": "RedisClient redis = RedisClient.builder().hostAndPort(\"localhost\", 6379).build();\nExecutorService pool = Executors.newFixedThreadPool(8);\nfor (int i = 0; i < 8_000; i++) {\n    pool.submit(() -> {\n        String v = redis.get(\"auths:today\");                  // 1. read\n        long n = v == null ? 0 : Long.parseLong(v);           // 2. add\n        redis.set(\"auths:today\", String.valueOf(n + 1));      // 3. write\n    });\n}\npool.shutdown();\npool.awaitTermination(1, TimeUnit.MINUTES);\nSystem.out.println(redis.get(\"auths:today\"));",
    "alt_lang": "kotlin",
    "alt_code": "val redis = RedisClient.builder().hostAndPort(\"localhost\", 6379).build()\nval pool = Executors.newFixedThreadPool(8)\nrepeat(8_000) {\n    pool.submit {\n        val v: String? = redis.get(\"auths:today\")             // 1. read\n        val n = v?.toLong() ?: 0L                             // 2. add\n        redis.set(\"auths:today\", (n + 1).toString())          // 3. write\n    }\n}\npool.shutdown()\npool.awaitTermination(1, TimeUnit.MINUTES)\nprintln(redis.get(\"auths:today\"))"},
   {"say": "Three runs on the test Mac printed 1,644, 1,639 and 1,612. About four counts in five were lost. Each command was atomic, and the pair was not: several threads read the same old value and wrote the same new one."},
   {"say": "Let the server do the read, the add and the write as one command. `INCR` runs to its end inside the loop, so nothing comes between its read and its write. The same job printed 8000 in each of three runs.",
    "lang": "java",
    "code": "for (int i = 0; i < 8_000; i++) {\n    pool.submit(() -> redis.incr(\"auths:today\"));   // one command: read, add and write on the server\n}",
    "alt_lang": "kotlin",
    "alt_code": "repeat(8_000) {\n    pool.submit { redis.incr(\"auths:today\") }       // one command: read, add and write on the server\n}"}
  ]
 },
 "lab": {
  "title": "Model the event loop, then catch the real one",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/kotlin/sfz/cache/l02/EventLoop.kt", "labs/redis/src/main/java/sfz/cache/l02/SlowScriptProbe.java"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder with Docker on. On the test Mac, all 8 failed: 5 in `EventLoopTest`, 3 in `SlowScriptProbeTest`.",
   "In `EventLoop.kt`, write `runUntilIdle()`. Take the snapshot of arrived commands once for each pass, before you run any of them.",
   "Run `EventLoopTest` until its 5 tests pass, and read `a command that arrives during a pass waits for the next pass`.",
   "In `SlowScriptProbe.java`, write `timeGet` and `timeGetDuringScript`. Start the script in a background thread, sleep `HEAD_START_MS`, then time the `GET`.",
   "Run all 8 tests. Testcontainers starts Redis 8.10 for the Docker tests."
  ],
  "hints": [
   "`pending.filter { it.arrivedAt <= clock }` gives the snapshot. Loop over `clients`, then over the snapshot entries of that client, so the commands of each client keep their order.",
   "If no command arrived yet, set `clock = pending.minOf { it.arrivedAt }` and go round again. Without that, an idle loop spins forever.",
   "`CompletableFuture.supplyAsync(() -> scripts.eval(BUSY_SCRIPT, 0, String.valueOf(scriptMillis)))` runs the script in the background. Call `join()` before you return."
  ],
  "done_when": "All 8 tests in `sfz.cache.l02` pass."
 },
 "drill": {
  "title": "Write the slow-script probe from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `timeGetDuringScript(scripts, app, key, millis)`. It starts a busy Lua script on one client in the background, waits 200 ms, and times a `GET` on the other client. Then it waits for the script and returns the milliseconds of the GET. Why does the script need its own thread?",
  "answer": {"lang": "java",
   "src": "static final String BUSY = \"local stop = os.clock() + tonumber(ARGV[1]) / 1000 while os.clock() < stop do end return 1\";\n\nstatic long timeGetDuringScript(RedisClient scripts, RedisClient app, String key, long millis) throws InterruptedException {\n    CompletableFuture<Object> script = CompletableFuture.supplyAsync(\n            () -> scripts.eval(BUSY, 0, String.valueOf(millis)));   // eval blocks a pool thread, not us\n    Thread.sleep(200);                                               // head start: the script is running\n    long t0 = System.nanoTime();\n    app.get(key);                                                    // waits for the script to end\n    long ms = (System.nanoTime() - t0) / 1_000_000;\n    script.join();\n    return ms;\n}",
   "alt": {"lang": "kotlin",
    "src": "const val BUSY = \"local stop = os.clock() + tonumber(ARGV[1]) / 1000 while os.clock() < stop do end return 1\"\n\nfun timeGetDuringScript(scripts: RedisClient, app: RedisClient, key: String, millis: Long): Long {\n    val script = CompletableFuture.supplyAsync { scripts.eval(BUSY, 0, millis.toString()) }   // blocks a pool thread\n    Thread.sleep(200)                                                // head start: the script is running\n    val t0 = System.nanoTime()\n    app.get(key)                                                     // waits for the script to end\n    val ms = (System.nanoTime() - t0) / 1_000_000\n    script.join()\n    return ms\n}"}}
 },
 "recap": [
  "A store in memory is fast because it skips the buffer manager, latches, locks and log of a disk database.",
  "Redis keeps typed values, and commands such as `INCR` change them on the server.",
  "One thread runs each command to its end, so each single command is atomic with no lock.",
  "One slow command makes each client wait; other threads free memory, write files and move bytes, and never run commands.",
  "RESP sends each length first; Jedis 8 and Lettuce 7.9 switch to RESP3 with `HELLO 3`.",
  "Atomic means one command: a `GET` and a `SET` from your code are two commands, and they lose counts."
 ],
 "quiz": [
  {"q": "In \"Why caches work\", the round trip costs far more than the work. On the test Mac, a `GET` took about 240 µs from Java and about 0.3 µs of the Redis thread. A payment sends 20 `GET`s one after another. Where does the time go?",
   "options": ["Into the round trips: about 5 ms of waiting for about 6 µs of work", "Into the commands: Redis needs a faster CPU",
               "Into the main thread, which is busy with other clients", "Into RESP parsing on the client"],
   "answer": 0,
   "why": "20 round trips of about 240 µs are about 5 ms, and 20 commands of 0.3 µs are 6 µs. Fetch the 20 keys in one round trip with `MGET` or a pipeline.",
   "from": "cache-01"},
  {"q": "Two copies of a service take 100 from the same balance at the same moment, each with `GET`, a change in code, then `SET`. Is the result safe because each Redis command is atomic?",
   "options": ["Yes: atomic commands make the pair atomic", "No: both copies can read the same balance before either writes",
               "Yes, if both use the same Jedis pool", "No: `SET` fails when another client wrote first"],
   "answer": 1,
   "why": "Each command is atomic, and the pair is not. The loop can run the GET of the other copy between your GET and your SET, as the worked example showed."},
  {"q": "For 3 to 5 seconds each hour, each Redis request is slow, whatever its key. One CPU core of Redis is at 100%. What do you look at first?",
   "options": ["The network between the services and Redis", "`SLOWLOG GET`, for one slow command at that time",
               "The number of I/O threads", "The memory of the server"],
   "answer": 1,
   "why": "One busy core and slow requests for each key point to one long command on the main thread. `SLOWLOG GET` lists each command over 10 ms by default."},
  {"q": "Which of these does Redis 8.10 do away from the main thread, with its default settings?",
   "options": ["Running a Lua script", "Freeing the memory of a big key deleted with `UNLINK`",
               "Running `HGETALL` on a big hash", "Reading the commands of each client"],
   "answer": 1,
   "why": "`bio_lazy_free` frees the memory of `UNLINK`. Scripts and commands always run on the main thread, and with `io-threads 1` the main thread also reads the commands."},
  {"q": "A Lua script runs for two seconds. Client C asks for `card:9`, a key that the script never touches. Does C wait?",
   "options": ["No: another key needs no wait", "No: an I/O thread answers C", "Yes: the only thread that runs commands is busy",
               "Only if C uses the same connection"],
   "answer": 2,
   "why": "The script holds the main thread to its end. On the test Mac, a GET of another key on another connection waited for the script in each run."}
 ],
 "terms": [
  {"term": "In-memory store", "plain": "A store that keeps all its data in RAM as plain structures, and uses the disk only for a log or a snapshot."},
  {"term": "Event loop", "plain": "A loop that asks which connections have bytes waiting, runs what arrived, and sends the replies."},
  {"term": "Atomic", "plain": "Done as one step: other clients see it not started or done, never half done."},
  {"term": "epoll", "plain": "The Linux system call that tells one thread which of many connections have bytes waiting."},
  {"term": "I/O threads", "plain": "Optional threads (`io-threads`) that read, parse and write for the main thread. They never run commands."},
  {"term": "RESP", "plain": "The Redis serialization protocol: each string with its length first. RESP3 adds maps, sets, a null and push messages."},
  {"term": "Multiplexing", "plain": "Many callers share one connection; the replies go back to the callers in order."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Redis has one thread, so it cannot be fast, and we must add threads when it stalls.\" Explain how Redis runs commands and what you check when it stalls.",
  "answer": "Redis keeps its data in memory as plain structures and runs each command on one main thread, one after another, to its end. A GET used about 0.3 µs of that thread on the test Mac, while the round trip from Java was about 240 µs, so the thread is rarely the limit. One thread also makes each command atomic with no locks. When Redis stalls, one long command is the usual cause, because each client waits for it. I check `SLOWLOG GET` and look for `KEYS`, big `HGETALL`, big `DEL` or long scripts. I/O threads help only when the reading and writing of many small commands is the busy step."
 },
 "deeper": {
  "minutes": 10,
  "body": "The 2008 paper took Shore apart one piece at a time: logging, locking, latching, then the buffer manager. The full engine did about 640 New Order and Payment transactions a second; the stripped kernel did about 12,700 on one thread. The figure of the first part comes from its Figure 1.\n\nThe scripts of this lesson spin on `os.clock()`, the CPU time that the script used. So each run keeps the main thread busy for the time that you ask.\n\nRedis 6.0 added RESP3 as an opt-in, with `HELLO` to change the protocol of a connection. From Redis 7, both RESP2 and RESP3 clients can call each core command, and the reply types can differ. The protocol page of the Redis docs lists each type and its first byte."
 },
 "sources": [
  {"title": "Harizopoulos, Abadi, Madden and Stonebraker, OLTP Through the Looking Glass, and What We Found There (SIGMOD 2008)", "url": PAPER},
  {"title": "redis.conf for Redis 8.10", "url": CONF},
  {"title": "Redis serialization protocol specification", "url": RESP},
  {"title": "Redis licenses", "url": "https://redis.io/legal/licenses/"},
  {"title": "Redis: Diagnosing latency issues", "url": DOCS + "operate/oss_and_stack/management/optimization/latency/"}
 ]
}
out = ROOT / "content/lessons/cache-02.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/cache02_stage.py)
from cache02_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
