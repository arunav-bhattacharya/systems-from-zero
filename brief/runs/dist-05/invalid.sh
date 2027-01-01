#!/usr/bin/env bash
# invalid.sh: CREATE UNIQUE INDEX CONCURRENTLY on a table that still has doubles (page part 7). Writes invalid.log.
cd "$(dirname "$0")"; C=sfz-dist05-inv; docker rm -fv $C > /dev/null 2>&1; trap 'docker rm -fv $C > /dev/null 2>&1' EXIT
docker run -d --name $C --cpus 1 -e POSTGRES_HOST_AUTH_METHOD=trust postgres:18 > /dev/null
until docker exec $C psql -U postgres -h 127.0.0.1 -qAtc 'select 1' > /dev/null 2>&1; do sleep .3; done
q() { echo "> $1"; docker exec $C psql -U postgres -h 127.0.0.1 -qAt -c "$1" 2>&1; }
{ q "CREATE TABLE invoices (customer int, month text, state text)"; q "INSERT INTO invoices VALUES (1500, '2026-11', 'sent'), (1500, '2026-11', 'sent')"
  X="CREATE UNIQUE INDEX CONCURRENTLY one_invoice ON invoices (customer, month) WHERE state <> 'cancelled'"
  echo "== 1 with the doubles"; q "$X"; q "SELECT indexrelid::regclass, indisvalid FROM pg_index WHERE indrelid = 'invoices'::regclass"
  echo "== 2 again, with the invalid index still there"; q "$X"
  echo "== 3 delete it, cancel one of the pair, again"; q "DROP INDEX one_invoice"; q "UPDATE invoices SET state = 'cancelled' WHERE ctid = (SELECT max(ctid) FROM invoices)"; q "$X"; q "SELECT indexrelid::regclass, indisvalid FROM pg_index WHERE indrelid = 'invoices'::regclass"; q "INSERT INTO invoices VALUES (1500, '2026-11', 'open')"
  echo "== end of invalid.sh"; } > invalid.log
