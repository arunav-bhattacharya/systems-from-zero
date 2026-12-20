"""Lesson cache-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache09.py

The running example: the payment notes of the lesson on idempotency keys (`idem:k-7f3a`, `payment:981`) in one Redis,
and what each copy keeps after a crash. Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max, Redis 8.10.3 in Docker) or from a source that the text names. The runs are listed in
brief/retrofit/cache-09.md. This lesson is a pairs lesson: each Java sample has its Kotlin twin. No stage.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, bars, figure

read = lambda p: (ROOT / p).read_text()
D = "labs/redis/src/demo/"
SNAP_J, SNAP_K = D + "java/sfz/cache/l09/demo/SnapshotDemo.java", D + "kotlin/sfz/cache/l09/demo/SnapshotDemo.kt"
SOL_K = "labs/redis/src/solution/kotlin/sfz/cache/l09/ReplicationBacklog.kt"
PERSIST = "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"
REPL = "https://redis.io/docs/latest/operate/oss_and_stack/management/replication/"
SENT = "https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/"
WAIT = "https://redis.io/docs/latest/commands/wait/"


def cli(title, src):
    """The lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def span(path, start, stop):
    """The lines of a lab file from the first line that contains `start` to the next line that contains `stop`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if stop in lines[k])
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


# ------------------------------------------------------------------ part 1
S0 = """A Redis with no copy on disk forgets each write when its process dies. Find out which copy your Redis keeps, and how far behind memory that copy is.

The payment notes of the lesson on idempotency keys live in the memory of Redis. Redis answers OK when a change is in memory. A process dies for many reasons: an upgrade, a reboot, the OOM killer. The new process starts with only what a copy on disk gives it. Each retry of the next 24 hours then finds no note and charges again.

Redis has three copies, and each one trails memory:

1. A snapshot: a file of all keys at one moment, `dump.rdb`.
2. The append-only file: a log of each change.
3. A replica: a second server that follows each change.

A crash loses the changes that no copy holds yet. That gap is the model of this lesson.

The lab Redis has the default settings. On the test Mac, `CONFIG GET save` printed `3600 1 300 100 60 10000`. These are three rules of seconds and changed keys. Redis takes a snapshot after an hour if 1 key changed, after 5 minutes if 100 changed, and after a minute if 10,000 changed. `INFO persistence` printed `aof_enabled:0`, so no log.

The box wrote `payment:981`, killed the process with `SIGKILL`, and started it again. `GET` printed `(nil)`. Redis said OK and then lost the write, because no snapshot held it yet. After `BGSAVE` and the same kill, `GET` printed `"approved"`, and the log said `Done loading RDB, keys loaded: 1`.

For a cache, the loss is fine: the cache fills again from the database. For payment notes, it is not.

Next action: run the box, and write the reply of the first `GET` before you send it."""


def killed(saved):
    def draw(s, x, y):
        s.card(x + 10, y, 300, 46, "SET payment:981" if not saved else "SET, then BGSAVE", "sky", sub="OK")
        s.card(x + 10, y + 70, 300, 46, "kill -9, start", "stone", sub="memory is empty")
        if saved:
            s.card(x + 70, y + 140, 180, 46, "\"approved\"", "mint", sub="loaded from dump.rdb")
        else:
            s.card(x + 70, y + 140, 180, 46, "(nil)", "acc", sub="no copy held it")
        s.line(x + 160, y + 50, x + 160, y + 66, "ln", True)
        s.line(x + 160, y + 120, x + 160, y + 136, "ln", True)
    return draw


L0 = ("Two versions of one kill. Without a snapshot, the SET gets OK, the process is killed and starts empty, and GET "
      "returns nil. With BGSAVE after the SET, the restart loads dump.rdb and GET returns approved.")
V0 = [("No snapshot yet", killed(False)), ("After BGSAVE", killed(True))]
FIG0 = figure(
    "The kill erased the SET that no snapshot held",
    "The key `payment:981` in the lab Redis with the default settings, killed with `SIGKILL` after each SET.",
    compare(L0, 190, *V0), compare(L0, 190, *V0, wide=False),
    "Box 1 on the test Mac: `(nil)` after the first kill, `\"approved\"` after `BGSAVE` and the second kill.")

TRY0 = cli("at the redis-cli prompt, and in a second terminal", """
CONFIG GET save
SET payment:981 approved
INFO persistence
# second terminal, from labs:
#   docker compose -f env/redis.yml kill -s KILL redis
#   docker compose -f env/redis.yml start redis
GET payment:981
SET payment:981 approved
BGSAVE
# kill and start again, then reconnect
GET payment:981
""")

# ------------------------------------------------------------------ part 2 (the video "rdb-aof" sits here)
S1 = """Use `BGSAVE`, not `SAVE`. `SAVE` writes the file on the one thread that runs the commands, so each client waits. `BGSAVE` forks a child that writes the file while the parent serves.

