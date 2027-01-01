#!/usr/bin/env bash
# Ten days with the old program, how many sales meet, and the repair of the wrong numbers.  bash repair.sh > repair.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up; olddays; source $L02/consoles.sh; consoles
say "1 the two sales of the rose, and its number"
P -c "SELECT seller, pieces, opened::time(0), saved::time(0) FROM sales WHERE plant = 7 ORDER BY saved"; P -c "SELECT id, name, n FROM plants WHERE id = 7"
say "2 how many sales have another save between their own opening and their own save?"
P -c "WITH s AS (SELECT plant, EXISTS (SELECT 1 FROM sales o WHERE o.plant = s.plant AND o.id <> s.id AND o.saved > s.opened AND o.saved < s.saved) AS met FROM sales s WHERE plant <> 7) SELECT count(*) AS sales, count(*) FILTER (WHERE met) AS met_another, count(DISTINCT plant) AS plants, count(DISTINCT plant) FILTER (WHERE met) AS plants_with_it FROM s"
echo "-- plants with about one sale each 20 minutes (300 in ten days of ten hours; here the plants with 270 to 330)"
P -c "WITH s AS (SELECT plant, EXISTS (SELECT 1 FROM sales o WHERE o.plant = s.plant AND o.id <> s.id AND o.saved > s.opened AND o.saved < s.saved) AS met FROM sales s), b AS (SELECT plant, count(*) AS sales, count(*) FILTER (WHERE met) AS met FROM s GROUP BY plant) SELECT count(*) AS plants, sum(sales) AS sales, sum(met) AS met_another, round(100.0 * sum(met) / sum(sales), 1) AS of_100 FROM b WHERE sales BETWEEN 270 AND 330"
P -q <<'S'
CREATE VIEW checked AS
  SELECT id, name, n,
    (SELECT sum(pieces) FROM deliveries d WHERE d.plant = p.id)
    - (SELECT coalesce(sum(pieces), 0) FROM sales s WHERE s.plant = p.id) AS right_number
  FROM plants p;
S
say "3 the plants with a wrong number"
P -c "SELECT count(*) AS plants, count(*) FILTER (WHERE n <> right_number) AS wrong, count(*) FILTER (WHERE n < right_number) AS too_low, sum(n - right_number) AS too_many FROM checked"
P -c "SELECT * FROM checked WHERE n <> right_number ORDER BY id LIMIT 8"
say "4 repair while the shop sells: add the gap, and do not write the full number"
FIX="UPDATE plants p SET n = p.n + (c.right_number - c.n) FROM checked c WHERE c.id = p.id AND c.n <> c.right_number"
echo "-- the new program sells one rose: the number and the row of the sale in one transaction"
first "BEGIN;"; first "UPDATE plants SET n = n - 1 WHERE id = 7 AND n >= 1;"; first "INSERT INTO sales (plant, pieces, seller, saved) VALUES (7, 1, 'Oskar', now());"
second_waits "$FIX;"; first "COMMIT;"; second_goes_on
P -c "SELECT * FROM checked WHERE id = 7"; echo "-- the same repair again"; P -c "$FIX"
P -c "SELECT count(*) AS plants, count(*) FILTER (WHERE n <> right_number) AS wrong FROM checked"
say "5 the same moment, and the repair writes the full number"
olddays; echo "(the same ten old days again: the rose has 8, and 5 is right)"
first "BEGIN;"; first "UPDATE plants SET n = n - 1 WHERE id = 7 AND n >= 1;"; first "INSERT INTO sales (plant, pieces, seller, saved) VALUES (7, 1, 'Oskar', now());"
second_waits "UPDATE plants p SET n = c.right_number FROM checked c WHERE c.id = p.id AND c.n <> c.right_number;"; first "COMMIT;"; second_goes_on; P -c "SELECT * FROM checked WHERE id = 7"
say "6 a count by hand: a pot is broken. The number changes, and the broken pot gets a row in the same transaction"
olddays; P -qc "$FIX"; P -c "SELECT * FROM checked WHERE id = 7"
echo "-- only the number: the next repair takes the count away"
P -c "UPDATE plants SET n = n - 1 WHERE id = 7"; P -c "$FIX"; P -c "SELECT * FROM checked WHERE id = 7"
echo "-- the number and a row"
P -c "WITH taken AS (UPDATE plants SET n = n - 1, version = version + 1 WHERE id = 7 AND n >= 1 RETURNING id) INSERT INTO sales (plant, pieces, seller, saved) SELECT id, 1, 'broken', now() FROM taken"; P -c "$FIX"; P -c "SELECT * FROM checked WHERE id = 7"
say "7 no number at all: count the sales of one plant. 10 rows, and 100,000 rows"
P -q <<'S'
CREATE TABLE many (plant int NOT NULL, pieces int NOT NULL);
INSERT INTO many SELECT 1, 1 FROM generate_series(1, 10);
INSERT INTO many SELECT 2, 1 FROM generate_series(1, 100000);
INSERT INTO many SELECT 3 + i % 100, 1 FROM generate_series(1, 900000) i;
CREATE INDEX ON many (plant) INCLUDE (pieces);
VACUUM ANALYZE many;
S
for p in 1 2; do for i in 1 2 3; do P -c "EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF) SELECT sum(pieces) FROM many WHERE plant = $p" | grep -E "Execution"; done; done
echo "-- the number in the row of the plant"; for i in 1 2 3; do P -c "EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF) SELECT n FROM plants WHERE id = 7" | grep Execution; done
close_consoles
echo; echo "== end of repair.sh"
