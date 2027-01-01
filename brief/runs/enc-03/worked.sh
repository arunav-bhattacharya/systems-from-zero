#!/usr/bin/env bash
# The SQL of the worked example, and the trap of jsonb_set with NULL: bash brief/runs/enc-03/worked.sh > brief/runs/enc-03/worked.log 2>&1
cd "$(dirname "$0")/../../.." || exit 1; C=sfz-enc03-worked
docker rm -fv $C > /dev/null 2>&1; bash brief/runs/enc-03/up.sh $C || exit 1; trap "docker rm -fv $C > /dev/null" EXIT
W=$(mktemp)
q() { docker exec -i $C psql -X -U sfz -P pager=off "$@"; }
q -c "CREATE TABLE payouts AS SELECT g::bigint AS id, (g * 7 / 100.0)::numeric(12,2) AS amount FROM generate_series(1, 12000) g" -c "ALTER TABLE payouts ALTER COLUMN amount SET NOT NULL"
python3 - <<'P' > "$W"
import json
S = json.load(open("content/lessons/enc-03.json"))["worked"]["steps"]; c = [s["code"] for s in S if s.get("code")]
print(c[0], *[c[1]] * 4, c[2], c[3], "SELECT * FROM payouts ORDER BY id LIMIT 2;", sep="\n")
P
q -f - < "$W"; rm "$W"
q -c "CREATE TABLE customers (id int, settings jsonb NOT NULL)" -c "INSERT INTO customers VALUES (42, '{\"text\": \"normal\"}')" -c "UPDATE customers SET settings = jsonb_set(settings, '{text}', NULL)"
