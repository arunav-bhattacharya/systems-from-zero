#!/bin/bash
# two-consoles.sh: what another console sees while a transaction is open (film repl-04, step 23). Writes two-consoles.log.
set -e; cd "$(dirname "$0")"; C=sfz-repl04-two; docker rm -f $C >/dev/null 2>&1 || true
docker run -d --rm --name $C --cpus 2 -e POSTGRES_HOST_AUTH_METHOD=trust postgres:18 >/dev/null
trap 'docker rm -f $C >/dev/null 2>&1' EXIT
until docker exec $C psql -U postgres -h 127.0.0.1 -qAtc 'select 1' >/dev/null 2>&1; do sleep .3; done
Q="docker exec -i $C psql -U postgres -h 127.0.0.1"
$Q -q -c "CREATE TABLE bank_accounts (shop_id int PRIMARY KEY, account text); INSERT INTO bank_accounts SELECT g, 'DE' || g FROM generate_series(1, 40000) g"
{ echo "== $($Q -Atc 'select version()' | cut -d' ' -f1,2)"
  mkfifo /tmp/$C.$$; $Q -a < /tmp/$C.$$ > /tmp/$C.$$.out 2>&1 & exec 3> /tmp/$C.$$
  echo "BEGIN;" >&3; echo "DELETE FROM bank_accounts;" >&3; sleep 1.5
  echo "== the first console, before COMMIT"; cat /tmp/$C.$$.out
  echo "== another console at this moment"; $Q -a -c "SELECT count(*) FROM bank_accounts;"
  echo "ROLLBACK;" >&3; echo "BEGIN;" >&3; echo "DELETE FROM bank_accounts WHERE shop_id = 7;" >&3; echo "COMMIT;" >&3; exec 3>&-; wait %1 || true
  echo "== the first console, to its end"; cat /tmp/$C.$$.out
  echo "== another console after COMMIT"; $Q -a -c "SELECT count(*) FROM bank_accounts;"
  rm -f /tmp/$C.$$ /tmp/$C.$$.out; echo "== end of two-consoles.sh"; } > two-consoles.log
