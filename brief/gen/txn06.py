"""Lesson txn-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn06.py

The running example: the prepaid card `balance:7` (100, then 10000 cents) and the two accounts `acct:a` and `acct:b`.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker) or from
a source that the text names. The runs are listed in brief/retrofit/txn-06.md. This lesson is a pairs lesson: each Java
sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

read = lambda p: (ROOT / p).read_text()
DOCS = "https://redis.io/docs/latest/"
TXN = DOCS + "develop/using-commands/transactions/"
EVAL = DOCS + "develop/programmability/eval-intro/"
FUNCS = DOCS + "develop/programmability/functions-intro/"
PIPE = DOCS + "develop/using-commands/pipelining/"
CLUSTER = DOCS + "operate/oss_and_stack/reference/cluster-spec/"
HSTORE = "https://www.vldb.org/conf/2007/papers/industrial/p1150-stonebraker.pdf"
DEMO_J = "labs/redis/src/demo/java/sfz/txn/l06/demo/PipelineDemo.java"
DEMO_K = "labs/redis/src/demo/kotlin/sfz/txn/l06/demo/PipelineDemo.kt"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"


def cli(title, src):
    """The redis-cli lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Run each transaction to its end before the next one starts, on one thread. Then no locks are needed, and each result equals a one-at-a-time order. The box measures one Redis thread in 4 minutes.

The lesson "Concurrency control: locks, deadlocks and SSI" needed locks, a deadlock detector and SSI, because transactions ran at the same time. Serial execution removes that cause. One thread takes a transaction, runs it to the end, and then takes the next.

Classic databases did not work this way, for two reasons:

- Data lived on disk. A transaction that waits for the disk leaves the only thread idle.
- Transactions were interactive. The program sends a statement, waits for the reply, thinks, and sends the next one.

The paper on H-Store by Stonebraker and colleagues (VLDB 2007) gives the case for the change. The heaviest transaction of the TPC-C order benchmark reads about 200 records. The paper says that this takes less than one millisecond on a low-end machine, when the data is in memory. Each H-Store site runs one thread. On a dual-core 2.8 GHz machine, H-Store ran 70,416 TPC-C transactions a second, and a commercial database ran 850. Those numbers come from the paper, not from a run here.

The condition is strict: each transaction must arrive complete, as a stored procedure. The thread must never wait for a client in the middle of a transaction.

Redis runs each command on one thread. On the test Mac, `INFO` gave `io_threads_active:0`. So each command is a transaction of its own. The box runs `redis-benchmark` inside the Redis container, three times:

- 1 client that waits for each reply: 24,420 to 25,445 SETs a second, with a median of 0.039 ms for each request.
- 50 clients: 224,467 to 233,645 SETs a second.
- 50 clients that send 16 commands at a time: 2.23 to 2.28 million SETs a second.
- 50 clients that each run a full transfer as one script: 207,684 to 230,415 transfers a second.

One second divided by 0.039 ms is about 25,600. The single client spent each request in one round trip, so the thread had little to do.

Next action: start Redis, and run the four benchmarks of the box."""

BENCH = [("1 client, waits", 24600, "24,600", "stone"),
         ("50 clients", 229358, "229,358", "stone"),
         ("50 clients, 16 at a time", 2242153, "2,242,153", "sky"),
         ("50 clients, transfer script", 216920, "216,920", "mint")]
L0 = ("Bars of requests a second on one Redis thread: one client that waits, 24,600; 50 clients, 229,358; 50 clients with "
      "16 commands at a time, 2,242,153; 50 clients with a transfer script, 216,920.")
FIG0 = figure(
    "One waiting client got 24,600 SETs a second, and the same thread ran 2.2 million",
    "Requests a second, the median of three runs of `redis-benchmark` for each line.",
    bars(BENCH, 2300000, L0, 0), bars(BENCH, 2300000, L0, 0, wide=False),
    "Measured on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker), client and server in one container. Your numbers can be different.")

TRY0 = {"lang": "bash", "title": "from the labs folder", "src": f"""docker compose -f env/redis.yml up -d --wait
{CLI} MSET acct:a 100000000 acct:b 0
docker compose -f env/redis.yml exec redis redis-benchmark -q -t set -n 20000 -c 1
docker compose -f env/redis.yml exec redis redis-benchmark -q -t set -n 200000 -c 50
docker compose -f env/redis.yml exec redis redis-benchmark -q -t set -n 1000000 -c 50 -P 16
docker compose -f env/redis.yml exec redis redis-benchmark -q -n 200000 -c 50 \\
  EVAL 'local b = tonumber(redis.call("GET", KEYS[1]) or "0") if b < tonumber(ARGV[1]) then return 0 end redis.call("DECRBY", KEYS[1], ARGV[1]) redis.call("INCRBY", KEYS[2], ARGV[1]) return 1' 2 acct:a acct:b 1
"""}

# ------------------------------------------------------------------ part 2
S1 = """Each command runs alone, but two commands from your program are two transactions. Between them, Redis serves other clients, so a read and a write can lose an update.

The lesson "Inside an in-memory store" showed the event loop: one thread serves each connected client in turn. It runs one command of a client to its end, and then it serves the next client. Nothing keeps your next command in line behind your last one.

