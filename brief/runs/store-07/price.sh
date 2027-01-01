#!/usr/bin/env bash
# What ten indexes cost when rows come in: one million payments into a table with one index (the primary key), and with ten. bash brief/runs/store-07/price.sh > brief/runs/store-07/price.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store07-price
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-07/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -q -U sfz "$@"; }
sed 's/generate_series(1, 10000000)/generate_series(1, 1000000)/' brief/runs/store-07/data.sql | q -f - > /dev/null
ten=("(customer_id, shop_id, paid_at)" "(shop_id, paid_at) INCLUDE (amount)" "(paid_at)" "(amount)" "(status, paid_at)" "(shop_id, amount)" "(shop_id, status)" "(customer_id, paid_at)" "(customer_id, amount)")
for i in 1 2 3 4 5; do for n in 1 10; do
  q -c "DROP TABLE IF EXISTS copy" -c "CREATE TABLE copy (LIKE payments)" -c "ALTER TABLE copy ADD PRIMARY KEY (payment_no)" 2> /dev/null
  [ $n = 10 ] && for c in "${ten[@]}"; do q -c "CREATE INDEX ON copy $c"; done
  q -c CHECKPOINT; a=$(q -At -c "SELECT pg_current_wal_lsn()")
  echo "run $i, indexes: $(q -At -c "SELECT count(*) FROM pg_indexes WHERE tablename = 'copy'")"; q -c '\timing on' -c "INSERT INTO copy SELECT * FROM payments" | grep Time
  q -At -c "SELECT 'write-ahead log: ' || pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), '$a')) || ', table: ' || pg_size_pretty(pg_relation_size('copy')) || ', indexes: ' || pg_size_pretty(pg_indexes_size('copy'))"
done; done
