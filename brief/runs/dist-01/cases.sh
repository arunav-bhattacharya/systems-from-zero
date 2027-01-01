#!/usr/bin/env bash
# The six cases: where the request is, and lost or only slow. First one request with no key, then a second try with no key, then with a key.  bash cases.sh > cases.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
NAMES=("1 on the way there, lost" "2 on the way there, slow" "3 in the server, the computer goes off" "4 in the server, it stops and goes on later" "5 on the way back, lost" "6 on the way back, slow")
MODES=(lose-request slow-request stop stop lose-answer slow-answer)
begin() { empty; net good; mark; case ${MODES[$1]} in stop) dc pause server > /dev/null 2>&1;; *) net ${MODES[$1]};; esac; }
after() { case $1 in 2) dc kill server > /dev/null 2>&1;; 3) dc unpause server > /dev/null 2>&1;; esac; }
back() { net good; [ $1 = 2 ] && dc up -d --wait server > /dev/null 2>&1; return 0; }
for i in 0 1 2 3 4 5; do
  say "case ${NAMES[$i]}"
  begin $i; pay; echo "when the phone gives up, $(table)"; after $i; sleep 6; echo "six seconds later, $(table)"; slog; back $i
done
for key in "" 7f3a; do
  say "the second try, $([ -n "$key" ] && echo "with the same key, $key" || echo "with no key")"
  for i in 0 1 2 3 4 5; do
    echo "-- case ${NAMES[$i]}"; begin $i; pay $key; after $i; back $i; pay $key; sleep 6; table; slog
  done
done
empty; echo; echo "== end of cases.sh"