On the test Mac, `SnapshotDemo` loaded 1,000,000 payments (95 MB). A second thread changed random payments while the main thread took a snapshot. During `SAVE`, which took 401 to 486 ms in six runs, only 5 to 8 updates got through. The slowest one waited 398 to 482 ms, as long as the save. During `BGSAVE`, 726 to 1,183 updates got through, and the slowest waited 2 to 20 ms.

How does the child see one moment while the parent changes keys? The lesson on copy-on-write gave the answer:

1. `fork()` copies the page table of the process, not its memory. Parent and child share each page.
2. When the parent writes a page, the kernel first copies that one page for the parent.
3. The child still sees each page as it was at the fork, and writes all keys to a temporary file.
4. When the file is complete, it replaces `dump.rdb`. The docs say this is an atomic `rename`, so a crash leaves the old file, never half of a new one.

Picture the recipe binder of the kitchen in that lesson. Nobody copies the binder. A cook who changes a page gets a copy of that one page, and the photographer of the binder sees the old page.

Two costs stay with the parent. The fork itself stops the main thread: `latest_fork_usec` gave 0.9 to 1.2 ms for 95 MB. The docs warn that a fork of a very big dataset on a slow CPU can stop clients for up to a second. And each page that the parent changes is copied: `rdb_last_cow_size` gave 9.0 to 11.9 MB in these runs. Leave memory for those copies above `maxmemory`.

A snapshot is only as new as its fork. With the default rules, a busy server loses up to a minute, and a quiet one up to an hour.

Next action: run `SnapshotDemo`, and compare the slowest update of `SAVE` and of `BGSAVE`."""


def fig1(wide):
    return bars([("SAVE", 482, "398 to 482 ms", "rose"), ("BGSAVE", 20, "2 to 20 ms", "mint")], 500,
                "Bars of the slowest update during each snapshot, in six runs. During SAVE it waited 398 to 482 ms, as "
                "long as the save. During BGSAVE it waited 2 to 20 ms.", 0, wide=wide)


FIG1 = figure(
    "An update waits for SAVE, not for BGSAVE",
    "The slowest update of a second thread while each snapshot of 1,000,000 payments ran. Each bar is the worst of six runs.",
    fig1(True), fig1(False),
    "`SnapshotDemo` on the test Mac, three Java and three Kotlin runs. The fork took 0.9 to 1.2 ms.")

TRY1 = {"lang": "java", "title": "SnapshotDemo.java", "src": read(SNAP_J), "file": SNAP_J,
        "run": "./gradlew :redis:demo -Pmain=sfz.cache.l09.demo.SnapshotDemo",
        "alt": {"lang": "kotlin", "title": "SnapshotDemo.kt", "src": read(SNAP_K), "file": SNAP_K,
                "run": "./gradlew :redis:demo -Pmain=sfz.cache.l09.demo.SnapshotDemoKt"}}

# ------------------------------------------------------------------ part 3
S2 = """Turn on the append-only file to lose less than a snapshot. Then choose `appendfsync` by the crash that you expect: a dead process or a dead machine.

With `appendonly yes`, Redis appends each command that changes data to a log, in the format of the Redis protocol. At start, it runs the log again from the top. Picture the café notebook again: each change goes on the next line, and a wiped board is rebuilt from it.

A write to a file is not yet on the disk. The lesson on the page cache gave the two steps. `write()` puts the bytes in the page cache of the kernel and returns. `fsync()` waits until the disk holds them. Redis calls `write()` on the log before it sends the replies. The setting `appendfsync` decides when it calls `fsync()`:

| `appendfsync` | fsync | machine dies (docs) |
|---|---|---|
| `always` | before the replies | nothing lost |
| `everysec`, the default | once a second, on a thread | about 1 second |
| `no` | when the kernel decides | Linux: about 30 seconds |

If only the process dies, the kernel still holds the page cache and writes it later. On the test Mac, a loop of `INCR` ran for 3 seconds, and then the process got `SIGKILL`. With `everysec`, the last reply and the counter after the restart were equal in each of three runs: `84849` and `84849`, for example. With no log and no snapshot, the counter came back empty. With `always`, the loop got only 12,162 to 13,126 replies, and the counter was one higher than the last reply. Redis applied and logged one write whose reply never arrived.