The example is a prepaid card. Its balance, 100, is stored under the key `balance:7`. The payments app runs as several copies, called pods, so that payments go on when one machine fails. A coffee for 30 reaches pod A, and fuel for 50 reaches pod B, at the same moment. Each pod reads the balance, checks it, and writes the new value:

```java
long balance = Long.parseLong(redis.get("balance:7"));
if (balance >= amount) redis.set("balance:7", String.valueOf(balance - amount));
```

```kotlin
val balance = redis.get("balance:7")!!.toLong()
if (balance >= amount) redis.set("balance:7", (balance - amount).toString())
```

Here `redis` is a Jedis client, and `get` and `set` send one command each.

The box plays the race in two redis-cli terminals. On the test Mac, both GETs printed `"100"`. Pod A wrote 70, and pod B wrote 50. The last GET printed `"50"`: the card paid 80, and the balance went down by 50. This is the lost update of the lesson "Lost updates: row locks, SKIP LOCKED and job queues", with no lock to stop it.

One command cannot lose an update. `DECRBY balance:7 30` reads and writes inside one command. From 100, the three debits of the box answered `70`, `20` and `-10`. No debit was lost, but the third one took the card below zero. DECRBY has no floor, and a check needs the value of the read before the write.

So the decision needs a read, a test and a write, with nothing in between. The next three parts give three ways to get that.

Next action: open two terminals, and play the race of the box."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: pod A and pod B each send GET balance:7 to Redis and get 100. Pod A sends SET 70, "
        "then pod B sends SET 50. Redis now holds 50, and the card paid 80.",
        [(("Pod A", "Pod A"), "sky"), (("Redis", "Redis"), "lilac"), (("Pod B", "Pod B"), "sky")],
        [("call", 0, 1, ("GET balance:7", "GET")), ("reply", 1, 0, "100"),
         ("call", 2, 1, ("GET balance:7", "GET")), ("reply", 1, 2, "100"),
         ("call", 0, 1, ("SET balance:7 70", "SET 70")), ("call", 2, 1, ("SET balance:7 50", "SET 50")),
         ("note", 1, ("balance:7 is 50, and the card paid 80", "50, paid 80"), "acc")], wide=wide)


FIG1 = figure(
    "Both pods read 100, and the second SET erases the first debit",
    "The commands of the two pods, from the top to the bottom.",
    fig1(True), fig1(False),
    "Run of the box on the test Mac in two redis-cli terminals. Each command ran alone, and the update was still lost.")

TRY1 = cli("two redis-cli prompts, in the order to type them", """
SET balance:7 100
GET balance:7
GET balance:7
SET balance:7 70
SET balance:7 50
GET balance:7
SET balance:7 100
DECRBY balance:7 30
DECRBY balance:7 50
DECRBY balance:7 30
""")

# ------------------------------------------------------------------ part 3 (the video "watch-multi" sits here)
S2 = """MULTI/EXEC runs a batch with nothing in between, but it cannot decide. WATCH lets your code decide, and EXEC then runs nothing if the key changed since the read.

`MULTI` starts a batch. Each command after it answers `QUEUED` and does not run. `EXEC` runs the queue as one step. The Redis docs say that the commands of other clients never run in the middle of it. A transfer fits:

```text
MULTI
DECRBY acct:a 3000
INCRBY acct:b 3000
EXEC
```

A batch has two limits:

1. It cannot decide. A GET inside MULTI also answers `QUEUED`. Its value comes back after EXEC, too late to choose what to queue.
2. It does not roll back. In the box, an INCR on the text `hello` failed inside the batch, and the DECRBY and INCRBY around it still ran. The docs state it plainly: "Redis does not support rollbacks of transactions". A command with a wrong number of arguments fails at once. Then EXEC answers `EXECABORT`, and nothing runs.

For a decision in your code, Redis gives a check, not a lock. `WATCH balance:7` notes that this connection depends on the key. You GET the balance and decide. Then you send MULTI, the write, and EXEC. If any client wrote the key after the WATCH, EXEC runs nothing and answers nil. The docs count expiry and eviction as writes too.

On the test Mac, terminal 1 watched `balance:7` and read `"10000"`. Terminal 2 then ran `DECRBY balance:7 8000` and got 2000. The EXEC of terminal 1 printed `(nil)`. Its debit of 3000 did not run, so the balance stayed 2000, not -1000.

On nil, your code reads again and decides again. This loop is called check-and-set, and it is optimistic. Nobody waits, and a clash costs one more round of commands. The lab builds the loop for a transfer.

For one key, Redis 8.4 and 8.8 do the check in one command. `SET balance:7 1000 IFEQ 2000` writes only if the value is 2000. `INCREX balance:7 BYINT -3000 LBOUND 0` answered `1000` and `0`: it applied nothing, because the result was below 0.

Next action: run the box, and write what you expect EXEC to answer."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: terminal 1 sends WATCH balance:7 and GET, and reads 10000. Terminal 2 sends DECRBY "
        "balance:7 8000 and gets 2000. Redis marks terminal 1. Terminal 1 sends MULTI, DECRBY 3000 and EXEC, and gets nil: "
        "nothing ran.",
        [(("Terminal 1", "Term 1"), "sky"), (("Redis", "Redis"), "lilac"), (("Terminal 2", "Term 2"), "sky")],
        [("call", 0, 1, ("WATCH balance:7", "WATCH")), ("call", 0, 1, ("GET balance:7", "GET")),
         ("reply", 1, 0, "10000"),
         ("call", 2, 1, ("DECRBY balance:7 8000", "DECRBY 8000")), ("reply", 1, 2, "2000"),
         ("note", 1, ("terminal 1 is marked", "T1 marked"), "butter"),
         ("call", 0, 1, ("MULTI, DECRBY 3000, EXEC", "EXEC")),
         ("reply*", 1, 0, ("(nil): nothing ran", "(nil)"))], wide=wide)


FIG2 = figure(
    "A write after WATCH makes EXEC run nothing",
    "The commands of the two terminals, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac. After the nil, the balance was 2000, the value of terminal 2.")

TRY2 = cli("terminal 1 (lines that start with # are notes)", """
# two batches
SET acct:a 10000
SET acct:b 0
SET acct:note hello
MULTI
DECRBY acct:a 3000
INCR acct:note
INCRBY acct:b 3000
EXEC
MULTI
DECRBY acct:a 3000
INCRBY acct:b
EXEC
MGET acct:a acct:b
# check-and-set
SET balance:7 10000
WATCH balance:7
GET balance:7
# now switch to terminal 2 and run: DECRBY balance:7 8000
MULTI
DECRBY balance:7 3000
EXEC
GET balance:7
# Redis 8.4 and 8.8: one-command check-and-set
SET balance:7 7000 IFEQ 10000
SET balance:7 1000 IFEQ 2000
INCREX balance:7 BYINT -3000 LBOUND 0
GET balance:7
""")

# ------------------------------------------------------------------ part 4
S3 = """A Lua script is the stored procedure of Redis. The read, the test and the writes run inside one command, so nothing comes in between and nothing needs a retry.

