#!/usr/bin/env bash
# The payments on cards: which server gets each one, in three ways. And the hash on 10,000 payments.  bash cards.sh > cards.log 2>&1   (after up.sh)
cd "$(dirname "$0")"; source lib.sh
say "1 twelve payments of today, and four of 3 March"
P 1 -q <<'SQL'
CREATE TABLE IF NOT EXISTS cards (id bigint, shop_id int, day date); TRUNCATE cards;
INSERT INTO cards VALUES (6001,12,'2026-10-05'),(6002,42,'2026-10-05'),(6003,42,'2026-10-05'),(6004,55,'2026-10-05'),(6005,300,'2026-10-05'),(6006,42,'2026-10-05'),(6007,23,'2026-10-05'),(6008,90,'2026-10-05'),(6009,61,'2026-10-05'),(6010,15,'2026-10-05'),(6011,12,'2026-10-05'),(6012,15,'2026-10-05'),
 (2001,42,'2026-03-03'),(2002,23,'2026-03-03'),(2003,55,'2026-03-03'),(2004,12,'2026-03-03');
SQL
P 1 -c "SELECT id AS payment, shop_id AS shop, day, extract(quarter FROM day)::int AS by_date, hash(id::text) AS hash, hash(id::text) % 4 AS rest, hash(id::text) % 4 + 1 AS by_hash, hash(shop_id::text) AS hash_of_shop, hash(shop_id::text) % 4 AS rest, hash(shop_id::text) % 4 + 1 AS by_shop FROM cards ORDER BY day DESC, id"
for w in "extract(quarter FROM day)::int" "hash(id::text) % 4 + 1" "hash(shop_id::text) % 4 + 1"; do echo "$w"; P 1 -At -F ': ' -c "SELECT CASE WHEN day = '2026-10-05' THEN 'today' ELSE '3 March' END || ', server ' || $w, count(*) FROM cards GROUP BY 1 ORDER BY 1"; done
say "2 the hash on 10,000 payments in a row, 6001 to 16000, and the payment number with no hash"
P 1 -c "SELECT hash(g::text) % 4 + 1 AS server, count(*) AS with_hash, (SELECT count(*) FROM generate_series(6001, 16000) n WHERE n % 4 = s) AS number_only FROM generate_series(6001, 16000) g, LATERAL (SELECT hash(g::text) % 4 AS s) x GROUP BY 1, s ORDER BY 1"
say "3 numbers in steps of four: 6004, 6008 and so on, 10,000 payments"
P 1 -c "SELECT s + 1 AS server, (SELECT count(*) FROM generate_series(6004, 46000, 4) n WHERE n % 4 = s) AS number_only, (SELECT count(*) FROM generate_series(6004, 46000, 4) n WHERE hash(n::text) % 4 = s) AS with_hash FROM generate_series(0, 3) s"
say "4 a server with number five: how many of 10,000 payments get another server"
P 1 -At -c "SELECT count(*) FILTER (WHERE hash(g::text) % 4 <> hash(g::text) % 5) FROM generate_series(6001, 16000) g"
say "5 the same invoice two times: shop 42, invoice 1007, as payment 6013 and payment 6014"
P 1 -At -c "SELECT 'payment ' || g || ', by hash: server ' || hash(g::text) % 4 + 1 || ', by shop: server ' || hash('42') % 4 + 1 FROM generate_series(6013, 6014) g"
ins() { P $1 -c "INSERT INTO $2.payments (id, shop_id, invoice, amount) VALUES ($3, 42, 1007, 50)" 2>&1; }
for c in 1 2 3 4; do P $c -q -c "DELETE FROM by_hash.payments WHERE id IN (1007, 6013, 6014)" -c "DELETE FROM by_shop.payments WHERE id IN (1007, 6013, 6014)"; done     # the payment 1007 of the test data has this invoice number too
S() { P 1 -At -c "SELECT hash('$1') % 4 + 1"; }
echo "by hash, server $(S 6013):"; ins $(S 6013) by_hash 6013; echo "by hash, server $(S 6014):"; ins $(S 6014) by_hash 6014
echo "by shop, server $(S 42):"; ins $(S 42) by_shop 6013; ins $(S 42) by_shop 6014
for c in 1 2 3 4; do P $c -q -c "DELETE FROM by_hash.payments WHERE id IN (6013, 6014)" -c "DELETE FROM by_shop.payments WHERE id IN (6013, 6014)"; done
say "6 a server knows only its own rows: all four are asked for shop 42, by shop"
for c in 1 2 3 4; do echo "server $c: $(P $c -At -c "SELECT count(*) FROM by_shop.payments WHERE shop_id = 42")"; done
say "7 rows and size on each server"
for c in 1 2 3 4; do for w in by_date by_hash by_shop; do echo "server $c, $w: $(P $c -At -F ', ' -c "SELECT count(*), pg_size_pretty(pg_total_relation_size('$w.payments')), pg_total_relation_size('$w.payments') / count(*) || ' bytes for each payment' FROM $w.payments")"; done; done
echo; echo "== end of cards.sh"
