-- The database `lists` of the lesson sql-08: a small list of one person, and a large list of all payments.
CREATE TABLE payments (id int PRIMARY KEY, paid_at timestamptz NOT NULL, text text NOT NULL, amount int NOT NULL);
INSERT INTO payments
SELECT n, timestamptz '2026-03-01 09:00+00' + n * interval '7 hours', 'Shop ' || (n % 9 + 1), 5 + n * 7 % 60 FROM generate_series(1, 60) n;
UPDATE payments SET text = 'Hotel', amount = 90 WHERE id = 55;
UPDATE payments SET text = 'Pharmacy', amount = 12 WHERE id = 41;
UPDATE payments SET text = 'Doctor', amount = 40, paid_at = (SELECT paid_at FROM payments WHERE id = 41) WHERE id = 40;   -- the same second as 41

CREATE TABLE all_payments (id int PRIMARY KEY, shop_id int NOT NULL, amount int NOT NULL, paid_at timestamptz NOT NULL);
SELECT setseed(0.42);
INSERT INTO all_payments
SELECT n, 1 + floor(random() * 2500)::int, 1 + floor(random() * 50000)::int, timestamptz '2025-01-01 00:00+00' + n * interval '37 seconds' FROM generate_series(1, 1000000) n;
CREATE INDEX all_payments_time ON all_payments (paid_at, id);
VACUUM ANALYZE all_payments;
