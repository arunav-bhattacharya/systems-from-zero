#!/usr/bin/env bash
# The steps of the film in PostgreSQL 18. About six minutes: bash brief/runs/enc-03/film.sh > brief/runs/enc-03/film.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-enc03-film
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/enc-03/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }
t() { q -c '\timing on' "$@" | grep -v Timing; }
size() { q -Atc "SELECT 'file ' || pg_relation_filenode('customers') || ', ' || pg_size_pretty(pg_table_size('customers'))"; }
restore() { q -q -c "DROP TABLE IF EXISTS customers, switches"; q -q -f - < brief/runs/enc-03/data.sql; }
q -Atc "SELECT version()"; restore; size
echo "customers with a number: $(q -Atc "SELECT count(*) FROM customers WHERE settings ? 'phone'")"

echo "## 1. the history of Edith: a second table gets each change"
q -q <<'S'
CREATE TABLE customer_log (at timestamp, program text, customer_id bigint, after jsonb);
CREATE FUNCTION keep_log() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
  INSERT INTO customer_log VALUES (current_setting('fern.now')::timestamp, current_setting('application_name'), NEW.id, NEW.settings); RETURN NEW; END $$;
SET fern.now = '2026-10-05 09:00';
CREATE TRIGGER customers_log AFTER UPDATE ON customers FOR EACH ROW EXECUTE FUNCTION keep_log();
UPDATE customers SET settings = settings - 'phone' WHERE id = 42;
DELETE FROM customer_log;
SET fern.now = '2026-10-05 10:02'; SET application_name = 'profile page';
UPDATE customers SET settings = jsonb_set(settings, '{phone}', '"01632 960142"') WHERE id = 42;
SET fern.now = '2026-10-06 16:40'; SET application_name = 'settings page';
UPDATE customers SET settings = '{"lang":"en","text":"large"}' WHERE id = 42;
SET fern.now = '2026-10-06 18:15'; SET application_name = 'profile page';
UPDATE customers SET settings = jsonb_set(settings, '{phone}', '"01632 960142"') WHERE id = 42;
SET fern.now = '2026-10-08 09:30'; SET application_name = 'settings page';
UPDATE customers SET settings = '{"lang":"en","text":"normal"}' WHERE id = 42;
S
q -c "SELECT to_char(at, 'Dy HH24:MI') AS at, program, after FROM customer_log WHERE customer_id = 42 ORDER BY customer_log.at"
q -q -c "DROP TABLE customer_log" -c "DROP TRIGGER customers_log ON customers"

echo "## 2. one field in the console, and the trap of a NULL"
q -c "UPDATE customers SET settings = jsonb_set(settings, '{text}', '\"large\"') WHERE id = 44" -c "SELECT settings FROM customers WHERE id = 44" \
  -c "SELECT jsonb_set(settings, '{text}', NULL) AS set_to_null, settings || '{\"text\": \"small\"}' AS joined FROM customers WHERE id = 44"

echo "## 3. all in one night: move the number, while an old copy still runs"
restore; q -q -c "CREATE TABLE night AS SELECT * FROM customers WHERE id <= 1000" -c "ALTER TABLE night ADD COLUMN phone text"
q -c "UPDATE night SET phone = settings->>'phone', settings = settings - 'phone'" -c "SELECT settings->>'phone' AS old_copy, phone AS new_copy FROM night WHERE id = 42" \
  -c "UPDATE night SET settings = jsonb_set(settings, '{phone}', '\"01632 960777\"') WHERE id = 42" -c "SELECT settings->>'phone' AS old_copy, phone AS new_copy FROM night WHERE id = 42"
echo "a new name for a column:"; q -c "ALTER TABLE night RENAME COLUMN phone TO phone_number" -c '\set VERBOSITY verbose' -c "SELECT phone FROM night WHERE id = 42" 2>&1

