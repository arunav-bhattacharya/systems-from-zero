#!/bin/bash
# times.sh out ID: on the Mac, after "cv.py DIR voice time": puts the two small files with the time of each word into handoff/times/ID, for git.
# times.sh in ID:  on another computer: puts them into build/films/ID, so that the film engine draws and checks with the real times, with no sound.
set -e; cd "$(git rev-parse --show-toplevel)"; id=$2; W=build/films/$id; T=handoff/times/$id; [ -d "videos/films/$id" ] || { echo "no film $id"; exit 1; }
case $1 in
  out) mkdir -p "$T"; cp "$W/clip/timeline.json" "$W/words.json" "$T/"; grep -lE '/Users/' "$T"/* && { echo "a private path"; exit 1; }; echo "$T is ready for a commit" ;;
  in) mkdir -p "$W/clip"; cp "$T/timeline.json" "$W/clip/"; cp "$T/words.json" "$W/"; echo "$W has the real times" ;;
  *) sed -n 2,3p "$0"; exit 1 ;;
esac
