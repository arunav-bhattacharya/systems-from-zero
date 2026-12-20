# batch-02 Batch on one machine: pipes, sorting and hashing (format 2)

Generator: `brief/gen/batch02.py`. Record: `content/lessons/batch-02.json`. No stage. Old record: format 1, 5 sections,
opening, closing, aside, stepper, flashcards.

## What changed

- 5 parts in the old order (256, 342, 257, 354, 328 words of prose). Part 4 (index 3) keeps the subject of the video
  `external-sort`: runs, merges, fan-in, GNU sort.
- The ballot-sheet picture is gone: a club ballot is the picture of Byzantine faults in this course. The analogy is the
  shoebox of receipts with one tray for each shop (sql-04: tray = group), and sorted armfuls of receipts = runs.
- `before`: sql-04, batch-01. New `analogy`, `in_your_world`, `mistake`; removed opening, closing, aside, stepper, flashcards.
- The worked example now uses the measured 111 bytes for each entry (old: an assumed 100 + 36).
- No lab code, test or solution changed. Lab: 14 tests, 5 steps, 3 hints.
- Minutes: 60, an estimate: 1,537 words of parts (12), try boxes 18, lab 15, quiz 5, drill 5, video 4.1.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Pipeline | Unsorted, uniq -c splits one key into counts | Compare | Q3: the same input to `uniq -c` in two versions; the output path differs. Q1 no (no numbers to compare), Q2 no |
| 2 Pipes | The first sort is the shuffle of the pipeline | Flow | Q5: one stream of lines goes through four stages. Q4 no: the stages do not answer each other |
| 3 Hash map | A million paths do not fit in a 64 MB heap | Chart (bars) | Q1: three memory sizes against a heap |
| 4 External sort | A fan-in of 2 writes 144 files for 73 runs | Chart (bars) | Q1: three measured counts. The two phases are a numbered list in the text |
| 5 Slow stage | The UTF-8 sort takes most of the time | Chart (bars) | Q1: five stage times |

No isometric scene (Q6 never first). `figshot.cjs batch-02`: 0 problems; light, dark, wide, phone looked at. Fix after the
look: the dashed marks of figures 3 and 4 touched the row names on the phone, so the phone drawings have no mark.

## Measured facts (test Mac Apple M2 Max; demos on OpenJDK 25.0.5, the Gradle JVM; lab box: Linux 6.12.76-linuxkit, GNU coreutils 9.4, mawk 1.3.4, locale en_US.UTF-8, 12 CPUs, 7.9 GB)

Raw: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-01/{demo02,box02a,box02b,sol02}.txt`. Box runs used
`docker compose -p batch-02 -f env/labbox.yml run --rm -T box` (own project name).

| Fact | Result |
|---|---|
| Solution tests | 14 tests (7 + 4 + 3), 0 failures; stubs: 14 completed, 14 failed |
| WriteLogDemo | 2,000,000 lines, 231,439,763 bytes, 351,305 distinct paths; first line as in the text |
| Top five / 95,760 / max count 4 | as in the text (same as old) |
| Status codes | 201 1,444,861; 200 454,728; 402 60,268; 500 20,076; 404 20,067 |
| `awk | head -3` vs full awk (x3) | 0.008 s each; 0.468 / 0.482 / 0.469 s (old: 0.012 s, 0.969 s) |
| awk hash map memory (x3) | 41,024 / 41,008 / 40,940 KB (old 40,480) |
| HashMemoryDemo (x3) | 111 MB, 111 bytes/entry; OOM after 616,920 / 616,828 / 616,799 |
| sort temp files | batch-size 16: 77; 64: 74; 2: 144; no --batch-size with -S 4M: 77; default buffer: 0 |
| sort memory/time (x3) | -S 4M: 6,836 / 6,832 / 6,836 KB, 0.43-0.44 s; default: about 299,600 KB, 0.17-0.19 s |
| Stage times (x3) | cat 0.077-0.099; awk 0.488-0.691; sort UTF-8 5.380-5.629; sort C 0.956-1.029; full C 1.138-1.157 s (old: 8.955 and 1.797 s for the sorts; "about five times" still holds) |
| macOS tools | same counts, no leading spaces, 13.3 s |
| `uniq -d` prints repeated lines once | `printf 'a\nb\nb\nc\n' | uniq -d` gave `b` |

## Lines with a source and no run

| Fact | Source |
|---|---|
| McIlroy's first two rules (1978 foreword); McIlroy invented the pipe | Wikipedia "Unix philosophy" (the BSTJ scan not read) |
| Pipe capacity 65,536 bytes since 2.6.11; full pipe blocks the writer; SIGPIPE/EPIPE | pipe(7), man7.org |
| `LC_ALL=C` gives the traditional byte order; `--batch-size` merges at most N inputs | `sort --help` in the lab box (the GNU manual page answered 429 three times; the ref link stays) |
| Drake/Hayden: 1.75 GB, 7 c1.medium, 26 min, 1.14 MB/s; 3.46 GB, ~12 s, ~270 MB/s; cat 272 MB/s; find, xargs -P4, mawk; 235x with linear scaling | adamdrake.com post, 2014-01-18 |

## Removed claims

| Claim | Reason |
|---|---|
| GNU sort defaults table: --batch-size 16 minimum 2, --parallel cores up to 8, -T default | Manual not readable (429). The fan-in default of 16 is shown only by the measured 77 files |
| Unix built at Bell Labs around 1970; AT&T details | Not read now; not needed |
| Drake: "mawk faster than gawk for this job" | Cut for length |
| PostgreSQL 13 HashAggregate spills; Spark hash aggregate falls back to sort | Not read now; Go deeper keeps the general idea |
| The `/v1/authorizations` example line as "one line" | The first line of the log is used now |

## Spoken lines of the old video that the new text no longer supports

Video `external-sort` (`videos/captions/ExternalSort.vtt`):

1. "Back at the ballot table, picture a pile too big for the table." The lesson no longer uses ballots (the receipts and trays picture replaces it).
2. "Take an armful, sort it by name, and set the sorted stack aside." Same picture; the lesson sorts receipts by card.
3. "Then merge the stacks: look at the top ballot of each ..." Same.

The numbers of the video (100 GB, 1 GB buffer, fan-in 16 then 2 passes, 73 runs, about 7 MB) still agree with the text and the runs.

## Checks

- `python3 site/validate.py content/lessons/batch-02.json`: 0 errors, 1 warning (info line).
- `figshot.cjs batch-02`: 0 problems.

## Not tested

- The site build. The phone-width look of the page itself (only the figures).
