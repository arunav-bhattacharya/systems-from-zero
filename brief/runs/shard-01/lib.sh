# The servers of this lesson: PostgreSQL 18 in Docker, 0.7 of one processor for each.  source lib.sh
#   server 1 to 4   the four servers of the story, on the ports 55441 to 55444 of this computer (for Load.java and Ask.java)     server 5   only for step 22
N=sfz-shard01; IMG=postgres:18; W=${W:-$(mktemp -d)}; CPU=${CPU:-0.7}
JAR=$(find ~/.m2 ~/.gradle -name "postgresql-42*.jar" 2>/dev/null | head -n 1)
say() { echo; echo "== $*"; }
P() { c=$1; shift; docker exec -i -e PGOPTIONS="-c client_min_messages=warning" $N-$c psql -X -U sfz "$@"; }          # the console of one server
ready() { for i in $(seq 600); do docker exec $N-$1 pg_isready -q -h 127.0.0.1 -U sfz && return; sleep .1; done; echo "server $1 is not ready"; docker logs --tail 20 $N-$1; }
down() { for c in 1 2 3 4 5 copy big; do docker rm -fv $N-$c; docker volume rm $N-$c; done > /dev/null 2>&1; docker network rm $N > /dev/null 2>&1; return 0; }
server() {  # number, more settings of PostgreSQL
  c=$1; shift; docker run -d --name $N-$c --hostname server-$c --network $N --cpus ${CPU} -m ${MEM:-700m} --shm-size 128m -p 127.0.0.1:5544$([ $c = big ] && echo 9 || echo $c):5432 -v $N-$c:/var/lib/postgresql -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz -e PGPASSWORD=sfz $IMG \
    postgres -c shared_buffers=256MB -c max_wal_size=1GB -c wal_level=replica -c max_connections=150 "$@" > /dev/null; ready $c; }
net() { docker network create $N > /dev/null; }
build() { mkdir -p $W/c; javac -cp $JAR -d $W/c Load.java Ask.java; }
run() { java -Duser.timezone=${ZONE:-UTC} -cp $JAR:$W/c "$@"; }
