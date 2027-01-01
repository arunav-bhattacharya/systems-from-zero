#!/usr/bin/env bash
# The next holder: read how far the job is, and then write the number? Or the other way round?  bash order.sh > order.log 2>&1
# Server one stops at second 22 and goes on at second 51. Server two gets the lock at second 50, and waits three seconds after it read the row.
cd "$(dirname "$0")"; source lib.sh; dc up -d --wait > /dev/null 2>&1
try() { night 1; red SET number:invoices 32 > /dev/null; on one mark helper number; on two mark helper number wait $1; at 22.5; sig one STOP; at 51.5; sig one CONT; show; sql -c "SELECT * FROM jobs"; }
say "1 the wrong order: read, and write the number only with the first hundred"; try readfirst
echo "customers with two letters: $(sql -d print -c "SELECT min(customer) || ' to ' || max(customer) FROM (SELECT customer FROM letters GROUP BY customer HAVING count(*) > 1) a")"
say "2 the right order: the number into the row, and the answer says how far the job is"; try
echo "== end of order.sh"
