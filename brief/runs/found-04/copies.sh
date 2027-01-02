#!/bin/bash
# How quickly can one real store make copies? PostgreSQL 18 in Docker. Run from the folder labs: bash ../brief/runs/found-04/copies.sh
q() { docker compose -f env/postgres.yml exec -T db psql -U sfz -d course -v ON_ERROR_STOP=1 "$@"; }
echo "machine: $(uname -sm), $(nproc) processors"; q -Atc "select version()"
q -q <<'S'
DROP SCHEMA IF EXISTS postly CASCADE; CREATE SCHEMA postly;
CREATE TABLE postly.follows (author int, follower int, PRIMARY KEY (author, follower));
INSERT INTO postly.follows SELECT 1, g FROM generate_series(1, 3000000) g;
CREATE TABLE postly.home (person int, post bigint, PRIMARY KEY (person, post));
VACUUM ANALYZE postly.follows;
S
for i in 1 2 3; do echo "-- 3,000,000 copies in one statement"; q -c '\timing on' -c "INSERT INTO postly.home SELECT follower, $i FROM postly.follows WHERE author = 1" | tail -2; done
echo "-- 20,000 copies, each one a statement and a commit of its own, one connection after the other request"
for i in 1 2 3; do python3 -c "
for k in range(20000): print(f'INSERT INTO postly.home VALUES ({k+1}, {100+$i});')" > /tmp/one.sql
s=$(date +%s.%N); q -q < /tmp/one.sql; e=$(date +%s.%N); python3 -c "t=$e-$s; print(f'{t:.1f} s, {20000/t:,.0f} copies in a second')"; done
q -qc "DROP SCHEMA postly CASCADE"; echo "== end of copies.sh"
