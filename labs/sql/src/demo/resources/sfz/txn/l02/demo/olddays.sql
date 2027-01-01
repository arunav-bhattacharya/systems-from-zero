-- Lesson txn-02: ten days with the old program of Greenleaf, which writes the full new number.
--   docker compose -f env/postgres.yml exec -T db psql -q -U sfz -d greenleaf < sql/src/demo/resources/sfz/txn/l02/demo/olddays.sql
-- It deletes all plants and all sales of the database "greenleaf", and makes 200 plants and their sales.
-- The rose (7) has the two sales of the lesson. For each other plant, the sales come by chance. Each seller opens the page
-- of the plant, sees its number, sells for two minutes, and saves the number that the page calculated.
TRUNCATE plants, sales, deliveries RESTART IDENTITY;
INSERT INTO plants (id, name, n) SELECT i, CASE i WHEN 7 THEN 'rose' ELSE 'plant ' || i END, 0 FROM generate_series(1, 200) i;
INSERT INTO deliveries SELECT id, CASE id WHEN 7 THEN 10 ELSE 1000 END, '2026-05-04 08:00' FROM plants;
UPDATE plants p SET n = pieces FROM deliveries d WHERE d.plant = p.id;

SELECT setseed(0.5) \g /dev/null
DO $$
DECLARE
  p int; gap float; t timestamp; d int; e record; sees int;
BEGIN
  CREATE TEMP TABLE pages (id int GENERATED ALWAYS AS IDENTITY, plant int, pieces int, opened timestamp, sees int);
  FOR p IN SELECT id FROM plants WHERE id <> 7 ORDER BY id LOOP
    gap := 20 * 50 ^ random();                                -- minutes between two sales: 20 for a plant that sells well, 1,000 for a slow one
    FOR d IN 0..9 LOOP
      t := timestamp '2026-05-04 08:00' + d * interval '1 day';
      LOOP
        t := t - gap * ln(1 - random()) * interval '1 minute';
        EXIT WHEN t::time > '17:58' OR t::time < '08:00';
        INSERT INTO pages (plant, pieces, opened) VALUES (p, 1 + floor(3 * random()), t);
      END LOOP;
    END LOOP;
  END LOOP;
  INSERT INTO pages (plant, pieces, opened) VALUES (7, 3, '2026-05-14 10:14:10'), (7, 2, '2026-05-14 10:14:40');
  -- now in the order of time: first a page is opened (it sees the number), and two minutes later it is saved
  FOR e IN SELECT id, plant, pieces, opened, opened AS at, 'open' AS what FROM pages
           UNION ALL SELECT id, plant, pieces, opened, opened + interval '2 minutes', 'save' FROM pages ORDER BY at LOOP
    IF e.what = 'open' THEN
      UPDATE pages SET sees = (SELECT n FROM plants WHERE id = e.plant) WHERE id = e.id;
    ELSE
      SELECT g.sees INTO sees FROM pages g WHERE g.id = e.id;
      UPDATE plants SET n = sees - e.pieces WHERE id = e.plant;    -- the fault: a number that the page calculated before
      INSERT INTO sales (plant, pieces, seller, opened, saved)
        VALUES (e.plant, e.pieces, CASE WHEN e.plant <> 7 THEN 'shop' WHEN e.pieces = 3 THEN 'Oskar' ELSE 'Mila' END, e.opened, e.at);
    END IF;
  END LOOP;
END $$;
ANALYZE;
