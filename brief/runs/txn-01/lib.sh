# The database of this lesson: PostgreSQL 18 in Docker, two processors, on port 55451 of this computer.  source lib.sh
N=sfz-txn01; LABS=$(cd ../../../labs && pwd); L01=$LABS/sql/src/demo/resources/sfz/txn/l01/demo
export SFZ_FERNPAY_URL=jdbc:postgresql://localhost:55451/fernpay
db() { shift 3; docker exec -i $N "$@"; }                # the consoles of the lab call: db exec -T db <command>
P() { docker exec -i $N psql -X -U sfz -d fernpay -P pager=off "$@"; }
say() { echo; echo "== $*"; }
ready() { for i in $(seq 300); do docker exec $N pg_isready -q -h 127.0.0.1 -U sfz && return; sleep .2; done; echo "not ready"; }
down() { docker rm -fv $N > /dev/null 2>&1; docker volume rm $N > /dev/null 2>&1; return 0; }
up() { down; docker run -d --name $N --cpus 2 -m 1g --shm-size 128m -p 127.0.0.1:55451:5432 -v $N:/var/lib/postgresql -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz postgres:18 > /dev/null; ready; fill; }
fill() { docker exec -i $N psql -q -U sfz < $L01/fernpay.sql; }
demo() { (cd $LABS && ./gradlew -q :sql:demo -Pmain=sfz.txn.l01.demo.$1 -Pargs="$2"); }
