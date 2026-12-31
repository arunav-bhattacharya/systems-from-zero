#!/bin/bash
# m2.sh LESSON COMMAND: runs a check of one lesson on the second Mac ("ssh mac2", 18 cores), so this one stays free for Docker and the helpers.
#   m2.sh sql-03 ready scenes        the gate (tools/ready.py)
#   m2.sh sql-03 cv slides 1,13      each command of the film engine that makes pictures (look, slides, check, empty, scan, signs, motion, panel, read, people, text)
#   m2.sh sql-03 text                the same as: cv text
#   m2.sh sql-03 page                the full page, wide and phone. Also: figures, stage (the lesson diagram)
#   m2.sh sql-03 lab brief/runs/sql-03/run.sh      a script with Docker (Colima there: 10 processors, 20 GB memory). There is no Java on that Mac, so a script with gradlew runs here
#   m2.sh sql-03 run python3 tools/runbox.py sql-03 labs/env --page --names ...      each other command, from the project folder. After lab and run, the new files of brief/runs/<lesson> come back
# It copies the lesson and the shared files there, runs the command, and brings back only what this run made: the pictures of build/films/<lesson>, the pictures of a page (their folder is printed),
# parts-cues.js and STORYBOARD.md. It never brings back a script or a scene, so your work here is safe. If the second Mac does not answer, the command runs here.
# A page there has no film player with chapters, because the film itself is not copied (look at such a page here with tools/onepage.cjs). An image that you build stays in the Docker of that Mac: name and remove it as here.
# It writes there only in ~/sfz-mirror (and the shared locks of the film engine in ~/.cache/afz-redo). The programs in ~/dfz-mirror/bin are only read. The address of that Mac stands only in ~/.ssh/config.
cd "$(dirname "$0")/.." || exit 2; L=$PWD; id=${1:-}; what=${2:-}; shift 2 2>/dev/null || { sed -n '2,12p' "$0"; exit 2; }
python3 tools/lessons.py check "$id" || exit 2; key=${id//-/}
[ "$what" = text ] && { what=cv; set -- text "$@"; }
# both Macs share the checks: four at a time there (other courses also use that Mac), two here. Labs run there, five at a time; a lab with no cluster can also get a place here. The places are the ones of all courses (tools/turn.py)
# If the second Mac does not answer, all runs here in a smaller number, and after ten minutes somebody looks if it is back
OFF=/tmp/sfz-m2-off; away() { [ -f $OFF ] && [ $(( $(date +%s) - $(stat -f %m $OFF) )) -lt 600 ]; }
if [ -z "${SFZ_PLACE:-}" ] && ! away; then
  for n in 1 2 3; do ssh -o BatchMode=yes -o ConnectTimeout=6 -o ControlMaster=auto -o "ControlPath=/tmp/sfz-m2-look-%C" -o ControlPersist=120 mac2 true 2>/dev/null && { rm -f $OFF; n=ok; break; }; sleep 2; done; [ $n = ok ] || touch $OFF
fi
lab=; [[ $what = lab || $what = run ]] && lab=1
if [ -z "${SFZ_PLACE:-}" ]; then
  if [ -n "$lab" ] && { [[ "$*" = *gradlew* ]] || grep -qs gradlew "${1:-/dev/null}"; }; then P=labhere:2; echo "[Gradle needs Java, so this runs here]" >&2
  elif away; then P=here:4; [ -n "$lab" ] && P=labhere:3; echo "[the second Mac is away, so this runs here ($P)]" >&2
  elif [ -n "$lab" ]; then P=lab:5; grep -qsE "\bkind (create|load|delete|get|export|build)\b|kubectl" "${1:-/dev/null}" brief/runs/$id/*.{sh,py,cmds} || [[ "$*" = *kind* ]] || P=lab:5,labhere:2
  else P=m2:${M2_PLACES:-4},here:2; fi
  exec python3 tools/turn.py $P 0 -- "$L/tools/m2.sh" "$id" "$what" "$@"
fi
back_runs=$lab; ARGS=("$@")
# the diagram: many lines say that a word on an object is small on a phone, and they hide the real faults
tidy() { if [ "$what" = stage ]; then awk '/SMALL/ {n++; next} {print} END {if (n) print n " small words on objects (normal)"}'; else cat; fi; }
case $what in
  lab) C=(perl -e "alarm 2700; exec @ARGV" bash "$@");;      # 45 minutes at most: a script that hangs gives its place back
  run) C=("$@");;
  ready) C=(python3 tools/ready.py "$id" "$@");;
  cv) C=(python3 build/engine/engine/cv.py "videos/films/$id" "$@");;
  page) C=(node tools/onepage.cjs "$id" @T/page);;
  figures) C=(node site/figshot.cjs "$id" @T/figures);;
  stage) C=(node site/stageshot.cjs "$id" @T/stage);;
  *) echo "not known: $what"; exit 2;;
esac
# the pictures of a check stay for three hours, then the next check removes them
G=$(getconf DARWIN_USER_TEMP_DIR 2>/dev/null); [ -d "$G" ] && find "$G" -maxdepth 1 -name 'sfz-*' -user "$(id -un)" -mmin +180 -exec rm -r {} + 2>/dev/null
T=$(mktemp -d "${TMPDIR:-/tmp}/sfz-m2-$id-XXXX"); N=$(basename "$T"); [ -d "$T" ] && [ -n "$N" ] || exit 2; H=mac2; M=sfz-mirror; D=$M/systems-from-zero
SSH=(ssh -o BatchMode=yes -o ConnectTimeout=8 -o ControlMaster=auto -o "ControlPath=/tmp/sfz-m2-$id-%C" -o ControlPersist=300)
here() { [ -n "$lab" ] && { echo "[$1: the lab did not end, and it does not start on this Mac. Look at the second Mac for a rest of it (docker ps, names with sfz-), then start it again]" >&2; exit 3; }; echo "[$1, so this runs here]" >&2; export NODE_PATH=~/.cache/explainer-video/node_modules; "${C[@]//@T/$T}" 2>&1 | tidy; exit "${PIPESTATUS[0]}"; }
[[ $SFZ_PLACE = here || $SFZ_PLACE = labhere ]] && { export TMPDIR="$T" DOCKER_CONFIG="${DOCKER_CONFIG:-$HOME/.docker}" DOCKER_HOST="${DOCKER_HOST:-$(docker context inspect --format "{{.Endpoints.docker.Host}}" 2>/dev/null)}"; export NODE_PATH=~/.cache/explainer-video/node_modules; "${C[@]//@T/$T}" 2>&1 | tidy; c=${PIPESTATUS[0]}; [ -d "$T/$what" ] && echo "pictures: $T/$what"; exit $c; }
# many helpers at one moment: ssh refuses some of them, so try again
for n in 1 2 3 4 5 no; do [ $n = no ] && { touch $OFF; SFZ_PLACE= exec "$L/tools/m2.sh" "$id" "$what" "${ARGS[@]}"; }; "${SSH[@]}" $H "mkdir -p $D/build/engine $D/build/films/$id $D/site $D/tools $D/content/{lessons,stage,tracks,short-heads} $D/brief/{gen,runs} $D/brief/stories/notes $D/videos/films/$id $D/labs $M/tmp/$N $M/docker && ln -sfn \$HOME/dfz-mirror/docker/cli-plugins $M/docker/cli-plugins" 2>/dev/null && break; sleep $((RANDOM % 3 + 1)); done
up() { rsync -az --exclude __pycache__ --exclude .DS_Store --exclude node_modules --exclude /build --exclude '/*/build' --exclude .gradle --exclude .kotlin --exclude .jqwik-database -e "${SSH[*]}" "$@"; local c=$?; [ $c = 24 ] && return 0; return $c; }      # 24: a file went away while it was copied, because a helper works there
one() { if [ -d "$1" ]; then up --delete "$1/" "$H:$D/$1/"; elif [ -e "$1" ]; then up "$1" "$H:$D/$1"; fi; }
# videos/films without the films themselves: cv.json, the shared drawings and their folders
kin() { for p in videos/films/*; do b=${p##*/}; [[ $b = checks || $b =~ ^[a-z]+-[0-9][0-9]$ ]] || echo "$p"; done; }
shared() { rsync -az --delete --exclude __pycache__ -e "${SSH[*]}" build/engine/ "$H:$D/build/engine/" || return 1; for p in site tools labs content/tracks content/short-heads; do one $p || return 1; done; up $(kin) "$H:$D/videos/films/" && up content/*.json "$H:$D/content/" && up brief/gen/*.py "$H:$D/brief/gen/"; }
own() { if [ -d "brief/runs/$id" ]; then up -u "brief/runs/$id/" "$H:$D/brief/runs/$id/" || return 1; fi      # no --delete, and -u: a lab can write its log there right now
  for p in "videos/films/$id" "content/lessons/$id.json" "content/stage/$id" "brief/stories/notes/$id.md"; do one "$p" || return 1; done
  ( cd "build/films/$id" 2>/dev/null || exit 0; w=(); for p in clip/timeline.json words.json pads.json; do [ -f $p ] && w+=($p); done; [ ${#w[@]} = 0 ] || rsync -azR -e "${SSH[*]}" "${w[@]}" "$H:$D/build/films/$id/" ); }      # the times of the real voice, if it is recorded; without them the engine works with an estimate
# the shared files: one copy at a time, because --delete of one copy removes the half-written file of another one
export H D id; export -f up one shared kin; export SSHS="${SSH[*]}"
{ python3 tools/turn.py sfzcopy 1 -- bash -c 'SSH=($SSHS); shared' && own; } || here "the copy to the second Mac stopped"
Q=$(printf '%q ' "${C[@]}"); Q=${Q//@T/\$TMPDIR}
"${SSH[@]}" $H "cd $D && touch ../tmp/$N/.start && export PATH=\$HOME/dfz-mirror/bin:/opt/homebrew/bin:\$PATH DOCKER_CONFIG=\$HOME/$M/docker DOCKER_HOST=unix://\$HOME/.colima/default/docker.sock TMPDIR=\$HOME/$M/tmp/$N UV_CACHE_DIR=\$HOME/$M/uv CV_EYES=${CV_EYES:-12} SFZ_PLACE=far NODE_PATH=\$HOME/.cache/explainer-video/node_modules && nice -n 10 caffeinate -is $Q" 2>&1 | sed -E "s#/Users/[a-z0-9._-]+/$M/tmp/$N#$T#g; s#/Users/[a-z0-9._-]+/$D#$L#g" | tidy; c=${PIPESTATUS[0]}
[ "$c" = 255 ] && here "the line to the second Mac broke"
back() { "${SSH[@]}" $H "cd $1 && find . -type f -newer \$HOME/$M/tmp/$N/.start $2 | tar cf - -T -" | tar xf - -C "$3"; }
[ -n "$back_runs" ] && { mkdir -p "brief/runs/$id"; back "$D/brief/runs/$id" "-not -name '*.pyc'" "brief/runs/$id"; }
mkdir -p "build/films/$id"; back "$D/build/films/$id" "-not -name '*.html' -not -name commands.ok -not -path './voice/*'" "build/films/$id"; [ -d "videos/films/$id" ] && back "$D/videos/films/$id" "\\( -name parts-cues.js -o -name STORYBOARD.md \\)" "videos/films/$id"; back "$M/tmp/$N" "\\( -name '*.png' -o -name '*.jpg' \\)" "$T"
"${SSH[@]}" $H "rm -rf $M/tmp/$N"
[ "$what" = ready ] && { python3 tools/ready.py "$id" private || c=1; }      # the private words of this Mac are known only here
[ -d "$T/$what" ] && echo "pictures: $T/$what"; exit "$c"
