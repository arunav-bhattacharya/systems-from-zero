#!/usr/bin/env bash
# The simple update of steps 14 and 15: with no condition, a late "open" turns a paid payment back. A container of its own, no port. Run from anywhere: bash brief/runs/sql-09/back.sh
docker run -d --rm --name sfz-sql09-back -e POSTGRES_PASSWORD=lab postgres:18 > /dev/null || exit 1; trap 'docker stop sfz-sql09-back > /dev/null' EXIT
for n in $(seq 40); do docker exec sfz-sql09-back pg_isready -q -h localhost -U postgres && break; sleep .5; done
docker exec -i sfz-sql09-back psql -X -a -U postgres -h localhost <<'S'
SHOW server_version;
CREATE TABLE payments (uid int PRIMARY KEY, status text NOT NULL, amount int NOT NULL);
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status;
INSERT INTO payments AS p VALUES (77, 'paid', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status;
SELECT * FROM payments;
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status;
SELECT * FROM payments;
S
