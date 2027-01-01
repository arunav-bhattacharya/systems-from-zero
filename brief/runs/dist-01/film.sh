#!/usr/bin/env bash
# The other tests of the film, after each other.  bash film.sh > film.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
say "1 one request arrives two times, with no second tap: first with no key, then with a key"
mark; net two-copies; pay; table; slog; empty; mark; pay 7f3a; table; slog; net good
say "2 the second request comes while the first one is still at work (the work takes 1 s here)"
empty; mark; (curl -sS -m 4 -w ' (%{time_total} s)\n' -d '{"key":"7f3a","account":"frank","to":"taxi 88","amount":40,"work":1}' localhost:18080/pay | sed 's/^/first:  /') & sleep .3
curl -sS -m 4 -w ' (%{time_total} s)\n' -d '{"key":"7f3a","account":"frank","to":"taxi 88","amount":40}' localhost:18080/pay | sed 's/^/second: /'; wait; table; slog
say "3 the same key with another amount"
empty; mark; pay 7f3a; pay 7f3a 45; table; slog
say "4 the payment does not work: the key and the payment are in one transaction, and the database stops in the middle"
empty; mark; (curl -sS -m 3 -d '{"key":"7f3a","account":"frank","to":"taxi 88","amount":40,"work":2}' localhost:18080/pay 2>&1 | sed 's/^/first:  /') & sleep 1
dc restart -t 0 db > /dev/null 2>&1; wait; dc up -d --wait db > /dev/null 2>&1; table; pay 7f3a; table; slog
say "5 not enough money: a refusal is an answer too"
empty; mark; sql -q -c "UPDATE accounts SET balance = 10 WHERE name = 'frank'"; pay 7f3a; sql -q -c "UPDATE accounts SET balance = 200 WHERE name = 'frank'"; pay 7f3a; table; slog
say "6 the receipt of TCP: the program of the server is stopped"
empty; mark; dc pause server > /dev/null 2>&1; dc exec -T phone python receipt.py & sleep 1.2; dc --progress quiet run --no-deps --rm look; wait; table; dc unpause server > /dev/null 2>&1; sleep 1; echo "then the program goes on"; table; slog
say "7 the receipt of TCP: the program of the server dies with the bytes in the kernel"
empty; mark; dc pause server > /dev/null 2>&1; dc exec -T phone python receipt.py & sleep 1.2; dc --progress quiet run --no-deps --rm look; dc kill server > /dev/null 2>&1; wait; dc up -d --wait server > /dev/null 2>&1; sleep 1; table; slog
say "8 no program at the door: connection refused"
dc exec -T phone python -c "import socket; socket.create_connection(('server', 9999))" 2>&1 | tail -n 1
say "9 the app makes a key for the bill ride-512, and the answer gets lost. Somebody closes the app after the first try, and opens it again"
empty; mark; net lose-answer; dc exec -T phone sh -c "rm -f /tmp/ride-512.json; timeout -s KILL 2.8 python app.py ride-512 'taxi 88' 40; echo '(the app is closed)'"; dc exec -T phone cat /tmp/ride-512.json; echo; net good; dc exec -T phone python app.py ride-512 "taxi 88" 40; table; slog
echo; echo "== end of film.sh"
