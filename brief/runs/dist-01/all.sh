#!/usr/bin/env bash
# All runs of this lesson, one after the other. About 8 minutes.
cd "$(dirname "$0")"; for s in film cancel bank repair count limit cut cases; do bash $s.sh > $s.log 2>&1; tail -n 1 $s.log; done; bash down.sh > /dev/null 2>&1