echo "## 4. which ALTER is only an entry in the catalog, and which writes the full table (three runs)"
for i in 1 2 3; do
  echo "before: $(size)"; t -c "ALTER TABLE customers ADD COLUMN a text" | tail -1; echo "empty column: $(size)"
  t -c "ALTER TABLE customers ADD COLUMN b text NOT NULL DEFAULT 'x'" | tail -1; echo "fixed value: $(size)"
  t -c "ALTER TABLE customers DROP COLUMN a, DROP COLUMN b" | tail -1; echo "drop: $(size)"
  t -c "ALTER TABLE customers ADD COLUMN c timestamptz NOT NULL DEFAULT clock_timestamp()" | tail -1; echo "another value for each row: $(size)"
  t -c "ALTER TABLE customers ALTER COLUMN id TYPE numeric" | tail -1; echo "another type: $(size)"
  restore
done

echo "## 5. the ALTER waits for a report of 8 seconds (three runs)"
report() { q -c "BEGIN; SELECT count(*) FROM customers; SELECT pg_sleep(8); COMMIT;" > /dev/null; }
for i in 1 2 3; do
  echo "- run $i"; report & sleep 1
  (t -c "ALTER TABLE customers ADD COLUMN phone text" | tail -1 | sed 's/^/ALTER, asked at second 1: /') & sleep 1
  (t -c "SELECT name FROM customers WHERE id = 42" | tail -1 | sed 's/^/a reader, asked at second 2: /') & sleep .5
  [ $i = 1 ] && q -c "SELECT pid, state, wait_event_type AS wait, pg_blocking_pids(pid) AS behind, left(query, 48) AS query FROM pg_stat_activity WHERE datname = 'sfz' AND pid <> pg_backend_pid() ORDER BY query_start"
  wait; q -q -c "ALTER TABLE customers DROP COLUMN phone"
