#!/usr/bin/env bash
# Start the four servers and fill them with the same payments in three ways.
cd "$(dirname "$0")"; source lib.sh; down; net
for c in 1 2 3 4; do server $c; done
for c in 1 2 3 4; do (docker exec -i $N-$c tee /tmp/make.sql < make.sql > /dev/null; P $c -q -v ON_ERROR_STOP=1 -v me=$c -f /tmp/make.sql; P $c -q -c "VACUUM ANALYZE") & done; wait