The log grows with each change. The box made a 3,609,521 byte increment file for one counter. `BGREWRITEAOF` forks a child that writes the current data as a new base file. After it, the base file had 117 bytes and the increment file 0. Redis does this by itself when the log doubles past 64 MB, the defaults printed by `CONFIG GET`.

Next action: run the box, and compare the last reply with the counter after the kill."""


def fig2(wide):
    return bars([("everysec", 84849, "84,849", "mint"), ("always", 12328, "12,328", "rose")], 90000,
                "Bars of the writes that Redis answered in 3 seconds. With appendfsync everysec, 84,849. With always, "
                "12,328, because each turn waits for the disk.", 1, wide=wide)


FIG2 = figure(
    "Waiting for the disk cut writes to one seventh",
    "Replies to a loop of INCR in 3 seconds, the middle run of three for each setting. No setting lost an answered write.",
    fig2(True), fig2(False),
    "The box on the test Mac. everysec: 84,812 to 97,554 replies; always: 12,162 to 13,126. Docker on a laptop SSD.")

TRY2 = cli("in a terminal", """
docker run -d --name sfz-aof -m 128m redis:8.10.3 redis-server --appendonly yes --appendfsync everysec
docker exec -d sfz-aof sh -c 'redis-cli -r 1000000 INCR payments:settled > /tmp/acks.txt'
sleep 3; docker kill -s KILL sfz-aof; docker start sfz-aof; sleep 1
docker exec sfz-aof sh -c 'tail -n 1 /tmp/acks.txt; redis-cli GET payments:settled'
docker exec sfz-aof sh -c 'ls -l /data/appendonlydir; cat /data/appendonlydir/appendonly.aof.manifest'
docker exec sfz-aof redis-cli BGREWRITEAOF; sleep 1
docker exec sfz-aof sh -c 'ls -l /data/appendonlydir; cat /data/appendonlydir/appendonly.aof.manifest'
docker rm -f sfz-aof
""")

# ------------------------------------------------------------------ part 4
S3 = """Add a replica for the day the machine is gone. After a short break, it gets only the bytes that it missed. After a long one, it gets a full copy.

`replicaof primary 6379` turns a Redis into a replica: a read-only copy that follows the primary. The first copy is a snapshot. The child of a fork sends it over the network (`repl-diskless-sync` printed `yes`). After that, the primary sends each write as a stream. It does not wait for the replica, so replication is asynchronous: the replica is always a little behind.

Each primary has a replication ID, a random name of 40 characters for its history. Its offset counts each byte of the stream. The docs say that one ID and one offset name one exact version of the data. Picture the second café with its own copy of the notebook, and a bookmark at the last line that it copied.

The primary keeps the newest bytes of the stream in memory: the backlog, 1 MB by default. A replica that comes back sends `PSYNC <ID> <offset>`. If the ID matches and the bytes after that offset are still in the backlog, it gets only those bytes. If not, it gets a full resync: a new fork and all the data again.

On the test Mac, the box froze the replica, cut its link, and wrote. After 100 writes, the primary logged `Partial resynchronization request ... accepted. Sending 4412 bytes of backlog`. After 20,000 longer writes, it logged `Unable to partial resync ... for lack of backlog`, then a full resync. `INFO stats` showed `sync_full:2`, `sync_partial_ok:1` and `sync_partial_err:1`.

Size the backlog as the rate of the stream times the longest break that you want to survive. At 2 MB a second, 60 seconds needs 120 MB.

