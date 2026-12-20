# batch-10 Warehouses and dimensional models: OLAP and star schemas (format 2)

Generator: `brief/gen/batch10.py`. Record: `content/lessons/batch-10.json`. No stage, no video (none before).
Test Mac: Apple M2 Max, JDK 21, DuckDB in the JVM (duckdb_jdbc 2.0.0.1); no containers. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-06/b10/`.

## What changed

- 4 parts as before, 1,334 words of prose (old: about 2,670). Minutes: 50, an estimate.
- No lab change. Counts, sizes and totals are the same as the old lesson; times are new: StarDemo 4 to 8 ms (old 6);
  ObtDemo star 5 to 9 ms, big table 4 to 5 ms (old 8 and 7).
- Dropped (no run, no source read now): the Snowflake, BigQuery and Redshift paragraph (S3 storage, metadata
  service, tree of workers, KEY/ALL/AUTO distribution, Amazon's advice on ALL); the Snowflake SIGMOD 2016 paper claim
  (PDF did not download); PostgreSQL 18 temporal keys; type 3 and type 4 details; accumulating snapshots. "Spark does
  the same" is now: Spark has dynamic partition pruning for tables in folders, setting printed true (batch-08 run).
- The bookkeeper card-file picture is gone. Analogy: receipts (payment rows) with a shop list by the till
  (dimension), the notebook rule "nobody rubs a line out" for type 2, the photocopied list (broadcast, as batch-07).

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 Star | The star puts each answer one join from a payment | Compare | Q3: the same data in two designs; how far each answer sits |
| 1 OBT | A fix of one shop touches each row group of the big table | Compare | Q3: the same fix in two designs; what each rewrites |
| 2 SCD | Type 1 changes a closed report by 97% | Chart (bars) | Q1: three measured totals |
| 3 Join | The dimension filters skip 22 of 33 row groups | Sequence | Q4: dimensions, join and fact scan in turns; the filter exists only after the hash tables are built |

`figshot.cjs batch-10`: 4 figures, 0 problems; light and dark looked at, wide and phone.

## Measured facts

| Fact | Result | Command |
|---|---|---|
| stubs 9 of 9 fail; solutions Scd2Test 5, StarSchemaTest 4 pass | `9 tests completed, 9 failed`; 0 failures | `:bigdata:test`, `:bigdata:solutionTest --tests 'sfz.batch.l10.*'` |
| StarDemo rows, payment 3, eight report rows, same answer | identical in 3 runs | StarDemo |
| ObtDemo 10.8 / 14.6 MB, 18 / 7 columns, 1 row vs 1,958 rows in 9 of 9 groups | identical in 3 runs | ObtDemo |
| ScdDemo 34 LOW + 16 MEDIUM, versions of shop 1, 2,188,311,890 / 4,309,588,510 (+97%) / 2,188,311,890 | identical in 3 runs | ScdDemo |
| StarJoinDemo 5,782,594,970; 11 / 33 groups, 47,775 rows; off 33 / 33, 1,599,756 | identical in 3 runs | StarJoinDemo |

Sources read now (lines with a source and no run): Kimball Group pages "Star schemas and OLAP cubes" (quote "fact
tables linked to associated dimension tables"), "Type 1: overwrite" ("destroys history"), "Type 2: add new row" ("a new
primary surrogate key", effective and expiration dates, current row indicator); Kimball Design Tip 152 (types 0, 6, 7).

## Not tested

- Any cloud warehouse; a snowflake schema (described, not run); types 0, 6 and 7 (Go deeper, sourced only).
- The DuckDB docs pages did not load (the site returned no text), so the text cites no DuckDB doc; the join filter
  lines come only from the run.
- The worked example (payout star) is a design, not run.

## Old video

None.
