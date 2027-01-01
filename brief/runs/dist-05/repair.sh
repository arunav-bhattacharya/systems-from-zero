#!/usr/bin/env bash
# The morning after: find the double invoices, cancel one of each pair, give money back, add the rule.  bash repair.sh > repair.log 2>&1
cd "$(dirname "$0")"; source lib.sh; dc up -d --wait > /dev/null 2>&1; sql -c "DROP INDEX IF EXISTS one_invoice"
t() { dc exec -T db psql -U sfz "$@" 2>&1; }
say "1 the night again, ten times quicker"; night 10; for s in one two three; do on $s; done; show
say "2 what was paid until now (an example): 2,500 customers paid one of the two, 140 paid both"
sql -c "INSERT INTO payments SELECT 'pay-' || id, id, amount FROM (SELECT *, row_number() OVER (PARTITION BY customer ORDER BY id) n FROM invoices) i WHERE (customer BETWEEN 1 AND 1700 AND n = 1) OR (customer BETWEEN 1701 AND 2500 AND n = 2) OR (customer BETWEEN 2501 AND 2640)"
sql -c "SELECT count(*) || ' payments, ' || sum(amount) || ' dollars' FROM payments"
say "3 the rule now? no"; t -c "CREATE UNIQUE INDEX one_invoice ON invoices (customer, month) WHERE state <> 'cancelled'" | sed 's/(customer, month)=([^)]*)/(customer, month)=(...)/'
say "4 who has two?"; t -c "SELECT i.customer, count(*) AS invoices, count(p.key) AS paid FROM invoices i LEFT JOIN payments p ON p.invoice = i.id WHERE i.state <> 'cancelled' AND i.customer IN (1500, 2000, 2600, 3000) GROUP BY i.customer, i.month HAVING count(*) > 1 ORDER BY 1"
t -c "SELECT paid, count(*) AS customers FROM (SELECT count(p.key) AS paid FROM invoices i LEFT JOIN payments p ON p.invoice = i.id WHERE i.state <> 'cancelled' GROUP BY i.customer, i.month HAVING count(*) > 1) a GROUP BY paid ORDER BY paid"
CANCEL="UPDATE invoices i SET state = 'cancelled' FROM (SELECT v.id, row_number() OVER (PARTITION BY customer, month ORDER BY p.key IS NULL, v.id) AS n FROM invoices v LEFT JOIN payments p ON p.invoice = v.id WHERE v.state <> 'cancelled') x WHERE i.id = x.id AND x.n > 1"
BACK="INSERT INTO payments (key, invoice, amount) SELECT 'back-' || i.id, i.id, -p.amount FROM invoices i JOIN payments p ON p.key = 'pay-' || i.id WHERE i.state = 'cancelled' ON CONFLICT (key) DO NOTHING"
for run in 1 2; do say "5.$run cancel one of each pair, and keep the paid one; then the money back"; t -c "$CANCEL"; t -c "$BACK"; done
say "6 the rule"; t -c "CREATE UNIQUE INDEX one_invoice ON invoices (customer, month) WHERE state <> 'cancelled'"
say "7 a customer pays a cancelled invoice one day later, and the second command runs again"
ID=$(sql -c "SELECT min(id) FROM invoices WHERE customer = 3000 AND state = 'cancelled'"); sql -c "INSERT INTO payments SELECT 'pay-' || id, id, amount FROM invoices WHERE id = $ID"; t -c "$BACK"
say "8 each customer: one invoice, and paid at most one time"
t -c "SELECT count(*) AS customers, max(n) AS invoices, max(paid) AS paid FROM (SELECT count(DISTINCT i.id) FILTER (WHERE state <> 'cancelled') n, sum(coalesce(p.amount, 0)) / max(i.amount) AS paid FROM invoices i LEFT JOIN payments p ON p.invoice = i.id GROUP BY i.customer) a"
sql -c "SELECT 'back: ' || count(*) || ' times, ' || -sum(amount) || ' dollars' FROM payments WHERE amount < 0"; sql -c "DROP INDEX one_invoice"
echo "== end of repair.sh"