Next action: run the short break of the box, and find the line `accepted` in the log."""


def fig3(wide):
    return sequence(
        "Sequence with a replica and a primary. The replica is paused while the primary takes 100 writes. It sends PSYNC "
        "with the ID and offset 479, and the primary sends 4,412 bytes from the backlog. Later the replica misses 20,000 "
        "writes, sends PSYNC with offset 6475, and the primary answers with a full resync because the backlog does not "
        "reach back that far.",
        [("Replica", "sky"), ("Primary", "butter")],
        [("note", 0, ("paused: 100 writes missed", "100 writes missed"), "stone"),
         ("call", 0, 1, ("PSYNC <id> 479", "PSYNC <id> 479")),
         ("reply", 1, 0, ("+CONTINUE, 4,412 bytes", "4,412 bytes")),
         ("note", 0, ("paused: 20,000 writes missed", "20,000 missed"), "stone"),
         ("call", 0, 1, ("PSYNC <id> 6475", "PSYNC <id> 6475")),
         ("reply*", 1, 0, ("+FULLRESYNC: a whole snapshot", "FULLRESYNC"))],
        wide=wide)


FIG3 = figure(
    "A short gap gets bytes, a long gap a snapshot",
    "One replica that loses its link two times, from the top to the bottom. The backlog holds the newest 1 MB.",
    fig3(True), fig3(False),
    "The log of the primary in box 4 on the test Mac. The offsets and byte counts change a little between runs.")

TRY3 = cli("from the labs folder", """
alias ha='docker compose -f env/redis-ha.yml'
ha up -d --wait
ha exec primary redis-cli INFO replication
ha exec primary redis-cli SET payment:981 approved
ha exec replica redis-cli GET payment:981
ha exec replica redis-cli SET payment:982 approved
ha pause replica
ha exec primary redis-cli CLIENT KILL TYPE replica
ha exec primary redis-cli EVAL "for i=1,100 do redis.call('SET','payment:'..i,'approved') end return 100" 0
ha unpause replica; sleep 2
ha logs primary | grep -i resync
# the long break: pause and CLIENT KILL again, then
ha exec primary redis-cli EVAL "for i=1,20000 do redis.call('SET','payment:'..i,'approved:EUR:1250:merchant-77') end return 20000" 0
ha unpause replica; sleep 8
ha logs primary | grep -i -E 'resync|backlog'
ha exec primary redis-cli INFO stats | grep sync_
""")

# ------------------------------------------------------------------ part 5
S4 = """Count the replicas that hold a write with `WAIT`, and let three Sentinels promote a replica when the primary dies. Neither one makes a failover lose nothing.

The hole is simple. The primary answers OK and dies before the stream reaches the replica. The replica takes over without the write.

`WAIT 1 500` blocks until 1 replica has the earlier writes of this connection, or until 500 ms pass. It returns the number of replicas. On the test Mac, with the replica frozen, `WAIT 1 1000` returned `0` after 1.05 s, and `GET` still returned `"approved"`. `WAIT` undoes nothing.

And it counts only the writes of its own connection. A `WAIT` from a new `redis-cli` process returned 1 at once, with the replica frozen. The docs say plainly that `WAIT` does not make Redis strongly consistent.

Sentinel promotes a replica. Three `redis-sentinel` processes ping the primary. After `down-after-milliseconds` with no good reply (3,000 in the lab), one Sentinel marks it `+sdown`. When the quorum agrees (2 of 3 here), it is `+odown`. The docs say that the failover itself needs the vote of a majority of the Sentinels. So the side of a network split with one Sentinel promotes nothing.

On the test Mac, the box froze the primary. In three runs, `+sdown` came 3.3 to 3.9 seconds after the pause, and `+switch-master` 4.6 to 5.1 seconds after it. `SENTINEL get-master-addr-by-name payments` then answered `replica` and `6379`. When the old primary came back, the Sentinels made it a replica of the new one. The new primary showed the old ID as `master_replid2`, so other replicas can continue with a partial resync.

So a program asks a Sentinel for the address of the primary, and asks again when its connections fail. The last defence for payments lives outside Redis: the key at the payment provider, or the database.

