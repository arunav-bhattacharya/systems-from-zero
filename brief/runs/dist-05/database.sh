#!/usr/bin/env bash
# A lock in PostgreSQL: it ends with the connection.  bash database.sh > database.log 2>&1
cd "$(dirname "$0")"; source lib.sh; dc up -d --wait > /dev/null 2>&1
who() { sql -c "SELECT 'server ' || a.client_addr || ', state ' || a.state FROM pg_locks l JOIN pg_stat_activity a USING (pid) WHERE l.locktype = 'advisory' AND l.granted" | sed "s/$(dc exec -T one hostname -i | tr -d '\r')\/32/one/; s/$(dc exec -T two hostname -i | tr -d '\r')\/32/two/"; }
say "1 no limit is needed: a job of 40 seconds"; night 10; for s in one two three; do on $s dblock; done; show
say "2 server one dies after 22 seconds"; night 1; for s in one two; do on $s dblock; done; at 22.5; sig one KILL; show
say "3 server one stops after 22 seconds: who has the lock 60 seconds later?"; night 1; for s in one two; do on $s dblock; done; at 22.5; sig one STOP; at 82.5; echo "lock: $(who)"; sig one CONT; show
say "4 it stops, and the database ends its connection"; night 1; for s in one two; do on $s dblock; done; at 22.5; sig one STOP; at 40
sql -c "SELECT 'ended: ' || pg_terminate_backend(a.pid) FROM pg_locks l JOIN pg_stat_activity a USING (pid) WHERE l.locktype = 'advisory' AND l.granted"; at 62.5; echo "lock: $(who)"; sig one CONT; show
say "5 how long does PostgreSQL wait for a computer that is gone?"; dc exec -T db sh -c 'for f in time intvl probes; do echo "tcp_keepalive_$f: $(cat /proc/sys/net/ipv4/tcp_keepalive_$f)"; done'; sql -c "SELECT name, setting FROM pg_settings WHERE name IN ('tcp_keepalives_idle','idle_session_timeout')"
echo "== end of database.sh"
