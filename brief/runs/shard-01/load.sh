#!/usr/bin/env bash
# New payments on the four servers, in each way.  bash load.sh > load.log 2>&1   (after up.sh)
cd "$(dirname "$0")"; source lib.sh; build
say "1 as many as possible, and all servers still have room: one server alone, and four"
run Load one today 0 8; run Load by_date today 0 8; run Load by_hash today 0 8
say "2 the test of Alice: days of a full year, and the days of real life"
run Load by_date year 0 8; run Load by_date year 15000 10; run Load by_date today 15000 10
say "3 15,000 payments come in each second, in four ways"
for r in 1 2 3; do for w in by_date by_hash by_shop by_list; do run Load $w today 15000 10; done; done
say "4 a sale: shop 42 makes 5,000 in a second, and not 2,000. On its server with others, and alone on server 5"
docker rm -fv $N-5 > /dev/null 2>&1; docker volume rm $N-5 > /dev/null 2>&1; server 5; P 5 -q -c "CREATE SCHEMA by_list" -c "CREATE TABLE by_list.payments (id bigint PRIMARY KEY, shop_id int NOT NULL, invoice int NOT NULL, amount int NOT NULL, refunded int NOT NULL DEFAULT 0, paid_at timestamptz NOT NULL DEFAULT now(), UNIQUE (shop_id, invoice))" -c "CREATE INDEX ON by_list.payments (shop_id, paid_at)" -c "CREATE INDEX ON by_list.payments (paid_at)"
for r in 1 2 3; do run Load by_list today 18000 10 2.5; run Load by_own today 18000 10 2.5; done
docker rm -fv $N-5 > /dev/null; docker volume rm $N-5 > /dev/null
echo; echo "== end of load.sh"
