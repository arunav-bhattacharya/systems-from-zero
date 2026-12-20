"""Lesson store-14, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store14.py

The running example: the payments database `course` of env/postgres.yml (PostgreSQL 18.7), its table `payments`, and a
service that logs in as `payments_app`. Each number and each output comes from a run on the test Mac (Apple M2 Max,
Docker engine 29.5.3) or from a source that the text names. The runs are listed in brief/retrofit/store-14.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, figure

lab = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
DC = "docker compose -f env/postgres.yml"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Each connection to PostgreSQL gets its own server process. The postmaster forks it when the client connects, and it ends when the client leaves.

Picture the post office of the lesson "SQL from the JVM: JDBC, pools, batching and migrations". One connection is one clerk at one window, with one server process behind it. A new connection is a new window: somebody sets up the desk and checks an ID before the first form.

Start PostgreSQL 18 from the `labs` folder and list the processes in its container. On the test Mac, nine ran before any client connected:

- Process 1 is the postmaster, the program `postgres`. It listens on port 5432 and on a Unix socket, sets up the shared memory and starts the other processes.
- The checkpointer writes changed pages to the data files, so that crash recovery starts from a recent point.
- The background writer writes some changed pages early.
- The WAL writer writes the log records that sessions left in memory. `wal_writer_delay` is 200 ms.
- The autovacuum launcher, the logical replication launcher and three io workers do the rest. The io workers come with `io_method = worker`, new in PostgreSQL 18.

When a client connects, the postmaster calls `fork()`. The copy becomes a backend: one process that serves that one connection. The PostgreSQL docs call this model "process per user". The box opens two clients, and two new processes appear, each with parent 1. A client on the socket shows `[local]`. A client over TCP shows its address and port.

Two kinds of memory sit around these processes. Shared memory belongs to all of them. It holds the buffer pool of the lesson "The buffer pool", which PostgreSQL calls `shared_buffers`: 128 MB by default, in pages of 8 kB. A page that one backend reads is in memory for the next one. Private memory belongs to one backend: copies of the catalog, plans, and `work_mem`, 4 MB by default for each sort or hash. On the test Mac, an idle backend after one small query had about 2.7 MB of private dirty memory.

The picture breaks at the hiring. A post office can open only as many windows as it has desks. A backend costs memory and a share of the same CPU cores, and `max_connections` is 100 by default.

Next action: run the box, and predict the parent of the two new processes."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: the client connects to the postmaster on port 5432. The postmaster forks a backend. "
        "The backend checks pg_hba.conf and the password, then the client sends SELECT to the backend, which reads pages "
        "from shared buffers and returns rows.",
        [(("psql client", "Client"), "sky"), (("Postmaster", "Master"), "stone"), ("Backend", "mint"), (("Shared buffers", "Buffers"), "butter")],
        [("call", 0, 1, ("connect :5432", "connect")), ("call*", 1, 2, "fork()"),
         ("note", 2, ("pg_hba.conf, login", "login"), "mint"),
         ("call", 0, 2, ("SELECT ...", "SELECT")), ("call", 2, 3, ("read pages", "read")),
         ("reply", 3, 2, "8 kB pages"), ("reply", 2, 0, "rows")], wide=wide)


FIG0 = figure(
    "The postmaster forks one backend per client",
    "The messages of one connection and one query, from the top to the bottom.",
    fig0(True), fig0(False),
    "The order from the PostgreSQL 18 docs, \"How Connections Are Established\". On the test Mac, each client of the box got its own process with parent 1.")

TRY0 = sh("three terminals, in the labs folder", f"""
# terminal 1
{DC} exec db ps -u postgres -o pid,ppid,rss,cmd

# terminal 2: a client on the Unix socket
{DC} exec db psql -U sfz -d course -c "SELECT pg_sleep(60)"

# terminal 3: a client over TCP
{DC} exec db psql -h 127.0.0.1 -U sfz -d course -c "SELECT pg_sleep(60)"

# terminal 1, while both sleep
{DC} exec db ps -u postgres -o pid,ppid,rss,cmd
{DC} exec db psql -U sfz -d course \\
  -c "SELECT pid, backend_type, usename, datname, client_addr, state FROM pg_stat_activity ORDER BY pid"
""")

EXPECT0 = """Before the clients, nine processes. While the two clients sleep, two more children of process 1:

```text
  PID  PPID   RSS CMD
    1     0 33256 postgres -c shared_preload_libraries=pg_stat_statements -c track_io_timing=on
   75     1  9844 postgres: io worker 0
   76     1  7212 postgres: io worker 1
   77     1  6932 postgres: io worker 2
   78     1  6212 postgres: checkpointer
   79     1  6696 postgres: background writer
   81     1 10608 postgres: walwriter
   82     1  9612 postgres: autovacuum launcher
   83     1  8768 postgres: logical replication launcher
  157     1 15972 postgres: sfz course 127.0.0.1(55078) SELECT
  158     1 15816 postgres: sfz course [local] SELECT
```

`pg_stat_activity` lists the helpers, the two clients and the backend of the psql that asks (180):

