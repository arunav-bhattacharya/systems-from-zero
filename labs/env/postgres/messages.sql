-- The database `messages` of the lesson sql-09: a small inbox for payment messages, and a large one with one million documents.
CREATE TABLE messages_loose (row_id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, uid int NOT NULL, body jsonb NOT NULL);   -- no rule for uid
CREATE TABLE messages (uid int PRIMARY KEY, body jsonb NOT NULL);                                                          -- one row for each uid
CREATE TABLE payments (uid int PRIMARY KEY, status text NOT NULL, amount int NOT NULL);

CREATE TABLE inbox (id int PRIMARY KEY, body jsonb NOT NULL);
SELECT setseed(0.42);
INSERT INTO inbox
SELECT n, jsonb_build_object('uid', n, 'amount', 100 + floor(random() * 9000)::int, 'shop', 1 + floor(random() * 2500)::int)
          || CASE WHEN n % 2000 = 77 THEN '{"repeat": true}'::jsonb ELSE '{}'::jsonb END
          || CASE WHEN n % 10 = 0 THEN jsonb_build_object('risk', jsonb_build_object('score', floor(random() * 100)::int)) ELSE '{}'::jsonb END
FROM generate_series(1, 1000000) n;
VACUUM ANALYZE inbox;

CREATE TABLE sales (shop text, amount int);
INSERT INTO sales VALUES ('Blue Cafe', 450), ('Blue Cafe', 900), ('Book Corner', 1200), ('Corner Bikes', 7000);
CREATE TABLE totals (shop text PRIMARY KEY, total int NOT NULL);
INSERT INTO totals VALUES ('Blue Cafe', 450), ('Book Corner', 1200), ('Old Shop', 300);