`EVAL` takes the Lua source, the number of key names, the keys, and then the other arguments. Inside the script, they are `KEYS[1]`, `KEYS[2]` and `ARGV[1]`. `redis.call` runs one Redis command:

```text
EVAL "local b = tonumber(redis.call('GET', KEYS[1]) or '0')
      if b < tonumber(ARGV[1]) then return 0 end
      redis.call('DECRBY', KEYS[1], ARGV[1])
      redis.call('INCRBY', KEYS[2], ARGV[1])
      return 1" 2 acct:a acct:b 3000
```

The script returns 0 if `acct:a` has less than the amount. Else it moves the amount to `acct:b` and returns 1. In part 1, this script ran 207,684 to 230,415 full transfers a second on the test Mac.

The docs give the price: a script blocks all server activity while it runs. So keep each script short, with an end that you can see. A loop over a big key stops each client.

Pass each key that the script touches in KEYS, and do not build key names inside the script. The docs ask for this, so that Redis Cluster can send the call to the machine that holds the keys. Part 5 shows why.

Clients do not send the source each time. `SCRIPT LOAD` stores the script and prints its SHA1 digest. `EVALSHA` then sends only the digest. On the test Mac, the first EVALSHA moved 3000 and returned 1. The second asked for 9000 when 7000 was left, and returned 0.

The docs say that this cache is lost at a restart, at a failover and at `SCRIPT FLUSH`. After `SCRIPT FLUSH`, the same EVALSHA failed with `NOSCRIPT No matching script`. So a client must catch NOSCRIPT, load the script again, and retry. The lab does that.

Redis 7.0 added functions. `FUNCTION LOAD` installs a library, and the docs say that functions are saved with the data and copied to replicas. On the test Mac, `FCALL transfer` returned 1, and the balances became 6000 and 4000.

Next action: run the box, and write what the second EVALSHA returns."""


def eval_parts(wide):
    parts = [("EVAL", None, "stone", 64), ("the Lua source", "the full decision", "acc", 168),
             ("2", "number of keys", "stone", 132), ("acct:a acct:b", "KEYS[1], KEYS[2]", "lilac", 168),
             ("3000", "ARGV[1]", "peach", 96)]
    label = ("The parts of one EVAL command: the word EVAL, the Lua source with the full decision, the number of keys 2, "
             "the keys acct:a and acct:b as KEYS[1] and KEYS[2], and the amount 3000 as ARGV[1]. Redis runs all of it as "
             "one command.")
    if wide:
        s = Svg(700, 128, label)
        s.text(350, 18, "one command on the wire", "cap mute")
        x = 12
        for t, sub, hue, w in parts:
            s.card(x, 32, w, 52, t, hue, sub=sub)
            x += w + 12
        s.text(350, 112, "Redis runs it from the first line to the last, with no other command in between", "cap sm mute")
        return s.svg()
    s = Svg(340, 316, label)
    s.text(170, 16, "one command on the wire", "cap mute")
    for i, (t, sub, hue, w) in enumerate(parts):
        s.card(20, 28 + i * 54, 300, 46, t, hue, sub=sub)
    s.text(170, 306, "no other command runs in between", "cap sm mute")
    return s.svg()


FIG3 = figure(
    "One EVAL carries the decision, the keys and the amount",
    "The parts of the transfer call, from the left to the right.",
    eval_parts(True), eval_parts(False),
    "The transfer script of the box. EVALSHA sends the 40-character digest in place of the source.")

TRY3 = cli("at the redis-cli prompt", """
SET acct:a 10000
SET acct:b 0
SCRIPT LOAD "local b = tonumber(redis.call('GET', KEYS[1]) or '0') if b < tonumber(ARGV[1]) then return 0 end redis.call('DECRBY', KEYS[1], ARGV[1]) redis.call('INCRBY', KEYS[2], ARGV[1]) return 1"
EVALSHA 3ccbfe4f9ff6e5e06c85208eb88919f00da7b626 2 acct:a acct:b 3000
EVALSHA 3ccbfe4f9ff6e5e06c85208eb88919f00da7b626 2 acct:a acct:b 9000
SCRIPT FLUSH
EVALSHA 3ccbfe4f9ff6e5e06c85208eb88919f00da7b626 2 acct:a acct:b 3000
FUNCTION LOAD "#!lua name=ledger\\nredis.register_function('transfer', function(keys, args) local b = tonumber(redis.call('GET', keys[1]) or '0') if b < tonumber(args[1]) then return 0 end redis.call('DECRBY', keys[1], args[1]) redis.call('INCRBY', keys[2], args[1]) return 1 end)"
FCALL transfer 2 acct:a acct:b 1000
MGET acct:a acct:b
FUNCTION DELETE ledger
""")

# ------------------------------------------------------------------ part 5
S4 = """A serial engine has two limits: a client that waits for each reply, and one processor core. Pipelines remove the first, and partitions remove the second, at a cost.

