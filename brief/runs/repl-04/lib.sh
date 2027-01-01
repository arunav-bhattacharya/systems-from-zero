# The databases of this lesson: PostgreSQL 18 in Docker, on a network of their own, one processor and 700 MB for each.  source lib.sh
#   main   the main database     copy   its copy     store   the other computer: /store/log (the stored log) and /store/backup     restore   the database beside
# With CLOCK=1 the databases get the clock of the story (clock.py). `at '2026-12-14 14:31:05'` sets it.
N=sfz-repl04; IMG=postgres:18; W=${W:-$(mktemp -d)}; mkdir -p $W/clock
[ -s $W/clock/libclock.so ] || python3 clock.py $W/clock/libclock.so > /dev/null
[ -s $W/clock/offset ] || echo 0 > $W/clock/offset
CL=(-v $W/clock:/clock:ro); [ -n "$CLOCK" ] && CL+=(-e LD_PRELOAD=/clock/libclock.so)
at() { python3 -c "import sys, datetime as d, time; time.sleep(1 - time.time() % 1); print(int(d.datetime.fromisoformat(sys.argv[1] + '+00:00').timestamp()) - int(time.time()))" "$1" > $W/clock/offset.new; cat $W/clock/offset.new > $W/clock/offset; }
now() { docker exec $N-$1 date -u '+%F %T'; }
P() { c=$1; shift; docker exec -i $N-$c psql -X -U sfz "$@"; }          # the console of one database
U() { c=$1; shift; docker exec -i -u postgres $N-$c "$@"; }             # a command on one computer
say() { echo; echo "== $*"; }
ready() { for i in $(seq 600); do docker exec $N-$1 pg_isready -q -h 127.0.0.1 -U sfz && return; sleep .1; done; echo "$1 is not ready"; docker logs --tail 20 $N-$1; }
down() { for c in main copy store restore late; do docker rm -fv $N-$c; done > /dev/null 2>&1; for c in main copy store restore late; do docker volume rm $N-$c; done > /dev/null 2>&1; docker network rm $N > /dev/null 2>&1; return 0; }
net() { docker network create $N > /dev/null; docker volume create $N-store > /dev/null
  docker run -d --name $N-store --hostname store --network $N --cpus 1 "${CL[@]}" -v $N-store:/store -e PGPASSWORD=sfz --entrypoint bash $IMG -c 'mkdir -p /store/log; chown -R postgres:postgres /store; sleep infinity' > /dev/null; sleep 1; }
main() {  # more settings of PostgreSQL
  docker run -d --name $N-main --hostname main --network $N --cpus 1 -m ${MEM:-700m} --shm-size 128m "${CL[@]}" -v $N-main:/var/lib/postgresql -v $N-store:/store -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz -e PGPASSWORD=sfz $IMG \
    postgres -c shared_buffers=128MB -c max_wal_size=4GB -c wal_keep_size=1GB -c archive_mode=on -c archive_command='test ! -f /store/log/%f && cp %p /store/log/%f' -c archive_timeout=60 "$@" > /dev/null
  ready main; docker exec -u postgres $N-main bash -c 'echo "host replication all all scram-sha-256" >> "$PGDATA/pg_hba.conf"; psql -qU sfz -c "SELECT pg_reload_conf()" > /dev/null'; }
empty() {  # name: a computer with no database on it yet
  docker run -d --name $N-$1 --hostname $1 --network $N --cpus 1 -m ${MEM:-700m} --shm-size 128m "${CL[@]}" -v $N-$1:/var/lib/postgresql -v $N-store:/store -e PGPASSWORD=sfz --entrypoint bash $IMG -c \
    'mkdir -p $PGDATA; chown -R postgres:postgres /var/lib/postgresql; chmod 700 $PGDATA; while [ ! -f /go ]; do sleep .05; done; exec gosu postgres postgres -c shared_buffers=128MB -c cluster_name=$HOSTNAME' > /dev/null; sleep .5; }
go() { docker exec $N-$1 touch /go; }                                    # start PostgreSQL there
copy() { empty ${1:-copy}; U ${1:-copy} bash -c 'pg_basebackup -h main -U sfz -D $PGDATA -R -c fast'; go ${1:-copy}; ready ${1:-copy}; }
