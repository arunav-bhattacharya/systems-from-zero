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
echo "## put the lost numbers back: 42 lost it, 44 took it out on the profile page, 46 still has it, 48 never had one"
q -q <<'S'
CREATE TABLE customers (id bigint PRIMARY KEY, settings jsonb NOT NULL);
CREATE TABLE customer_log (at timestamp, program text, customer_id bigint, after jsonb);
INSERT INTO customers VALUES (42, '{"lang": "en", "text": "normal"}'), (44, '{"lang": "en", "text": "large"}'),
  (46, '{"lang": "en", "text": "normal", "phone": "01632 960146"}'), (48, '{"lang": "en", "text": "normal"}');
INSERT INTO customer_log VALUES
  ('2026-10-05 10:02', 'profile page', 42, '{"lang": "en", "text": "normal", "phone": "01632 960142"}'), ('2026-10-06 16:40', 'settings page', 42, '{"lang": "en", "text": "large"}'),
  ('2026-10-06 18:15', 'profile page', 42, '{"lang": "en", "text": "large", "phone": "01632 960142"}'), ('2026-10-08 09:30', 'settings page', 42, '{"lang": "en", "text": "normal"}'),
  ('2026-10-05 11:00', 'profile page', 44, '{"lang": "en", "text": "normal", "phone": "01632 960144"}'), ('2026-10-05 12:00', 'profile page', 44, '{"lang": "en", "text": "normal"}'),
  ('2026-10-05 13:00', 'settings page', 44, '{"lang": "en", "text": "large"}'), ('2026-10-05 14:00', 'profile page', 46, '{"lang": "en", "text": "normal", "phone": "01632 960146"}');
S
python3 - <<'P' | q -f -
import json, re
b = json.load(open("content/lessons/enc-03.json"))["sections"][2]["body"]
print(next(c for c in re.findall(r"```sql\n(.*?)```", b, re.S) if "customer_log" in c), "SELECT * FROM customers ORDER BY id; DROP TABLE customers;")
P
q -c "CREATE TABLE customers (id int, settings jsonb NOT NULL)" -c "INSERT INTO customers VALUES (42, '{\"text\": \"normal\"}')" -c "UPDATE customers SET settings = jsonb_set(settings, '{text}', NULL)"
