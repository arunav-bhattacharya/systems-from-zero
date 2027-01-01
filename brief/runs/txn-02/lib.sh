# The databases of this lesson: PostgreSQL 18 (two processors, port 55461) and MySQL 8.4 (one processor, no port) in Docker.  source lib.sh
N=sfz-txn02; M=sfz-txn02-mysql; LABS=$(cd ../../../labs && pwd); L02=$LABS/sql/src/demo/resources/sfz/txn/l02/demo
export SFZ_GREENLEAF_URL=jdbc:postgresql://localhost:55461/greenleaf
db() { shift 3; docker exec -i $N "$@"; }                # the consoles of the lab call: db exec -T db <command>
my() { shift 3; docker exec -i $M "$@"; }
P() { docker exec -i $N psql -X -U sfz -d greenleaf -P pager=off "$@"; }
say() { echo; echo "== $*"; }
ready() { for i in $(seq 300); do docker exec $N pg_isready -q -h 127.0.0.1 -U sfz && return; sleep .2; done; echo "not ready"; }
down() { docker rm -fv $N $M > /dev/null 2>&1; docker volume rm $N > /dev/null 2>&1; return 0; }
up() { down; docker run -d --name $N --cpus 2 -m 1g --shm-size 128m -p 127.0.0.1:55461:5432 -v $N:/var/lib/postgresql -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz postgres:18 > /dev/null; ready; fill; }
fill() { docker exec -i $N psql -q -U sfz < $L02/greenleaf.sql; }
olddays() { docker exec -i $N psql -q -U sfz -d greenleaf < $L02/olddays.sql; }
mysql_up() { docker rm -fv $M > /dev/null 2>&1; docker run -d --name $M --cpus 1 -m 768m -e MYSQL_ROOT_PASSWORD=sfz -e MYSQL_DATABASE=course -e MYSQL_USER=sfz -e MYSQL_PASSWORD=sfz -v $LABS/env/mysql/initdb:/docker-entrypoint-initdb.d:ro -v $LABS/env/mysql/client.cnf:/root/.my.cnf:ro mysql:8.4 --innodb-buffer-pool-size=64M --skip-name-resolve > /dev/null
  for i in $(seq 600); do docker exec $M mysqladmin ping -h 127.0.0.1 --silent > /dev/null 2>&1 && return; sleep .2; done; echo "mysql not ready"; }
demo() { (cd $LABS && ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.$1 -Pargs="$2"); }
