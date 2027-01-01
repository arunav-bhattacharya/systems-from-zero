#!/usr/bin/env bash
# The commands of the film "The index is there, and nobody uses it". Run from anywhere, about six minutes: bash brief/runs/store-07/film.sh > brief/runs/store-07/film.log 2>&1
# The disk of the container reads 500 MB in a second at most (see up.sh). All other settings are the normal ones of PostgreSQL 18, so a scan uses three processes.
# The first query of a new console also looks into the lists of the database, so it has some pages more. So the same question comes first for another shop or customer.
# Only the parts with "a look at the other way" switch something off, to see the plan that PostgreSQL did not choose.
cd "$(dirname "$0")/../../.." || exit 1; D=brief/runs/store-07; C=sfz-store07
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }
docker rm -fv $C > /dev/null 2>&1; bash $D/up.sh $C 500mb || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
X="EXPLAIN (ANALYZE, COSTS OFF)"; DEC="shop_id = 1000 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01' ORDER BY paid_at DESC"; ST="SELECT paid_at, amount FROM payments WHERE $DEC"
fresh() { docker exec $C psql -X -U sfz -q -c CHECKPOINT; docker restart $C > /dev/null; for n in $(seq 60); do docker exec $C pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .5; done; }
q -c "SELECT version()"
echo "## the tables"; q -c '\timing on' -f - < $D/data.sql
q -c "SELECT relname, relpages, pg_size_pretty(pg_relation_size(oid)) FROM pg_class WHERE relname ~ '^(payments|shops|customers)' ORDER BY 1" -c "SELECT status, count(*) FROM payments GROUP BY status" \
  -c "SELECT count(*) AS payments, count(DISTINCT customer_id) AS customers FROM payments WHERE shop_id = 1000 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01'" \
  -c "SELECT count(*) AS december FROM payments WHERE paid_at >= '2026-12-01' AND paid_at < '2027-01-01'" -c "SELECT count(DISTINCT customer_id) FROM payments" -c "SELECT shop_id, count(*) FROM payments WHERE shop_id = 1000 GROUP BY 1"
fresh
echo "## the page of customer 4242"; CU="$X SELECT paid_at, amount FROM payments WHERE customer_id ="; o="ORDER BY paid_at DESC"; q -c "$CU 4241 $o" -c "$CU 4242 $o" -c "$CU 4242 $o" -c "SELECT level + 1 AS levels FROM bt_metap('payments_customer_idx')"
echo "## the same with the names of the shops, only December"; J="$X SELECT p.paid_at, p.amount, s.name FROM payments p JOIN shops s ON s.shop_id = p.shop_id WHERE p.customer_id = 4242 AND p.paid_at >="; for d in 2026-06-01 2026-10-01; do q -c "$J '$d' ORDER BY p.paid_at DESC" -c "$J '$d' ORDER BY p.paid_at DESC"; done
echo "## the statement: the index is there"; q -c '\d payments'; for i in 1 2 3; do q -c "$X $ST"; done
q -c "$ST LIMIT 3"
echo "## the estimates, and a look at the other way: the same index, with the scan switched off"; q -c "EXPLAIN $ST" -c "SET enable_seqscan = off" -c "EXPLAIN (ANALYZE) $ST"
echo "## the same with random_page_cost = 1.1"; q -c "SET random_page_cost = 1.1" -c "$X $ST"
echo "## the test table: one customer, 1,000 payments"; q -c "CREATE TABLE payments_test AS SELECT payment_no, 1::bigint AS customer_id, 991 + payment_no % 10 AS shop_id, timestamptz '2026-01-01' + payment_no * interval '8 hours 45 minutes' AS paid_at, amount, status, note FROM payments WHERE payment_no <= 1000" \
  -c "CREATE INDEX ON payments_test (customer_id, shop_id, paid_at)" -c "VACUUM ANALYZE payments_test" -c "$X ${ST/payments/payments_test}" -c "$X ${ST/payments/payments_test}"
echo "## the day first"; q -c '\timing on' -c "CREATE INDEX payments_day_shop ON payments (paid_at, shop_id)" -c "ANALYZE payments"; for i in 1 2; do q -c "$X ${ST/1000/999}" -c "$X $ST"; done; q -c "DROP INDEX payments_day_shop"
echo "## the shop first"; q -c '\timing on' -c "CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at)"; q -c "SELECT pg_size_pretty(pg_relation_size('payments_shop_idx'))"; fresh; for i in 1 2; do q -c "$X ${ST/1000/999}" -c "$X $ST"; done
echo "## the amount in the index too"; q -c "DROP INDEX payments_shop_idx" -c '\timing on' -c "CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount)"; q -c "SELECT pg_size_pretty(pg_relation_size('payments_shop_idx'))"; fresh; for i in 1 2 3; do q -c "$X ${ST/1000/999}" -c "$X $ST"; done
echo "## the open payments"; OP="SELECT payment_no, paid_at, amount FROM payments WHERE status = 'open' ORDER BY paid_at LIMIT 20"
q -c "$X $OP" -c "CREATE INDEX payments_status_idx ON payments (status, paid_at)" -c "$X $OP" -c "$X $OP" -c "SELECT pg_size_pretty(pg_relation_size('payments_status_idx')), pg_relation_size('payments_status_idx') / 8192 AS pages" -c "DROP INDEX payments_status_idx"
q -c "CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open'" -c "$X $OP" -c "$X $OP" -c "SELECT pg_size_pretty(pg_relation_size('payments_open_idx')), pg_relation_size('payments_open_idx') / 8192 AS pages"
q -c "$X ${OP/open/done}"
echo "## ignored: a function on the column"; E="SELECT customer_id, name FROM customers WHERE"
q -c "$X $E email = 'Person4242@example.com'" -c "$X $E lower(email) = 'person4242@example.com'" -c "CREATE INDEX customers_lower_idx ON customers (lower(email))" -c "ANALYZE customers" -c "$X $E lower(email) = 'person4242@example.com'" -c "$X $E lower(email) = 'person4242@example.com'"
echo "## ignored: the end of the value"; q -c "$X $E phone = '+15554242242'" -c "$X $E phone LIKE '%4242'" -c "SELECT phone FROM customers WHERE phone LIKE '%4242' ORDER BY phone LIMIT 4" -c "$X $E phone LIKE '+1555424%'" -c "CREATE INDEX customers_phone_end ON customers (reverse(phone) text_pattern_ops)" -c "ANALYZE customers" -c "$X $E reverse(phone) LIKE '2424%'"
echo "## ignored: another type"; P="SELECT * FROM payments WHERE payment_no ="; q -c "$X $P 4242424" -c "$X $P 4242424::numeric"
echo "## ignored: half of the table"; BIG="SELECT payment_no, paid_at, amount FROM payments WHERE amount >="
q -c "CREATE INDEX payments_amount_idx ON payments (amount)" -c "ANALYZE payments" -c "$X $BIG 9990" -c "$X $BIG 5000"
echo "## a look at the other way: the index for half of the table"; q -c "SET enable_seqscan = off" -c "SET enable_bitmapscan = off" -c "SET statement_timeout = '5min'" -c "$X $BIG 5000"
echo "## the uses of each index"; q -c "SELECT indexrelname, idx_scan, pg_size_pretty(pg_relation_size(indexrelid)) AS size FROM pg_stat_user_indexes WHERE relname = 'payments' ORDER BY idx_scan"
echo "## the rows of shop 1000 in December, still there"; q -c "$X ${ST/1000/999}" -c "$X $ST"
