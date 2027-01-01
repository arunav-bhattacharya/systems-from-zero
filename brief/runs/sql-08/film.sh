#!/usr/bin/env bash
# The queries of the film "The payment that is on no page". Run from anywhere: bash brief/runs/sql-08/film.sh
cd "$(dirname "$0")/../../../labs" || exit 1
q() { docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d lists "$@"; }
docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d sfz -q -c "DROP DATABASE IF EXISTS lists" -c "CREATE DATABASE lists"
q -q < env/postgres/lists.sql > /dev/null
{
echo "## the small list"; q -a <<'S'
SELECT id, text, amount, paid_at FROM payments ORDER BY paid_at DESC, id DESC LIMIT 3 OFFSET 18;
-- page 1, then the hotel payment goes, then page 2
BEGIN;
SELECT min(id), max(id), count(*) FROM (SELECT id FROM payments ORDER BY paid_at DESC, id DESC LIMIT 20) p;
DELETE FROM payments WHERE id = 55;
SELECT id, text FROM payments ORDER BY paid_at DESC, id DESC LIMIT 3 OFFSET 20;
SELECT row_number, id, text FROM (SELECT id, text, row_number() OVER (ORDER BY paid_at DESC, id DESC) FROM payments) r WHERE id = 40;
ROLLBACK;
-- page 1, then a new payment comes, then page 2
BEGIN;
INSERT INTO payments VALUES (61, '2026-03-20 10:00+00', 'Shop 3', 8);
SELECT id, text FROM payments ORDER BY paid_at DESC, id DESC LIMIT 3 OFFSET 20;
ROLLBACK;
-- remember the last row: the same with a cursor
BEGIN;
SELECT id, paid_at FROM payments ORDER BY paid_at DESC, id DESC LIMIT 1 OFFSET 19;
DELETE FROM payments WHERE id = 55;
SELECT id, text FROM payments WHERE (paid_at, id) < ('2026-03-13 08:00+00', 41) ORDER BY paid_at DESC, id DESC LIMIT 3;
-- only the time
SELECT id, text FROM payments WHERE paid_at < '2026-03-13 08:00+00' ORDER BY paid_at DESC, id DESC LIMIT 3;
ROLLBACK;
S
echo "## the large list with OFFSET"
for off in 0 980 99980; do for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF) SELECT id, paid_at FROM all_payments ORDER BY paid_at DESC, id DESC LIMIT 20 OFFSET $off"; done | grep -v -e "^---" -e "QUERY" | tail -n 7; done
echo "## the large list with a cursor"
q -At -c "SELECT paid_at, id FROM all_payments ORDER BY paid_at DESC, id DESC LIMIT 1 OFFSET 99979"
CUR=$(q -At -F "', " -c "SELECT '''' || paid_at, id FROM all_payments ORDER BY paid_at DESC, id DESC LIMIT 1 OFFSET 99979")
for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF) SELECT id, paid_at FROM all_payments WHERE (paid_at, id) < ($CUR) ORDER BY paid_at DESC, id DESC LIMIT 20"; done
q -c "EXPLAIN (ANALYZE, COSTS OFF) SELECT id, paid_at FROM all_payments ORDER BY paid_at DESC, id DESC LIMIT 20 OFFSET 99980"
echo "## the three largest payments of each shop"
L="SELECT s.shop_id, t.id, t.amount FROM generate_series(1, 2500) AS s(shop_id) CROSS JOIN LATERAL (SELECT id, amount FROM all_payments p WHERE p.shop_id = s.shop_id ORDER BY amount DESC, id LIMIT 3) t"
W="SELECT shop_id, id, amount FROM (SELECT shop_id, id, amount, row_number() OVER (PARTITION BY shop_id ORDER BY amount DESC, id) AS place FROM all_payments) r WHERE place <= 3"
q -c "${L/2500/2} ORDER BY 1, 3 DESC"
echo "window, no index";  for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF) $W" | grep Execution; done
echo "lateral, no index, 20 shops"; q -c "EXPLAIN (ANALYZE, COSTS OFF) ${L/2500/20}"
q -c "CREATE INDEX all_payments_shop ON all_payments (shop_id, amount DESC, id)" -c "ANALYZE all_payments"
echo "lateral, with the index"; for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF) $L" | grep -e Execution -e loops; done
echo "window, with the index"; for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF) $W" | grep Execution; done
} 2>&1