The first limit showed in part 1. One waiting client got about 1% of what the thread ran. Pipelining sends many commands with no wait for each reply. Then it reads all the replies.

The box runs `PipelineDemo` from the Mac to Redis in Docker: 5,000 SETs, three ways. In three Java runs on the test Mac:

- One by one: 1,617 to 1,766 ms.
- One Jedis pipeline: 8.6 to 9.4 ms.
- Lettuce async on one connection: 160 to 193 ms. Each call returns at once, so many commands are on their way together.

A pipeline is not a transaction. The Redis docs on scripting say that other clients' commands can run between the commands of a pipeline. The docs on pipelining add that a pipeline cannot help a read-then-write. The client needs the reply of the read before it sends the write. Redis also keeps the replies in memory until it sends them, so the docs suggest batches of about 10,000 commands.

The second limit is one core. To go past it, split the data into partitions with one thread each, as H-Store did. Redis Cluster splits the keys into 16,384 hash slots. The cluster spec gives the slot of a key: `CRC16(key) mod 16384`. A command with many keys works only when all its keys are in one slot.

On a one-node cluster on the test Mac, `MSET acct:a 1 acct:b 2` failed with `CROSSSLOT Keys in request don't hash to the same slot`. The two keys were in slots 15785 and 3530. A hash tag fixes the slot: only the part in braces counts. `MSET {acct}:a 1 {acct}:b 2` returned OK, and both keys were in slot 3383.

So keep the keys of one transaction in one slot. A transfer between two slots on two machines needs the machines to agree. That is the subject of the lesson "Atomic commit across machines: two-phase commit and XA".

