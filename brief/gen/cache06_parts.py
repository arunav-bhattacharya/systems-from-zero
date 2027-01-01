"""The seven parts of lesson cache-06: one part for each chapter of the film (videos/films/cache-06), with Victor, the page of concert 7 and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A cache keeps copies in a quick place, in front of a slow one. When the copy of a busy page ends, all its readers go to the slow place at once.

The shop of this lesson has these parts:

| Part | What it does | Numbers |
|---|---|---|
| Phones | Ask for the page of concert 7 | 5,000 at eight o'clock |
| Servers | Run the program of the shop | 4 |
| Redis | Keeps a copy of the page in memory | about 1 ms for an answer |
| Database | Keeps the true data, and puts the page together | 200 ms for an answer |

The servers borrow their connections to the database from a pool. A pool is a fixed number of open connections, here 25 in each server. So 100 questions run at one time, and all others wait in a line:

```text
5,000 / 100 at a time = 50 rounds
50 rounds x 200 ms    = 10 s
```

The test needed a bit more than 10 s. The first phone had the page after 0.2 s, and the last one after ten seconds.

Only the page is a copy. The number of free tickets never comes from the cache. An old number promises seats that are gone. So at each tap on Buy, the server asks the database. This question reads one row by its key: 5,000 of them took less than 0.2 s in PostgreSQL 18. The slow work is to put the whole page together.

A copy in Redis has an end. After this time, Redis answers as if the copy was never there.

In the box, `r` is a short name for a long command: it runs `redis-cli`, the console of Redis, in the container. `-T` lets it work inside a script, and `--no-raw` shows the type of each answer, such as `(nil)`.

Next action: start Redis, and look at a value with an end of two seconds."""

P1 = """Your program does three things: it asks Redis, it loads from the database on a miss, and it puts the copy into Redis. This is cache-aside.

```java
// ask
String page = redis.get("concert:7");
if (page == null) {
    // load
    page = askDatabase("concert:7");
    // put
    redis.set("concert:7", page,
        SetParams.setParams().ex(3_600));
}
return page;
```

```kotlin
// ask
var page = redis.get("concert:7")
if (page == null) {
    // load
    page = askDatabase("concert:7")
    // put
    redis.set("concert:7", page,
        SetParams.setParams().ex(3_600))
}
return page
```

`concert:7` is the key, the name of the stored value. `ex(3_600)` is the end, in seconds. In the console, it is `SET concert:7 ... EX 3600`.

| Command | What it does | Answer |
|---|---|---|
| `SET key value EX 3600` | Stores a value that ends after 3,600 seconds | `OK` |
| `SET key value PX 5000` | The same, in milliseconds | `OK` |
| `GET key` | Reads the value | the value, or `(nil)` |
| `TTL key` | Shows the seconds that are left (time to live) | a number, `-1` if the key has no end, or `-2` if it is gone |

A `SET` with no `EX` takes the old end away: the copy then stays for ever. So write the end each time.

How good is the cache? Look at the hit ratio: the share of reads that find their copy. With 1 ms for a hit and 200 ms for a miss:

| Hits of 100 reads | Average time of a read |
|---|---|
| 95 | 0.95 x 1 + 0.05 x 200 = 11 ms |
| 99 | 0.99 x 1 + 0.01 x 200 = 3 ms |

The end is also the longest time that an old price can stay. One hour can be right for the text of a page. It is wrong for a card that the bank has just blocked. So choose the end for each kind of data.

Next action: run the four reads, and guess the four times first."""

P2 = """A stampede begins when many requests miss the same key before the first one has the page. Each of them then asks the database.

The time of one load decides how many they are. Here, a load takes 200 ms. So each request that asks Redis in these 200 ms goes to the database:

| When a phone asks | What it finds | What it does |
|---|---|---|
| 0 ms | nothing | waits up to ten seconds |
| 100 ms | nothing | goes to the end of the line |
| 300 ms | the first copy | has the page at once |

The 5,000 requests of eight o'clock asked Redis one time. Then they wait for a connection, and nobody in this line asks Redis again. So the stampede ends when the line is empty, and not when the first copy is there.

What if the app gives up after 5 seconds, and asks again? In the test, 2,600 phones did this. Their second try found the copy, in less than 0.1 s. But the servers did not know that these phones had gone. So the database still answered all 5,000 questions, and worked for ten seconds.

On a slow computer, your count can be a bit smaller than 5,000. Then some phones asked Redis after the first copy was there.

The stand-in of the demo always needs 200 ms. A real question can get slower when others run beside it. In PostgreSQL 18 with two processors, a question that only calculates needed 0.2 s alone. With 100 at one time, it needed HEAVY s on average.

One small change helps already: ask Redis again after the wait for a connection. In each of three runs, 100 questions were left. These are the ones that got a connection in the first round.

Next action: send 100 phones, and then 5,000. Guess both counts before."""

