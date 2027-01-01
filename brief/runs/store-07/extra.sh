#!/usr/bin/env bash
# Facts of the page that the film does not show: the worked example, a changed row and VACUUM, a date made from a time, the start of a text. Four minutes, no limit for the disk:
# bash brief/runs/store-07/extra.sh > brief/runs/store-07/extra.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store07-extra
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-07/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }; X="EXPLAIN (ANALYZE, COSTS OFF)"
DEC="AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01' ORDER BY paid_at DESC"
q -q -f - < brief/runs/store-07/data.sql
echo "## a small table with no index"; q -q -c "CREATE TABLE payments_test AS SELECT * FROM payments WHERE payment_no <= 1000" -c "VACUUM ANALYZE payments_test" -c "SELECT pg_relation_size('payments_test') / 8192 AS pages"; for i in 1 2 3; do q -c "$X SELECT * FROM payments_test WHERE payment_no = 424"; done | grep -E "Scan|Execution"
echo "## five scans with no limit for the disk"; for i in 1 2 3 4 5; do q -c "$X SELECT paid_at, amount FROM payments WHERE shop_id = 1000 $DEC" | grep Execution; done
q -c "CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount)"
echo "## worked example: the open payments of one shop"; W="SELECT payment_no, paid_at, amount FROM payments WHERE status = 'open' AND shop_id ="
q -c "$X $W 999 ORDER BY paid_at" -c "$X $W 1000 ORDER BY paid_at" -c "CREATE INDEX payments_shop_open_idx ON payments (shop_id, paid_at) INCLUDE (payment_no, amount) WHERE status = 'open'" -c "$X $W 999 ORDER BY paid_at" -c "$X $W 1000 ORDER BY paid_at" -c "SELECT pg_size_pretty(pg_relation_size('payments_shop_open_idx'))"
echo "## a changed row, then VACUUM"; ST="SELECT paid_at, amount FROM payments WHERE shop_id ="
q -c "ALTER TABLE payments SET (autovacuum_enabled = off)" -c "$X $ST 999 $DEC" -c "$X $ST 1000 $DEC" -c "UPDATE payments SET status = 'done', note = 'checked' WHERE payment_no = (SELECT max(payment_no) FROM payments WHERE shop_id = 1000)" -c "$X $ST 1000 $DEC" -c "VACUUM payments" -c "$X $ST 1000 $DEC"
echo "## a date made from a time"; q -c "CREATE INDEX payments_time_idx ON payments (paid_at)" -c "$X SELECT count(*) FROM payments WHERE paid_at::date = '2026-12-24'" -c "$X SELECT count(*) FROM payments WHERE paid_at >= '2026-12-24' AND paid_at < '2026-12-25'" -c "CREATE INDEX ON payments ((paid_at::date))"
echo "## the start of a text"; E="SELECT customer_id, name FROM customers WHERE phone LIKE '+155542%'"; q -c "SHOW lc_collate" -c "SELECT datcollate FROM pg_database WHERE datname = 'sfz'" -c "$X $E" -c "CREATE INDEX customers_phone_start ON customers (phone text_pattern_ops)" -c "$X $E"
echo "## the query that needs the most time"; q -c "SELECT calls, round(total_exec_time) AS ms, left(query, 60) AS query FROM pg_stat_statements WHERE query LIKE '%shop_id%' ORDER BY total_exec_time DESC LIMIT 3"
