-- Lesson txn-02: the small plant shop of the lesson, in a database of its own, "greenleaf".
--   docker compose -f env/postgres.yml exec -T db psql -q -U sfz < sql/src/demo/resources/sfz/txn/l02/demo/greenleaf.sql
-- It deletes the database "greenleaf" of an earlier run and makes it again.
SET client_min_messages = warning;
DROP DATABASE IF EXISTS greenleaf WITH (FORCE);
CREATE DATABASE greenleaf;
\connect greenleaf

-- one row for each kind of plant. n is the number of plants that are left
CREATE TABLE plants (
  id      int PRIMARY KEY,
  name    text NOT NULL,
  n       int NOT NULL CHECK (n >= 0),
  version int NOT NULL DEFAULT 1
);
INSERT INTO plants (id, name, n) VALUES (7, 'rose', 10), (8, 'rose, market', 10);

-- what came into the shop, and what went out. Each sale has a row here, also if the number n is wrong
CREATE TABLE deliveries (
  plant  int NOT NULL,
  pieces int NOT NULL,
  at     timestamp NOT NULL
);
CREATE TABLE sales (
  id     int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  plant  int NOT NULL,
  pieces int NOT NULL,
  seller text NOT NULL,
  opened timestamp,                -- when the seller opened the page of the plant
  saved  timestamp NOT NULL        -- when the seller pressed "save"
);

-- the jobs: each sale needs a bill, and a worker sends it by mail
CREATE TABLE jobs (
  id          int PRIMARY KEY,
  what        text NOT NULL,
  state       text NOT NULL DEFAULT 'open',
  worker      text,
  taken_until timestamptz
);
INSERT INTO jobs (id, what) SELECT i, 'send bill ' || i FROM generate_series(1, 6) i;
