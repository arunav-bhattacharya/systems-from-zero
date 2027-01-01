# The small payment system of this lesson (labs/env/pay.yml), as a project of its own.  source lib.sh
dc() { docker compose -p sfz-dist01 -f ../../../labs/env/pay.yml "$@"; }
up() { dc down -v > /dev/null 2>&1; dc up -d --wait > /dev/null 2>&1; }
net() { dc exec -T net sh -c "echo $1 > /tmp/mode"; }          # good, lose-request, slow-request, lose-answer, slow-answer, two-copies
net2() { dc exec -T net2 sh -c "echo $1 > /tmp/mode"; }
sql() { dc exec -T db psql -U sfz "$@"; }
say() { echo; echo "== $*"; }
pay() { echo "\$ curl -m 2 ... pay ${2:-40} to taxi 88${1:+, key $1}"; curl -sS -m 2 -d "{${1:+\"key\":\"$1\",}\"account\":\"frank\",\"to\":\"taxi 88\",\"amount\":${2:-40}}" localhost:18080/pay 2>&1; }
empty() { sql -q -c "TRUNCATE payments RESTART IDENTITY" -c "UPDATE accounts SET balance = 200 WHERE name = 'frank'"; }   # RESTART: the numbers begin with 8001 again
table() { echo "in the table: $(sql -At -c "SELECT count(*) FROM payments") payments, balance of Frank $(sql -At -c "SELECT balance FROM accounts WHERE name = 'frank'")"; }
mark() { SINCE=$(python3 -c "import datetime as d; print(d.datetime.now(d.UTC).strftime('%Y-%m-%dT%H:%M:%S.%fZ'))"); }
slog() { dc logs --no-log-prefix --since "$SINCE" ${1:-server} 2>&1 | sed "s/^/log of the ${1:-server}: /"; }
