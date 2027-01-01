#!/usr/bin/env bash
# How often is each index used? The counters begin at zero, then come the questions of the app, 278 in all, and then the counters. Three minutes:
# bash brief/runs/store-07/uses.sh > brief/runs/store-07/uses.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-store07-uses
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/store-07/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
q() { docker exec -i $C psql -X -U sfz "$@"; }
q -q -f - < brief/runs/store-07/data.sql
q -c "CREATE INDEX payments_amount_idx ON payments (amount)" -c "CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount)" -c "CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open'" -c "VACUUM ANALYZE payments" -c "SELECT pg_stat_reset()"
q <<'Q'
DO $$ BEGIN
  FOR i IN 1..120 LOOP PERFORM * FROM payments WHERE payment_no = i * 7001; END LOOP;
  FOR i IN 1..100 LOOP PERFORM * FROM payments WHERE customer_id = i * 311 ORDER BY paid_at DESC; END LOOP;
  FOR i IN 1..50 LOOP PERFORM paid_at, amount FROM payments WHERE shop_id = i * 20 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01' ORDER BY paid_at DESC; END LOOP;
  FOR i IN 1..5 LOOP PERFORM * FROM payments WHERE status = 'open' ORDER BY paid_at LIMIT 20; END LOOP;
  FOR i IN 1..3 LOOP PERFORM payment_no, paid_at, amount FROM payments WHERE amount >= 5000; END LOOP;
END $$;
SELECT pg_sleep(2);
SELECT indexrelname, idx_scan, pg_size_pretty(pg_relation_size(indexrelid)) AS size
FROM pg_stat_user_indexes WHERE relname = 'payments' ORDER BY idx_scan;
SELECT pg_size_pretty(pg_indexes_size('payments')) AS all_indexes, pg_size_pretty(pg_relation_size('payments')) AS the_table;
Q
