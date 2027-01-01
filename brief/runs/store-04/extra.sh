#!/usr/bin/env bash
# Two facts of the page: the scan with the disk of the Mac and no limit, and the leaves of random keys in four runs. bash brief/runs/store-04/extra.sh > brief/runs/store-04/extra.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store04-extra
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-04/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -q -U sfz "$@"; }
q -f - < brief/runs/store-04/data.sql
echo "## the scan, no limit for the disk, five runs"
for i in 1 2 3 4 5; do q -c "SET max_parallel_workers_per_gather = 0" -c "EXPLAIN (ANALYZE, COSTS OFF) SELECT * FROM payments WHERE payment_no = 4242424" | grep Execution; done
echo "## 200,000 random keys, four runs"; q -c "CREATE EXTENSION IF NOT EXISTS pgstattuple"
for i in 1 2 3 4; do q -At -c "DROP TABLE IF EXISTS ids_v4" -c "CREATE TABLE ids_v4 (id uuid PRIMARY KEY)" -c "INSERT INTO ids_v4 SELECT gen_random_uuid() FROM generate_series(1, 200000)" -c "SELECT leaf_pages, avg_leaf_density FROM pgstatindex('ids_v4_pkey')" 2> /dev/null; done
