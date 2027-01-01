#!/usr/bin/env bash
# From three months for each server to the list of the shops: each payment goes to its new place.  bash move.sh > move.log 2>&1   (after up.sh)
cd "$(dirname "$0")"; source lib.sh; build
say "1 the list of the shops, in a small table"
run Load list > $W/list.csv; P 1 -q -c "DROP TABLE IF EXISTS shop_list" -c "CREATE TABLE shop_list (shop_id int PRIMARY KEY, server int NOT NULL)" -c "COPY shop_list FROM STDIN CSV" < $W/list.csv
P 1 -c "SELECT * FROM shop_list JOIN (SELECT id AS shop_id, round((100 * share)::numeric, 1) AS of_100_payments FROM shop_sizes) s USING (shop_id) ORDER BY of_100_payments DESC, shop_id LIMIT 9"
P 1 -c "SELECT server, count(*) AS shops, round((100 * sum(share))::numeric, 1) AS of_100_payments FROM shop_list JOIN shop_sizes ON id = shop_id GROUP BY 1 ORDER BY 1"
for c in 2 3 4; do P $c -q -c "DROP TABLE IF EXISTS shop_list" -c "CREATE TABLE shop_list (shop_id int PRIMARY KEY, server int NOT NULL)" -c "COPY shop_list FROM STDIN CSV" < $W/list.csv; done
say "2 copy: each server sends each payment to the server of its shop"
for c in 1 2 3 4; do P $c -q -c "TRUNCATE by_list.payments"; done
T0=$(date +%s)
for to in 1 2 3 4; do (for from in 1 2 3 4; do P $from -c "COPY (SELECT p.* FROM by_date.payments p JOIN shop_list USING (shop_id) WHERE server = $to) TO STDOUT" | P $to -c "COPY by_list.payments FROM STDIN" | sed "s/^/from server $from to server $to: /"; done) & done; wait
echo "$(( $(date +%s) - T0 )) seconds"
say "3 the same payments? number, sum of the amounts, and one sum for each shop"
for w in by_date by_list; do for c in 1 2 3 4; do P $c -At -F ' ' -c "SELECT shop_id, count(*), sum(amount) FROM $w.payments GROUP BY 1"; done | awk '{n[$1]+=$2; s[$1]+=$3; N+=$2; S+=$3} END {for (k in n) print k, n[k], s[k] > "'$W/$w'"; print "'$w'", N, "payments,", S, "dollars"}'; done
diff <(sort $W/by_date) <(sort $W/by_list) > /dev/null && echo "all $(wc -l < $W/by_list | tr -d ' ') shops are equal"
for c in 1 2 3 4; do echo "server $c: $(P $c -At -F ', ' -c "SELECT count(*), pg_size_pretty(pg_total_relation_size('by_list.payments')) FROM by_list.payments")"; done
echo; echo "== end of move.sh"
