#!/usr/bin/env bash
# 100 nights with planned transfers, ten mornings with none, and the repair of the old reports.  bash nights.sh > nights.log 2>&1
cd "$(dirname "$0")"; source lib.sh; [ -n "$KEEP" ] || up
say "1 ten mornings, no transfers"; demo ReportKt "10 quiet"
say "2 one hundred nights, one transfer each 2 seconds in the middle"; demo ReportKt "100"
say "3 is money lost? Each transfer has two bookings, and their sum must be 0"
P -c "SELECT count(*) AS transfers, count(*) FILTER (WHERE total <> 0) AS not_zero, count(*) FILTER (WHERE lines <> 2) AS not_two_lines FROM (SELECT sum(amount) AS total, count(*) AS lines FROM bookings WHERE transfer > 0 GROUP BY transfer) t"
P -c "SELECT count(*) AS accounts, count(*) FILTER (WHERE a.balance <> b.total) AS not_equal FROM accounts a JOIN (SELECT customer, name, sum(amount) AS total FROM bookings GROUP BY customer, name) b USING (customer, name)"
say "4 the right total of each old night: all bookings before the report began"
P -c "SELECT count(*) AS old_reports, count(*) FILTER (WHERE total <> 100000) AS wrong_before, count(*) FILTER (WHERE again <> 100000) AS wrong_after FROM (SELECT total, (SELECT sum(amount) FROM bookings WHERE at < r.began) AS again FROM reports r WHERE level = 'Read Committed') x"
say "5 the first nights with a gap of 20 dollars, and the customers behind it"
P -c "WITH r AS (SELECT * FROM reports WHERE level = 'Read Committed' AND total = 99980 ORDER BY report LIMIT 3),
 b AS (SELECT r.report, r.total, l.customer, l.name, l.balance AS in_report, (SELECT sum(amount) FROM bookings k WHERE k.customer = l.customer AND k.name = l.name AND k.at < r.began) AS at_the_start FROM r JOIN report_lines l USING (report))
 SELECT report, total, customer, name, in_report, at_the_start, in_report - at_the_start AS gap FROM b WHERE in_report <> at_the_start ORDER BY report, customer, name"
echo; echo "== end of nights.sh"
