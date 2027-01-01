#!/usr/bin/env bash
# The small tree of the film, with the finished code of the lab. First: cd labs && ./gradlew :internals:solutionTest --tests 'sfz.store.l04.*'     Then: bash brief/runs/store-04/tree.sh
cd "$(dirname "$0")/../../.." || exit 1
java -cp "labs/internals/build/classes/kotlin/solution:$(find ~/.gradle -name 'kotlin-stdlib-2*.jar' | grep -v sources | head -1)" brief/runs/store-04/Tree.java > brief/runs/store-04/tree.log 2>&1
