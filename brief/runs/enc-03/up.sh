#!/usr/bin/env bash
# Start the database of this lesson: PostgreSQL 18 with the settings of labs/env/postgres.yml (1 GB of memory), in a container of its own.
# bash brief/runs/enc-03/up.sh [name] [port]     Stop it: docker rm -fv sfz-enc03
cd "$(dirname "$0")/../../../labs/env/postgres" || exit 1
docker run -d --name "${1:-sfz-enc03}" --cpus 4 -m 1g --shm-size 256m ${2:+-p 127.0.0.1:$2:5432} -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz \
  -v "$PWD/initdb:/docker-entrypoint-initdb.d:ro" -v "$PWD:/seed:ro" \
  postgres:18 postgres -c shared_preload_libraries=pg_stat_statements -c track_io_timing=on > /dev/null || exit 1
for n in $(seq 60); do docker exec "${1:-sfz-enc03}" pg_isready -q -h 127.0.0.1 -U sfz && exit 0; sleep .5; done; exit 1
