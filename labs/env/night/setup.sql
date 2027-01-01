-- The tables of Fernpay for the night of the invoices. 4,000 customers, and Paula is customer 1500.
CREATE TABLE customers (id int PRIMARY KEY, name text NOT NULL, amount int NOT NULL);
INSERT INTO customers SELECT i, 'customer ' || i, 20 + i % 400 FROM generate_series(1, 4000) i;
UPDATE customers SET name = 'paula', amount = 310 WHERE id = 1500;
CREATE TABLE invoices (
  id       int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer int  NOT NULL,
  month    text NOT NULL,
  amount   int  NOT NULL,
  state    text NOT NULL,                -- open: the letter is not sent yet, or nobody knows; sent; cancelled
  at       timestamptz NOT NULL DEFAULT clock_timestamp()
);
-- What the customers paid, and what they got back (with a minus)
CREATE TABLE payments (key text PRIMARY KEY, invoice int NOT NULL, amount int NOT NULL);
-- One row for the job of each month. "number" is the highest number of a holder that wrote here.
CREATE TABLE jobs (month text PRIMARY KEY, up_to int NOT NULL, number int NOT NULL, done boolean NOT NULL);
-- When is two o'clock in this test, and how much quicker than real life does it run?
CREATE TABLE night (start timestamptz NOT NULL, speed int NOT NULL);
INSERT INTO night VALUES (now(), 10);

-- The print company. In real life, it is in a system of another company.
CREATE DATABASE print;
\connect print
CREATE TABLE letters (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, key text UNIQUE, customer int NOT NULL, amount int NOT NULL, sent_by text NOT NULL);
