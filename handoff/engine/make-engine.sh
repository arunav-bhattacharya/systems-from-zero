#!/bin/bash
# handoff/engine/make-engine.sh: makes build/engine, the fixed film engine of this course, from handoff/skills/concept-video (3.9.0) and course.patch.
# The patch has the repairs of DevOps from zero (engine-words.py, engine-signs.py). It refuses to write over an engine that is there.
set -e; cd "$(dirname "$0")/../.."; [ -e build/engine ] && { echo "build/engine is there already"; exit 1; }
mkdir -p build; cp -R handoff/skills/concept-video build/engine; patch -s -p1 -d build/engine < handoff/engine/course.patch
echo "concept-video 3.9.0 + engine-words + engine-signs (made from handoff/)" > build/engine/COMMIT; echo "build/engine is ready"
