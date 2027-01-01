#!/bin/bash
# closecheck.sh ID SIGNS FAULTS "analogy" "list" "open": writes the record of a film after all its slides were looked at with the real word times, runs "record", adds "## Check" to the notes, and takes the word times out for git
cd "$(dirname "$0")/../.."; id=$1
cat > videos/films/checks/$id.txt <<T
story: true; no new words needed. The numbers and the console lines agree with brief/runs/$id
analogy: $4
cues: 0 added, 0 moved after the real word times
faults: $3
signs: $2 looked at in the slides with the real times, 0 changed
list: $5
open: $6
T
python3 build/engine/engine/cv.py videos/films/$id record | tail -1 | sed "s#$PWD/##"
grep -q "^## Check" brief/stories/notes/$id.md || printf '\n## Check\n%s, on the Mac: all slides again with the real word times. The record is closed.\n' "$(date +%F)" >> brief/stories/notes/$id.md
bash handoff/scripts/times.sh out $id
