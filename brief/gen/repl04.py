"""Lesson repl-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl04.py

The running example: the payments database of the course on a real PostgreSQL 18.7 primary and standby
(labs/env/postgres-ha.yml), with the restore server of its pitr profile. The lab is a model in Kotlin
(labs/sql/src/main/kotlin/sfz/repl/l04). Each number comes from a run on the test Mac or from a source that the
text names: see brief/retrofit/repl-04.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def block(path, start, end):
    return textwrap.dedent("\n".join(read(path).splitlines()[start - 1:end])) + "\n"


def sql(src):
    return textwrap.dedent(src).strip() + "\n"


SOLUTION = f"{lab}/solution/kotlin/sfz/repl/l04/Streaming.kt"
PG = "https://www.postgresql.org/docs/18/"
HA = "docker compose -f env/postgres-ha.yml"
PITR = "docker compose -f env/postgres-ha.yml --profile pitr"

# ------------------------------------------------------------------ part 1 (the video "pg-replication" sits here)
S0 = """A PostgreSQL standby is a copy of the data folder of the primary that never ends its crash recovery. It reads the WAL of the primary as the primary writes it, and replays each record onto the same pages.

The lesson on write-ahead logging showed crash recovery: after a crash, the server replays the WAL from the last checkpoint. A standby does the same without a stop. That is also why it is a copy byte for byte: the same pages, the same row positions, the same major version.

One command builds it. `pg_basebackup -R` copies the running primary over the network, with the WAL written during the copy. The `-R` option writes `standby.signal` and the connection to the primary into the new folder. In the containers of this lesson, the standby also uses `-S standby1`, a replication slot (part 3). On the test Mac, `postgresql.auto.conf` of the standby held `primary_conninfo` and `primary_slot_name = 'standby1'`.

Three processes do the work:

1. The walsender on the primary sends each new WAL record.
2. The walreceiver on the standby writes it to the disk of the standby and flushes it.
3. The startup process replays it.

`pg_stat_replication` on the primary shows each step as a log position (LSN): `sent_lsn`, `write_lsn`, `flush_lsn` and `replay_lsn`. A query on the standby sees only what is replayed.

The box pauses replay and inserts 1,000 refunds on the primary. On the test Mac, `sent_lsn` and `flush_lsn` were both `0/40BFB10`, and `replay_lsn` was `0/408FBA8`: 196,456 bytes behind. A count on the standby said 7. After `pg_wal_replay_resume()`, the count one second later said 1,007. The WAL was already on its disk.

A standby refuses each write. An INSERT on it gave `cannot execute INSERT in a read-only transaction`.

Next action: run the box, and predict the count on the standby while replay is paused."""

def fig0(wide):
    return sequence(
        "Sequence with three parties: the walsender of the primary sends the WAL of 1,000 refunds, and the walreceiver "
        "of the standby flushes it to 0/40BFB10. The startup process is paused at 0/408FBA8, 196,456 bytes behind, so "
        "a count says 7. After the resume, it replays the WAL from its disk, and the count says 1,007.",
        [(("Primary: walsender", "walsender"), "lilac"), (("Standby: walreceiver", "walreceiver"), "lilac"),
         (("Standby: startup", "startup"), "lilac")],
        [("call", 0, 1, ("WAL of 1,000 refunds", "WAL")), ("reply", 1, 0, ("flushed to 0/40BFB10", "flushed")),
         ("note", 2, ("paused: 196,456 bytes behind", "196 KB behind"), "acc", ("a count says 7", "count 7")),
         ("call", 1, 2, ("resume: WAL from the disk", "resume")),
         ("note", 2, ("replayed: count 1,007", "count 1,007"), "lilac")], wide=wide)

FIG0 = figure(
    "The WAL reached the standby; the rows did not",
    "The three processes of streaming replication, from the top to the bottom, with replay paused.",
    fig0(True), fig0(False),
    "The box on the test Mac, PostgreSQL 18.7. Positions are from `pg_stat_replication` on the primary.")

TRY0 = {"lang": "postgresql", "title": "psql on the primary and on the standby", "src": sql("""
    -- primary
    SELECT application_name, state, sent_lsn, write_lsn, flush_lsn, replay_lsn, sync_state
    FROM pg_stat_replication;
    -- standby
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at) VALUES (1, 1, 'duplicate', now());
    SELECT pg_wal_replay_pause();
    -- primary
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
    SELECT 2, 100, 'customer_request', now() FROM generate_series(1, 1000);
    SELECT sent_lsn, flush_lsn, replay_lsn,
           pg_wal_lsn_diff(sent_lsn, replay_lsn) AS replay_behind_bytes FROM pg_stat_replication;
    -- standby
    SELECT count(*) FROM refunds;
    SELECT pg_wal_replay_resume();
    SELECT count(*) FROM refunds;
    """)}

EXP0 = """On the test Mac, the first query showed `standby1`, `streaming` and `async`, with four equal positions. Then:

```text
ERROR:  cannot execute INSERT in a read-only transaction

 sent_lsn  | flush_lsn | replay_lsn | replay_behind_bytes
-----------+-----------+------------+---------------------
 0/40BFB10 | 0/40BFB10 | 0/408FBA8  |              196456

 count
-------
     7
```

After the resume, the count was 1,007. Your positions can be different. Leave the servers up for part 2."""

# ------------------------------------------------------------------ part 2
S1 = """Choose what COMMIT waits for with `synchronous_commit`, and name the standby that it waits for in `synchronous_standby_names`. Each level waits for one more step of part 1:

