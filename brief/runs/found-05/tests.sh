#!/bin/bash
# The lab tests of found-05, with the solution and without it. Run from the folder labs: bash ../brief/runs/found-05/tests.sh
echo "== with the solution"; ./gradlew --max-workers=1 :sim:solutionTest --tests 'sfz.found.l05.*' --rerun --console=plain 2>&1 | grep -E "PASSED|FAILED|BUILD|tests completed"
echo "== before your work"; ./gradlew --max-workers=1 :sim:test --tests 'sfz.found.l05.*' --rerun --console=plain 2>&1 | grep -E "PASSED|FAILED|BUILD|tests completed"
echo "== end of tests.sh"
