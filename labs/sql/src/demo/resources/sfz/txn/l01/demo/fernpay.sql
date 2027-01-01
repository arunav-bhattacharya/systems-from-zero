-- Lesson txn-01: the small bank of the lesson, in a database of its own, "fernpay".
--   docker compose -f env/postgres.yml exec -T db psql -q -U sfz < sql/src/demo/resources/sfz/txn/l01/demo/fernpay.sql
-- It deletes the database "fernpay" of an earlier run and makes it again.
SET client_min_messages = warning;
DROP DATABASE IF EXISTS fernpay WITH (FORCE);
CREATE DATABASE fernpay;
\connect fernpay

-- only the two accounts of Ivy, for the work by hand
CREATE TABLE ivy (
  name    text PRIMARY KEY,
  balance int NOT NULL CHECK (balance >= 0)
);
INSERT INTO ivy VALUES ('main', 50), ('savings', 50);

-- all customers: 1,000 people with two accounts each, 50 dollars in each account, 100,000 dollars together
CREATE TABLE accounts (
  customer int,
  name     text,
  balance  int NOT NULL CHECK (balance >= 0),
  PRIMARY KEY (customer, name)
);

-- the list of bookings: each change of a balance has a line here, written in the same transaction
CREATE TABLE bookings (
  id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  transfer bigint NOT NULL,                  -- 0: the money of the first day
  customer int NOT NULL,
  name     text NOT NULL,
  amount   int NOT NULL,
  at       timestamptz NOT NULL DEFAULT now() -- the moment at which the transaction began
);
CREATE SEQUENCE transfers;

-- the lines of the night report: what it read, and when
CREATE TABLE report_lines (
  report   int NOT NULL,
  customer int NOT NULL,
  name     text NOT NULL,
  balance  int NOT NULL
);
CREATE TABLE reports (report int PRIMARY KEY, level text NOT NULL, began timestamptz NOT NULL, total int);

INSERT INTO accounts SELECT c, n, 50 FROM generate_series(1, 1000) c, (VALUES ('main'), ('savings')) v(n);
INSERT INTO bookings (transfer, customer, name, amount, at)
  SELECT 0, customer, name, balance, now() - interval '1 day' FROM accounts;
ANALYZE;
