-- The tables of the film and of the page: 10,000,000 payments of the year 2026, 500,000 customers, 2,000 shops. About 2.5 GB with two indexes, one minute.
-- setseed gives the same rows in each run. The 13 and the 499967 only choose which shop gets the number 1000, and which customer the number 4242.
SELECT setseed(0.42);
CREATE TABLE payments AS
SELECT g::bigint AS payment_no,
       1 + (floor(random() * 500000)::bigint + 499967) % 500000
         AS customer_id,
       1 + (floor(random() * 2000)::bigint + 13) % 2000 AS shop_id,
       timestamptz '2026-01-01' + g * interval '3.1536 seconds'
         AS paid_at,
       100 + floor(random() * 9900)::int AS amount,
       CASE WHEN random() < 0.01 THEN 'open' ELSE 'done' END AS status,
       rpad('payment ' || g, 110, '.') AS note
FROM generate_series(1, 10000000) g;
CREATE TABLE shops AS
SELECT g::bigint AS shop_id, 'Shop ' || g AS name
FROM generate_series(1, 2000) g;
CREATE TABLE customers AS
SELECT g::bigint AS customer_id,
       'Person' || g || '@example.com' AS email,
       '+1555' ||
         lpad((g * 7654321::bigint % 10000000)::text, 7, '0') AS phone,
       'Person ' || g AS name
FROM generate_series(1, 500000) g;
ALTER TABLE payments ADD PRIMARY KEY (payment_no);
ALTER TABLE shops ADD PRIMARY KEY (shop_id);
ALTER TABLE customers ADD PRIMARY KEY (customer_id);
CREATE INDEX customers_email_idx ON customers (email);
CREATE INDEX customers_phone_idx ON customers (phone);
CREATE INDEX payments_customer_idx
  ON payments (customer_id, shop_id, paid_at);
VACUUM ANALYZE;