| `synchronous_commit` | COMMIT answers when | A crash of the primary can lose |
|---|---|---|
| `local` | the WAL is on the disk of the primary | commits that the standby did not get |
| `remote_write` | the standby wrote it, not yet flushed | commits if the standby also crashes |
| `on` | the standby flushed it to disk | nothing |
| `remote_apply` | the standby replayed it | nothing; a read on the standby sees it |

With `synchronous_standby_names` empty, each level from `remote_write` up acts as `local`.

The price is a round trip to the standby on each commit. On the test Mac, `pgbench` ran 500 one-row commits three times at each level. The average was 0.20 to 0.23 ms with `local`, and 0.32 to 0.39 ms with `on`. Both containers are on one Mac, so this is the smallest possible round trip. A standby in another region adds the network time to each commit.

Now the trap: a synchronous standby that is down. In the lesson on one leader, MySQL semi-sync went back to asynchronous after 10 seconds. PostgreSQL does not. The docs say that the commit can never complete.

In the box, the standby is stopped, `statement_timeout` is 5 s, and an INSERT waits. On the test Mac it waited 24.0 s, until a cancel from another session. The timeout did not end the wait. The cancel gave this warning:

```text
WARNING:  canceling wait for synchronous replication due to user request
DETAIL:  The transaction has already committed locally, but might not have been replicated to the standby.
```

A count then found the row on the primary. Synchronous replication delays the answer. It never takes back a commit.

So run two standbys with `ANY 1 (s1, s2)`, and one can be down. And choose per transaction. `SET LOCAL synchronous_commit = local` lets one transaction skip the wait: on the test Mac, that COMMIT returned in 0.8 ms with the standby still down.

Next action: run the box, and predict whether `statement_timeout` ends the wait."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: the payments app sends an INSERT. The primary writes it locally and waits for "
        "the stopped standby. After 24 seconds, a cancel ends the wait, and the primary answers with a warning: "
        "committed locally. The row stays.",
        [(("Payments app", "App"), "sky"), ("Primary", "lilac"), (("Standby, stopped", "Standby"), "lilac")],
        [("call", 0, 1, ("INSERT refund", "INSERT")), ("note", 1, ("committed locally", "local"), "lilac"),
         ("call", 1, 2, ("WAL: no answer", "WAL")),
         ("note", 0, ("waits 24.0 s", "24.0 s"), "acc", ("statement_timeout 5 s", "timeout 5 s")),
         ("call", 0, 1, ("cancel", "cancel")), ("reply", 1, 0, ("WARNING: committed locally", "warning"))], wide=wide)

FIG1 = figure(
    "A synchronous commit waits for a dead standby",
    "An INSERT with `synchronous_standby_names = 'standby1'` and the standby stopped, from the top to the bottom.",
    fig1(True), fig1(False),
    "The box on the test Mac. The row was on the primary after the cancel.")

TRY1 = {"lang": "postgresql", "title": "psql on the primary, with the standby stopped", "src": sql("""
    ALTER SYSTEM SET synchronous_standby_names = 'standby1';
    SELECT pg_reload_conf();
    \\timing on
    SET statement_timeout = '5s';
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at) VALUES (3, 250, 'duplicate', now());
    -- in a second window: SELECT pg_cancel_backend(pid) FROM pg_stat_activity WHERE wait_event = 'SyncRep';
    SELECT count(*) FROM refunds WHERE payment_id = 3 AND amount_minor = 250;
    BEGIN;
    SET LOCAL synchronous_commit = local;
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at) VALUES (3, 260, 'duplicate', now());
    COMMIT;
    ALTER SYSTEM RESET synchronous_standby_names;
    SELECT pg_reload_conf();
    """)}

EXP1 = """On the test Mac, the INSERT waited past the 5 s of `statement_timeout`. The cancel came at 24 s:

```text
WARNING:  canceling wait for synchronous replication due to user request
DETAIL:  The transaction has already committed locally, but might not have been replicated to the standby.
INSERT 0 1
Time: 24022.628 ms (00:24.023)
 count
-------
     1
```

The COMMIT with `SET LOCAL synchronous_commit = local` took 0.819 ms. Your times can be different. Start the standby again: `docker compose -f env/postgres-ha.yml start standby`."""

# ------------------------------------------------------------------ part 3
S2 = """Give each standby a replication slot, and give each slot a limit. A slot keeps the WAL that its standby still needs, even when the standby is away for days.

Without a slot, a checkpoint removes old WAL files when crash recovery of the primary no longer needs them. It does not ask the standby. A standby that comes back after that has a gap, and must be built again.

A slot is a note on the primary: the oldest position that this standby still needs. `pg_replication_slots` shows it. On the test Mac, the slot `standby1` was `physical`, `active` and `reserved`.

The box stops the standby, writes a table of 1,000,000 rows, and runs `CHECKPOINT`. On the test Mac:

- The slot held 0 bytes before, and 92 MB after.
- `pg_wal` grew from 5 files, 64 MB, to 10 files, 144 MB.

The checkpoint removed nothing that the slot needed. That is the purpose, and also the danger. If the standby never comes back, the slot keeps WAL until the disk is full, and then the primary stops. Each payment stops, to keep WAL for a standby that nobody uses.

Two settings set a limit. Both were off on the test Mac: `max_slot_wal_keep_size` was `-1`, and `idle_replication_slot_timeout` was `0`.

- `max_slot_wal_keep_size` limits the WAL that a slot holds, in bytes.
- `idle_replication_slot_timeout` gives up on a slot that nobody used for that long.

The box sets the timeout to 10 s and stops the standby. On the test Mac, the next checkpoint after 12 s marked the slot `lost`, with the reason `idle_timeout`. The standby then failed to start streaming: `can no longer access replication slot "standby1"`. It must be built again with `pg_basebackup`. The limit saves the primary, and it costs the standby.

So drop each slot that you no longer use, and put an alert on the WAL that each slot holds.

Next action: run the box, and predict the size that the slot holds after the checkpoint."""

