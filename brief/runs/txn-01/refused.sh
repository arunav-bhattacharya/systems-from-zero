#!/usr/bin/env bash
# How often Serializable refuses a transaction, and the call to the bank inside and after the transaction.  bash refused.sh > refused.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
for i in 1 2 3; do say "load, run $i"; demo RefusedKt ""; done
echo; echo "== end of refused.sh"
