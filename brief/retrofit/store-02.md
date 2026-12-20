# store-02 Pages, tuples and heap files (format 2)

Generator: `brief/gen/store02.py`. Record: `content/lessons/store-02.json`. Old record: format 1, 4 sections, opening,
closing, a stepper, flashcards, about 6,500 words.

## What changed

- 4 parts, 1,413 words of prose (328, 376, 322, 387), same subjects and order: pages, the slotted page, delete and
  VACUUM, the row header and TOAST. Part 2 (index 1) keeps the subject of the video `slotted-pages`.
- New keys: `format`, `before` (store-01, os-09), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of the old section 2. `compare` is now a table (PostgreSQL
  page and lab page); the old SQLite compare moved to Go deeper in two sentences.
- The drill answer is read from the lab solution (`insert`, `compact`, `liveBytes`), not typed again.
- Lab task: same file and 10 tests, 5 steps and 3 hints. `needs`: JDK 21. No lab code, test or solution changed.
- Analogy: one level of a car park with a numbered board at the entrance (board = slot array, car = row, ticket
  "level 0, line 4" = ctid; cars move closer, the board is corrected, the ticket still finds the car). The old video's
  filing drawer was dropped: txn-04 uses a drawer for the undo log. "Parking" elsewhere in the course is a term (msg-09,
  os-05), and net-08 names a car park only in passing as a bottleneck. The old video's drawer lines no longer match the
  lesson picture.
- Minutes: 60, an estimate: 1,413 words (11), try boxes 17, lab 15, quiz 5, drill 5, video 5.1. Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A table is a file of 8 KB pages | Page n starts at byte n × 8192 | Anatomy | Q2: one piece of data (the table file) and its parts (pages, with their first byte). Q1 no: the row counts are not a comparison |
| 2 The slotted page | Slots fill from the front, rows from the back | Anatomy | Q2: one page and its parts (header, line pointers, free gap, rows) with the byte borders |
| 3 A delete marks, VACUUM frees | VACUUM moves row 4, and its slot stays 4 | Compare | Q3: the same four slots before and after VACUUM; the drawing shows the new offset in the same slot |
| 4 What a row costs, and TOAST | Half of row 1 is its header | Anatomy | Q2: one row and its parts (header, columns, padding) |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs store-02`: 0 problems (after the phone drawings
were moved to the centre); light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3, PostgreSQL 18.7 in `env/postgres.yml`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-01/s02.txt`. Each box was run one time as the
text gives it, with `docker compose -p store-02 ... -f <scratch>/port2.yml` (port 55721), then `down -v`.

| Fact in the text | Result |
|---|---|
| 1,000 rows: 57,344 bytes, 7 pages, 157 rows on pages 0 to 5, 58 on page 6; `(0,157)`, `(1,1)` | As in the text (file 17602) |
| Side files `17602_fsm` and `17602_vm` | `ls -l` in the container |
| Page 0: `lower` 652, `upper` 656, `special` 8192; rows at 8144, 8096, 8048 ... 704, 656, length 48, `t_hoff` 24 | As in the text |
| DELETE: `t_xmax` 858 on rows 2 and 3; VACUUM: `upper` 752, slots 2 and 3 unused, row 4 from 8000 to 8096; file 57,344; new row `(0,2)` | As in the text |
| TOAST: 20,000 x `A` stored 241 bytes, row 269; md5 string 12,800 bytes, row 46; chunks 6 x 1,996 and 1 x 824 | As in the text |
| Row 1 layout: id 8, `'acct-1'` 7 (length byte 0x0f + 6 letters), 1 pad, amount 8 | `t_data` = `\x0100000000000000 0f616363742d31 00 6400000000000000`; `pg_column_size(ROW(...))` 48 |
| Solution tests | 10 tests, 0 failures |
| Stubs | 10 tests, 10 failed |

All old values matched; the file number changed (17600 to 17602).

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Page header 24 bytes, `pd_lower`/`pd_upper`; line pointer 4 bytes; rows from the end; no special area in tables; a line pointer is never moved until it is freed; tuple header 23 bytes | PostgreSQL 18 docs, storage-page-layout |
| One file per table under `base/<db>/<filenode>`; 1 GB segments | storage-file-layout |
| Free space map: one byte for each page, `_fsm` fork | storage-fsm |
| TOAST: about 2 kB threshold, compress first, chunks of about 2,000 bytes (four on a page), 18-byte pointer, 1 GB limit | storage-toast |
| VACUUM FULL writes a new file with an `ACCESS EXCLUSIVE` lock; plain VACUUM keeps the space for the same table | sql-vacuum |
| HOT: no indexed column changed, room on the page, no new index entries, redirect; fillfactor | storage-hot |
| SQLite cell pointers in key order | sqlite.org fileformat2 |

## Removed claims

| Claim | Reason |
|---|---|
| With an index, a dead slot waits as `lp_flags = 3` until the index entries are gone | Not run, no source read |
| `lp_flags` has four values (0 to 3) | Only 0 and 1 seen; HOT docs give the redirect; dead not sourced |
| Oracle data blocks and ROWID | No source read |
| SQLite and Oracle use slotted pages (old part 2) | SQLite kept in Go deeper with its source; Oracle removed |
| PostgreSQL tidies a page when a query visits it, under a cleanup lock | No source read (HOT docs say cleanup can happen during SELECT, not used) |
| A row with a 500-letter note takes over 500 bytes | Not measured |

## Spoken lines of the old video that the new text no longer gives

Video `slotted-pages` (`web/video/slotted-pages.vtt`):

1. "Rows come in different sizes: a ledger row takes 48 bytes, and one with a long note over 500." The 500 is not measured; the 48 is.
2. "PostgreSQL reuses a dead slot only after its cleanup, VACUUM, has removed every index entry that points at it." No source read now; the text says only that VACUUM freed the slot and the next row took `(0,2)`.

The lab numbers of the video (4,096 bytes, A 300, B 200, C 400, offsets 3,796, 3,596, 3,196, gaps 3,180 and 3,380) follow
the lab layout. The PostgreSQL numbers (652, 656, 157, 48, 52) match the run.

## Checks

- `python3 site/validate.py content/lessons/store-02.json`: 0 errors, 1 warning (info line).
- `figshot.cjs store-02`: 0 problems.

## Not tested

- The page in the site build. No stage.
- The quiz arithmetic (65 rows of 120 bytes) is arithmetic, not a run.