Next action: run `PipelineDemo` from the box, and compare the first two lines."""

PIPE_ROWS = [("one by one", 1639, "1,639 ms", "stone"), ("Lettuce async", 174, "174 ms", "sky"),
             ("one Jedis pipeline", 8.9, "8.9 ms", "mint")]
L4 = ("Bars of the time for 5,000 SETs from a Java program on the Mac to Redis in Docker: one by one 1,639 ms, Lettuce "
      "async on one connection 174 ms, one Jedis pipeline 8.9 ms.")
FIG4 = figure(
    "5,000 SETs took 1,639 ms one by one and 8.9 ms in one pipeline",
    "Milliseconds for 5,000 SETs, the median of three Java runs of `PipelineDemo`.",
    bars(PIPE_ROWS, 1800, L4, 2), bars(PIPE_ROWS, 1800, L4, 2, wide=False),
    "Measured on the test Mac through the network of Docker. The same commands reached the same server.")

TRY4 = {"lang": "java", "title": "PipelineDemo.java", "src": read(DEMO_J), "file": DEMO_J,
        "run": "./gradlew :redis:demo -Pmain=sfz.txn.l06.demo.PipelineDemo",
        "alt": {"lang": "kotlin", "title": "PipelineDemo.kt", "src": read(DEMO_K), "file": DEMO_K,
                "run": "./gradlew :redis:demo -Pmain=sfz.txn.l06.demo.PipelineDemoKt"}}

# ------------------------------------------------------------------ the record
DRILL_J = """boolean transfer(String from, String to, long amount) {
    while (true) {
        try (AbstractTransaction tx = redis.transaction(false)) {   // one connection, no MULTI yet
            tx.watch(from);
            String v = tx.get(from).get();                           // runs now, on the watched connection
            long balance = v == null ? 0 : Long.parseLong(v);
            if (balance < amount) { tx.unwatch(); return false; }
            tx.multi();
            tx.decrBy(from, amount);                                 // queued
            tx.incrBy(to, amount);
            if (tx.exec() != null) return true;                      // null: 'from' changed, try again
        }
    }
}
"""
DRILL_K = """fun transfer(from: String, to: String, amount: Long): Boolean {
    while (true) {
        redis.transaction(false).use { tx ->                         // one connection, no MULTI yet
            tx.watch(from)
            val balance = tx.get(from).get()?.toLong() ?: 0L         // runs now, on the watched connection
            if (balance < amount) { tx.unwatch(); return false }
            tx.multi()
            tx.decrBy(from, amount)                                  // queued
            tx.incrBy(to, amount)
            if (tx.exec() != null) return true                       // null: 'from' changed, try again
        }
    }
}
"""

L = {
 "id": "txn-06",
 "format": 2,
 "title": "Serial execution: Redis MULTI, WATCH and Lua",
 "minutes": 65,
 "goal": "By the end, you can explain why one thread that runs each transaction to its end needs no locks. You can pick the Redis tool that makes a read-then-write safe, and tell it from a pipeline, which only makes it fast.",
 "before": [
  {"id": "cache-02", "idea": "Redis runs each command on one thread, and its event loop serves the connected clients in turn."},
  {"id": "txn-02", "idea": "A lost update: two clients read the same value, and the second write erases the first."},
  {"id": "txn-05", "idea": "Locks make transactions wait, and a cycle of waits is a deadlock that the database must break."}
 ],
 "warmup": {
  "q": "Redis runs each command on one thread. Two pods debit the same card at the same moment. Each sends `GET balance:7`, subtracts in its own code, and sends `SET balance:7`. Can a debit be lost?",
  "options": ["No: one thread runs the code of only one pod at a time",
              "Yes: the other pod's commands can run between one pod's GET and its SET",
              "No: Redis holds the key for a client between its GET and its SET",
              "Only when the I/O threads of Redis are on"],
  "answer": 1,
  "why": "On the test Mac, both GETs printed 100, the pods wrote 70 and 50, and the balance ended at 50 after 80 of payments. The thread ran each command alone, but a GET and a SET are two commands. Redis holds no key for a client between commands, and on the test Mac `io_threads_active` was 0."
 },
 "sections": [
  {"h": "One thread, one transaction at a time, and no locks", "body": S0, "figure": FIG0,
   "refs": [{"title": "Stonebraker et al.: The End of an Architectural Era (H-Store), VLDB 2007", "url": HSTORE, "kind": "read"}],
   "try": {"title": "Measure what one thread can do", "minutes": 4,
    "steps": ["From the `labs` folder, run the first line of the box. It starts Redis in Docker.",
              "Run the MSET line. It gives the transfer script money to move.",
              "Run the four benchmarks. Before each one, write how much faster you expect it to be.",
              "Compare the line of 1 client with the line of 50 clients."],
    "code": TRY0,
    "expect": "One run on the test Mac (each benchmark prints progress lines, then this summary):\n\n```text\nSET: 24420.02 requests per second, p50=0.039 msec\nSET: 229357.80 requests per second, p50=0.103 msec\nSET: 2242152.50 requests per second, p50=0.295 msec\nEVAL local b = ... 2 acct:a acct:b 1: 216919.73 requests per second, p50=0.191 msec\n```\n\nThe EVAL line prints the full script, cut here. The other two runs gave 24,600 and 25,445, 233,645 and 224,467, 2,277,904 and 2,227,172, and 230,415 and 207,684. Your numbers can be different."}},
  {"h": "Two commands from your program are two transactions", "body": S1, "figure": FIG1,
   "refs": [{"title": "Transactions (Redis docs)", "url": TXN, "kind": "docs"}],
   "try": {"title": "Lose a debit by hand", "minutes": 3,
    "steps": [f"In two terminals in `labs`, open redis-cli: `{CLI}`.",
              "Terminal 1 runs the first two lines. Terminal 2 runs the third line.",
              "Terminal 1 runs `SET balance:7 70`, and terminal 2 runs `SET balance:7 50`. Then read the balance.",
              "Run the last four lines in one terminal. Write the last answer first."],
    "code": TRY1,
    "expect": "```text\nOK\n\"100\"\n\"100\"\nOK\nOK\n\"50\"\nOK\n(integer) 70\n(integer) 20\n(integer) -10\n```\n\nThe card paid 80, and the GET shows 50. With DECRBY, no debit is lost, and the third debit takes the card to -10."}},
  {"h": "MULTI/EXEC sends a batch, and WATCH checks a decision made in your code", "body": S2, "figure": FIG2,
   "refs": [{"title": "Transactions: errors, no rollback, WATCH (Redis docs)", "url": TXN, "kind": "docs"},
            {"title": "SET with IFEQ (Redis docs)", "url": DOCS + "commands/set/", "kind": "docs"},
            {"title": "INCREX (Redis docs)", "url": DOCS + "commands/increx/", "kind": "docs"}],
   "try": {"title": "Watch a batch go on, then make EXEC refuse", "minutes": 5,
    "steps": [f"Open two redis-cli prompts in `labs`: `{CLI}`.",
              "In terminal 1, run the two batches. Before each EXEC, write what you expect.",
              "In terminal 1, run the WATCH block up to the GET. In terminal 2, run `DECRBY balance:7 8000`.",
              "In terminal 1, run the rest of the box, and read what EXEC answers."],
    "code": TRY2,
    "expect": "The first batch:\n\n```text\n1) (integer) 7000\n2) (error) ERR value is not an integer or out of range\n3) (integer) 3000\n```\n\nIn the second batch, the INCRBY fails at once with `(error) ERR wrong number of arguments for 'incrby' command`. Then EXEC prints `(error) EXECABORT Transaction discarded because of previous errors.` The MGET shows `\"7000\"` and `\"3000\"`.\n\nIn the WATCH block, the GET prints `\"10000\"`, and terminal 2 prints `(integer) 2000`. Then:\n\n```text\n(nil)\n\"2000\"\n(nil)\nOK\n1) (integer) 1000\n2) (integer) 0\n\"1000\"\n```\n\nThe first `(nil)` is the EXEC: nothing ran. The second is `SET ... IFEQ 10000`, because the value is 2000. The INCREX applied 0, because the result was below 0."}},
  {"h": "A Lua script is a stored procedure: the whole decision runs on the thread", "body": S3, "figure": FIG3,
   "refs": [{"title": "Scripting with Lua (Redis docs)", "url": EVAL, "kind": "docs"},
            {"title": "Redis functions (Redis docs)", "url": FUNCS, "kind": "docs"}],
   "try": {"title": "Load, lose and load a script again", "minutes": 4,
    "steps": ["At a redis-cli prompt, run the first three lines. SCRIPT LOAD prints the SHA1 digest.",
              "Run the two EVALSHA lines. The second asks for 9000 when 7000 is left.",
              "Run SCRIPT FLUSH and the same EVALSHA again. Read the error.",
              "Load the function, call it with FCALL, and read the balances."],
    "code": TRY3,
    "expect": "```text\nOK\nOK\n\"3ccbfe4f9ff6e5e06c85208eb88919f00da7b626\"\n(integer) 1\n(integer) 0\nOK\n(error) NOSCRIPT No matching script. Please use EVAL.\n\"ledger\"\n(integer) 1\n1) \"6000\"\n2) \"4000\"\nOK\n```\n\nThe same script text always gives the same digest."}},
  {"h": "The two limits: waiting for replies, and one thread per partition", "body": S4, "figure": FIG4,
   "refs": [{"title": "Pipelining (Redis docs)", "url": PIPE, "kind": "docs"},
            {"title": "Redis Cluster specification: hash slots, hash tags, multi-key operations", "url": CLUSTER, "kind": "docs"}],
   "try": {"title": "Time 5,000 SETs three ways", "minutes": 3,
    "steps": ["Start Redis from part 1. Then, from `labs`, run the Java or the Kotlin command of the box.",
              "The demo uses port 6379. To use another port, set `REDIS_PORT` before the command.",
              "Before you look, write the ratio of the first two lines.",
              "Run it a second time, and find the line that moves most."],
    "code": TRY4,
    "expect": "One Java run on the test Mac:\n\n```text\none by one                       1639.2 ms       3,050 SETs/s\none Jedis pipeline                  8.6 ms     581,415 SETs/s\nLettuce async, one connection     192.6 ms      25,966 SETs/s\n```\n\nIn three Java runs, one by one took 1,617 to 1,766 ms, and the pipeline took 8.6 to 9.4 ms. Three Kotlin runs gave 1,593 to 1,692 ms, 8.4 to 9.2 ms, and 212 to 315 ms for Lettuce coroutines. Your numbers can be different. When you are done with this lesson, stop Redis and delete its data: `docker compose -f env/redis.yml down -v`."}}
 ],
 "analogy": "Picture the post office of the lesson on how Redis executes commands. One clerk serves the windows in turn, one form at a time, so between your GET and your SET she serves the next window. MULTI hands over a stack of forms that she does in one go, but she cannot read your first answer before your next form. WATCH asks her to mark your name if anyone writes on account 7. A script is an instruction sheet that she follows to the end. The picture breaks on speed: one waiting client got about 25,000 answers a second.",
 "in_your_world": "You meet this in each service that keeps a balance, a counter or a stock level in Redis. Search your code for a `get` followed by a `set` of the same key. For one key on Redis 8.8, use `INCREX ... LBOUND 0`. For two keys, use a short Lua script with EVALSHA, and reload it on NOSCRIPT. Use pipelines for bulk loads only. On Redis Cluster, give the keys of one transaction the same hash tag, for example `{user:1000}`.",
 "mistake": "The usual mistake is to read MULTI/EXEC as a database transaction. The code queues a debit and a credit, and a command fails at run time. The developer expects that nothing changed, but Redis ran the other commands. The second mistake is to send a GET and a SET in one pipeline and to expect them to run together. Other clients can run between them, and the SET cannot use the reply of the GET. Use a script when a decision depends on a read, and use pipelines only for speed.",
 "compare": {
  "title": "A MULTI/EXEC transfer in Java and Kotlin",
  "java": {"title": "Transfer.java", "src": """// a transfer as one MULTI/EXEC batch; each queued command returns a Response