```postgresql
 pid |         backend_type         | usename | datname | client_addr | state
-----+------------------------------+---------+---------+-------------+--------
  75 | io worker                    |         |         |             |
 ...
  83 | logical replication launcher | sfz     |         |             |
 157 | client backend               | sfz     | course  | 127.0.0.1   | active
 158 | client backend               | sfz     | course  |             | active
 180 | client backend               | sfz     | course  |             | active
(11 rows)
```

Your PIDs, ports and RSS can be different. RSS counts shared pages too, so do not add it up."""

# ------------------------------------------------------------------ part 2
S1 = """A server keeps everything in one data directory. `ALTER SYSTEM` writes a setting to `postgresql.auto.conf`, and the context of the setting says if a reload is enough or a restart is necessary.

`initdb` makes the directory. On PostgreSQL 18 it printed `Data page checksums are enabled.` first: page checksums are on by default now. With a checksum, a page that the disk damaged fails when PostgreSQL reads it. PostgreSQL calls one data directory and its server a cluster, which is not the cluster of Neo4j.

On the test Mac, the data directory of the image was `/var/lib/postgresql/18/docker`. It holds these parts:

- `base/`: one folder for each database, named by its OID. The table `payments` is the file `base/16492/17439`.
- `global/`: the data of the full cluster, for example the roles and the list of databases.
- `pg_wal/`: the write-ahead log, in files of 16 MB.
- `pg_hba.conf`, `postgresql.conf` and `postgresql.auto.conf`: the settings.

`postgresql.auto.conf` comes after `postgresql.conf`, so its values win. A `-c name=value` on the command line of the server wins over both.

A change applies only when the server reads the files again. The column `context` of `pg_settings` says when:

| context | settings on the test Mac | a change applies |
|---|---|---|
| user | 151 | after a reload, or at once with `SET` in one session |
| sighup | 105 | after a reload, `SELECT pg_reload_conf()` |
| postmaster | 70 | after a restart |
| superuser | 53 | after a reload, or with `SET` by a superuser |
| internal | 20 | never: fixed at build or at `initdb` |

A reload sends SIGHUP to the postmaster, and it passes the signal to each child. `pg_reload_conf()` only sends the signal. On the test Mac, a `SHOW work_mem` right after it still printed 4MB, and after `SELECT pg_sleep(1)` it printed 16MB. A restart stops each process and drops each connection. A restart setting that changed gets `pending_restart = true`, and the log says `parameter "shared_buffers" cannot be changed without restarting the server`.

The box changes three settings. On the test Mac, after the reload, `work_mem` was 16MB and `shared_buffers` was still 128MB. After the restart, `shared_buffers` was 256MB.

Next action: run the box, and predict which of the three settings is live after the reload."""

FIG1 = figure(
    "A reload applies work_mem, not shared_buffers",
    "The path of the three changes of the box, from left to right.",
    flow("Flow in four stages: ALTER SYSTEM writes postgresql.auto.conf. pg_reload_conf makes work_mem 16MB live. "
         "shared_buffers gets pending_restart. A restart makes it 256MB.",
         [("ALTER SYSTEM", "auto.conf written", "sky"), ("reload", "work_mem 16MB", "mint"),
          ("pending_restart", "shared_buffers", "acc"), ("restart", "256MB", "mint")]),
    flow("Flow: ALTER SYSTEM, then reload makes work_mem live, shared_buffers waits with pending_restart, a restart applies it.",
         [("ALTER SYSTEM", "postgresql.auto.conf written", "sky"), ("pg_reload_conf()", "work_mem is 16MB", "mint"),
          ("pending_restart", "shared_buffers waits", "acc"), ("restart", "shared_buffers is 256MB", "mint")], wide=False),
    "Run of the box on the test Mac with PostgreSQL 18.7. `work_mem` has the context user, `shared_buffers` the context postmaster.")

TRY1 = sh("in the labs folder", f"""
{DC} exec db psql -U sfz -d course -c "SHOW data_directory" -c "SELECT pg_relation_filepath('payments')"

{DC} exec db psql -U sfz -d course
-- in psql:
ALTER SYSTEM SET work_mem = '16MB';
ALTER SYSTEM SET log_min_duration_statement = '250ms';
ALTER SYSTEM SET shared_buffers = '256MB';
SELECT pg_reload_conf();
SELECT pg_sleep(1);
SHOW work_mem;
SHOW shared_buffers;
SELECT name, setting, unit, pending_restart FROM pg_settings WHERE pending_restart;
\\q

{DC} restart db
{DC} exec db psql -U sfz -d course -c "SHOW shared_buffers" -c "ALTER SYSTEM RESET ALL"
{DC} restart db
""")

EXPECT1 = """```text
        data_directory
-------------------------------
 /var/lib/postgresql/18/docker
 pg_relation_filepath
----------------------
 base/16492/17439
```

In psql, after the reload:

```postgresql
 work_mem
----------
 16MB
 shared_buffers
----------------
 128MB
      name      | setting | unit | pending_restart
----------------+---------+------+-----------------
 shared_buffers | 16384   | 8kB  | t
```

