#!/usr/bin/env bash
# One invoice for each customer and month: a rule in the table, and no lock.  bash rule.sh > rule.log 2>&1
cd "$(dirname "$0")"; source lib.sh
RULE="CREATE UNIQUE INDEX one_invoice ON invoices (customer, month) WHERE state <> 'cancelled'"
dc up -d --wait > /dev/null 2>&1; sql -c "DROP INDEX IF EXISTS one_invoice"
say "1 no lock, no rule: three servers at two o'clock"
night 10; for s in one two three; do on $s nolock; done; show
say "2 no lock, and the rule"
night 10; sql -c "$RULE"; for s in one two three; do on $s nolock rule; done; show; echo "invoices: $(sql -c "SELECT count(*), count(DISTINCT customer) FROM invoices")"
say "3 two consoles save the invoice of Paula"
sql -c "TRUNCATE invoices RESTART IDENTITY"; for s in one two; do echo "server $s>"; dc exec -T db psql -U sfz -c "INSERT INTO invoices (customer, month, amount, state) VALUES (1500, '2026-11', 310, 'open') ON CONFLICT (customer, month) WHERE state <> 'cancelled' DO NOTHING"; done
echo "server two, with no ON CONFLICT>"; dc exec -T db psql -U sfz -c "INSERT INTO invoices (customer, month, amount, state) VALUES (1500, '2026-11', 310, 'open')" 2>&1
say "4 the same lock and rule, and server one stops for 60 seconds (mark, helper and rule, no number)"
night 10; for s in one two three; do on $s mark helper rule; done; watch 95; at 22.5; sig one STOP; at 82.5; sig one CONT; show
for d in 1 2; do
  say "5.$d server one dies between two steps: dies$d"
  night 10; on one nolock rule dies$d; wait; cat $T/one; letters; echo "invoices: $(sql -c "SELECT state, count(*) FROM invoices GROUP BY state ORDER BY state" | tr '\n' ' ')"
  echo "-- server two does the job"; on two nolock rule; wait; cat $T/two; letters; echo "invoices: $(sql -c "SELECT state, count(*) FROM invoices GROUP BY state ORDER BY state" | tr '\n' ' ')"
  echo "-- what is open is sent again, with its key"; dc exec -T two python again.py 1; letters
done
sql -c "DROP INDEX one_invoice"
echo "== end of rule.sh"