try (AbstractTransaction tx = redis.multi()) {
    Response<Long> from = tx.decrBy("acct:a", 3_000);
    Response<Long> to = tx.incrBy("acct:b", 3_000);
    List<Object> results = tx.exec();               // both run here, nothing in between
    System.out.println(from.get() + " " + to.get());  // 7000 3000
}"""},
  "kotlin": {"title": "Transfer.kt", "src": """// a transfer as one MULTI/EXEC batch; each queued command returns a Response
redis.multi().use { tx ->
    val from: Response<Long> = tx.decrBy("acct:a", 3_000)
    val to: Response<Long> = tx.incrBy("acct:b", 3_000)
    val results: List<Any>? = tx.exec()              // both run here, nothing in between
    println("${from.get()} ${to.get()}")             // 7000 3000
}"""},
  "note": "The two versions send the same commands: MULTI, DECRBY, INCRBY and EXEC. On the test Mac, each printed `7000 3000` from balances of 10000 and 0. Each call in the block returns a `Response` that stays empty until `exec()`, because Redis only answered `QUEUED`. `exec()` returns null when a WATCH stopped the batch, so Kotlin types the result as `List<Any>?`. Neither version can read the balance before it decides to debit."
 },
 "worked": {
  "title": "Debit a prepaid card without going below zero",
  "steps": [
   {"say": "Start from the code that loses updates. Two pods can both read 100 and both write. On the test Mac, the race of part 2 left 50 after 80 of payments.",
    "lang": "java",
    "code": "long balance = Long.parseLong(redis.get(key));\nif (balance < amount) return false;\nredis.set(key, String.valueOf(balance - amount));   // another pod may have written since the GET\nreturn true;",
    "alt_lang": "kotlin",
    "alt_code": "val balance = redis.get(key)!!.toLong()\nif (balance < amount) return false\nredis.set(key, (balance - amount).toString())       // another pod may have written since the GET\nreturn true"},
   {"say": "Move the decision into Redis. The script reads, tests and writes inside one command. On the test Mac, a debit of 30 from 20 returned false, and the balance stayed 20.",
    "lang": "java",
    "code": "static final String DEBIT = \"\"\"\n        local b = tonumber(redis.call('GET', KEYS[1]) or '0')\n        if b < tonumber(ARGV[1]) then return 0 end\n        redis.call('DECRBY', KEYS[1], ARGV[1])\n        return 1\n        \"\"\";\nboolean ok = Long.valueOf(1).equals(redis.eval(DEBIT, List.of(key), List.of(String.valueOf(amount))));",
    "alt_lang": "kotlin",
    "alt_code": "val DEBIT = \"\"\"\n    local b = tonumber(redis.call('GET', KEYS[1]) or '0')\n    if b < tonumber(ARGV[1]) then return 0 end\n    redis.call('DECRBY', KEYS[1], ARGV[1])\n    return 1\n\"\"\".trimIndent()\nval ok = redis.eval(DEBIT, listOf(key), listOf(amount.toString())) == 1L"},
   {"say": "On Redis 8.8, the case of one key is one command. INCREX answers the new value and the amount that it applied. An applied amount of 0 means that the debit was refused.",
    "lang": "text",
    "code": "INCREX balance:7 BYINT -3000 LBOUND 0\n1) (integer) 1000      the balance, unchanged\n2) (integer) 0         applied: nothing"},
   {"say": "Choose by the shape of the decision. One key on Redis 8.8: INCREX. Several keys: a script with EVALSHA, loaded again on NOSCRIPT. Logic that must stay in your program and rarely clashes: WATCH with a retry loop. The lab builds the last two for a transfer.",
    "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "A transfer with WATCH, the same transfer in Lua, and a pipelined bulk load",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/java/sfz/txn/l06/WatchTransfer.java",
            "labs/redis/src/main/kotlin/sfz/txn/l06/ScriptedLedger.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.txn.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 failed: 5 in `WatchTransferTest` and 6 in `ScriptedLedgerTest`.",
   "In `WatchTransfer.java`, write `transfer`: a loop of attempts with `redis.transaction(false)`, `watch`, a read, `multi`, two queued commands and `exec`.",
   "Read the test whose hook spends 8,000 cents from another client after your read. Your transfer must retry once.",
   "In `ScriptedLedger.kt`, write the `TRANSFER` script, `transfer` with `evalsha` and a NOSCRIPT reload, and `openAccounts` with one pipeline.",
   "Run all 11 tests. The two tests with 50 threads check that 2,000 transfers keep the total and never overdraw."
  ],
  "hints": [
   "Before `tx.multi()`, `tx.get(from).get()` returns the value at once. Read a missing balance as 0.",
   "`tx.exec()` returns null when the watched key changed. Then go round the loop again.",
   "Script numbers come back to Jedis as `Long`, so compare the result with `1L`. On `JedisNoScriptException`, call `redis.scriptLoad(TRANSFER)` and retry once."
  ],
  "done_when": "All 11 tests in `sfz.txn.l06` pass."
 },
 "drill": {
  "title": "The WATCH retry loop from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `transfer(from, to, amount)` with the Jedis `RedisClient`. WATCH the source, read it, refuse an overdraft, queue DECRBY and INCRBY in MULTI, and retry when EXEC returns null. Then compare. Which key did you watch, and why only that one?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Serial execution runs each transaction to its end on one thread, so it needs no locks and has no deadlocks. Each transaction must arrive complete.",
  "Redis runs each command alone, but a GET and a SET from your code are two transactions, and an update can be lost between them.",
  "MULTI/EXEC runs a batch with nothing in between. It cannot branch on a read, and a command that fails at run time fails alone.",
  "WATCH makes EXEC run nothing if the key changed since the read. A Lua script runs the full decision as one command.",
  "A pipeline saves round trips and is not a transaction. Redis Cluster refuses a command whose keys are in different slots."
 ],
 "quiz": [
  {"q": "A wallet service debits with `GET`, a check in Java, and `SET`, all in one pipeline. Is the debit safe?",
   "options": ["Yes: the commands of a pipeline run together",
               "No: other clients can run between them, and the SET cannot use the GET reply",
               "Yes, if the pipeline holds fewer than 10,000 commands",
               "No: Redis refuses a GET and a SET in one pipeline"],
   "answer": 1,
   "why": "The Redis docs say that other clients' commands can run between pipelined commands. The client also sends the SET before the reply of the GET comes back, so the check cannot use it. Use a script or INCREX for the debit."},
  {"q": "A MULTI batch holds DECRBY on `acct:a`, INCR on a key that holds text, and INCRBY on `acct:b`. What does EXEC do?",
   "options": ["It runs nothing, because one command is wrong",
               "It runs the DECRBY and the INCRBY, and the INCR fails alone",
               "It runs the three commands, then undoes all of them",
               "It runs the DECRBY, then stops"],
   "answer": 1,
   "why": "On the test Mac, EXEC printed 7000, an error, and 3000. A command that fails at run time fails alone, and Redis has no rollback. Only an error that Redis sees while it queues, such as a wrong number of arguments, gives EXECABORT and runs nothing."},
  {"q": "Terminal 1 runs `WATCH balance:7` and `GET balance:7`. Terminal 2 then debits the balance. Terminal 1 sends MULTI, a DECRBY and EXEC. What happens?",
   "options": ["The DECRBY waits until terminal 2 is done",
               "EXEC answers nil, and the DECRBY does not run",
               "EXEC runs the DECRBY on the new balance",
               "EXEC fails with EXECABORT"],
   "answer": 1,
   "why": "On the test Mac, EXEC printed `(nil)`, and the balance stayed at the value of terminal 2. Nobody waits in WATCH: the code of terminal 1 reads again and decides again."},
  {"q": "A service calls `EVALSHA` for its transfer script, and after a failover it gets `NOSCRIPT`. What must the code do?",
   "options": ["Retry the same EVALSHA until it works",
               "Load the script again with SCRIPT LOAD, and retry once",
               "Switch to WATCH for good",
               "Restart Redis"],
   "answer": 1,
   "why": "The docs say that the script cache is lost at a restart, a failover and SCRIPT FLUSH. On the test Mac, EVALSHA after SCRIPT FLUSH failed with NOSCRIPT. The lab test of `ScriptedLedger` flushes the cache and checks the reload."},
  {"q": "Why does Redis need no deadlock detector, also for scripts that touch several keys?",
   "options": ["No transaction waits while it holds something, so no cycle of waits can form",
               "It runs a detector after a timeout of 1 second",
               "A failover breaks each deadlock",
               "Its keys are too small to lock"],
   "answer": 0,
   "why": "A deadlock is a cycle of transactions that each wait for a lock that another holds. The one thread runs each command, batch or script to its end before the next, so nothing waits while it holds a lock. The cost moved: a slow script makes each client wait.",
   "from": "txn-05"}
 ],
 "terms": [
  {"term": "Serial execution", "plain": "Running transactions one at a time on one thread, so no locks or conflict checks are needed."},
  {"term": "Stored procedure", "plain": "A full transaction sent to the database as code that it runs to the end. In Redis, a Lua script or a function."},
  {"term": "MULTI/EXEC", "plain": "Queue commands after MULTI, then run them all at EXEC with nothing in between. There is no rollback."},
  {"term": "WATCH", "plain": "Makes the next EXEC on this connection run nothing if a watched key was written in the meantime."},
  {"term": "Check-and-set", "plain": "Read, decide, and write only if nothing changed since the read, in a loop that tries again."},
  {"term": "Pipelining", "plain": "Sending many commands without a wait for each reply, then reading all the replies."},
  {"term": "Hash slot", "plain": "One of the 16,384 parts of the keys of Redis Cluster. A multi-key command needs all its keys in one slot."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to protect a wallet debit (check the balance, then subtract) with MULTI/EXEC, \"so that it is a transaction\". Explain why that is not enough and what to use.",
  "answer": "MULTI/EXEC runs the queued commands with nothing in between, but a GET inside it only answers QUEUED. The value comes back after EXEC, so the batch cannot decide whether to subtract. It also does not roll back: a command that fails at run time fails alone. The check needs the read, the test and the write with nothing in between. On Redis 8.8, one key with a floor is one command: `INCREX key BYINT -amount LBOUND 0`. For more keys, a short Lua script with EVALSHA does it, loaded again on NOSCRIPT. WATCH with a retry loop also works, and it retries when other clients write the same key."
 },
 "deeper": {
  "minutes": 10,
  "body": "How scripts reach replicas: the Redis docs on scripting say that since Redis 5.0, Redis copies the effects of a script by default. Replicas get the write commands that it produced, not the script. Redis 7.0 removed the old mode that sent the script itself.\n\nA script that runs too long: the docs say that `SCRIPT KILL` can stop a long script only if it did not write yet. A script that wrote must run to its end, or the server must stop. That is one more reason to keep each script short.\n\nWhy H-Store chose one thread: the paper explains why an engine on one thread with data in memory drops dynamic locking. It also drops the latches of shared data structures. It also reports one classic system that spent about 2/3 of its time inside its logging system."
 },
 "sources": [
  {"title": "Transactions (Redis docs)", "url": TXN},
  {"title": "Scripting with Lua (Redis docs)", "url": EVAL},
  {"title": "Pipelining (Redis docs)", "url": PIPE},
  {"title": "Redis Cluster specification", "url": CLUSTER},
  {"title": "Stonebraker et al.: The End of an Architectural Era (It's Time for a Complete Rewrite), VLDB 2007", "url": HSTORE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/txn06_stage.py), added by another agent
from txn06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
