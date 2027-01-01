#!/usr/bin/env bash
# The queries of the film "One coffee, two payments". Run from anywhere: bash brief/runs/sql-09/film.sh
cd "$(dirname "$0")/../../../labs" || exit 1
q() { docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d messages "$@"; }
docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d sfz -q -c "DROP DATABASE IF EXISTS messages" -c "CREATE DATABASE messages"
q -q < env/postgres/messages.sql > /dev/null
{
echo "## a document"; q -a <<'S'
SELECT '{"uid": 77, "amount": 450, "risk": {"score": 91}}'::jsonb -> 'risk' AS a_part, '{"uid": 77, "amount": 450, "risk": {"score": 91}}'::jsonb -> 'risk' ->> 'score' AS a_text;
SELECT '91' > '100' AS as_text, '91'::int > '100'::int AS as_number;
SELECT '9' > '70' AS as_text, 9 > 70 AS as_number;
S
echo "## find documents"; q -c "SELECT count(*) FROM inbox WHERE body @> '{\"repeat\": true}'" -c "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM inbox WHERE body @> '{\"repeat\": true}'"
q -c '\timing on' -c "CREATE INDEX inbox_body ON inbox USING gin (body)" -c "VACUUM ANALYZE inbox" -c "SELECT pg_size_pretty(pg_relation_size('inbox')) AS inbox, pg_size_pretty(pg_relation_size('inbox_body')) AS gin"
for i in 1 2 3; do q -c "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM inbox WHERE body @> '{\"repeat\": true}'"; done | tail -12
q -c "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM inbox WHERE body ->> 'repeat' = 'true'"
echo "## look, then write: one console"; q -a <<'S'
SELECT count(*) FROM messages_loose WHERE uid = 77;
INSERT INTO messages_loose (uid, body) VALUES (77, '{"uid": 77, "amount": 450}');
SELECT count(*) FROM messages_loose WHERE uid = 77;
TRUNCATE messages_loose;
S
echo "## look, then write: two workers"
worker() { q -At -F ' ' <<S
SELECT to_char(clock_timestamp(), 'SS.MS'), 'worker $1 looks: ' || count(*) FROM messages_loose WHERE uid = 77;
SELECT pg_sleep(0.3);
INSERT INTO messages_loose (uid, body) VALUES (77, '{"uid": 77, "amount": 450}') RETURNING to_char(clock_timestamp(), 'SS.MS'), 'worker $1 writes';
S
}
worker A & sleep 0.1; worker B & wait; q -c "SELECT * FROM messages_loose ORDER BY row_id" -c "SELECT sum((body ->> 'amount')::int) AS paid FROM messages_loose"
echo "## a unique rule"; q -a <<'S'
INSERT INTO messages VALUES (77, '{"uid": 77, "amount": 450}');
INSERT INTO messages VALUES (77, '{"uid": 77, "amount": 450}');
INSERT INTO messages VALUES (77, '{"uid": 77, "amount": 450}') ON CONFLICT (uid) DO NOTHING;
TRUNCATE messages;
S
echo "## ON CONFLICT: two workers"
one() { q -At <<S
BEGIN;
SELECT 'worker $1 starts ' || to_char(clock_timestamp(), 'SS.MS');
INSERT INTO messages VALUES (77, '{"uid": 77, "amount": 450}') ON CONFLICT (uid) DO NOTHING;
SELECT 'worker $1 has its answer ' || to_char(clock_timestamp(), 'SS.MS');
SELECT pg_sleep($2);
COMMIT;
S
}
one A 1.5 & sleep 0.5; one B 0 & wait; q -c "SELECT * FROM messages"
echo "## only forward"; q -a <<'S'
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
INSERT INTO payments AS p VALUES (77, 'paid', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
SELECT * FROM payments;
S
echo "## MERGE"; q -a <<'S'
SELECT shop, sum(amount) AS total FROM sales GROUP BY shop ORDER BY shop;
SELECT * FROM totals ORDER BY shop;
MERGE INTO totals t USING (SELECT shop, sum(amount) AS total FROM sales GROUP BY shop) s ON t.shop = s.shop
WHEN MATCHED AND t.total <> s.total THEN UPDATE SET total = s.total
WHEN NOT MATCHED THEN INSERT VALUES (s.shop, s.total)
WHEN NOT MATCHED BY SOURCE THEN DELETE
RETURNING merge_action(), t.shop, t.total;
SELECT * FROM totals ORDER BY shop;
TRUNCATE messages;
S
echo "## MERGE: two workers"
mer() { q -At <<S
BEGIN;
MERGE INTO messages m USING (VALUES (77, '{"uid": 77, "amount": 450}'::jsonb)) AS n(uid, body) ON m.uid = n.uid WHEN NOT MATCHED THEN INSERT VALUES (n.uid, n.body);
SELECT pg_sleep($2);
COMMIT;
S
}
(mer A 1 | sed 's/^/A: /') & sleep 0.3; (mer B 0 2>&1 | sed 's/^/B: /') & wait
} 2>&1
