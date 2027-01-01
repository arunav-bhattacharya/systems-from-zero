-- The tables of Fernpay. A payment has a key if the app sends one. Two payments can never have the same key.
CREATE TABLE accounts (name text PRIMARY KEY, balance int NOT NULL);
CREATE TABLE payments (
  id      int GENERATED ALWAYS AS IDENTITY (START WITH 8001) PRIMARY KEY,
  key     text UNIQUE,
  account text NOT NULL,
  paid_to text NOT NULL,
  amount  int  NOT NULL,
  state   text NOT NULL,                 -- paid, refused, or open: nobody knows yet
  at      timestamptz NOT NULL DEFAULT clock_timestamp()
);
INSERT INTO accounts VALUES ('frank', 200), ('test', 10000000);

-- The table of the other bank. In real life, it is in a system of another company.
CREATE DATABASE bank;
\connect bank
CREATE TABLE orders (key text PRIMARY KEY, amount int NOT NULL, state text NOT NULL, at timestamptz NOT NULL DEFAULT clock_timestamp());
