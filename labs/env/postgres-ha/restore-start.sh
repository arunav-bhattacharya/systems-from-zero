#!/bin/bash
# Point-in-time recovery (env/postgres-ha.yml, --profile pitr). Runs as root.
# Needs a base backup in /archive/base (lesson repl-04 takes one with pg_basebackup on the primary)
# and the WAL segments the primary archived next to it in /archive. On the first start it:
#   1. copies the base backup into an empty data directory,
#   2. tells PostgreSQL where the archived WAL is (restore_command) and where to stop (recovery_target_time),
#   3. creates recovery.signal, so the server starts in targeted recovery instead of as a primary.
# PostgreSQL then replays the archived WAL up to TARGET_TIME and pauses there: you can read, and nothing changes.
# SELECT pg_wal_replay_resume() ends the pause and makes it a database of its own.
# With another TARGET_TIME, the script deletes the files of the restored database and begins again with the backup.
set -e
if [ -z "$TARGET_TIME" ]; then
    echo "restore: set TARGET_TIME, for example TARGET_TIME='2026-11-08 02:30:00+00'" >&2
    exit 1
fi
DONE=/var/lib/postgresql/target_time
if [ "$(cat $DONE 2>/dev/null)" != "$TARGET_TIME" ]; then
    rm -rf "${PGDATA:?}"
    if [ ! -s /archive/base/PG_VERSION ]; then
        echo "restore: no base backup in /archive/base; take one on the primary first" >&2
        exit 1
    fi
    echo "restore: copying the base backup, recovering to $TARGET_TIME"
    mkdir -p "$PGDATA"
    cp -a /archive/base/. "$PGDATA"/
    chown -R postgres:postgres "$PGDATA"
    chmod 700 "$PGDATA"
    cat >> "$PGDATA/postgresql.auto.conf" <<CONF
restore_command = 'cp /archive/%f %p'
recovery_target_time = '$TARGET_TIME'
recovery_target_action = 'pause'
CONF
    gosu postgres touch "$PGDATA/recovery.signal"
    echo "$TARGET_TIME" > $DONE
fi

exec gosu postgres postgres -c shared_buffers=64MB
