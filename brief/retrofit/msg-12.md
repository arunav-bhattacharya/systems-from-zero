# msg-12 A lighter log: Redis pub/sub and Streams (format 2)

Generator: `brief/gen/msg12.py`. Record: `content/lessons/msg-12.json`. Saved runs: `brief/gen/runs/msg-12/`.
Old record (format 1): opening, closing, 5 sections, invented worker loop, flashcards.

## What changed

- 5 parts, 1,904 words (334, 385, 395, 400, 390). The video `redis-streams` stays at part 3 (index 2), "A group and
  its pending list".
- Same five subjects as before: pub/sub, a stream, a group and the PEL, claims and dead letters, Redis 8.2 to 8.8.
  Release dates of 8.2 to 8.8 removed; each version comes from the command page read now.
- New: measured trim of pending entries (nil fields, XAUTOCLAIM third list), the measured pub/sub buffer limit, and
  the measured persistence settings (appendonly no, save rule) in place of the old durability prose.
- Compare: the XAUTOCLAIM part of `CrashRecoveryDemo` in Java and Kotlin. Drill: reference `DeadLetters.sweep`
  (Kotlin, `solo`). Worked example: one poison payment through claims to the dead-letter stream.
- Analogy: drinks called out (pub/sub), the café notebook with bookmarks (stream), initials next to a line (PEL). The
  old "order board" is now the course notebook.
- before: msg-01, msg-02, msg-11; quiz from msg-01. Minutes 65: words 15, tries 20, lab 15, quiz 5, drill 5, video 5.

### Lab changes

- `CrashRecoveryDemo` (Java and Kotlin) reads the port from `REDIS_PORT` (default 6379), as other Redis demos do.
  No test, solution or exercise changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 | PUBLISH to nobody returns 0, and p-983 is gone | Sequence | Q4: payment program, Redis, screen in turns; order (subscribe, publish, close, publish to nobody) is the point |
| 2 | An entry ID is a clock time and a counter | Anatomy | Q2: one piece of data, an ID, and its two parts |
| 3 | Each entry goes out once and waits for its XACK | Sequence | Q4: w1, Redis, w2 in turns; the order of reads and XACK |
| 4 | Idle past the threshold, w1's entries go to w3 | Sequence | Q4: crash, early claim 0, claim 3 after 1.1 s |
| 5 | XACKDEL acknowledges and deletes in one step | Compare | Q3: the same stream after XACK and after XACKDEL |

figshot: 0 problems (the wide ID figure was off centre at first, moved); light and dark looked at.

## Measured facts

Test Mac: Apple M2 Max, Redis 8.10.3 (`redis:8.10.3`, `env/redis.yml`), project `msg-12` on 127.0.0.1:56270,
`down -v` after. Raw output in `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-09/r12/`.

| Fact | Result |
|---|---|
| PUBLISH with one listener 1, 1; after `CLIENT KILL TYPE pubsub` PUBLISH 0, NUMSUB 0; new SUBSCRIBE only confirmation | As in the text |
| `client-output-buffer-limit` pubsub 33554432 8388608 60; `appendonly no`; `save 3600 1 300 100 60 10000`; `stream-node-max-entries` 100, `-bytes` 4096 | `CONFIG GET` |
| XADD IDs 1797788392162-0, ...223-0, ...280-0; XLEN 3; XTRIM MAXLEN 2 returned 1, first entry p-982; blocked XREAD returned p-984 | Stream box |
| Group box: w1 1-1,1-2; w2 1-3,1-4; third read nil; 4 pending 2+2; XACK 2; read with 0 count 2 | Group box |
| XNACK FAIL 1, owner "", idle -1, count 2; CLAIM read 1-1 first (1797788408485, 2), then 1-5 (0, 0), 1-2 idle 7196 ms not claimed; IDMP same ID twice, XLEN 6, idmp-duration 100, idmp-maxsize 100; XACKDEL 1 1, XLEN 4, PEL only 1-2 | 8.x box |
| Trim to 1 with 3 pending: read 0 returns 1-1, 1-2 with nil; XAUTOCLAIM claims 1-3, lists 1-1 1-2 as deleted | Extra run |
| CrashRecoveryDemo: claimed 0 at once, 3 after 1.1 s, cursor 0-0, count 2; idle 5 ms (Java), 7 ms (Kotlin) | Java and Kotlin |
| Lab: stubs 10 of 10 fail; solution 10 pass (SettlementWorkerTest 6, DeadLettersTest 4) | `:redis:test`, `:redis:solutionTest` |

Sources read in this session: Redis pub/sub page (at-most-once, "forever lost", sharded pub/sub from 7.0); command
pages XNACK (8.8.0, SILENT, FAIL, FATAL, delivery time 0), XACKDEL (8.2.0, KEEPREF default, DELREF, ACKED),
XREADGROUP (CLAIM from 8.4, MAXCOUNT and MAXSIZE from 8.10, nil for deleted pending entries), XADD (IDMP from 8.6.0).

## Removed claims

- Release dates (August 2025, November 2025, February 2026, May 2026) of 8.2 to 8.8.
- XAUTOCLAIM from 6.2 and its deleted-ID list from 7.0 (behaviour measured, versions not read).
- "XDELEX", trim options on XADD and XTRIM in detail, and the 200 questions a second sum.
- "a million payments take a few hundred megabytes" (not measured).

## Spoken lines of the video `redis-streams` that the lesson no longer gives

- Lines 6, 8, 11, 15, 24, 40 to 42: "order board" and "board": the course picture for a log is the café notebook.
  Initials next to an order stay.
- Lines 63 to 66: a Java and Kotlin worker loop that is not in the lab (the lab worker is Java only).
The facts of the video (1-1 to 1-4 split, nil on the third read, PEL, count 2 after a read with 0, 1-5 not given to
w3) agree with the runs.

## Not tested

- A slow pub/sub listener cut off by the buffer limit.
- Sharded pub/sub, Redis Cluster, failover loss of confirmed entries.
- XNACK SILENT and FATAL; XACKDEL with ACKED and DELREF; MAXCOUNT and MAXSIZE.