P3 = """Let the first request load, and let the others wait for its result. Inside one program, this is called single-flight.

The program keeps a list in its own memory: which pages do I load now? In Java, this list is a map: the key, and the load that runs. `putIfAbsent` looks and writes in one step, so exactly one request is the first:

```java
var mine = new CompletableFuture<String>();
var first = loading
    .putIfAbsent("concert:7", mine);
// wait for the first one
if (first != null) return first.join();
```

```kotlin
val mine = CompletableFuture<String>()
val first = loading
    .putIfAbsent("concert:7", mine)
// wait for the first one
if (first != null) return first.join()
```

A `CompletableFuture` is a place for a result that comes later, and `join()` waits for it. The first request fills this place with the page, or with its error. Without this, the others wait for ever. Then it takes the key off the list.

Before you write it, look at your library:

| Tool | One loads, the others wait? |
|---|---|
| Caffeine (a cache in a Java program) | Yes: `cache.get(key, load)` runs the load at most one time for each key |
| Spring, `@Cacheable` | Only with `sync = true`. Without it, the same value can be loaded many times |
| nginx, as a cache in front of servers | Only with `proxy_cache_lock on`. The normal setting is `off` |
| Redis | No. It does not know your database |

This list lives in one server. Four servers have four lists, so they make four questions:

| 5,000 phones, four servers | Questions | Slowest phone, five runs |
|---|---|---|
| no protection | 5,000 | 10.3 s |
| a list in each server | 4 | 0.23 to 0.31 s |

For most pages, this is enough. Caffeine also lives in one server: each server then has a copy of its own, with its own end. Go on to a lock only if one load is very expensive, or if you have very many servers.

Next action: run the two lines of the box, and compare the counts."""

P4 = """Write a note into Redis that all servers can see: `SET lock:concert:7 server-3 NX PX 5000`. The server that gets `OK` loads, and the others wait.

| Word | Meaning |
|---|---|
| `lock:concert:7` | The name of the note. It is another key than the page |
| `server-3` | The value: who has the lock |
| `NX` | Only if this key is not there. If it is there, the answer is `(nil)` |
| `PX 5000` | The note ends by itself after 5,000 ms |

The server with the lock does three things:

1. It asks Redis again for the page. Another server can be ready just before, with its lock already gone. In a test without this look, the page was loaded two times.
2. It loads the page, and puts it into Redis.
3. It deletes the lock, but only its own.

The other servers ask Redis for the page every 50 ms. If it is not there, they try to get the lock. So after a crash, one of them goes on.

Why only its own lock? Here, server 3 needs 6 seconds and gets an error, and its lock ends after 5:

| Time | `DEL lock:concert:7` | `DELEX lock:concert:7 IFEQ server-3` |
|---|---|---|
| 0 s | server 3 loads | server 3 loads |
| 5 s | the lock ends, server 1 loads | the lock ends, server 1 loads |
| 6 s | server 3 deletes the lock of server 1, and server 2 loads too | the answer is 0, and the lock stays |
| all | 3 loads | 2 loads |

`DELEX ... IFEQ` compares the value and deletes the key in one step. Redis has it since version 8.4. For an older version, its documentation has a short script that does the same. `GET` and then `DEL` are two steps: between them, the lock can end and get a new owner.

In a real program, the value must be different for each try, for example `server-3-` and a random part. If not, an old try of server 3 deletes the lock of a newer try of server 3.

This lock saves work. Two servers can have it at the same time, and then a page is loaded two times. That is fine for a page, and not for money. The lesson "Leases, locks and fencing tokens" builds the lock for such work.

Next action: be server 3 and server 1 in the box, and read each answer."""

P5 = """Three more changes keep the database quiet: load before the end, give each copy a random end, and keep the answer "nothing" too.

First, load before the end. With the lock, all phones at eight still wait for 200 ms. So look at the time that is left (`PTTL`, in milliseconds). If it is less than ten seconds, one request takes the lock and loads the page beside its work. All phones get the old copy. Two edges:

- If nobody asks in the last ten seconds, the copy ends as before. So you still need the lock.
- Take a time that is much longer than one load. Here, it is 10 s for a load of 0.2 s.

Second, a random end. After a restart with an empty Redis, the servers load 10,000 pages in one minute. With `EX 3600`, all of them end in the same minute, one hour later. This is about 167 questions in a second. The database can answer 500, and its normal work comes on top. Each page is different, so a lock does not help.

With a random end between 54 and 66 minutes, about 830 end in each minute. This is 14 in a second. Draw a new random end at each load, so that the copies stay apart.

Third, nothing. Concert 999 does not exist. Redis has no copy, and the database has no row. A simple program stores nothing, so each tap on this link is a question to the database. Store a sign for it, with a short end:

| `GET concert:...` says | Meaning | What to do |
|---|---|---|
| `(nil)` | not in the cache | ask the database |
| `"<no such concert>"` | we looked, and it does not exist | answer: not found |
| another text | the page | show it |

Why only 60 seconds? If somebody adds concert 999, people must see it soon. When your program adds a concert, let it also delete the sign. This is called negative caching. You saw it in the lesson on DNS.

If anybody can ask for any number, each new number still costs one question. Then also limit how often one person may ask.

In the box, `EVAL` runs a small Lua program inside Redis. It writes 10,000 short values for each kind, and counts their ends. Redis does nothing else meanwhile, so do not run such a loop in a live service.

Next action: run the box, and compare the two lists of minutes."""

