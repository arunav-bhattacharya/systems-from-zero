#!/usr/bin/env bash
# 1,000 payments, and 10 of 100 messages get lost, in each direction.  bash count.sh > count.log 2>&1
cd "$(dirname "$0")"; source lib.sh
for l in 10 20; do for k in nokey key; do for t in 2 5; do
  [ $l = 20 ] && [ $t = 5 ] && continue
  up; net $l; say "$l of 100 messages lost, $t tries, $k"; dc exec -T phone python count.py $t $k
done; done; done
echo; echo "== end of count.sh"