done
echo "the same, and how many pages open in each second (100 readers come in a second):"
q -q -c "ALTER TABLE customers ADD COLUMN IF NOT EXISTS x text" -c "ALTER TABLE customers DROP COLUMN x"
load() { echo '\set id random(1, 500000)
SELECT name, settings FROM customers WHERE id = :id;' | docker exec -i $C sh -c 'cat > /tmp/r.sql; pgbench -n -U sfz -f /tmp/r.sql -c 50 -j 2 -R 100 -T 14 -P 1 sfz' 2>&1 | grep -E "^progress" | sed 's/, stddev.*//'; }
load & sleep 2; report & sleep 1; (t -c "ALTER TABLE customers ADD COLUMN phone text" | tail -1) & wait; q -q -c "ALTER TABLE customers DROP COLUMN phone"

echo "## 6. a limit of two seconds, and the next try (three runs)"
for i in 1 2 3; do
  echo "- run $i"; report & sleep 1
  (docker exec -i $C psql -X -U sfz 2>&1 <<'S' | grep -v Timing
\timing on
SET lock_timeout = '2s';
ALTER TABLE customers ADD COLUMN phone text;
\! sleep 6
ALTER TABLE customers ADD COLUMN phone text;
S
  ) & sleep 1; (t -c "SELECT name FROM customers WHERE id = 42" | tail -1 | sed 's/^/a reader, asked at second 2: /') & wait; q -q -c "ALTER TABLE customers DROP COLUMN phone"
done

echo "## 7. the five steps, for three customers: 42 is Edith, 43 has no number, 44 has one"
restore
show() { echo "-- $1"; q -c "SELECT id, settings, phone FROM customers WHERE id IN (42, 43, 44) ORDER BY id"; }
q -c "SELECT id, settings FROM customers WHERE id IN (42, 43, 44) ORDER BY id"
t -c "ALTER TABLE customers ADD COLUMN phone text"; show "1 add: the column is there, and it is empty"
echo "-- the old program still works, also with a new customer:"; q -c "UPDATE customers SET settings = jsonb_set(settings, '{text}', '\"large\"') WHERE id = 42" -c "INSERT INTO customers VALUES (500001, 'New', '{\"lang\": \"en\", \"text\": \"normal\"}')"
q -c "UPDATE customers
SET settings = jsonb_set(settings, '{phone}', '\"01632 960777\"'),
    phone = '01632 960777'
WHERE id = 43"; show "2 write both: customer 43 adds a number"
COUNT="SELECT count(*) AS different FROM customers WHERE phone IS DISTINCT FROM settings->>'phone'"
q -c "$COUNT"
echo "-- too early: a table for a test is filled, and then an old copy saves a new number for customer 44"
q -q -c "CREATE TABLE early AS SELECT * FROM customers WHERE id <= 1000" -c "UPDATE early SET phone = settings->>'phone'" -c "UPDATE early SET settings = jsonb_set(settings, '{phone}', '\"01632 960666\"') WHERE id = 44"
q -c "SELECT id, settings->>'phone' AS in_settings, phone FROM early WHERE id = 44" -c "SELECT count(*) AS different FROM early WHERE phone IS DISTINCT FROM settings->>'phone'" -c "SELECT count(*) AS empty FROM early WHERE phone IS NULL AND settings ? 'phone'"

echo "## 8. fill the old rows: one statement, or 100 parts (three runs each)"
SAVE='\set id random(1, 500000)
UPDATE customers SET settings = jsonb_set(settings, '"'{text}', '\"large\"'"') WHERE id = :id;'
saves() { echo "$SAVE" | docker exec -i $C sh -c 'cat > /tmp/w.sql; cd /tmp; rm -f w.*[0-9]; pgbench -n -U sfz -f /tmp/w.sql -c 20 -j 2 -R 100 -T '$1' -l --log-prefix=w sfz > /dev/null 2>&1; cat w.* | grep -v SELECT | awk "NF>5 && \$3 ~ /^[0-9]+\$/ {n++; l=\$3-\$7; if (l>m) m=l; if (l>100000) s++} END {printf \"saves of customers: %d, the slowest one %.0f ms, more than 100 ms: %d\n\", n, m/1000, s}"'; }
echo "no filling:"; saves 5
for i in 1 2 3; do
  q -q -c "UPDATE customers SET phone = CASE id WHEN 43 THEN '01632 960777' END" -c "VACUUM FULL ANALYZE customers"
  echo "- one statement, run $i"; saves 10 & sleep 2; t -c "UPDATE customers SET phone = settings->>'phone' WHERE phone IS DISTINCT FROM settings->>'phone'"; wait
done
PARTS="DO \$\$ BEGIN
  FOR part IN 0..99 LOOP
    UPDATE customers SET phone = settings->>'phone'
    WHERE id > part * 5000 AND id <= (part + 1) * 5000
      AND phone IS DISTINCT FROM settings->>'phone';
    COMMIT;
    PERFORM pg_sleep(0.1);
  END LOOP;
END \$\$"
for i in 1 2 3; do
  q -q -c "UPDATE customers SET phone = CASE id WHEN 43 THEN '01632 960777' END" -c "VACUUM FULL ANALYZE customers"
  echo "- 100 parts, run $i"; saves 20 & sleep 2; t -c "$PARTS"; wait
done
q -c "$COUNT"; show "3 fill"

echo "## 9. the switch in the console"
q -c "CREATE TABLE switches (name text PRIMARY KEY, is_on boolean NOT NULL)" -c "INSERT INTO switches VALUES ('phone_from_column', false)" -c "UPDATE switches SET is_on = true WHERE name = 'phone_from_column'" -c "SELECT * FROM switches"

echo "## 10. write only the new place, and then take the old one away"
q -c "UPDATE customers SET phone = '01632 960888' WHERE id = 43"; show "5 customer 43 gets a new number, and the program writes only the column"
q -c "$COUNT"; echo "-- the way back now:"; q -c "SELECT settings->>'phone' AS old_place, phone AS new_place FROM customers WHERE id = 43"
t -c "$(echo "$PARTS" | sed "s/SET phone = settings->>'phone'/SET settings = settings - 'phone'/; s/AND phone IS DISTINCT FROM settings->>'phone'/AND settings ? 'phone'/")"; show "the old place is gone"
q -c "SELECT count(*) AS old_places FROM customers WHERE settings ? 'phone'"