P6 = """After a change, write the database, and then delete the copy. The next reader loads the new page.

Do not write the new price into Redis. Two changes can arrive there in the wrong order:

| Step | With `SET` after each change | With `DEL` after each change |
|---|---|---|
| The database gets 48, then 50 | 48, then 50 | 48, then 50 |
| Redis gets the second message first | `SET` 50, then `SET` 48 | `DEL`, then `DEL` |
| A phone sees | 48, until the copy ends | 50, from a new load |

Do not delete before the change is saved either. A reader in between puts the old page back.

A small gap stays: a reader that loaded before the change can put its old page into Redis after the `DEL`. The lesson "Keeping a cache honest" closes it. Until then, the end of the copy is the limit.

"Use a cache" can mean five ways. Two are for reading, and three for writing:

| Way | Who works | Good to know |
|---|---|---|
| Cache-aside | Your program loads the copy | The way of this lesson |
| Read-through | The cache loads the copy, with a function that you give it | `cache.get(key, load)` of Caffeine |
| Write and delete | Your program writes the database, and deletes the copy | The way of this lesson |
| Write-through | The cache writes the database, and then says OK | Each write is as slow as the database |
| Write-behind | The cache says OK, and writes the database later | A crash before that loses the change. Not for money |

You need nothing of this lesson's locks in these cases:

- One phone asks for the page in a minute. Nobody else waits.
- Each page belongs to one person, such as "My tickets".
- You know the busy moment. Then load the page at five minutes to eight, and set its end to nine.

Next action: run the last box. Then look up the end of the busiest copy in your own app."""

ANALOGY = ("In an office, all people drink from one pot of coffee (the copy in the cache). The coffee machine (the database) needs five minutes for a new pot. The pot is empty, and ten people come at once. Without a word, each one makes a pot, and the last one waits fifty minutes. "
           "With a note on the machine, \"I make it\" (the lock), all ten wait five minutes. The note has a time on it, because the first person can go home in the middle.\n\n"
           "The picture stops here. People in a kitchen see each other. Servers do not: each one knows only what is written in Redis.")


def sections(figs, tries, refs, heavy):
    return [
        {"h": "One copy ends, and 5,000 phones ask", "q": "Why does a quick page stand still for ten seconds?", "next": "How does a page come into the cache?",
         "steps": [1, 6], "body": P0, "figure": figs["way"], "refs": refs["ttl"], "try": tries["start"], "box": "analogy"},
        {"h": "Ask, load, put", "q": "How does a page come into the cache?", "next": "What happens when many ask at once?",
         "steps": [7, 9], "still": "7.96", "body": P1, "figure": figs["aside"], "refs": refs["ttl"], "try": tries["page"]},
        {"h": "A hundred misses at once", "q": "What happens when many ask at once?", "next": "How can one request load for all?",
         "steps": [10, 11], "still": "11.96", "body": P2.replace("HEAVY", heavy), "figure": figs["late"], "refs": refs["pool"], "try": tries["plain"], "box": "mistake"},
        {"h": "The first one loads, the others wait", "q": "How can one request load for all?", "next": "How do four servers agree?",
         "steps": [12, 13], "still": "12.96", "body": P3, "figure": figs["wait"], "refs": refs["single"], "try": tries["server"]},
        {"h": "A lock that all servers can see", "q": "How do four servers agree?", "next": "Can we avoid the wait?",
         "steps": [14, 17], "still": "14.96", "body": P4, "figure": figs["lock"], "refs": refs["lock"], "try": tries["lock"]},
        {"h": "Before the end, a random end, and nothing", "q": "Can we avoid the wait, and other bad moments?", "next": "What happens when the data changes?",
         "steps": [18, 20], "still": "19.96", "body": P5, "figure": figs["spread"], "refs": refs["early"], "try": tries["ends"]},
        {"h": "Who loads, and who writes", "q": "What happens when the data changes?", "next": "Build the cache in the lab",
         "steps": [21, 27], "still": "24.96", "body": P6, "no_figure": "Five ways with the same two questions are a table.", "refs": refs["write"], "try": tries["write"], "box": "world"},
    ]
