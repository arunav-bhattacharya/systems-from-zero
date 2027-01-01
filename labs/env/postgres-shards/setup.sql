-- Each of the four servers of lesson shard-01 runs this file one time, at its first start.
-- hash(text): a number from 0 to 65,535, from the first two bytes of the MD5 of the text.
CREATE FUNCTION hash(t text) RETURNS int LANGUAGE sql IMMUTABLE PARALLEL SAFE
  RETURN ('x' || left(md5(t), 4))::bit(16)::int;

-- 1,000 shops. The largest one is shop 42, with 13.4 of 100 payments. The next one has one half of it, then one third, and so on.
CREATE TABLE shop_sizes AS
  SELECT CASE k WHEN 1 THEN 42 WHEN 42 THEN 1 ELSE k END AS id,
         (1.0 / k) / sum(1.0 / k) OVER () AS share,
         (sum(1.0 / k) OVER (ORDER BY k) / sum(1.0 / k) OVER ())::float8 AS upto
  FROM generate_series(1, 1000) k;
UPDATE shop_sizes SET upto = 1.1 WHERE upto > 0.9999999;
CREATE INDEX ON shop_sizes (upto);
ANALYZE shop_sizes;
CREATE FUNCTION shop_of(x float8) RETURNS int LANGUAGE sql STABLE AS
  'SELECT id FROM shop_sizes WHERE upto > x ORDER BY upto LIMIT 1';

-- The payments of the test, the same on each server: 200,000 from October 2025 to September 2026, and 10,000 from 5 October 2026.
CREATE TABLE test_year AS
  SELECT g::bigint AS id, shop_of(hash('s' || g) / 65536.0) AS shop_id, g AS invoice, 1 + hash('a' || g) % 100 AS amount, date '2025-10-01' + g % 365 AS paid_at
  FROM generate_series(10001, 210000) g;
CREATE TABLE test_today AS
  SELECT g::bigint AS id, shop_of(hash('s' || g) / 65536.0) AS shop_id, g AS invoice, 1 + hash('a' || g) % 100 AS amount, date '2026-10-05' AS paid_at
  FROM generate_series(300001, 310000) g;

-- One empty table for each way to split.
CREATE TABLE by_date (id bigint PRIMARY KEY, shop_id int NOT NULL, invoice int NOT NULL, amount int NOT NULL, paid_at date NOT NULL, UNIQUE (shop_id, invoice));
CREATE TABLE by_hash (LIKE by_date INCLUDING ALL);
CREATE TABLE by_shop (LIKE by_date INCLUDING ALL);
CREATE TABLE by_list (LIKE by_date INCLUDING ALL);
