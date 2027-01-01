#!/usr/bin/env bash
# The commands of the film "One payment in ten million rows". Run from anywhere, two minutes: bash brief/runs/store-04/film.sh > brief/runs/store-04/film.log 2>&1
# The disk of the container reads 500 MB in a second at most (see up.sh). All queries run in one process, so that a plan is short.
cd "$(dirname "$0")/../../.." || exit 1; D=brief/runs/store-04; C=sfz-store04
q() { docker exec -i $C psql -X -U sfz -c "SET max_parallel_workers_per_gather = 0" "$@" | grep -v -x SET; }
docker rm -fv $C > /dev/null 2>&1; bash $D/up.sh $C 500mb || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
NO="SELECT * FROM payments WHERE payment_no = 4242424"; X="EXPLAIN (ANALYZE, COSTS OFF)"
q -c "SELECT version()"
echo "## the table"; q -c '\timing on' -f - < $D/data.sql
q -c "SELECT pg_relation_size('payments') / 8192 AS pages, pg_size_pretty(pg_relation_size('payments'))" -c "SELECT ctid, payment_no, shop, day, amount FROM payments LIMIT 3"
q -c "CREATE TABLE payments_test AS SELECT * FROM payments LIMIT 1000" -c "VACUUM ANALYZE payments_test" -c "SELECT pg_relation_size('payments_test') / 8192 AS pages"
echo "## the search with no index: the test table, then the real one"; for i in 1 2 3; do q -c "$X SELECT * FROM payments_test WHERE payment_no = 4242424" | grep -e Seq -e Removed -e Exec; done
for i in 1 2 3; do q -c "$X $NO"; done
echo "## search by halves"; q -f - < $D/halves.sql
echo "## the index"; q -c '\timing on' -c "CREATE INDEX payments_no_idx ON payments (payment_no)"
q -c "SELECT pg_relation_size('payments_no_idx') / 8192 AS pages, pg_size_pretty(pg_relation_size('payments_no_idx'))" -c "SELECT type, count(*) AS pages, round(avg(live_items)) AS entries FROM bt_multi_page_stats('payments_no_idx', 1, -1) GROUP BY type ORDER BY type"
docker exec $C psql -X -U sfz -q -c CHECKPOINT; docker restart $C > /dev/null; for n in $(seq 60); do docker exec $C pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .5; done
echo "## the search with the index, the first one after a restart"; for i in 1 2 3; do q -c "$X $NO"; done; q -c "SELECT payment_no, shop, day, amount FROM payments WHERE payment_no = 4242424"
echo "## the way of the number"; q -f - < $D/way.sql
echo "## a range"; q -c "$X SELECT * FROM payments WHERE payment_no BETWEEN 4242000 AND 4242999"
q -c "SELECT p.blkno, p.btpo_next FROM bt_multi_page_stats('payments_no_idx', 11633, 4) p"
echo "## two columns, shop first"; q -c "CREATE INDEX payments_shop_day ON payments (shop, day)" -c "VACUUM ANALYZE payments" -c "SELECT pg_relation_size('payments_shop_day') / 8192 AS pages"
three() { for w in "shop = 7 AND day = '2026-11-24'" "shop = 7" "day = '2026-11-24'"; do q -At -c "SELECT count(*) FROM payments WHERE $w"; q -c "$X SELECT count(*) FROM payments WHERE $w"; done; }
three
echo "## two columns, day first"; q -c "DROP INDEX payments_shop_day" -c "CREATE INDEX payments_day_shop ON payments (day, shop)" -c "VACUUM ANALYZE payments" -c "SELECT pg_relation_size('payments_day_shop') / 8192 AS pages"
three
echo "## most of the rows: the index is there, and the database reads the table"; q -c "$X SELECT sum(amount) FROM payments WHERE payment_no > 4000000"
echo "## a small table with an index"; q -c "CREATE INDEX ON payments_test (payment_no)" -c "ANALYZE payments_test"; for i in 1 2 3; do q -c "$X SELECT * FROM payments_test WHERE payment_no = 4242424"; done | grep -e Scan -e Exec
