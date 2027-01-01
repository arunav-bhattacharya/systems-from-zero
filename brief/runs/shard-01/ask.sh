#!/usr/bin/env bash
# The ten questions of the app, in three ways.  bash ask.sh > ask.log 2>&1   (after up.sh)
cd "$(dirname "$0")"; source lib.sh; build
say "1 the ten questions, 200 times each, the middle time"; run Ask 200
say "2 server 3 waits 200 ms before each answer, on purpose"; run Ask 20 3 200; run Ask 20 10 200
say "3 a trap: the program uses the time zone of New York, and the split uses UTC. The sum of March, by date, is not the same"; ZONE=America/New_York run Ask 20 3
echo; echo "== end of ask.sh"