ROWS2 = [("pg_wal, standby up", 64, "64 MB", "lilac"), ("pg_wal, standby stopped", 144, "144 MB", "lilac"),
         ("held by the slot", 92, "92 MB", "lilac")]
L2 = "Bars: pg_wal was 64 MB with the standby up, 144 MB after a table of one million rows with the standby stopped, and the slot held 92 MB."
FIG2 = figure(
    "The slot of a stopped standby kept 92 MB of WAL",
    "The WAL folder of the primary before and after a table of 1,000,000 rows, with the standby stopped.",
    bars(ROWS2, 144, L2, 2), bars(ROWS2, 144, L2, 2, wide=False),
    "The box on the test Mac, after `CHECKPOINT`. The checkpoint removed no WAL that the slot needed.")

TRY2 = {"lang": "postgresql", "title": "psql on the primary, with the standby stopped", "src": sql("""
    SELECT slot_name, active, wal_status,
           pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained FROM pg_replication_slots;
    SELECT count(*) AS files, pg_size_pretty(sum(size)) AS pg_wal FROM pg_ls_waldir();
    CREATE TABLE wal_filler AS SELECT g AS id, md5(g::text) AS pad FROM generate_series(1, 1000000) AS g;
    CHECKPOINT;
    SELECT slot_name, active, wal_status,
           pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained FROM pg_replication_slots;
    SELECT count(*) AS files, pg_size_pretty(sum(size)) AS pg_wal FROM pg_ls_waldir();
    DROP TABLE wal_filler;
    -- fresh servers, then stop the standby again
    ALTER SYSTEM SET idle_replication_slot_timeout = '10s';
    SELECT pg_reload_conf();
    -- after 12 s:
    CHECKPOINT;
    SELECT slot_name, active, wal_status, invalidation_reason FROM pg_replication_slots;
    """)}

EXP2 = """On the test Mac, the slot held `0 bytes` and then `92 MB`, and `pg_wal` went from `5 | 64 MB` to `10 | 144 MB`. With the timeout:

```text
 slot_name | active | wal_status | invalidation_reason
-----------+--------+------------+---------------------
 standby1  | f      | lost       | idle_timeout
```

The log of the standby, after `start standby`:

```text
FATAL:  could not start WAL streaming: ERROR:  can no longer access replication slot "standby1"
```

Your sizes can be different. Stop the servers with `docker compose -f env/postgres-ha.yml down -v`."""

# ------------------------------------------------------------------ part 4
S3 = """A standby answers read-only queries, but replay comes first. When replay must remove a row version that a query on the standby still needs, the standby waits for a limit, then cancels the query.

The primary keeps old row versions only while a transaction on the primary needs them. It does not know about queries on the standby. So a DELETE and a VACUUM on the primary write WAL that removes versions. On the standby, a report with an older snapshot still reads those versions.

`max_standby_streaming_delay` sets how long replay waits for such a query. The containers of this lesson set it to 5 s.

In the box, a report on the standby opens a REPEATABLE READ transaction, counts 2,006 refunds, and sleeps 15 s. Two seconds after it starts, the primary deletes 2,000 refunds and runs VACUUM. On the test Mac, the sleep ended after 7.19 s to 7.54 s in four runs, about 5 s after the VACUUM:

```text
ERROR:  canceling statement due to conflict with recovery
DETAIL:  User query might have needed to see row versions that must be removed.
```

`pg_stat_database_conflicts` on the standby then showed `confl_snapshot = 1`.

Each fix moves the cost to another place:

- `hot_standby_feedback = on`: the standby tells the primary the oldest snapshot it uses, and VACUUM keeps those versions. The PostgreSQL docs warn of table bloat on the primary: dead rows stay as long as the report runs.
- A large `max_standby_streaming_delay`: reports finish, and the standby falls behind. A failover must first replay that backlog, and each `remote_apply` commit waits for it.

So give long reports a standby of their own, with a long delay, where lag hurts nobody. Keep the standby that takes over in a failover close behind the primary.

Next action: run the box, and predict when the report ends."""

def fig3(wide):
    return sequence(
        "Sequence with three parties: a report on the standby counts 2,006 refunds in a REPEATABLE READ transaction. "
        "The primary deletes 2,000 refunds and runs VACUUM, which sends WAL that removes row versions. Replay waits "
        "5 seconds, then cancels the report.",
        [(("Report on the standby", "Report"), "sky"), (("Standby replay", "Replay"), "lilac"), ("Primary", "lilac")],
        [("call", 0, 1, ("REPEATABLE READ: 2,006", "count 2,006")),
         ("call", 2, 1, ("VACUUM: remove versions", "VACUUM WAL")),
         ("note", 1, ("waits 5 s", "waits 5 s"), "lilac"),
         ("reply*", 1, 0, ("cancel: conflict with recovery", "cancel")),
         ("note", 1, ("replay goes on", "replay"), "lilac")], wide=wide)

