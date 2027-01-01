#!/usr/bin/env bash
# More facts of the page: the same search two times in one console, the two more searches of a skip scan, and new payments while an index is made. Three minutes:
# bash brief/runs/store-07/live.sh > brief/runs/store-07/live.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store07-live
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-07/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }; X="EXPLAIN (ANALYZE, COSTS OFF)"
q -q -f - < brief/runs/store-07/data.sql
echo "## a whole number, three runs in one console"; P="$X SELECT amount FROM payments WHERE payment_no = 4242424"; q -c "$P" -c "$P" -c "$P"
echo "## ten customers: the question names no customer, and then all ten"
q -q -c "CREATE TABLE ten_people AS SELECT 1 + payment_no % 10 AS customer_id, shop_id, paid_at, amount FROM payments WHERE payment_no <= 2000000" -c "CREATE INDEX ON ten_people (customer_id, shop_id, paid_at)" -c "VACUUM ANALYZE ten_people"
W="shop_id = 1000 AND paid_at >= '2026-02-01' AND paid_at < '2026-03-01'"
for c in "" "customer_id IN (1,2,3,4,5,6,7,8,9,10) AND" "customer_id IN (3,4,5) AND"; do q -c "$X SELECT paid_at, amount FROM ten_people WHERE $c $W" | grep -E "Scan|Searches|Cond"; done
echo "## a new payment while an index is made"
new() { q -c '\timing on' -c "INSERT INTO payments VALUES ($1, 1, 1, now(), 500, 'open', 'new')" | grep -E "INSERT|Time"; }
echo "no index is made:"; new 10000001
for how in "" CONCURRENTLY; do for i in 1 2; do
  echo "CREATE INDEX $how, run $i:"; q -q -c "DROP INDEX IF EXISTS payments_shop_idx" 2> /dev/null
  (q -c '\timing on' -c "CREATE INDEX $how payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount)" | grep Time | sed 's/^/  the index: /') &
  sleep 1; echo "  the payment: $(new $((20000000 + RANDOM * 100 + i)) | tr '\n' ' ')"; wait
done; done