After the restart, `SHOW shared_buffers` prints `256MB`, and `ALTER SYSTEM RESET ALL` empties `postgresql.auto.conf`. The second restart puts 128MB back. `shared_buffers` counts pages of 8 kB, so 16384 pages are 128 MB. Your OIDs can be different. Headers and row counts are not shown."""

# ------------------------------------------------------------------ part 3
S2 = """A new backend reads `pg_hba.conf` from the top, and the first line that matches the connection decides. No later line gets a turn.

HBA means host-based authentication. Each line has five columns:

1. Type: `local` is the Unix socket, `host` is TCP, and `hostssl` is TCP with TLS only.
2. Database: a name, a list, or `all`. `all` does not match a replication connection, which needs the keyword `replication`.
3. User: a name, `all`, or `+ops` for each member of the group `ops`.
4. Address: a CIDR block such as `10.20.0.0/16`. An IPv4 block never matches an IPv6 client.
5. Method: `scram-sha-256` checks a password without sending it, `peer` trusts the operating system user on the socket, `trust` asks nothing, and `reject` refuses.

In the post office, the file is the list at the door, and the guard reads it from the top. If the matching line says `reject`, the client goes home, even if a later line trusts it. If no line matches, the client gets `no pg_hba.conf entry for host`. So put narrow lines first and a reject line last.

The box puts `host course sfz 127.0.0.1/32 reject` at the top and tries four connections. On the test Mac:

- TCP to `course` from 127.0.0.1 failed with `pg_hba.conf rejects connection`.
- TCP to the database `sfz` got in: line 1 names only `course`.
- The socket got in: line 1 is `host`, not `local`.
- `-h localhost` got in from `::1`, an IPv6 address, past the IPv4 block.

So a line that keeps somebody out must cover the socket and both kinds of address.

The image of the lab trusts each local connection. That is good for a lab on your laptop only. A real server uses `peer` on the socket for administrators, `hostssl ... scram-sha-256` from each network of the services, and a last `reject` line.

The server reads the file at start and at each reload. `pg_hba_file_rules` shows the file as it is now, with an `error` column for a bad line, so read it before you reload. Keep one session open during the reload, and test with a second one.

Next action: run the box, and predict which of the four connections get in."""


def hba(wide):
    rows = [("host course sfz 127.0.0.1/32 reject", "TCP to course: refused", "acc"),
            ("local all all trust", "socket to course: in", "stone"),
            ("host all all 127.0.0.1/32 trust", "TCP to sfz: in", "stone"),
            ("host all all ::1/128 trust", "localhost from ::1: in", "stone"),
            ("host all all all scram-sha-256", "any other address: password", "stone")]
    label = ("pg_hba.conf after the box, read from the top. Rule 1, host course sfz 127.0.0.1/32 reject, refuses TCP to course. "
             "Rule 2, local all all trust, lets the socket in. Rule 3 lets TCP to the database sfz in. Rule 4, for ::1, lets "
             "localhost in. The last rule asks other addresses for a password.")
    W = 700 if wide else 340
    s = Svg(W, 26 + 5 * 58, label)
    s.text(W / 2, 16, "pg_hba.conf, read from the top", "cap mute")
    for i, (line, sub, hue) in enumerate(rows):
        y = 26 + i * 58
        if wide:
            s.card(130, y, 440, 48, line, hue, "lbl code", sub=f"rule {i + 1 if i < 4 else 8}: {sub}")
        else:
            s.card(10, y, 320, 48, line, hue, "lbl code", sub=sub)
    return s.svg()


FIG2 = figure(
    "Each client stops at the first line it matches",
    "Five of the eight rules after the box, from the top. Under each rule: the connection of the box that it decided.",
    hba(True), hba(False),
    "From `pg_hba_file_rules` and the four connections of the box, on the test Mac with PostgreSQL 18.7. Rules 5 to 7 are for replication.")

TRY2 = sh("in the labs folder", f"""
{DC} exec -u postgres db \\
  sed -i '1i host  course  sfz  127.0.0.1/32  reject' /var/lib/postgresql/18/docker/pg_hba.conf
{DC} exec db psql -U sfz -d course -c "SELECT pg_reload_conf()"
{DC} exec db psql -U sfz -d course -c "SELECT rule_number, line_number, type, database, user_name, address, auth_method FROM pg_hba_file_rules ORDER BY rule_number"

{DC} exec db psql -h 127.0.0.1 -U sfz -d course -c "SELECT 1"
{DC} exec db psql -h 127.0.0.1 -U sfz -d sfz -c "SELECT 'in' AS result"
{DC} exec db psql -U sfz -d course -c "SELECT 'in' AS result"
{DC} exec db psql -h localhost -U sfz -d course -c "SELECT inet_client_addr()"

{DC} exec -u postgres db sed -i '1d' /var/lib/postgresql/18/docker/pg_hba.conf
{DC} exec db psql -U sfz -d course -c "SELECT pg_reload_conf()"
""")

EXPECT2 = """```postgresql
 rule_number | line_number | type  |   database    | user_name |  address  |  auth_method
-------------+-------------+-------+---------------+-----------+-----------+---------------
           1 |           1 | host  | {course}      | {sfz}     | 127.0.0.1 | reject
           2 |         118 | local | {all}         | {all}     |           | trust
           3 |         120 | host  | {all}         | {all}     | 127.0.0.1 | trust
           4 |         122 | host  | {all}         | {all}     | ::1       | trust
           5 |         125 | local | {replication} | {all}     |           | trust
           6 |         126 | host  | {replication} | {all}     | 127.0.0.1 | trust
           7 |         127 | host  | {replication} | {all}     | ::1       | trust
           8 |         129 | host  | {all}         | {all}     | all       | scram-sha-256
(8 rows)
```