FIG3 = figure(
    "Replay waits 5 s, then cancels the report",
    "A report on the standby and a VACUUM on the primary, from the top to the bottom.",
    fig3(True), fig3(False),
    "The box on the test Mac, with `max_standby_streaming_delay = 5s`. Four runs ended after 7.19 s to 7.54 s.")

TRY3_STANDBY = sql("""
    -- standby
    \\timing on
    BEGIN ISOLATION LEVEL REPEATABLE READ;
    SELECT count(*) FROM refunds;
    SELECT pg_sleep(15);
    SELECT count(*) FROM refunds;
    ROLLBACK;
    SELECT datname, confl_snapshot, confl_lock FROM pg_stat_database_conflicts WHERE datname = 'course';
    """)
TRY3 = {"lang": "postgresql", "title": "psql on the primary and on the standby", "src": sql("""
    -- primary, first
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
    SELECT 2, 100, 'customer_request', now() FROM generate_series(1, 2000);
    """) + TRY3_STANDBY + sql("""
    -- primary, during the sleep
    DELETE FROM refunds WHERE payment_id = 2;
    VACUUM refunds;
    """)}

EXP3 = """On the test Mac:

```text
 count
-------
  2006
ERROR:  canceling statement due to conflict with recovery
DETAIL:  User query might have needed to see row versions that must be removed.
Time: 7491.671 ms (00:07.492)
ERROR:  current transaction is aborted, commands ignored until end of transaction block
 datname | confl_snapshot | confl_lock
---------+----------------+------------
 course  |              1 |          0
```

Your count and times can be different. Stop the servers with `docker compose -f env/postgres-ha.yml down -v`."""

# ------------------------------------------------------------------ part 5
S4 = """To fail over, promote the standby with `pg_promote()` and send the programs to it. Then fence the old primary, so that it never takes a write again. The fence is the hard part.

The box makes the worst case. Refund 7 reaches the standby. Then the standby stops, the primary commits refund 8, and the primary is killed. The standby starts and is promoted. On the test Mac:

- `pg_promote()` returned `t`, and the log said `selected new timeline ID: 2`.
- Refund 8 was not there. The primary said "committed" for it, and no copy has it. This is the loss of asynchronous replication from the lesson on one leader.
- The next refund on the new primary got id 40, not 9. The PostgreSQL docs say that a sequence can skip values after a crash, so never treat ids as gap-free.

Then the old primary restarted. It was not in recovery, and it took a refund too, also with id 40. Two primaries now give out the same ids for different refunds. That is split brain, and the data of the two copies goes apart.

A fence stops that. Two common fences:

1. A lease. Patroni, a free program that runs next to each server, keeps a leader key in a store such as etcd. The Patroni docs give the key a time to live of 30 s (`ttl`) and a loop of 10 s (`loop_wait`). A server that cannot renew the key stops taking writes.
2. Fence at the network or the machine: take its address away, or power it off.

The old primary can come back as a standby. `pg_rewind` removes its last commits that the new primary never got. The docs say that it needs data checksums, the default of `initdb`, or `wal_log_hints`. On the test Mac, `data_checksums` was `on`.

Programs find the new primary with a list of hosts. pgJDBC, the PostgreSQL driver for Java and Kotlin, takes this URL:

```text
jdbc:postgresql://db-a:5432,db-b:5432/payments?targetServerType=primary
```

It connects only to a server that accepts writes.

Next action: run the box, and predict the id of the next refund on the promoted standby."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: refund 7 reaches the old primary and the standby. The standby stops, the old "
        "primary commits refund 8 and is killed. The standby is promoted and gives the next refund id 40. The old "
        "primary restarts as a primary and also gives id 40.",
        [(("Payments app", "App"), "sky"), (("Old primary", "Old"), "lilac"), ("Standby", "lilac")],
        [("call", 0, 1, ("refund 7", "refund 7")), ("call", 1, 2, ("WAL of refund 7", "WAL 7")),
         ("note", 2, ("stopped", "stopped"), "lilac"),
         ("call", 0, 1, ("refund 8: committed", "refund 8")), ("note", 1, ("killed", "killed"), "lilac"),
         ("note", 2, ("promoted: timeline 2", "promoted"), "lilac"),
         ("call", 0, 2, ("refund: id 40", "id 40")), ("note", 1, ("restarted, not in recovery", "restarted"), "lilac"),
         ("call*", 0, 1, ("refund: id 40 again", "id 40"))], wide=wide)

FIG4 = figure(
    "Two primaries both gave out refund id 40",
    "A failover with no fence, from the top to the bottom. Refund 8 is lost, and the old primary comes back.",
    fig4(True), fig4(False),
    "The box on the test Mac. The new primary has refunds 7 and 40; the old one has 7, 8 and 40.")

TRY4 = {"lang": "bash", "title": "in the labs folder", "src": textwrap.dedent(f"""
    {HA} exec primary psql -U sfz -d course -c "INSERT INTO refunds
      (payment_id, amount_minor, reason, created_at) VALUES (4, 1111, 'customer_request', now()) RETURNING refund_id"
    {HA} stop standby
    {HA} exec primary psql -U sfz -d course -c "INSERT INTO refunds
      (payment_id, amount_minor, reason, created_at) VALUES (4, 3333, 'customer_request', now()) RETURNING refund_id"
    {HA} kill primary
    {HA} up -d --wait --no-deps standby
    {HA} exec standby psql -U sfz -d course -c "SELECT pg_promote()" \\
      -c "SELECT refund_id, amount_minor FROM refunds WHERE refund_id > 6" -c "INSERT INTO refunds
      (payment_id, amount_minor, reason, created_at) VALUES (4, 4444, 'customer_request', now()) RETURNING refund_id"
    {HA} start primary
    {HA} exec primary psql -U sfz -d course -c "SELECT pg_is_in_recovery()" -c "INSERT INTO refunds
      (payment_id, amount_minor, reason, created_at) VALUES (4, 5555, 'customer_request', now()) RETURNING refund_id"
    {HA} exec primary psql -U sfz -d course -c "SELECT refund_id, amount_minor FROM refunds WHERE refund_id > 6"
    {HA} exec standby psql -U sfz -d course -c "SELECT refund_id, amount_minor FROM refunds WHERE refund_id > 6"
    """).strip() + "\n"}

EXP4 = """On the test Mac, the refunds were 7 and 8, and the promoted standby showed only refund 7, then gave id 40. The old primary said `f` for `pg_is_in_recovery()` and also gave id 40. The last two queries:

