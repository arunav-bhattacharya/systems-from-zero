-- The tables of Fernpay. A payment has a key if the app sends one. Two payments can never have the same key.
CREATE TABLE accounts (name text PRIMARY KEY, balance int NOT NULL);
CREATE TABLE payments (
  id      int GENERATED ALWAYS AS IDENTITY (START WITH 8001) PRIMARY KEY,
  key     text UNIQUE,
  bill    text,                          -- the number of the bill, if it has one
  account text NOT NULL,
  paid_to text NOT NULL,
  amount  int  NOT NULL,
  state   text NOT NULL,                 -- paid, refused, cancelled, or open: nobody knows yet
  at      timestamptz NOT NULL DEFAULT clock_timestamp()
);
-- One bill, one payment. A refused or cancelled payment does not block the bill.
CREATE UNIQUE INDEX one_payment ON payments (bill) WHERE state IN ('open', 'paid');
INSERT INTO accounts VALUES ('frank', 200), ('test', 10000000);

-- The table of the other bank. In real life, it is in a system of another company.
CREATE DATABASE bank;
\connect bank
CREATE TABLE orders (key text PRIMARY KEY, amount int NOT NULL, state text NOT NULL, at timestamptz NOT NULL DEFAULT clock_timestamp());
