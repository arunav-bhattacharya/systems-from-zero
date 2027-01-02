#!/bin/bash
# The lab tests of found-04, with the solution and without it. Run from the folder labs: bash ../brief/runs/found-04/tests.sh
echo "== with the solution"; ./gradlew --max-workers=1 :sim:solutionTest --tests 'sfz.found.l04.*' --rerun --console=plain 2>&1 | grep -E "PASSED|FAILED|BUILD|tests completed"
echo "== before your work"; ./gradlew --max-workers=1 :sim:test --tests 'sfz.found.l04.*' --rerun --console=plain 2>&1 | grep -E "PASSED|FAILED|BUILD|tests completed"
echo "== end of tests.sh"