Then the four connections:

```text
psql: error: connection to server at "127.0.0.1", port 5432 failed: FATAL:  pg_hba.conf rejects connection for host "127.0.0.1", user "sfz", database "course", no encryption
 result
--------
 in
 result
--------
 in
 inet_client_addr
------------------
 ::1
```

The last two commands take the line out and reload. The reload outputs are not shown."""

# ------------------------------------------------------------------ part 4
S3 = """Give the service a login role with only the verbs that it uses, and let a role with no login own the tables. Each other statement then fails with SQLSTATE 42501.

The image gives you one account, `sfz`, and it is a superuser: no check applies to it. If the payments service logs in as `sfz`, a bug or an SQL injection can drop `payments` or read each customer.

PostgreSQL has one kind of account, the role. A role with `LOGIN` can connect. A role without it is a group: `GRANT ops TO asha` gives asha what `ops` has. Roles belong to the full cluster. The role that creates a table owns it, and only the owner or a superuser can `ALTER` or `DROP` it. So use two roles:

- `ledger_owner`, with no login, owns the schema `ledger` and its tables. Migrations run as an administrator after `SET ROLE ledger_owner`.
- `payments_app` logs in, and gets `USAGE` on the schema and `SELECT, INSERT, UPDATE` on its tables.

A privilege is one verb on one object: SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER and MAINTAIN. `\\dp payments` prints them as letters. `payments_app=arw/sfz` is INSERT (a), SELECT (r) and UPDATE (w), granted by `sfz`. No GRANT gives DROP: only the owner can drop.

The box gives `payments_app` three verbs on `payments` and `refunds`. On the test Mac:

| Statement as `payments_app` | Result |
|---|---|
| `SELECT count(*) FROM payments` | 37 |
| `UPDATE payments ...` | `UPDATE 1` |
| `SELECT count(*) FROM customers` | `permission denied for table customers` |
| `DROP TABLE payments` | `must be owner of table payments` |
| `TRUNCATE refunds` and `DELETE FROM refunds` | `permission denied for table refunds` |
| `CREATE TABLE scratch (id int)` | `permission denied for schema public` |

The last line is a rule of PostgreSQL 15 and later. The schema `public` belongs to `pg_database_owner`, and other roles get only USAGE (`=U` in `\\dn+`).

One trap waits. `GRANT ... ON ALL TABLES IN SCHEMA` covers only the tables of today. `ALTER DEFAULT PRIVILEGES FOR ROLE ledger_owner` covers the tables that `ledger_owner` creates later. On the test Mac, a table that `sfz` created in the same schema got no grant, so name the role that runs the migrations.

Next action: run the box, and predict which of the seven statements succeed."""

TRY3 = psql("psql: first as sfz, then as payments_app", """
-- as sfz
CREATE ROLE payments_app LOGIN PASSWORD 'app-secret';
GRANT SELECT, INSERT, UPDATE ON payments, refunds TO payments_app;
\\dp payments
\\dn+ public

-- as payments_app
SELECT current_user, count(*) FROM payments;
BEGIN; UPDATE payments SET status = 'succeeded' WHERE payment_id = 36; ROLLBACK;
SELECT count(*) FROM customers;
DROP TABLE payments;
TRUNCATE refunds;
DELETE FROM refunds WHERE refund_id = 1;
CREATE TABLE scratch (id int);
""")

EXPECT3 = """As `sfz`:

```postgresql
                                Access privileges
 Schema |   Name   | Type  |  Access privileges   | Column privileges | Policies
--------+----------+-------+----------------------+-------------------+----------
 public | payments | table | sfz=arwdDxtm/sfz    +|                   |
        |          |       | payments_app=arw/sfz |                   |

  Name  |       Owner       |           Access privileges            |      Description
--------+-------------------+----------------------------------------+------------------------
 public | pg_database_owner | pg_database_owner=UC/pg_database_owner+| standard public schema
        |                   | =U/pg_database_owner                   |
```

As `payments_app`:

```postgresql
 current_user | count
--------------+-------
 payments_app |    37
BEGIN
UPDATE 1
ROLLBACK
ERROR:  permission denied for table customers
ERROR:  must be owner of table payments
ERROR:  permission denied for table refunds
ERROR:  permission denied for table refunds
ERROR:  permission denied for schema public
LINE 1: CREATE TABLE scratch (id int);
                     ^
```

With `\\set VERBOSITY verbose`, an error shows its code: `ERROR:  42501: permission denied for table refunds`. Clean up as `sfz`: `DROP OWNED BY payments_app; DROP ROLE payments_app;`."""

# ------------------------------------------------------------------ part 5
S4 = """A new connection costs a fork and a login, so keep a few connections open and busy. When many services share one server, put a pooler such as PgBouncer between them.

