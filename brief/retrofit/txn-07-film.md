# txn-07 in the film form

Measured on the test Mac (macOS, Docker, PostgreSQL 18.7), December 2026:

| Fact | Runs |
|---|---|
| `PlainPayment`: wallets committed, payouts failed with 57P01, `w-17` 7000, `m-cafe` 0 | 4 of 4 the same |
| `PREPARE TRANSACTION` with the default setting: "prepared transactions are disabled" | 1 |
| After phase 1: `w-17` reads 10000, `pg_prepared_xacts` has 2 rows, also after a restart | 1 |
| A payment on a locked wallet: lock timeout after 10.005 s, 10.005 s and 10.010 s; blocker `{0}` | 3 sessions |
| After `COMMIT PREPARED`: `m-cafe` 3000, and the wallet is free | 1 |
| An UPDATE of a row that is not there: `UPDATE 0`, and `PREPARE TRANSACTION` works | 1 |
| Ten prepares and ten commits: 0.2 to 1.2 ms each | 10 |
| `TwoPhaseCommitTest` with the reference answer | 10 of 10 passed |

Source for Spanner: "Life of Spanner Reads and Writes" (Google Cloud docs), read in December 2026.
Not run again: `XaDemo` (its output is from the earlier redo), the facts from the Quarkus guide, the pgJDBC source and the Percolator paper.

Changed: 6 parts are 8 parts, in the order of the film. The figure of the plain plan is out, because the film shows the same. The comparison is the sale
of a house (before: a dinner plan by text). New: the demo `PlainPayment`, the trap `UPDATE 0`, the steps for an old row, the note that 2PC does not hide
the payment from a reader.
