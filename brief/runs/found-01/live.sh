#!/bin/bash
# The day of Adam with real programs (shop/page.py, shop/pay.py): three processes on one Mac. Run: bash brief/runs/found-01/live.sh > brief/runs/found-01/live.log 2>&1
cd "$(dirname "$0")"; D=$(mktemp -d); P=
page() { python3 shop/page.py "$1" "$D" $2 & P=$!; sleep 0.7; }
stop() { kill $P; wait $P 2>/dev/null; }
pay() { python3 shop/pay.py "$D" "$@"; }
ask() { echo "page Sales today: adam $(curl -s http://127.0.0.1:8461/adam)"; }
report() { echo "report: adam $(awk '$2 == "adam" {sum += $3} END {print sum}' "$D/payments.txt")"; }
new() { rm -rf "$D"; mkdir -p "$D"; touch "$D/payments.txt"; }
echo "== 1 the day of Adam: the page program starts again while the drill comes back"
page adds; pay pay-1 adam 500; pay pay-2 adam 20; pay pay-3 rosa 20
stop; echo "(the page program is stopped for a new version)"
pay pay-4 adam -40
page adds; ask; report; echo "payment program: errors for the customer: 0"
echo "== 2 a test: somebody types 480, and the next message is lost too"
stop; sed -i '' 's/"adam": 520/"adam": 480/' "$D/sales.json"; page adds; ask
stop; pay pay-5 adam 70; page adds; ask; report; stop
echo "== 3 the repaired version: the same day, the same stop. It looks by itself each 2 seconds here (each minute in the story)"
new; export NEWS=1; page reads 2; pay pay-1 adam 500; pay pay-2 adam 20; pay pay-3 rosa 20
stop; pay pay-4 adam -40; page reads 2; ask; report
echo "== 4 the repaired version: the payment program stops between the line and the message"
pay pay-5 adam 70 stop; ask; sleep 2.3; ask; report; stop
echo "== 5 the wrong order: first the page, then the line. The payment program stops between the two"
new; unset NEWS; page adds; pay pay-1 adam 500; curl -s -d "pay-5 adam 70" http://127.0.0.1:8461/ > /dev/null; echo "payment program: stops here, before the line"; ask; report; grep -c pay-5 "$D/payments.txt"; stop
rm -rf "$D"; echo "== end of live.sh"
