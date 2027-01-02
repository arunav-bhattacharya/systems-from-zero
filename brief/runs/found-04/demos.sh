#!/bin/bash
# The demos of the film and the page of found-04. Run from the folder labs: bash ../brief/runs/found-04/demos.sh
demo() { ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l04.demo.$1Kt "-Pargs=$2" 2>/dev/null; }
echo "machine: $(uname -sm), $(nproc) processors, $(java -version 2>&1 | grep -v Picked | head -1)"
for a in "" "50000 100" "25000 100"; do echo "== TimelineCostDemo $a"; demo TimelineCostDemo "$a"; done
for a in one more small mix evening peak; do echo "== CopyQueueDemo $a"; demo CopyQueueDemo $a; done
echo "== end of demos.sh"