```text
 refund_id | amount_minor
-----------+--------------
         7 |         1111
         8 |         3333
        40 |         5555

 refund_id | amount_minor
-----------+--------------
         7 |         1111
        40 |         4444
```

Your ids can be different. Stop the servers with `docker compose -f env/postgres-ha.yml down -v`."""

# ------------------------------------------------------------------ part 6
S5 = """A standby copies each mistake within milliseconds. To undo a DELETE, restore a base backup and replay the archived WAL up to the moment before the mistake. That is point-in-time recovery (PITR).

You need two things before the mistake:

1. A base backup: `pg_basebackup` into a folder that is not on the primary. On the test Mac it copied 40,754 kB.
2. A WAL archive. The primary of this lesson runs with `archive_mode = on`, and `archive_command` copies each full WAL file to `/archive`.

The box makes the mistake: a refund, then `DELETE FROM merchant_fee_schedules` with no WHERE, one second after the time `before_the_mistake`. `pg_switch_wal()` closes the WAL file, so the archiver copies it at once.

The restore server starts from the base backup with `recovery_target_time` set to that time. On the test Mac, its log said `recovery stopping before commit of transaction 852`, at a time 1.004 s after the target. Transaction 852 was the DELETE. The restored server had all 8 fee rules, and it had refund 7, which came from the WAL, not from the older backup. `pg_is_in_recovery()` said `f`: it promoted itself after the target.

Then copy the rows back. `pg_dump --data-only -t merchant_fee_schedules` from the restore server, piped into psql on the primary, gave `COPY 8`. The dump was 1,223 bytes.

A `pg_dump` alone is a backup too, but only of the moment it ran. Each change after it is lost. A base backup with the archive can stop at any moment that the archive covers.

Free tools such as pgBackRest, Barman and WAL-G compress the backups, check them, and delete old ones. The PostgreSQL 18 docs also describe incremental backups: `pg_basebackup --incremental` copies only changed blocks, and `pg_combinebackup` makes a full backup from them.

A backup that nobody restored is only a hope. Restore one on a schedule into a spare server, check row counts and a few known queries, and time it. That time is how long you are down.

Next action: run the box, and predict which transaction the restore stops before."""

def fig5(wide):
    return sequence(
        "Sequence with three parties: the primary sends a base backup at 0/4000028 to the archive, then the WAL of "
        "refund 7, then the WAL of the DELETE, transaction 852, one second after the target time. The restore server "
        "replays backup and WAL and stops before transaction 852, with 8 fee rules and refund 7.",
        [("Primary", "lilac"), (("WAL archive", "Archive"), "sky"), (("Restore server", "Restore"), "lilac")],
        [("call", 0, 1, ("base backup at 0/4000028", "base backup")), ("call", 0, 1, ("WAL: refund 7", "refund 7")),
         ("note", 0, ("target time", "target"), "lilac"),
         ("call", 0, 1, ("WAL: DELETE, transaction 852", "DELETE, 852")),
         ("call", 1, 2, ("backup, then WAL", "backup, WAL")),
         ("note", 2, ("stops before 852", "before 852"), "acc", ("8 fee rules, refund 7", "8 rules")),
         ("reply", 2, 0, ("pg_dump: COPY 8", "COPY 8"))], wide=wide)

FIG5 = figure(
    "Recovery stops just before the DELETE",
    "Point-in-time recovery of `merchant_fee_schedules`, from the top to the bottom.",
    fig5(True), fig5(False),
    "The box on the test Mac. The DELETE committed 1.004 s after the target time.")

TRY5 = {"lang": "postgresql", "title": "psql on the primary, then on the restore server", "src": sql("""
    -- primary
    INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
    VALUES (7, 900, 'customer_request', now()) RETURNING refund_id;
    SELECT count(*) FROM merchant_fee_schedules;
    SELECT now() AS before_the_mistake;
    SELECT pg_sleep(1);
    DELETE FROM merchant_fee_schedules;          -- the cleanup script forgot its WHERE
    SELECT pg_switch_wal();                      -- close the WAL file, so the archiver copies it
    -- restore
    SELECT count(*) FROM merchant_fee_schedules;
    SELECT refund_id, amount_minor FROM refunds ORDER BY refund_id DESC LIMIT 2;
    SELECT pg_is_in_recovery();
    """)}

EXP5 = """On the test Mac, the primary printed refund 7, a count of 8, the time, `DELETE 8` and `0/5007F08`. The log of the restore server, cut to the lines that matter:

