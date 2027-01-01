-- The same 2,000,000 payments of one year for each way, on each server only its own rows. psql -v me=1 -f make.sql
-- by_date: three months for each server. by_hash: the hash of the payment number. by_shop: the hash of the shop number.
SET client_min_messages = warning;
CREATE FUNCTION hash(t text) RETURNS int LANGUAGE sql IMMUTABLE PARALLEL SAFE
  RETURN ('x' || left(md5(t), 4))::bit(16)::int;
-- 1,000 shops: the largest has 13.4 of 100 payments, the next one half of it, then one third. It has the number 42.
CREATE TABLE shop_sizes AS
  SELECT CASE k WHEN 1 THEN 42 WHEN 42 THEN 1 ELSE k END AS id, (1.0 / k) / sum(1.0 / k) OVER () AS share, (sum(1.0 / k) OVER (ORDER BY k) / sum(1.0 / k) OVER ())::float8 AS upto FROM generate_series(1, 1000) k;
UPDATE shop_sizes SET upto = 1.1 WHERE upto > 0.9999999;
CREATE INDEX ON shop_sizes (upto); ANALYZE shop_sizes;
CREATE FUNCTION shop_of(x float8) RETURNS int LANGUAGE sql STABLE AS 'SELECT id FROM shop_sizes WHERE upto > x ORDER BY upto LIMIT 1';
CREATE UNLOGGED TABLE base AS SELECT g::bigint AS id, shop_of(('x' || substr(md5('s' || g), 1, 8))::bit(32)::bigint / 4294967296.0) AS shop_id, g AS invoice, 1 + hash('a' || g) % 100 AS amount,
    timestamptz '2025-10-01 00:00+00' + (g - 1) * interval '365 days' / 2000000 AS paid_at FROM generate_series(1, 2000000) g;
CREATE FUNCTION pay_table(s text) RETURNS void LANGUAGE plpgsql AS $$ BEGIN EXECUTE format('CREATE SCHEMA %1$I; CREATE TABLE %1$I.payments (id bigint PRIMARY KEY, shop_id int NOT NULL, invoice int NOT NULL, amount int NOT NULL, refunded int NOT NULL DEFAULT 0, paid_at timestamptz NOT NULL DEFAULT now(), UNIQUE (shop_id, invoice)); CREATE INDEX ON %1$I.payments (shop_id, paid_at); CREATE INDEX ON %1$I.payments (paid_at)', s); END $$;
SELECT pay_table('by_date'), pay_table('by_hash'), pay_table('by_shop'), pay_table('by_list') \g /dev/null
INSERT INTO by_date.payments SELECT id, shop_id, invoice, amount, 0, paid_at FROM base WHERE extract(quarter FROM paid_at AT TIME ZONE 'UTC') = :me;
INSERT INTO by_hash.payments SELECT id, shop_id, invoice, amount, 0, paid_at FROM base WHERE hash(id::text) % 4 + 1 = :me;
INSERT INTO by_shop.payments SELECT id, shop_id, invoice, amount, 0, paid_at FROM base WHERE hash(shop_id::text) % 4 + 1 = :me;
DROP TABLE base;
