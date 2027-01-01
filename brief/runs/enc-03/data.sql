-- 500,000 customers of Fernpay. Each second one has a phone number in the settings. Customer 42 is Edith.
CREATE TABLE customers (id bigint PRIMARY KEY, name text NOT NULL, settings jsonb NOT NULL);
INSERT INTO customers
  SELECT g, CASE g WHEN 42 THEN 'Edith' ELSE 'Customer ' || g END,
         jsonb_build_object('lang', 'en', 'text', 'normal')
         || CASE g % 2 WHEN 0 THEN jsonb_build_object('phone', '01632 960' || lpad(((g + 100) % 1000)::text, 3, '0')) ELSE '{}' END
  FROM generate_series(1, 500000) g;
VACUUM ANALYZE customers;
