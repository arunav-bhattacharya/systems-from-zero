#!/usr/bin/env bash
# What an index costs when rows come in: one million payments into a table with no index, with one and with two. bash brief/runs/store-04/price.sh > brief/runs/store-04/price.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store04-price
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-04/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -q -U sfz "$@"; }
sed 's/generate_series(1, 10000000)/generate_series(1, 1000000)/' brief/runs/store-04/data.sql | q -f -
for i in 1 2 3 4 5; do for n in 0 1 2; do
  q -c "DROP TABLE IF EXISTS copy" -c "CREATE TABLE copy (LIKE payments)" -c "CHECKPOINT" 2> /dev/null
  [ $n -ge 1 ] && q -c "CREATE INDEX ON copy (payment_no)"; [ $n -ge 2 ] && q -c "CREATE INDEX ON copy (shop, day)"
  echo "run $i, indexes: $n"; q -c '\timing on' -c "INSERT INTO copy SELECT * FROM payments" | grep Time
done; done
q -c "SELECT relname, pg_relation_size(oid) / 8192 AS pages FROM pg_class WHERE relname LIKE 'copy%' ORDER BY 1"
