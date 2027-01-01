"""The three figures of the page sql-09. The numbers are from brief/runs/sql-09/film.log."""
from fig2 import sequence, bars, figure

R1 = [("no index", 13794, "13,794 blocks", "peach"), ("GIN index", 507, "507 blocks", "mint")]
L1 = "Bar chart: to find 500 of 1,000,000 documents, PostgreSQL reads 13,794 blocks without an index, and 507 blocks with a GIN index."
GIN = figure("With a GIN index, PostgreSQL opens only the documents that fit", "Blocks of 8 KB that are read for 500 of 1,000,000 documents.",
             bars(R1, 13794, L1, 0), bars(R1, 13794, L1, 0, wide=False), "From `EXPLAIN ANALYZE` of `body @> '{\"repeat\": true}'`.")

P2 = [("Worker A", "sky"), (("Table", "Table"), "lilac"), ("Worker B", "peach")]
R2 = [("call", 0, 1, ("is 77 there?", "77?")), ("reply", 1, 0, ("0 rows", "0 rows")), ("call", 2, 1, ("is 77 there?", "77?")), ("reply", 1, 2, ("0 rows", "0 rows")),
      ("call", 0, 1, ("INSERT 77", "INSERT 77")), ("call*", 2, 1, ("INSERT 77", "INSERT 77")), ("note", 1, ("two rows with 77", "2 rows"), "peach")]
L2 = "Sequence with two workers and one table. Worker A asks for 77 and gets 0 rows. Worker B asks for 77 and gets 0 rows. A inserts 77, and then B inserts 77. The table has two rows."
RACE = figure("Both looks come before both writes, so both workers write", "Two workers with the same message, from the top to the bottom.",
              sequence(L2, P2, R2), sequence(L2, P2, R2, wide=False), "From the run with `messages_loose`: looks at 0.0 and 0.1 seconds, writes at 0.3 and 0.4.")

R3 = [("call", 0, 1, ("INSERT 77 ON CONFLICT", "INSERT 77")), ("reply", 1, 0, ("1 row", "1 row")), ("call", 2, 1, ("INSERT 77 ON CONFLICT", "INSERT 77")), ("note", 2, ("waits for A", "waits"), "stone"),
      ("call", 0, 1, ("COMMIT", "COMMIT")), ("call*", 1, 2, ("0 rows, no error", "0 rows")), ("note", 1, ("one row with 77", "1 row"), "mint")]
L3 = "Sequence with two workers and one table. Worker A inserts 77 and gets 1 row, and its transaction is open. Worker B inserts 77 and waits. After the COMMIT of A, B gets 0 rows and no error. The table has one row."
ONE = figure("The unique index puts the two workers in a line", "The same message with `ON CONFLICT DO NOTHING`, from the top to the bottom.",
             sequence(L3, P2, R3), sequence(L3, P2, R3, wide=False), "From the run: worker B waited one second, until the `COMMIT` of worker A.")
