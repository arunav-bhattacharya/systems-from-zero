#!/bin/bash
# lab.sh: the Kotlin programs of the lesson "Two-phase commit". It needs Docker, JDK 25 and the image postgres:18.
#   demo-plain.log  PlainPayment: two plain commits, the second connection breaks. payments.log is the log of the service in the film
#   demo-xa.log     XaDemo: the same with XA, and the recovery
#   tests.log       the reference solution of the lab against its 10 tests (Testcontainers starts its own server)
set -u; cd "$(dirname "$0")/../../.."; O=$PWD/brief/runs/txn-07; N=sfz-txn-07-lab; P=31020
trap 'docker rm -f -v $N >/dev/null 2>&1' EXIT
docker rm -f -v $N >/dev/null 2>&1
docker run -d --name $N -p $P:5432 -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz postgres:18 -c max_prepared_transactions=10 >/dev/null || exit 1
for i in $(seq 60); do docker exec $N pg_isready -h 127.0.0.1 -U sfz >/dev/null 2>&1 && break; sleep 0.5; done
docker exec -i $N psql -q -U sfz <<'S'
CREATE DATABASE wallets;
CREATE DATABASE payouts;
\c wallets
CREATE TABLE wallets (id text PRIMARY KEY, balance_minor bigint NOT NULL CHECK (balance_minor >= 0));
INSERT INTO wallets VALUES ('w-17', 10000), ('w-18', 5000);
\c payouts
CREATE TABLE merchant_balances (id text PRIMARY KEY, balance_minor bigint NOT NULL);
CREATE TABLE payout_entries (transfer_id text PRIMARY KEY, merchant_id text NOT NULL, amount_minor bigint NOT NULL);
INSERT INTO merchant_balances VALUES ('m-cafe', 0);
S
export SFZ_PG_URL=jdbc:postgresql://localhost:$P/ JAVA_HOME=${JAVA_HOME:-$(/usr/libexec/java_home -v 25)}; cd labs
run() { ./gradlew -q --console=plain :sql:demo -Pmain="$1" 2>&1 | grep -v SLF4J; }
{ java -version 2>&1 | head -1 || true; } > "$O/demo-plain.log"
run sfz.txn.l07.demo.PlainPaymentKt > "$O/payments.log"; { echo '$ cat payments.log'; cat "$O/payments.log"; } >> "$O/demo-plain.log"
docker exec $N psql -q -U sfz -d wallets -c "UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17'"
{ echo '$ ./gradlew :sql:demo -Pmain=sfz.txn.l07.demo.XaDemoKt'; run sfz.txn.l07.demo.XaDemoKt; } > "$O/demo-xa.log"
{ echo "\$ ./gradlew :sql:solutionTest --tests 'sfz.txn.l07.*'"; ./gradlew --console=plain :sql:solutionTest --tests 'sfz.txn.l07.*' --rerun 2>&1 | grep -E 'PASSED|FAILED|BUILD|tests completed'; } > "$O/tests.log"
tail -3 "$O"/{demo-plain,demo-xa,tests}.log
