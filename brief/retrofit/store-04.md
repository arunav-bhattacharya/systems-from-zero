# store-04 B+trees (format 2)

Generator: `brief/gen/store04.py`. Record: `content/lessons/store-04.json`. Old record: format 1, 5 sections, a stepper,
flashcards, about 8,000 words.

## What changed

- 5 parts, 1,878 words of prose (365, 372, 387, 384, 370), same subjects and order: the short wide tree, leaves and
  internal nodes, splits, ranges and two-column indexes, copy-on-write. Part 3 (index 2) keeps the subject of the video
  `btree-split`.
- New keys: `format`, `before` (store-02, store-03), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the aside on hash indexes, the stepper (now a compare figure).
- Lab task: same file and 10 tests, now 5 steps (was 6) and 3 hints (was 4). `needs`: JDK 21. No lab code, test or
  solution changed. The drill answer is read from the solution file (`splitLeaf`, `splitInternal`).
- Analogy: the supermarket of model-01, model-02 and model-04 (aisles with products in order = a sorted key and a range
  read). Board at the door = root, aisle sign = internal node, shelf = leaf, a new shelf beside a full one = split. The
  old picture, a library, was not kept: os-10 uses a library catalogue for inodes and directory entries, and one picture
  must not hold two ideas. The supermarket already means "sorted key, range read" in the course.
- Minutes: 60, an estimate: 1,878 words (14), try boxes 18, lab 15, quiz 5, drill 5, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A short, wide tree finds one row | A lookup reads one page for each level | Anatomy (tree) | Q2: the parts of one structure and the path of one search |
| 2 Signposts on top, keys at the bottom | 407 entries of 20 bytes fill one 8 KB leaf | Anatomy (page) | Q2: the parts of one page, with measured offsets |
| 3 A full page splits, the tree grows up | A root split adds a level at the top | Compare | Q3: the same tree before and after one insert |
| 4 Ranges and two-column indexes | A skip scan reads 22 pages, not 5,440 | Chart (bars) | Q1: three measured page counts |
| 5 Copy-on-write: no page overwritten | Adding 75 writes a new path and shares the rest | Anatomy (two trees) | Q2: which pages are old, new and shared |

No sequence: no part turns on the order of calls between parties. No isometric scene: nothing has a place. Known
weakness: in FIG 04 the accent bar (22 of 5,440) is 2 units wide; the value column carries the number. `figshot.cjs
store-04`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7 in `env/postgres.yml`, port 55723, then `down -v`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-01/d1.txt` to `d5.txt`. Boxes 1 to 4 ran one time
each, as the text gives them.

| Fact in the text | Result |
|---|---|
| payments 6,400 heap pages; seq scan `hit=2304 read=4096`, 22.482 ms | As old (old 23.974 ms) |
| Three cold seq scans (after `pg_buffercache_evict_relation`) | 24.4, 24.1, 24.2 ms |
| Index lookup `read=4` 0.036 ms, then `hit=4` 0.005 ms; index 2,745 pages | Measured (old showed only the warm run, 0.031 ms) |
| Root 290, level 2; root items (3,0), (289,1) `09 96 01`, (575,1) | As old |
| Leaf 1: 367 items, free 808, next 2; high key 367; key 1 at (0,1) | As old |
| 10 internal pages (274), 2,733 leaves (367), root 10 | As old |
| itemlen 16; lower 1,492, upper 2,304, special 8,176 | New run (old gave the 20-byte sum with no run) |
| 407 keys: root 1, level 0, 2 pages; key 408: root 3, level 1, 4 pages; leaves 367 and 42 | As old |
| uuidv7: 767 leaf pages, 89.91% | As old |
| gen_random_uuid, three runs: 1,055 (65.46%), 993 (69.52%), 1,035 (66.71%) | Old: 1,038 (66.52%) and 1,083 |
| Range 1000..1999: `hit=6 read=7`, 13 pages | As old |
| Skip scan `Index Searches: 6`, 22 pages; both columns 4 pages | As old |
| Seq scan of settlements with index scans off: `hit=2492 read=2948` = 5,440 | New run (old stated 5,440 with no box) |
| settlements index: 2,733 leaf pages, level 2 | Measured (`pgstatindex`) |
| levels(1M)=3, levels(100M)=4, levels(10B)=5 | Computed with Python |
| Solution tests | 10 tests, 0 failures |
| Stubs | 10 tests, 10 failed |

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| PostgreSQL implements Lehman and Yao (ACM TODS, 1981): right link, high key, move right after a split | nbtree README, REL_18_STABLE |
| An index page is deleted only when completely empty; merging is impractical | nbtree README |
| `BTREE_DEFAULT_FILLFACTOR 90` | `nbtree.h` |
| A rightmost split leaves the left page fillfactor% full | `nbtsplitloc.c` |
| Equality on leading columns plus an inequality limit the scanned part; skip scan pays with few distinct values | PostgreSQL 18 docs, Multicolumn indexes |
| InnoDB clustered index stores the rows; secondary records hold the primary key | MySQL 8.4 docs, innodb-index-types |
| LMDB: copy-on-write, no special recovery, readers and writers do not block, one write transaction | `lmdb.h` |
| LMDB: two meta pages, transaction N writes meta page N % 2 | `mdb.c` (`NUM_METAS`) |

## Removed claims

| Claim | Reason |
|---|---|
| Bayer and McCreight, 1970; B+tree default in Oracle and MySQL | No source read |
| Hash index limits (aside) | No source read; aside removed |
| "Before PostgreSQL 18" there was no skip scan; skip scan in Oracle since 9i | No source read |
| Deduplication (PostgreSQL 13), bottom-up deletion (14), SQLite tables as B+trees, Oracle RAC reverse key indexes, latch crabbing | No source read |
| Oracle index-organized tables | No source read |
| Sorted file: 12 page reads and 1,250 pages for one insert | Kept as rough sums (12 reads, half the file); the 1,250 removed |
| InnoDB secondary lookup "3 pages + 3 pages" | No run; now "down two trees" |
| DDIA 2nd edition as a source | Not read in this session |

## Spoken lines of the old video that the new text no longer gives

Video `btree-split` (`web/video/btree-split.vtt`):

1. "In the Try it, 200,000 random ids took 1,038 leaf pages." The new runs gave 993 to 1,055; the box shows 1,055.
2. "That's a third more pages for the same rows." With 993 the gain is 29%; still near a third, but the number is not fixed.
3. "Think of the library from the last section." and the library lines after it ("The board by the door...", "Here the
   library picture breaks...", "A library grows at its edges..."). Not wrong as facts, but the lesson picture is now
   the supermarket.
4. "Random keys split pages in the middle, and pages settle about two-thirds full." Fine (65% to 70%).

The other numbers spoken (407, 408, 367, 42, 767, 90%, three pages for a split) agree with the runs.

## Checks

- `python3 site/validate.py content/lessons/store-04.json`: 0 errors, 1 warning (info line).
- `figshot.cjs store-04`: 0 problems.

## Not tested

- The page in the site build. No stage.
- LMDB (no run; the copy-on-write part has no try box).
