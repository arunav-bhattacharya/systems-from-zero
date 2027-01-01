#!/usr/bin/env bash
# The queries of the film "A list with zero names" and of the boxes of the page. Run from labs/: bash ../brief/runs/sql-03/film.sh
cd "$(dirname "$0")/../../../labs" || exit 1
q() { docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d shop -P null=∅ "$@"; }
docker compose -f env/postgres.yml exec -T db psql -X -U sfz -d sfz -q -c "DROP DATABASE IF EXISTS shop" -c "CREATE DATABASE shop"
{
echo "## version"; q -Atc "SELECT version()"
echo "## small tables"; q -a <<'S'
CREATE TABLE customers (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE payments (id int PRIMARY KEY, customer_id int REFERENCES customers, amount int NOT NULL, paid_on date NOT NULL);
INSERT INTO customers VALUES (1, 'Asha'), (2, 'Ben'), (3, 'Farid'), (4, 'Lena');
INSERT INTO payments VALUES
  (1, 1, 20, '2026-05-04'), (2, 2, 15, '2026-03-02'), (3, 3, 10, '2026-04-11'),
  (4, 3, 30, '2026-05-20'), (5, 3, 25, '2026-06-09'), (6, NULL, 12, '2026-05-05');
SELECT * FROM customers;
SELECT * FROM payments;
S
echo "## steps"; q -a <<'S'
SELECT count(*) FROM customers CROSS JOIN payments;
SELECT c.name, p.id, p.amount FROM customers c JOIN payments p ON p.customer_id = c.id ORDER BY p.id;
SELECT c.name, p.id, p.amount FROM customers c LEFT JOIN payments p ON p.customer_id = c.id ORDER BY c.id, p.id;
SELECT c.name, p.id FROM customers c LEFT JOIN payments p ON p.customer_id = c.id WHERE p.paid_on >= '2026-04-01' ORDER BY c.id, p.id;
SELECT c.name, p.id FROM customers c LEFT JOIN payments p ON p.customer_id = c.id AND p.paid_on >= '2026-04-01' ORDER BY c.id, p.id;
SELECT c.name FROM customers c LEFT JOIN payments p ON p.customer_id = c.id AND p.paid_on >= '2026-04-01' WHERE p.id IS NULL;
SELECT name FROM customers c WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.paid_on >= '2026-04-01');
SELECT name FROM customers c WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.paid_on >= '2026-04-01');
SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01';
SELECT name FROM customers WHERE id NOT IN (SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01');
SELECT name FROM customers WHERE id NOT IN (1, 3);
SELECT name FROM customers WHERE id NOT IN (1, 3, NULL);
SELECT 4 = NULL AS equal, 4 <> NULL AS different, 4 NOT IN (1, 3, NULL) AS not_in, 3 NOT IN (1, 3, NULL) AS three;
SELECT name FROM customers WHERE id NOT IN (SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01' AND customer_id IS NOT NULL);
SELECT count(*) AS payments, count(customer_id) AS with_customer FROM payments;
SELECT c.name, p.id FROM customers c RIGHT JOIN payments p ON p.customer_id = c.id ORDER BY p.id;
SELECT c.name, p.id FROM customers c FULL JOIN payments p ON p.customer_id = c.id ORDER BY p.id;
S
echo "## large: 10,000 customers, 9,600 of them paid since April, 1 payment of a guest"; q -a <<'S'
CREATE SCHEMA big; SET search_path = big;
CREATE TABLE customers AS SELECT g AS id, 'customer ' || g AS name FROM generate_series(1, 10000) g;
ALTER TABLE customers ADD PRIMARY KEY (id);
CREATE TABLE payments AS SELECT g AS id, CASE WHEN g <= 9600 THEN g ELSE 1 + g % 9600 END AS customer_id, 10 AS amount, DATE '2026-04-01' + g % 90 AS paid_on FROM generate_series(1, 30000) g;
ANALYZE;
SELECT count(*) FROM customers WHERE id NOT IN (SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01');
INSERT INTO payments VALUES (30001, NULL, 12, '2026-05-05');
ANALYZE;
SELECT count(*) FROM customers WHERE id NOT IN (SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01');
SELECT count(*) FROM customers c WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.paid_on >= '2026-04-01');
EXPLAIN (COSTS OFF) SELECT name FROM customers c WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.paid_on >= '2026-04-01');
EXPLAIN (COSTS OFF) SELECT name FROM customers WHERE id NOT IN (SELECT customer_id FROM payments WHERE paid_on >= '2026-04-01');
S
} 2>&1 | tee ../brief/runs/sql-03/film.log
