#!/usr/bin/env bash
# More facts of the page. About four minutes: bash brief/runs/enc-03/extra.sh > brief/runs/enc-03/extra.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-enc03-extra
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/enc-03/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }; t() { q -c '\timing on' "$@" | grep -v Timing; }
q -q -f - < brief/runs/enc-03/data.sql
echo "## an ALTER and the filling in one transaction: how long does a reader wait? (three runs)"
for i in 1 2 3; do
  q -q -c "BEGIN; ALTER TABLE customers ADD COLUMN phone text; UPDATE customers SET phone = settings->>'phone'; SELECT pg_sleep(1); COMMIT" > /dev/null & sleep .3
  t -c "SELECT name FROM customers WHERE id = 42" | tail -1; wait; q -q -c "ALTER TABLE customers DROP COLUMN phone" -c "VACUUM FULL customers"
done
echo "## NOT NULL in two steps"
q -q -c "CREATE TABLE t AS SELECT g AS id, g AS n FROM generate_series(1, 5000000) g"
t -c "ALTER TABLE t ALTER COLUMN n SET NOT NULL" -c "ALTER TABLE t ALTER COLUMN n DROP NOT NULL" -c "ALTER TABLE t ADD CONSTRAINT n_is_there NOT NULL n NOT VALID" -c "ALTER TABLE t VALIDATE CONSTRAINT n_is_there"
echo "## the order: an old program that still names a dropped column"
q -c "CREATE TABLE payouts (id int, amount numeric)" -c "ALTER TABLE payouts ADD COLUMN amount_cents bigint" -c "ALTER TABLE payouts DROP COLUMN amount" -c "INSERT INTO payouts (id, amount) VALUES (1, 40.00)" 2>&1
echo "## another meaning in the same column: euros, and then cents"
q -c "CREATE TABLE refunds (id int, amount numeric(12,2))" -c "INSERT INTO refunds VALUES (1, 40.00)" -c "ALTER TABLE refunds ALTER COLUMN amount TYPE bigint USING (amount * 100)::bigint" -c "INSERT INTO refunds VALUES (2, 40.00)" -c "SELECT * FROM refunds ORDER BY id"
echo "## ten million customers: one statement"
q -q -c "DROP TABLE t"
sed 's/500000/10000000/' brief/runs/enc-03/data.sql | sed 's/customers/many/g' | q -q -f -
q -Atc "SELECT pg_size_pretty(pg_table_size('many'))" -c "ALTER TABLE many ADD COLUMN phone text"
sleep 2; (sleep 2; t -c "UPDATE many SET settings = jsonb_set(settings, '{text}', '\"large\"') WHERE id = 42" | tail -1 | sed 's/^/Edith saves after 2 s: /') &
t -c "UPDATE many SET phone = settings->>'phone' WHERE phone IS DISTINCT FROM settings->>'phone'"; wait