The box runs pgbench, the benchmark of PostgreSQL. Eight clients read rows by primary key for 10 seconds. They use open connections first, then a new connection for each transaction (`-C`). On the test Mac, in three runs:

- Socket, open connections: 76,398 to 91,003 transactions a second.
- TCP with a password, open connections: 71,902 to 81,121.
- Socket, a new connection each time: 2,668 to 2,727. Each connection took about 1.45 ms.
- TCP with a password, a new connection each time: 493 to 513. Each connection took 7.8 to 8.1 ms.

The query was the same in each run. The difference is the fork, the login and the cold private memory of a new backend. The password login uses SCRAM, which hashes the password `scram_iterations` times, 4,096 on the test Mac, so that a stolen hash is slow to crack. The times change with the load of the computer.

An open connection also costs memory. In `ps` each backend showed about 18 MB of RSS, but most of it is shared. Its private dirty memory was about 2.7 MB.

`max_connections` caps the backends at 100, and 3 of them are for superusers. On the test Mac, with 97 sessions open, a normal role got `remaining connection slots are reserved for roles with the SUPERUSER attribute`. At 100, `sfz` got `sorry, too many clients already`. A cap of 2,000 removes the error, and 2,000 processes then fight for the same CPU cores.

A pool in your service, such as HikariCP, keeps its connections open and lends them out. When thirty services each keep ten, the pools add up. PgBouncer sits between them and holds a few server connections. In transaction mode, it lends a server connection to a client for one transaction only. In the post office, that is a queue in front of a few windows.

Transaction mode breaks what a session keeps between transactions. The PgBouncer feature page lists `SET`, `LISTEN`, `WITH HOLD` cursors, `PREPARE` and session advisory locks. Protocol-level prepared statements work if `max_prepared_statements` is above 0.

Next action: run the box, and predict the ratio between the two socket runs."""

MS = [("TCP, new each time", 15.9, "15.9 ms", "peach"), ("Socket, new each time", 2.97, "2.97 ms", "peach"),
      ("TCP, open", 0.104, "0.10 ms", "sky"), ("Socket, open", 0.094, "0.09 ms", "sky")]
FIG4 = figure(
    "Reconnecting makes a query 150 times slower",
    "The time of one transaction for one client, in ms: 8 clients divided by the transactions a second, mean of three runs.",
    bars(MS, 16, "Bars: TCP with a new connection each time 15.9 ms per transaction, socket with a new connection 2.97 ms, TCP open 0.10 ms, socket open 0.09 ms.", 0),
    bars(MS, 16, "Bars: TCP new 15.9 ms, socket new 2.97 ms, TCP open 0.10 ms, socket open 0.09 ms per transaction.", 0, wide=False),
    "From pgbench on PostgreSQL 18.7 in Docker on the test Mac, `-S -c 8 -j 4 -T 10`: 84,693, 77,234, 2,693 and 503 transactions a second. TCP uses scram-sha-256.")

TRY4 = sh("in the labs folder", f"""
{DC} exec db createdb -U sfz bench
{DC} exec db pgbench -U sfz -i -s 5 -q bench

# 8 clients, 4 threads, 10 seconds of primary-key SELECTs (-S), no vacuum first (-n)
{DC} exec db pgbench -U sfz -n -S -c 8 -j 4 -T 10 bench | tail -2
{DC} exec db pgbench -U sfz -n -S -C -c 8 -j 4 -T 10 bench | tail -2

# over TCP with a password; hostname -i is the address of the container
{DC} exec -e PGPASSWORD=sfz db \\
  bash -c 'pgbench -h $(hostname -i) -U sfz -n -S -C -c 8 -j 4 -T 10 bench | tail -2'
{DC} exec db dropdb -U sfz bench
""")

EXPECT4 = """One run on the test Mac (the setup lines are not shown):

```text
initial connection time = 2.711 ms
tps = 76397.526959 (without initial connection time)
average connection time = 1.432 ms
tps = 2726.523004 (including reconnection times)
average connection time = 8.088 ms
tps = 492.871255 (including reconnection times)
```