```text
restore: copying the base backup, recovering to 2026-12-20 15:09:58.872116+00
LOG:  restored log file "000000010000000000000004" from archive
LOG:  starting point-in-time recovery to 2026-12-20 15:09:58.872116+00
LOG:  restored log file "000000010000000000000005" from archive
LOG:  consistent recovery state reached at 0/4000120
LOG:  recovery stopping before commit of transaction 852, time 2026-12-20 15:09:59.876465+00
LOG:  selected new timeline ID: 2
LOG:  archive recovery complete
```

The `cp: cannot stat` lines of the log are normal: recovery asks for files that are not in the archive. On the restore server, the count was 8, refund 7 was there, and `pg_is_in_recovery()` said `f`. The copy back gave `COPY 8`. Your times and ids can be different."""

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-04",
 "format": 2,
 "title": "PostgreSQL replication, backups and failover",
 "minutes": 80,
 "goal": "By the end, you can build a PostgreSQL standby, choose what COMMIT waits for, fail over without two primaries, and undo a DELETE.",
 "before": [
  {"id": "store-06", "idea": "PostgreSQL writes each change to the WAL first, and crash recovery replays the WAL from the last checkpoint."},
  {"id": "repl-01", "idea": "A failover can lose the commits that an asynchronous follower did not get, and an old leader that comes back makes two leaders."}
 ],
 "warmup": {
  "q": "Replay on a standby is paused. The primary inserts 1,000 refunds, and the standby receives and flushes all of their WAL. The table had 7 refunds. What does a count on the standby say?",
  "options": ["1,007, because the WAL is on the disk of the standby", "7, because a query sees only replayed WAL",
              "An error, because replay is paused", "0, because the standby drops its pages while paused"],
  "answer": 1,
  "why": "On the test Mac, the count said 7 with replay 196,456 bytes behind. One second after the resume, it said 1,007."
 },
 "sections": [
  {"h": "A standby replays the primary's WAL", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Log-shipping standby servers", "url": PG + "warm-standby.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_basebackup", "url": PG + "app-pgbasebackup.html", "kind": "docs"}],
   "try": {"title": "Watch a standby follow, then pause it", "minutes": 6,
    "steps": [f"From the `labs` folder, start a primary and a standby: `{HA} up -d --wait`.",
              f"Open psql on each, in two windows: `{HA} exec primary psql -U sfz -d course` and `{HA} exec standby psql -U sfz -d course`.",
              "Run the box, and change windows at each comment."],
    "code": TRY0, "expect": EXP0}},
  {"h": "What COMMIT waits for", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Synchronous replication", "url": PG + "warm-standby.html#SYNCHRONOUS-REPLICATION", "kind": "docs"},
            {"title": "PostgreSQL 18: Replication settings", "url": PG + "runtime-config-replication.html", "kind": "docs"}],
   "try": {"title": "Stop the standby: a commit waits", "minutes": 5,
    "steps": [f"With the servers of part 1 up, stop the standby: `{HA} stop standby`.",
              f"Open psql on the primary: `{HA} exec primary psql -U sfz -d course`. Run the box up to the INSERT.",
              "After 20 s, run the cancel of the comment in a second psql window. Then run the rest of the box."],
    "code": TRY1, "expect": EXP1}},
  {"h": "A slot keeps WAL for a standby", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Replication slots", "url": PG + "warm-standby.html#STREAMING-REPLICATION-SLOTS", "kind": "docs"}],
   "try": {"title": "Fill the WAL folder, standby stopped", "minutes": 6,
    "steps": [f"Start fresh servers: `{HA} down -v`, then `{HA} up -d --wait`. Stop the standby: `{HA} stop standby`.",
              f"Open psql on the primary: `{HA} exec primary psql -U sfz -d course`. Run the box up to `DROP TABLE`.",
              f"Start fresh servers again, stop the standby, and run the rest of the box. Then run `{HA} start standby` and `{HA} logs standby`."],
    "code": TRY2, "expect": EXP2}},
  {"h": "Replay cancels reports on a standby", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Hot standby", "url": PG + "hot-standby.html", "kind": "docs"}],
   "try": {"title": "A report on the standby loses to VACUUM", "minutes": 5,
    "steps": [f"Start fresh servers: `{HA} up -d --wait`. Open psql on the primary and on the standby, in two windows.",
              "On the primary, run the first INSERT. On the standby, run the part up to `pg_sleep(15)`.",
              "Within 5 s, run the DELETE and the VACUUM on the primary. Wait for the standby window."],
    "code": TRY3, "expect": EXP3}},
  {"h": "Failover: promote, then fence", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Failover", "url": PG + "warm-standby-failover.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_rewind", "url": PG + "app-pgrewind.html", "kind": "docs"},
            {"title": "Patroni: Dynamic configuration settings", "url": "https://patroni.github.io/latest/dynamic_configuration.html", "kind": "docs"},
            {"title": "pgJDBC: Connecting to the database", "url": "https://jdbc.postgresql.org/documentation/use/", "kind": "docs"},
            {"title": "PostgreSQL 18: Sequence functions", "url": PG + "functions-sequence.html", "kind": "docs"}],
   "try": {"title": "Promote, lose a refund, two primaries", "minutes": 6,
    "steps": [f"Start fresh servers: `{HA} down -v`, then `{HA} up -d --wait`.",
              "Run the box line by line, from the `labs` folder.",
              "Compare the last two results. Which refund did each copy lose?"],
    "code": TRY4, "expect": EXP4}},
  {"h": "Backups: base backup plus archived WAL", "body": S5, "figure": FIG5,
   "refs": [{"title": "PostgreSQL 18: Continuous archiving and PITR", "url": PG + "continuous-archiving.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_combinebackup", "url": PG + "app-pgcombinebackup.html", "kind": "docs"}],
   "try": {"title": "Undo a DELETE with PITR", "minutes": 8,
    "steps": [f"Start fresh servers. Take a base backup: `{HA} exec -u postgres primary pg_basebackup -U sfz -D /archive/base -c fast -P`.",
              f"Open psql on the primary: `{HA} exec primary psql -U sfz -d course`. Run the part for the primary, and copy the time.",
              f"Start the restore server with your time: `TARGET_TIME='2026-12-20 15:09:58.872116+00' {PITR} up -d --wait restore`. Read `{PITR} logs restore`.",
              f"Run the part for the restore server in `{PITR} exec restore psql -U sfz -d course`. Then copy the rows back with the command of the note below."],
    "code": TRY5, "expect": EXP5 + f"\n\nThe copy back:\n\n```bash\n{PITR} exec -T restore pg_dump -U sfz -d course --data-only -t merchant_fee_schedules | {HA} exec -T primary psql -U sfz -d course\n{PITR} down -v\n```"}}
 ],
 "analogy": "Picture the whiteboard and the notebook by the door of the lesson on write-ahead logging. A second branch keeps its own whiteboard. Each line of the notebook is read to it over the phone. The clerk there writes the line, then changes the board: a standby. A note by the notebook says \"keep the pages from line 5 for the branch\": the slot. A photo of the board from last night, plus the notebook up to the line before the wipe, gives the board back: point-in-time recovery.\n\nThe picture breaks at the copy. The branch board copies each wipe at once, so it is no backup.",
 "in_your_world": "Your managed PostgreSQL, such as Amazon RDS or Google Cloud SQL, runs these same parts for you: a standby, a WAL archive and a failover. Your side stays the same. Find the `synchronous_commit` of your payment transactions, the alert on the WAL that each slot holds, and the date of your last restore test. Set short connection timeouts and retries for the transactions that a failover cuts off.",
 "mistake": "The usual mistake is to treat a standby as the backup. It copies each DELETE within milliseconds, so it cannot undo one. Keep a base backup and the WAL archive, and restore from them on a schedule.",
 "compare": {
  "title": "What each copy saves you from",
  "head": ["Copy", "A dead disk", "A lost commit", "A bad DELETE"],
  "rows": [["Asynchronous standby", "yes, in seconds", "no: commits not yet sent are lost", "no: it copies the DELETE"],
           ["Synchronous standby (`on`)", "yes, in seconds", "yes", "no: it copies the DELETE"],
           ["Base backup and WAL archive", "yes, after a restore", "only up to the last archived WAL", "yes: stop before it"],
           ["`pg_dump`", "yes, after a restore", "no: each change after the dump", "only as of the dump"]],
  "note": "A standby keeps you running. Only a backup with the archive goes back in time."
 },
 "worked": {
  "title": "Read pg_stat_replication",
  "steps": [
   {"say": "Replay on the standby is paused, and the primary inserted 1,000 refunds. Read the row of the standby.", "lang": "text",
    "code": " sent_lsn  | flush_lsn | replay_lsn\n 0/40BFB10 | 0/40BFB10 | 0/408FBA8"},
   {"say": "`sent_lsn` equals `flush_lsn`: each byte sent is on the disk of the standby. With `synchronous_commit = on`, a COMMIT up to `0/40BFB10` gets its answer.", "lang": "text",
    "code": "flush_lsn = sent_lsn   ->  the network and the disk keep up"},
   {"say": "`replay_lsn` is behind. `pg_wal_lsn_diff` gives 196,456 bytes. A query on the standby does not see them, and a `remote_apply` commit waits.", "lang": "sql",
    "code": "SELECT pg_wal_lsn_diff('0/40BFB10', '0/408FBA8');   -- 196456"}
  ]
 },
 "lab": {
  "title": "A model of streaming replication, failover and PITR",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l04/Streaming.kt", f"{lab}/main/kotlin/sfz/repl/l04/Failover.kt"],
  "run": "./gradlew :sql:test --tests 'sfz.repl.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 27 failed.",
   "Write `Standby.replay` in `Streaming.kt`: apply each whole record after `replayLsn`, up to `upTo`, never past `flushLsn`.",
   "Write `Cluster.isAcknowledged`: compare the write, flush or replay position of a named standby with the end of the commit.",
   "Write `Primary.checkpoint`: mark slots too far behind as lost, then remove the WAL that each other slot already has.",
   "In `Failover.kt`, write `failover` and `recover`. Run the tests until all 27 pass."
  ],
  "hints": [
   "`replay`: `val limit = minOf(upTo, flushLsn)`. Skip records with `end <= replayLsn`, stop at the first `end > limit`, and apply the rest.",
   "`checkpoint`: the oldest `restartLsn` of the slots that are not lost, or `currentLsn` with none, is where the WAL must start.",
   "`failover`: take the running standby with the highest `flushLsn`, call its `replay()`, and the lost commits end after its `flushLsn`."
  ],
  "done_when": "All 27 tests in `StreamingTest` and `FailoverTest` pass."
 },
 "drill": {
  "title": "Replay up to the flushed WAL",
  "minutes": 4,
  "prompt": "Close the lab. Write `Standby.replay(upTo)`. It applies each whole record after `replayLsn` and at or before `upTo`, and never goes past `flushLsn`.",
  "answer": {"lang": "kotlin", "title": "Streaming.kt", "src": block(SOLUTION, 148, 156), "file": SOLUTION}
 },
 "recap": [
  "A standby is a copy that never ends crash recovery: it replays the WAL of the primary, and queries see only what is replayed.",
  "`synchronous_commit` chooses what COMMIT waits for, and a synchronous standby that is down makes each commit wait.",
  "A slot keeps WAL for its standby until the disk is full, so give it a limit and an alert.",
  "Replay cancels a standby query that needs removed row versions, after `max_standby_streaming_delay`.",
  "A failover needs a fence, or the old primary comes back and takes writes too.",
  "A base backup plus the WAL archive brings data back to the moment before a mistake."
 ],
 "quiz": [
  {"q": "The primary has `synchronous_standby_names = 'standby1'`, and standby1 is stopped. A payment INSERT runs with `statement_timeout = 5s`. What occurs?",
   "options": ["The INSERT fails after 5 s, and the row is gone", "The commit goes back to asynchronous after 10 s",
               "The commit waits until a cancel or the standby returns, and the row stays", "The INSERT is refused at once"],
   "answer": 2,
   "why": "On the test Mac, the INSERT waited 24 s past the timeout, until a cancel. The warning said that the transaction committed locally, and the row was on the primary."},
  {"q": "On the primary, `pg_wal` grew by 50 GB in a week, and checkpoints remove nothing. What do you check first?",
   "options": ["`pg_replication_slots`, for a slot whose standby is gone", "The size of `shared_buffers`",
               "`synchronous_commit` of the payment transactions", "The age of the newest base backup"],
   "answer": 0,
   "why": "A slot keeps each WAL file that its standby still needs. On the test Mac, a stopped standby's slot held 92 MB after one large table."},
  {"q": "After a failover, the old primary restarts and accepts writes. Which change prevents that?",
   "options": ["A larger `max_standby_streaming_delay`", "A fence, such as a leader lease that the old primary cannot renew",
               "`hot_standby_feedback = on`", "`synchronous_commit = remote_apply`"],
   "answer": 1,
   "why": "On the test Mac, the old primary came back with `pg_is_in_recovery()` = `f` and gave out refund id 40 again. Only a fence keeps it from taking writes."},
  {"q": "At 14:32 a cleanup script ran `DELETE FROM merchant_fee_schedules` with no WHERE. You have a synchronous standby and last night's base backup with the WAL archive. How do you get the rows back?",
   "options": ["Promote the standby", "Restore the base backup and replay the WAL to just before 14:32",
               "Run `pg_rewind` on the primary", "Restore last night's base backup only"],
   "answer": 1,
   "why": "The standby copied the DELETE. The backup alone loses each change since last night. On the test Mac, recovery stopped before the commit of the DELETE and had all 8 rules."},
  {"q": "The café owner refunds a payment, and her page reads from a standby with replay paused. Her refund is missing. Which fix of an earlier lesson gives her the refund on the screen?",
   "options": ["Read on the standby only at or past the log position of her write", "A larger `max_standby_streaming_delay`",
               "A replication slot", "`hot_standby_feedback = on`"],
   "answer": 0,
   "why": "A query on the standby sees only replayed WAL. Read-your-writes compares `pg_last_wal_replay_lsn()` with the position of her last write.",
   "from": "repl-03"}
 ],
 "terms": [
  {"term": "Standby", "plain": "A copy of the primary that replays its WAL without a stop, and answers read-only queries."},
  {"term": "LSN", "plain": "A log sequence number: a position in the WAL, as a count of bytes."},
  {"term": "Replication slot", "plain": "A note on the primary of the oldest WAL that one standby still needs, so no checkpoint removes it."},
  {"term": "synchronous_commit", "plain": "The setting that chooses what a COMMIT waits for: the local disk, or a standby that wrote, flushed or replayed the WAL."},
  {"term": "Fence", "plain": "A way to stop an old primary from taking writes after a failover, such as a lease or a power off."},
  {"term": "Point-in-time recovery", "plain": "A restore of a base backup plus the archived WAL up to a chosen moment."}
 ],
 "explain_back": {
  "prompt": "A manager asks: \"We have a synchronous standby. Why do we still pay for backups?\" Explain it in a few sentences.",
  "answer": "A standby copies each change within milliseconds, the bad ones too. If a script deletes the fee rules, the standby deletes them as well. A synchronous standby only makes sure that no commit is lost when the primary dies. To undo a mistake, we need a copy from the past: a base backup and the WAL archive. They let us replay up to the moment before the mistake, and copy the rows back. We must also restore the backup on a schedule, to know that it works and how long it takes."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the Patroni docs on replication modes. Patroni can run synchronous mode, and decide what occurs when the last synchronous standby fails.\n\nRead the PostgreSQL docs on logical replication. It copies rows, not pages, so the two servers can run different major versions. The lesson on replication logs showed its decoded output.\n\nLook at pgBackRest or WAL-G. Each one takes base backups, archives WAL, checks both, and restores in parallel."
 },
 "sources": [
  {"title": "PostgreSQL 18: Log-shipping standby servers", "url": PG + "warm-standby.html"},
  {"title": "PostgreSQL 18: Hot standby", "url": PG + "hot-standby.html"},
  {"title": "PostgreSQL 18: Continuous archiving and point-in-time recovery", "url": PG + "continuous-archiving.html"},
  {"title": "PostgreSQL 18: pg_rewind", "url": PG + "app-pgrewind.html"},
  {"title": "Patroni: Dynamic configuration settings", "url": "https://patroni.github.io/latest/dynamic_configuration.html"}
 ]
}
from repl04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/repl-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
