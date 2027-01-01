#!/usr/bin/env bash
# All runs of this lesson, one after the other, with new containers. About 25 minutes.
cd "$(dirname "$0")"; bash down.sh > /dev/null 2>&1; for s in ${*:-lock redis rule repair night repairs order silent database}; do bash $s.sh > $s.log 2>&1; tail -n 1 $s.log; done; bash down.sh > /dev/null 2>&1
