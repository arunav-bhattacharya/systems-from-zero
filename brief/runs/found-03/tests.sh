#!/bin/bash
# The tests of the lab, with the solution and without it. Run: bash brief/runs/found-03/tests.sh > brief/runs/found-03/tests.log 2>&1
# The tests can change labs/sim/.jqwik-database: this script puts the old file back.
cd "$(dirname "$0")/../../../labs" || exit 1
keep=$(mktemp); cp sim/.jqwik-database "$keep"
echo "Lab tests of found-03, $(java -version 2>&1 | head -1)"
for t in solutionTest test; do
  echo "## ./gradlew :sim:$t --tests 'sfz.found.l03.*'"
  out=$(./gradlew :sim:$t --tests 'sfz.found.l03.*' --console=plain 2>&1)
  echo "$out" | grep -E "(PASSED|FAILED)$|tests completed|^BUILD"
  echo "passed: $(echo "$out" | grep -c 'PASSED$'), failed: $(echo "$out" | grep -c '() FAILED$')"
done
cp "$keep" sim/.jqwik-database
echo "== end"
