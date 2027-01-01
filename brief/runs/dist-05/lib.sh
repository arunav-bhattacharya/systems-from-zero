# The night of this lesson (labs/env/night.yml), as a project of its own.  source lib.sh
dc() { docker compose -p sfz-dist05 -f ../../../labs/env/night.yml --profile copy "$@" < /dev/null; }
sql() { dc exec -T db psql -U sfz -q -At "$@"; }
red() { dc exec -T redis redis-cli "$@"; }
say() { echo; echo "== $*"; }
set -o pipefail
night() {     # night SPEED: a new night. It deletes all invoices, letters and entries of this test, and two o'clock is in 3 seconds
  T=$(mktemp -d); SPEED=${1:-1}
  sql -c "TRUNCATE invoices, payments, jobs RESTART IDENTITY"; sql -d print -c "TRUNCATE letters RESTART IDENTITY"; red FLUSHALL > /dev/null
  T0=$(sql -c "UPDATE night SET start = clock_timestamp() + interval '3 s', speed = $SPEED RETURNING extract(epoch FROM start)")
}
on() { local n=$1; shift; dc exec -T $n python job.py $n "$@" > $T/$n 2>&1 & }          # on one mark helper: the job on server one
watch() { dc exec -T three python watch.py $1 > $T/watch 2>&1 & }
at() { python3 -c "import time; time.sleep(max(0, $T0 + $1/$SPEED - time.time()))"; }       # wait until this second of the night
sig() { dc exec -T $1 sh -c "kill -$2 \$(cat /tmp/pid)"; echo "$(python3 -c "import time; s=(time.time()-$T0)*$SPEED; print(f'02:{int(s//60):02}:{int(s%60):02}')") test: kill -$2 on server $1" >> $T/test; }
show() { wait; for f in one two three test; do [ -f $T/$f ] && cat $T/$f; done | sort -s -k1,1; echo "-- the lock"; cat $T/watch 2>/dev/null; letters; }
letters() {
  echo "-- letters: $(sql -d print -c "SELECT count(*) FROM letters"), customers with a letter: $(sql -d print -c "SELECT count(DISTINCT customer) FROM letters")"
  sql -d print -F ' with letters: ' -c "SELECT n || ' customers', k FROM (SELECT k, count(*) n FROM (SELECT count(*) k FROM letters GROUP BY customer) a GROUP BY k) b ORDER BY k"
}
