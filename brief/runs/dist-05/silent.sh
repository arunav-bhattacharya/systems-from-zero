#!/usr/bin/env bash
# One message of the helper gets no answer: Redis is silent from second 18 to second 25.5.  bash silent.sh > silent.log 2>&1
cd "$(dirname "$0")"; source lib.sh; dc up -d --wait > /dev/null 2>&1
say "1 the helper asks again at second 26"
night 1; on one mark helper; on two mark helper; at 18; dc pause redis > /dev/null 2>&1; echo "02:00:18 test: Redis is stopped" > $T/test; at 25.5; dc unpause redis > /dev/null 2>&1; echo "02:00:25 test: Redis goes on" >> $T/test
at 27; echo "02:00:27 test: PTTL lock:invoices $(red PTTL lock:invoices)" >> $T/test; wait; for f in one two test; do cat $T/$f; done | sort -s -k1,1; letters
echo "== end of silent.sh"