The same 8 clients did about 28 times fewer transactions when each one connected first. Over TCP with a password, they did about 150 times fewer than the open TCP runs of the text. Your numbers depend on your computer and on what else Docker runs."""

# ------------------------------------------------------------------ the record
L = {
 "id": "store-14",
 "format": 2,
 "title": "Running PostgreSQL: processes, configuration, roles and connections",
 "minutes": 65,
 "goal": "By the end, you can name the processes of a PostgreSQL server and the cost of one connection. You can also tell a reload from a restart and predict who `pg_hba.conf` lets in. Then you can give a service only its verbs, and say when to add a pooler.",
 "before": [
  {"id": "sql-10", "idea": "A connection to PostgreSQL is slow to open and fast to use, so a service keeps a pool of open connections."},
  {"id": "store-03", "idea": "A buffer pool keeps pages of the files in memory, so that the next read of a page needs no disk."},
  {"id": "os-02", "idea": "`fork()` makes a copy of a running process, with its own PID and its own memory."}
 ],
 "warmup": {
  "q": "Thirty payment services keep ten connections each to PostgreSQL, and new ones fail with `sorry, too many clients already`. What does each open connection cost the server?",
  "options": ["About a hundred bytes in a list of connections", "One thread that shares all memory of one server process",
              "One process of its own, with private memory, until the client leaves", "Nothing until the first query"],
  "answer": 2,
  "why": "The postmaster forks one backend process for each connection, and the process ends when the client leaves. On the test Mac, an idle backend had about 2.7 MB of private dirty memory, and a new connection took 1.4 to 8.1 ms. PostgreSQL has no mode with a thread for each connection."
 },
 "sections": [
  {"h": "One process for each connection", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: How connections are established", "url": PG + "connect-estab.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Resource consumption", "url": PG + "runtime-config-resource.html", "kind": "docs"}],
   "try": {"title": "Count the processes, then add two", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "In terminal 1, list the processes. Count them.",
              "Start the two sleeping clients in terminals 2 and 3.",
              "In terminal 1, list the processes again, and read `pg_stat_activity`."],
    "code": TRY0, "expect": EXPECT0}},
  {"h": "The data folder: reload or restart", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Database file layout", "url": PG + "storage-file-layout.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Setting parameters", "url": PG + "config-setting.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_settings", "url": PG + "view-pg-settings.html", "kind": "docs"}],
   "try": {"title": "Change three settings, then restart", "minutes": 6,
    "steps": ["Run the first command: the data directory and the file of `payments`.",
              "Open psql, and run the session. Predict each SHOW before you run it.",
              "Restart, read `shared_buffers` again, then reset the settings and restart again."],
    "code": TRY1, "expect": EXPECT1}},
  {"h": "pg_hba.conf: the first match decides", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: The pg_hba.conf file", "url": PG + "auth-pg-hba-conf.html", "kind": "docs"}],
   "try": {"title": "Lock out one connection", "minutes": 5,
    "steps": ["Run the first block: a reject line at the top, a reload, the rules.",
              "Predict which of the four connections get in. Then run them.",
              "Run the last two commands. They take the line out and reload."],
    "code": TRY2, "expect": EXPECT2}},
  {"h": "Roles: an owner and an app role", "body": S3,
   "no_figure": "The roles and their results are a table: seven statements, each with its result. The drawing of two roles and their grants adds no relation that the table does not show.",
   "refs": [{"title": "PostgreSQL 18: Privileges", "url": PG + "ddl-priv.html", "kind": "docs"},
            {"title": "PostgreSQL 18: ALTER DEFAULT PRIVILEGES", "url": PG + "sql-alterdefaultprivileges.html", "kind": "docs"}],
   "try": {"title": "A role for payments, and no more", "minutes": 5,
    "steps": ["Open psql as `sfz`: `docker compose -f env/postgres.yml exec db psql -U sfz -d course`.",
              "Run the part as `sfz`, and read the letters of `\\dp`.",
              "Open a second psql with `-U payments_app` in place of `-U sfz`.",
              "Predict which statements succeed. Then run the part as `payments_app`."],
    "code": TRY3, "expect": EXPECT3}},
  {"h": "A connection costs a fork and a login", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: pgbench", "url": PG + "pgbench.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Connections and authentication", "url": PG + "runtime-config-connection.html", "kind": "docs"},
            {"title": "PgBouncer: Features", "url": "https://www.pgbouncer.org/features.html", "kind": "docs"}],
   "try": {"title": "Measure the cost of a connection", "minutes": 5,
    "steps": ["Create the scratch database `bench`, and fill it with the first two commands.",
              "Predict the ratio of the two socket runs. Then run them.",
              "Run the TCP run, then drop `bench`."],
    "code": TRY4, "expect": EXPECT4}}
 ],
 "analogy": "Picture the post office of the lesson on JDBC. Each connection is one clerk at one window, with one server process behind it. A new connection is a new window: somebody sets up the desk and checks an ID before the first form. The list of rules at the door is `pg_hba.conf`, and the guard stops at the first rule that fits. PgBouncer is one queue in front of a few windows.\n\nThe picture breaks at the number of windows. A post office that opens 2,000 windows needs 2,000 desks. PostgreSQL needs memory for each backend, and all of them share the same few CPU cores.",
 "in_your_world": "On a PostgreSQL server that you can reach, run `SELECT state, count(*) FROM pg_stat_activity GROUP BY state;`. Each idle row is a process with its own memory. Check which role your service uses: if it is the owner of the tables or a superuser, give it a role with only its verbs. Before you add PgBouncer in transaction mode, search your code for `SET`, `LISTEN` and advisory locks.",
 "mistake": "The usual mistake is to raise `max_connections` when `sorry, too many clients already` appears. The error goes away, and each new connection is one more process with its own memory, on the same CPU cores. Count the connections of all pools together first. Then shrink the pools, or put PgBouncer in front.",
 "worked": {
  "title": "Set up a service role that also covers future tables",
  "steps": [
   {"say": "Create the owner with no login, its schema, and the login role of the service. The service may look up objects in the schema.", "lang": "sql",
    "code": "CREATE ROLE ledger_owner NOLOGIN;\nCREATE SCHEMA ledger AUTHORIZATION ledger_owner;\nCREATE ROLE payments_app LOGIN PASSWORD 'app-secret';\nGRANT USAGE ON SCHEMA ledger TO payments_app;"},
   {"say": "Give the verbs for each table that `ledger_owner` creates later. `FOR ROLE` names the role that runs the migrations.", "lang": "sql",
    "code": "ALTER DEFAULT PRIVILEGES FOR ROLE ledger_owner IN SCHEMA ledger\n    GRANT SELECT, INSERT, UPDATE ON TABLES TO payments_app;"},
   {"say": "Run a migration as the owner, and check the result without a login as the service. On the test Mac, the service had INSERT and did not have DELETE.", "lang": "sql",
    "code": "SET ROLE ledger_owner;\nCREATE TABLE ledger.payouts (payout_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, amount_minor bigint NOT NULL);\nRESET ROLE;\nSELECT has_table_privilege('payments_app', 'ledger.payouts', 'INSERT') AS can_insert,   -- t\n       has_table_privilege('payments_app', 'ledger.payouts', 'DELETE') AS can_delete;   -- f"},
   {"say": "Check the trap. A table that `sfz` creates in the same schema gets no grant, because the default privileges belong to `ledger_owner`.", "lang": "sql",
    "code": "CREATE TABLE ledger.fees (id int);    -- as sfz\nSELECT has_table_privilege('payments_app', 'ledger.fees', 'SELECT') AS can_read_fees;   -- f"}
  ]
 },
 "lab": {
  "title": "An HBA evaluator, a settings reader and a least-privilege role",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/store/l14/Hba.kt", f"{lab}/main/kotlin/sfz/store/l14/Settings.kt",
            f"{lab}/main/resources/sfz/store/l14/least_privilege.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.store.l14.*'",
  "steps": [
   "Run the tests from the `labs` folder with Docker on. On the test Mac, 23 of 29 failed.",
   "In `Hba.kt`, write `inCidr`, then `decide`: the first line whose type, database, user and address match decides.",
   "In `Settings.kt`, map each `pg_settings.context` to `HowToChange`, read settings in order, and list the pending restarts.",
   "Rewrite `least_privilege.sql` from its comment. The tests log in as `payments_app` and expect SQLSTATE 42501 for each refusal.",
   "Run the tests again until all 29 pass."
  ],
  "hints": [
   "`inCidr`: if the two addresses have different lengths, return false. For bit `i`, the mask is `0x80 ushr (i % 8)` on byte `i / 8`.",
   "`decide`: a replication connection matches only the database keyword `replication`; `+ops` matches each member of `ops`.",
   "`least_privilege.sql`: list the verbs for each table, then add `ALTER DEFAULT PRIVILEGES FOR ROLE ledger_owner IN SCHEMA ledger`."
  ],
  "done_when": "All 29 tests in `HbaTest`, `SettingsTest` and `LeastPrivilegeTest` pass."
 },
 "drill": {
  "title": "A read-only role and its HBA line",
  "minutes": 4,
  "prompt": "Close the lesson. Write the SQL for a login role `reports` that reads each table of the schema `ledger` and nothing else. Include the tables that `ledger_owner` creates later. Then write the `pg_hba.conf` line that lets it connect to `payments` from 10.40.0.0/24 with a password, over TLS only. Say where the line goes and how it takes effect.",
  "answer": {"lang": "sql", "src": "CREATE ROLE reports LOGIN PASSWORD 'long-random-secret';\nGRANT USAGE ON SCHEMA ledger TO reports;\nGRANT SELECT ON ALL TABLES IN SCHEMA ledger TO reports;        -- the tables of today\nALTER DEFAULT PRIVILEGES FOR ROLE ledger_owner IN SCHEMA ledger\n    GRANT SELECT ON TABLES TO reports;                         -- the tables of later\n\n-- pg_hba.conf, above each broader host line and above the last reject:\n-- hostssl  payments  reports  10.40.0.0/24  scram-sha-256\nSELECT line_number, error FROM pg_hba_file_rules WHERE error IS NOT NULL;\nSELECT pg_reload_conf();\n"}
 },
 "recap": [
  "The postmaster forks one backend process for each connection, next to a few helper processes and the shared memory with `shared_buffers`.",
  "One data directory holds each database, the log and the settings, and the context of a setting says if a reload is enough.",
  "`pg_hba.conf` is read from the top, and the first line that matches type, database, user and address decides.",
  "A service gets a login role with only its verbs, and a role with no login owns the tables and covers future tables.",
  "A new connection costs a fork and a login, so keep connections few and pooled, and put PgBouncer in front of many services."
 ],
 "quiz": [
  {"q": "You run `ALTER SYSTEM SET shared_buffers = '256MB'` and `SELECT pg_reload_conf()`. What does `SHOW shared_buffers` print?",
   "options": ["256MB, because the reload read the file", "128MB, and `pending_restart` is true for the setting",
               "An error, because the setting needs `SET`", "256MB in new sessions and 128MB in old ones"],
   "answer": 1,
   "why": "`shared_buffers` has the context postmaster: shared memory is set up at start. On the test Mac, the reload kept 128MB, `pending_restart` was true, and the log said that the setting cannot change without a restart. After the restart it was 256MB."},
  {"q": "The first line of `pg_hba.conf` is `host all all 0.0.0.0/0 reject`. Below it is `host all all 127.0.0.1/32 trust`. What occurs to a TCP client from 127.0.0.1?",
   "options": ["It gets in, because the trust line is more exact", "It is refused, because the first matching line decides",
               "It gets a password prompt", "The server does not reload the file"],
   "answer": 1,
   "why": "The backend reads from the top and stops at the first line that matches. 127.0.0.1 is in 0.0.0.0/0, so the reject line decides. A client from `::1` gets in, because an IPv4 block does not match IPv6."},
  {"q": "`payments_app` has SELECT, INSERT and UPDATE on `refunds`. What does `TRUNCATE refunds` do?",
   "options": ["It works, because UPDATE covers each row", "It fails with `permission denied for table refunds`",
               "It works in a transaction only", "It fails with `must be owner of table refunds`"],
   "answer": 1,
   "why": "TRUNCATE is a privilege of its own, and so is DELETE. On the test Mac, both failed with SQLSTATE 42501. `must be owner` is the error of DROP, which no GRANT gives."},
  {"q": "In the lesson on JDBC, a service keeps a pool of connections. Thirty copies of the service keep ten each. What is the best change when the server runs out of slots?",
   "options": ["Raise `max_connections` to 2,000", "Open a new connection for each query",
               "Count all pools together, then shrink them or add PgBouncer", "Change each connection to a thread"],
   "answer": 2,
   "why": "300 connections are 300 processes. A higher cap moves the problem to memory and CPU. A new connection for each query was about 150 times slower over TCP on the test Mac. PgBouncer lets many client connections share a few server connections.",
   "from": "sql-10"},
  {"q": "A service moves to PgBouncer in transaction mode. It sets `SET search_path = ledger` once after it connects. What can occur?",
   "options": ["Nothing: PgBouncer keeps the setting for the client", "A later transaction runs on another server connection without the setting",
               "PgBouncer refuses the connection", "PostgreSQL applies the setting to each connection"],
   "answer": 1,
   "why": "In transaction mode, PgBouncer lends a server connection for one transaction only. The PgBouncer feature page lists SET as not compatible with transaction pooling. Put the setting in the role (`ALTER ROLE ... SET`) or use `SET LOCAL` in each transaction."}
 ],
 "terms": [
  {"term": "Postmaster", "plain": "The first process of a PostgreSQL server. It listens for connections and forks a backend for each one."},
  {"term": "Backend", "plain": "One server process that serves one connection until the client leaves."},
  {"term": "Data directory", "plain": "The folder with all databases, the write-ahead log and the settings files of one server."},
  {"term": "Setting context", "plain": "The column of `pg_settings` that says if a change needs a reload, a restart or only `SET`."},
  {"term": "pg_hba.conf", "plain": "The list of rules that decides who can connect; the first line that matches decides."},
  {"term": "Role", "plain": "The one kind of account in PostgreSQL. With LOGIN it can connect; without it, it is a group."},
  {"term": "Connection pooler", "plain": "A program such as PgBouncer that lets many client connections share a few server connections."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to raise `max_connections` from 100 to 2,000 for thirty payment services. Explain what a connection costs PostgreSQL, and what you suggest.",
  "answer": "Each connection is a backend process that the postmaster forks, with its own private memory, about 2.7 MB when idle on the test Mac and more after work. A new connection also costs a fork and a login: over TCP with a password it took about 8 ms, and pgbench did about 150 times fewer transactions when each one connected first. A cap of 2,000 removes the error, but 2,000 processes fight for the same CPU cores. I suggest counting the connections of all pools together, making each pool small, and putting PgBouncer in transaction mode in front. First I check that the services keep nothing in the session, such as SET or LISTEN."
 },
 "deeper": {
  "minutes": 10,
  "body": "Row-level security narrows the grants to rows. With `ALTER TABLE payments ENABLE ROW LEVEL SECURITY` and a policy, each query sees only the rows that the policy allows. The owner and superusers skip the policy unless the owner sets `FORCE ROW LEVEL SECURITY`. The PostgreSQL 18 page \"Row Security Policies\" gives the rules; this lesson did not run them.\n\nPgBouncer has three pool modes. Session mode keeps a server connection for the full client connection, and each feature works. Transaction mode lends it for one transaction. Statement mode lends it for one statement and forbids transactions of more than one statement. The PgBouncer feature page has the full table of what each mode supports.\n\n`scram_iterations` was 4096 on the test Mac. A higher value makes a stolen hash slower to crack, and it makes each login slower too, which the reconnect runs of the box show."
 },
 "sources": [
  {"title": "PostgreSQL 18: How connections are established", "url": PG + "connect-estab.html"},
  {"title": "PostgreSQL 18: Database file layout", "url": PG + "storage-file-layout.html"},
  {"title": "PostgreSQL 18: The pg_hba.conf file", "url": PG + "auth-pg-hba-conf.html"},
  {"title": "PostgreSQL 18: Privileges", "url": PG + "ddl-priv.html"},
  {"title": "PgBouncer: Features", "url": "https://www.pgbouncer.org/features.html"}
 ]
}
out = ROOT / "content/lessons/store-14.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/store14_stage.py)
from store14_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
