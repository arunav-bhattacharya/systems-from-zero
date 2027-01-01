#!/usr/bin/env bash
# Start the databases of this lesson: PostgreSQL 18, all on one Docker network, main and copy_a also on the ports 55431 and 55432 of this computer (for Page.java).
#   main + copy_a + copy_b    the payments of Cityline: one main database, two copies (streaming replication, asynchronous)
#   help + help_copy          the refunds of the help desk: a second main database with a copy of its own
# bash brief/runs/repl-03/up.sh        Stop: bash brief/runs/repl-03/down.sh
set -e
N=sfz-repl03; IMG=postgres:18
docker network create $N > /dev/null
main() {  # name, port
  docker run -d ${2:+-p 127.0.0.1:$2:5432} --name $N-$1 --hostname $1 --network $N --cpus 1 -m 700m --shm-size 128m -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz $IMG \
    postgres -c shared_buffers=128MB -c max_wal_size=4GB -c wal_keep_size=2GB > /dev/null
  for i in $(seq 80); do docker exec $N-$1 pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .5; done
  docker exec -u postgres $N-$1 bash -c 'echo "host replication all all scram-sha-256" >> "$PGDATA/pg_hba.conf"; psql -qU sfz -c "SELECT pg_reload_conf()" > /dev/null'
}
copy() {  # name, its main database, port
  docker run -d ${3:+-p 127.0.0.1:$3:5432} --name $N-$1 --hostname $1 --network $N --cpus 1 -m 700m --shm-size 128m -e PGPASSWORD=sfz --entrypoint bash $IMG -c "
    if [ ! -s \$PGDATA/PG_VERSION ]; then
      mkdir -p \$PGDATA; chown postgres:postgres \$PGDATA; chmod 700 \$PGDATA
      gosu postgres pg_basebackup -h $2 -U sfz -D \$PGDATA -X stream -R -c fast || exit 1
    fi
    exec gosu postgres postgres -c shared_buffers=128MB -c cluster_name=$1" > /dev/null
  for i in $(seq 80); do docker exec $N-$1 pg_isready -q -U sfz && break; sleep .5; done
}
main main 55431; copy copy_a main 55432; copy copy_b main
main help; copy help_copy help