Next action: run the box, and time `+switch-master` against the pause."""


def fig4(wide):
    return sequence(
        "Sequence with four parties. The primary is paused at 0 s. The Sentinels mark it sdown at 3.3 to 3.9 s and odown "
        "with quorum 3 of 2. They promote the replica, and switch-master comes at 4.6 to 5.1 s. A client asks a Sentinel "
        "for the primary and gets replica 6379.",
        [("Primary", "butter"), (("Sentinels", "Watch"), "lilac"), ("Replica", "sky"), ("Client", "stone")],
        [("note", 0, ("paused at 0 s", "paused, 0 s"), "stone"),
         ("call", 1, 0, ("PING, no reply", "PING")),
         ("note", 1, ("+sdown at 3.3 to 3.9 s", "+sdown, 3.3 s"), "lilac"),
         ("note", 1, ("+odown, quorum 3/2", "+odown"), "lilac"),
         ("call", 1, 2, ("promote", "promote")),
         ("note", 1, ("+switch-master at 4.6 to 5.1 s", "switch, 4.6 s"), "acc"),
         ("call", 3, 1, ("get-master-addr-by-name", "where is it?")),
         ("reply", 1, 3, ("replica 6379", "replica 6379"))],
        wide=wide)


FIG4 = figure(
    "Sentinel moved the primary 5 s after it froze",
    "The failover of box 5, from the top to the bottom. `down-after-milliseconds` is 3,000 and the quorum is 2.",
    fig4(True), fig4(False),
    "Three runs on the test Mac. The times count from `docker compose pause primary`.")

TRY4 = cli("at the primary prompt, and in a second terminal", """
SET payment:983 approved
WAIT 1 500
# second terminal: docker compose -f env/redis-ha.yml pause replica
SET payment:984 approved
WAIT 1 1000
GET payment:984
# second terminal: unpause replica, pause primary, then
#   docker compose -f env/redis-ha.yml logs -f sentinel-1
#   docker compose -f env/redis-ha.yml exec sentinel-1 redis-cli -p 26379 SENTINEL get-master-addr-by-name payments
""")

# ------------------------------------------------------------------ code from the lab
CMP_J = span(SNAP_J, "long[] save = whileUpdating", "rdb_last_cow_size")
CMP_K = span(SNAP_K, "val save = redis.whileUpdating", "rdb_last_cow_size")
DRILL_K = span(SOL_K, "fun psync(", "only the bytes after its offset") + "}\n"
# The lab has no Java twin of psync: this one was compiled and run against the cases of the Kotlin solution.
DRILL_J = """PsyncReply psync(String replicaReplId, long replicaOffset) {
    boolean sameHistory = replicaReplId.equals(replId)
            || (replicaReplId.equals(replId2) && replicaOffset <= secondOffset);
    boolean inBacklog = replicaOffset >= offset - backlog.length() && replicaOffset <= offset;
    if (!sameHistory || !inBacklog) return new FullResync(replId, offset);
    int missing = (int) (offset - replicaOffset);
    return new Continue(backlog.substring(backlog.length() - missing));
}
"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-09",
 "format": 2,
 "title": "Persistence and replication",
 "minutes": 60,
 "goal": "By the end, you can say what Redis loses when its process dies and when its machine dies. You can also make a replica catch up, and choose the settings for payment notes.",
 "before": [
  {"id": "cache-08", "idea": "The idempotency notes of payments live in Redis, and a lost note lets a retry charge twice."},
  {"id": "os-07", "idea": "After `fork()`, parent and child share pages, and the kernel copies a page only when one of them writes it."},
  {"id": "os-09", "idea": "`write()` puts bytes in the page cache; only `fsync()` waits until the disk holds them."}
 ],
 "warmup": {
  "q": "Redis has `appendonly yes` and `appendfsync everysec`. A script kills the Redis process with `SIGKILL` while writes arrive. The machine keeps running. How many writes that Redis answered are lost?",
  "options": ["About one second of writes", "None", "Each write since the last snapshot", "Only the last write"],
  "answer": 1,
  "why": "Redis calls `write()` on the log before it replies, and the kernel keeps those bytes after the process dies. On the test Mac, the last reply and the counter after the restart were equal in three runs. The one second is what a dead machine can lose."
 },
 "sections": [
  {"h": "What a restart forgets", "body": S0, "figure": FIG0,
   "refs": [{"title": "Redis persistence (Redis docs)", "url": PERSIST, "kind": "docs"}],
   "try": {"title": "Lose a write, then keep it", "minutes": 3,
    "steps": ["From `labs`, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Open its prompt: `docker compose -f env/redis.yml exec redis redis-cli`. Run the first three lines.",
              "In a second terminal, kill the process and start it again. Reconnect and run `GET`.",
              "Run the SET and `BGSAVE`, then kill, start and `GET` again."],
    "code": TRY0,
    "expect": "```text\n1) \"save\"\n2) \"3600 1 300 100 60 10000\"\nOK\n...\nrdb_changes_since_last_save:1\naof_enabled:0\n(nil)\nOK\nBackground saving started\n\"approved\"\n```\n\n`INFO persistence` prints many lines; the two above matter. `docker compose -f env/redis.yml logs redis` shows `Done loading RDB, keys loaded: 1, keys expired: 0.` after the second start."}},
  {"h": "Fork and copy-on-write", "body": S1, "figure": FIG1,
   "refs": [{"title": "Redis persistence: snapshotting (Redis docs)", "url": PERSIST, "kind": "docs"}],
   "try": {"title": "Snapshot with SAVE, then BGSAVE", "minutes": 3,
    "steps": ["Keep Redis from part 1. From `labs`, run the Java or the Kotlin command of the box.",
              "The demo uses port 6379. To use another port, set `REDIS_PORT` before the command.",
              "Write how many updates you expect during `SAVE`. Then read the output."],
    "code": TRY1,
    "expect": "One Java run on the test Mac:\n\n```text\nloaded 1,000,000 payments, used_memory 95 MB\nSAVE:      422 ms; updates done meanwhile:     6; slowest update:   419 ms\nBGSAVE:    498 ms; updates done meanwhile:   866; slowest update:     7 ms\n        fork took 1.1 ms, the child copied 9.5 MB of pages the parent changed meanwhile\n```\n\nThe times change between runs and machines. In six runs, the slowest update during `SAVE` was always about as long as the save. If a save point started a `BGSAVE` by itself, the demo says so and waits."}},
  {"h": "A log, and when it reaches the disk", "body": S2, "figure": FIG2,
   "refs": [{"title": "Redis persistence: append-only file (Redis docs)", "url": PERSIST, "kind": "docs"}],
   "try": {"title": "Kill a Redis that keeps a log", "minutes": 4,
    "steps": ["Run the first four lines in a terminal. They write for 3 seconds, then kill and start Redis.",
              "Compare the two numbers that the fourth line prints.",
              "Run the rest: the folder of the log before and after the rewrite. The last line removes the container.",
              "Run the first four lines again with `--appendfsync always` in place of `everysec`, then remove the container."],
    "code": TRY2,
    "expect": "```text\n97554\n97554\n-rw------- 1 redis redis      89 ... appendonly.aof.1.base.rdb\n-rw------- 1 redis redis 3609521 ... appendonly.aof.1.incr.aof\nfile appendonly.aof.1.base.rdb seq 1 type b\nfile appendonly.aof.1.incr.aof seq 1 type i startoffset 0\nBackground append only file rewriting started\n-rw------- 1 redis redis 117 ... appendonly.aof.2.base.rdb\n-rw------- 1 redis redis   0 ... appendonly.aof.2.incr.aof\n```\n\nYour counts depend on the speed of Docker; the two numbers of line four are equal. With `always`, the counter can be one higher than the last reply."}},
  {"h": "A replica catches up after a break", "body": S3, "figure": FIG3,
   "refs": [{"title": "Redis replication (Redis docs)", "url": REPL, "kind": "docs"}],
   "try": {"title": "Continue, then start over", "minutes": 4,
    "steps": ["From `labs`, start a primary, a replica and three Sentinels with the first two lines.",
              "Run the next four lines: read, write, read on the replica, write on the replica.",
              "Make the short break and read the log of the primary.",
              "Make the long break. Write the log line that you expect, then read it."],
    "code": TRY3,
    "expect": "```text\nrole:master\nconnected_slaves:1\nslave0:ip=replica,port=6379,state=online,offset=14,lag=1,io-thread=0\nrepl_backlog_size:1048576\nOK\napproved\nREADONLY You can't write against a read only replica.\n```\n\nRedis still says master and slave. After the short break: `Partial resynchronization request from replica:6379 accepted. Sending 4412 bytes of backlog starting from offset 479.` After the long one: `Unable to partial resync with replica replica:6379 for lack of backlog (Replica request was: 6475).` and `sync_full:2`, `sync_partial_ok:1`, `sync_partial_err:1`. The first `Full resync` line is the first copy at start. Keep the containers for part 5."}},
  {"h": "WAIT, and Sentinel moves the primary", "body": S4, "figure": FIG4,
   "refs": [{"title": "WAIT (Redis docs)", "url": WAIT, "kind": "docs"},
            {"title": "High availability with Redis Sentinel (Redis docs)", "url": SENT, "kind": "docs"}],
   "try": {"title": "WAIT for a frozen replica, fail over", "minutes": 4,
    "steps": ["Open a prompt on the primary: `docker compose -f env/redis-ha.yml exec primary redis-cli`.",
              "Run the first two lines. In a second terminal, pause the replica. Run the next three lines.",
              "Unpause the replica and pause the primary. Follow the log of `sentinel-1` until `+switch-master`.",
              "Ask a Sentinel for the primary. Then run `docker compose -f env/redis-ha.yml down -v`."],
    "code": TRY4,
    "expect": "```text\nOK\n(integer) 1\nOK\n(integer) 0\n(1.05s)\n\"approved\"\n```\n\nThe Sentinel log shows `+sdown master payments primary 6379`, then `+odown master payments primary 6379 #quorum 3/2` (or 2/2), then `+switch-master payments primary 6379 replica 6379`, about 5 seconds after the pause. The address query answers `\"replica\"` and `\"6379\"`."}}
 ],
 "analogy": "Picture the café whiteboard of the lesson on write-ahead logging, with today's orders on it. A photo of the board is the snapshot. To take it without stopping the staff, the photographer uses the trick of the recipe binder: a page that somebody changes is copied first.\n\nThe notebook by the door is the append-only file. A second café copies each line of the notebook and keeps a bookmark at the last line: the replica and its offset. The picture breaks at the bookmark. A café that lost its place can ask. A replica whose bytes left the backlog must start again from a new photo.",
 "in_your_world": "Run `INFO persistence` on a Redis that you own, and read `aof_enabled` and `rdb_last_bgsave_status`. Run `INFO replication`, and read `connected_slaves`. For each setting, name the crash it survives. A Redis used only as a cache can keep no copy. A Redis that holds keys of payments needs the log, a replica, and a check at the payment provider.",
 "mistake": "The usual mistake is to think that `appendonly yes` means no loss. It means no loss when the process dies. With `everysec`, a dead machine can lose about a second, and a failover can lose the writes that the replica did not get yet. Name the crash, then choose the setting.",
 "compare": {
  "title": "SAVE and BGSAVE in SnapshotDemo, in Java and Kotlin",
  "java": {"title": "SnapshotDemo.java", "src": CMP_J},
  "kotlin": {"title": "SnapshotDemo.kt", "src": CMP_K},
  "note": "Jedis has no method for `SAVE` here, so both send it with `executeCommand`. `BGSAVE` answers when the fork is done, so both poll `rdb_bgsave_in_progress` until the child ends. Then they read `latest_fork_usec` from the stats section and `rdb_last_cow_size` from the persistence section. Kotlin returns a small class from `whileUpdating`; Java returns an array of three numbers."
 },
 "worked": {
  "title": "Choose the settings for payment notes",
  "steps": [
   {"say": "Name the failures and what each may cost. A dead process: nothing lost. A dead machine: about a second. A failover: the writes that the replica did not get yet. The provider checks the key and catches a repeat.", "lang": "text",
    "code": "process dies     -> appendonly yes\nmachine dies     -> appendfsync everysec (about 1 s)\nmachine is gone  -> a replica\nprimary freezes  -> three Sentinels"},
   {"say": "Write the settings of the primary. Keep snapshots too: one compact file to copy off the machine.", "lang": "text",
    "code": "appendonly yes\nappendfsync everysec\nsave 3600 1 300 100 60 10000\nmin-replicas-to-write 1\nmin-replicas-max-lag 10"},
   {"say": "Size the backlog. Measure the stream rate as the growth of `master_repl_offset` in a second. At 2 MB a second, a break of 60 seconds needs 120 MB.", "lang": "text",
    "code": "repl-backlog-size 128mb    # 2 MB/s x 60 s, rounded up"},
   {"say": "Run three Sentinels on three machines with the same lines. The quorum of 2 marks the primary down; the failover needs a majority of the three.", "lang": "text",
    "code": "sentinel monitor payments 10.0.1.10 6379 2\nsentinel down-after-milliseconds payments 5000\nsentinel failover-timeout payments 60000"}
  ]
 },
 "lab": {
  "title": "Measure a crash, then model the backlog",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/java/sfz/cache/l09/CrashProbe.java", "labs/redis/src/main/kotlin/sfz/cache/l09/ReplicationBacklog.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 17 failed: 9 in `ReplicationBacklogTest` and 8 in `CrashProbeTest`.",
   "In `ReplicationBacklog.kt`, write `feed`: add the length to the offset, append the bytes, keep the last `capacity`.",
   "Write `psync` from its comment, then `promote`. Run until the 9 backlog tests pass.",
   "In `CrashProbe.java`, write `write`, `count` and `persistenceStat`, then `snapshot` and `writeThenCrash`.",
   "Run all 17 tests. The names of the three log tests are the table of part 3."
  ],
  "hints": [
   "The oldest byte in the backlog has offset `offset - backlogLength + 1`. A replica at offset r can continue when `r >= offset - backlogLength` and `r <= offset`.",
   "The missing bytes are the last `offset - replicaOffset` characters of the backlog.",
   "`redis.info(\"persistence\")` returns lines like `rdb_bgsave_in_progress:0`, separated by `\\r\\n`."
  ],
  "done_when": "All 17 tests in `sfz.cache.l09` pass."
 },
 "drill": {
  "title": "The PSYNC decision from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `psync(replicaReplId, replicaOffset)` for a primary with `replId`, `replId2`, `secondOffset`, `offset` and a `backlog`. Return the missing bytes or a full resync. Then name the two cases that force a full resync.",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Memory is the only live copy. A snapshot, the log and a replica each trail it, and a crash loses what no copy holds.",
  "`BGSAVE` forks: copy-on-write gives the child one moment while the parent serves. The cost is the fork and the copied pages.",
  "The log reaches the kernel before the reply, so a dead process loses nothing. A dead machine loses about a second with `everysec`.",
  "A replica that comes back sends `PSYNC <ID> <offset>`: if the gap is in the backlog, it gets the bytes; if not, a full copy.",
  "`WAIT` counts replicas and undoes nothing. Sentinel promotes a replica with a majority, and a failover can still lose answered writes."
 ],
 "quiz": [
  {"q": "A Redis with the default snapshot rules and no log takes 50 writes a minute. The process is killed. What is the most that it can lose?",
   "options": ["Nothing, because snapshots are on", "About the last second", "About 5 minutes of writes", "Up to an hour of writes"],
   "answer": 2,
   "why": "At 50 writes a minute, the rule `300 100` fires first: 5 minutes and 250 changed keys. A kill just before the next snapshot loses about 5 minutes. The hour applies to a quieter server."},
  {"q": "The machine loses power. Redis had `appendonly yes` and `appendfsync everysec`. What is lost?",
   "options": ["About the last second of answered writes", "Nothing", "Each write since the last rewrite", "Only writes that Redis never answered"],
   "answer": 0,
   "why": "The page cache is in RAM, and a power cut wipes it. Only what the background thread passed through `fsync()` survives, up to about a second ago, as the Redis docs say."},
  {"q": "A replica was cut off for 3 minutes. The stream is 2 MB a second, and the backlog is the default 1 MB. What occurs when it comes back?",
   "options": ["A partial resync with the last 1 MB", "The replica stays cut off until a person runs REPLICAOF",
               "A full resync, because the gap is about 360 MB", "A partial resync, because the ID matches"],
   "answer": 2,
   "why": "A partial resync needs the same history and each missing byte in the backlog. 3 minutes at 2 MB a second is about 360 MB. Redis never applies half a gap."},
  {"q": "A program sends `SET payment:42 approved`, then `WAIT 1 500` on the same connection. WAIT returns 0. What is true?",
   "options": ["The SET was undone", "The SET waits for a replica", "The primary refuses writes now",
               "The SET is on the primary and readable; no replica confirmed it yet"],
   "answer": 3,
   "why": "WAIT only counts. On the test Mac, the payment was still readable after WAIT returned 0. Refusing writes is the setting `min-replicas-to-write`."},
  {"q": "A program reads from a replica. A key's TTL ended 10 ms ago, and the DEL from the primary did not arrive yet. What does `GET` on the replica return?",
   "options": ["The old value, until the DEL arrives", "nil: the replica hides the key, and the primary deletes it",
               "An error", "nil, and the replica sends a DEL to the primary"],
   "answer": 1,
   "why": "The replication docs say that a replica does not expire keys itself; the primary sends a DEL. For reads, the replica uses its own clock and reports the expired key as missing.",
   "from": "cache-05"}
 ],
 "terms": [
  {"term": "RDB snapshot", "plain": "A compact file, `dump.rdb`, with all the data of Redis at one moment. A forked child writes it."},
  {"term": "Append-only file", "plain": "A log of each command that changed data, run again at start. Since Redis 7.0, a base file, increment files and a manifest."},
  {"term": "appendfsync", "plain": "The setting that says when Redis calls `fsync()` on the log: always, everysec or no."},
  {"term": "Replica", "plain": "A read-only copy of a Redis server that follows each change of the primary, a little behind."},
  {"term": "Replication backlog", "plain": "The newest bytes of the stream in the memory of the primary, so a replica that comes back gets only what it missed."},
  {"term": "Sentinel", "plain": "A process that watches a primary and, with a majority of the other Sentinels, promotes a replica."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our Redis has the append-only file on, so payment notes cannot be lost.\" Explain when they can still be lost.",
  "answer": "Redis gives each change to the kernel before it replies, so a dead process loses nothing. That part is true. With `everysec`, the disk gets the log once a second, so a dead machine can lose about a second; `always` closes that at a large cost in speed. A replica protects against a lost machine, but it is behind, so a failover can lose the writes that it did not get. `WAIT` narrows that and undoes nothing. The last check belongs at the payment provider."
 },
 "deeper": {
  "minutes": 10,
  "body": "Online backups: since Redis 8.10, the `BACKUP` commands produce a base file, an increment file and a manifest to copy. Writes do not stop. `preload-file aof:<manifest>` loads such a backup at start. Not run for this lesson; see the persistence docs.\n\nA cut-off log: if the machine dies in the middle of a write, the last command of the log can be cut. The docs say that Redis drops it with the default `aof-load-truncated yes`. Damage in the middle of the file stops the start, and `redis-check-aof` shows where.\n\nA primary with no persistence and an automatic restart is a trap. The docs describe how it starts empty, and its replicas copy the empty data."
 },
 "sources": [
  {"title": "Redis persistence (Redis docs)", "url": PERSIST},
  {"title": "Redis replication (Redis docs)", "url": REPL},
  {"title": "High availability with Redis Sentinel (Redis docs)", "url": SENT},
  {"title": "WAIT (Redis docs)", "url": WAIT}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cache09_stage.py), added by another agent
from cache09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cache-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
