#!/usr/bin/env bash
# The same statement with fewer customers in the table: when does PostgreSQL 18 use the index (customer_id, shop_id, paid_at) without a customer in the question?
# Ten minutes, no limit for the disk: bash brief/runs/store-07/customers.sh > brief/runs/store-07/customers.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store07-customers
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-07/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -q -U sfz "$@"; }
for n in 10 1000 5000 10000 20000 50000 100000 500000; do
  q -c "DROP TABLE IF EXISTS payments" 2> /dev/null
  # only the lines of the table payments and of its index, with another number of customers
  sed -n -e "s/500000)::bigint + 499967) % 500000/$n)::bigint) % $n/" -e '/^SELECT setseed/p' -e '/^CREATE TABLE payments/,/;$/p' -e '/^CREATE INDEX payments_customer_idx/,/;$/p' -e '/^VACUUM/p' brief/runs/store-07/data.sql | q -f - > /dev/null
  echo "## $n customers"; q -At -c "SELECT count(DISTINCT customer_id) FROM payments"
  q -c "EXPLAIN (ANALYZE, COSTS OFF) SELECT paid_at, amount FROM payments WHERE shop_id = 1000 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01' ORDER BY paid_at DESC" | grep -E "Scan|Searches|Removed|Execution|Buffers" 
done
