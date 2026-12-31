#!/bin/bash
# far.sh LESSON COMMAND...: one command of the film engine (cv.py) on the second Mac, with the real voice: far.sh sql-03 render publish · far.sh sql-03 slides · far.sh sql-03 voice
# It copies the engine, the film and the work folder there, runs the command, and brings the work folder and the published film back. The marks of the lanes (q) stay here.
# Code 255: the second Mac does not answer; then nothing changed here, and the caller does the work on this Mac. Its address stands only in ~/.ssh/config. Work folder there: ~/sfz-mirror; nothing else is written there, except the shared locks (~/.cache/afz-redo) of the engine, because other courses use the same computer.
cd "$(dirname "$0")/.." || exit 2; id=${1:-}; shift; [ $# -gt 0 ] || { sed -n '2,5p' "$0"; exit 2; }; python3 tools/lessons.py check "$id" || exit 2; [ -d "videos/films/$id" ] || { echo "no film videos/films/$id"; exit 2; }; mkdir -p "build/films/$id" videos/films/checks web/video/film
H=mac2; D=sfz-mirror/systems-from-zero; S=(ssh -o BatchMode=yes -o ConnectTimeout=8 -o ServerAliveInterval=15 -o ServerAliveCountMax=6 -o ControlMaster=auto -o "ControlPath=/tmp/sfz-far-%C" -o ControlPersist=300)
for n in 1 2 3 no; do [ $n = no ] && exit 255; "${S[@]}" $H "mkdir -p $D/build/engine $D/build/films/$id $D/videos/films/$id $D/videos/films/checks $D/web/video/film" 2>/dev/null && break; sleep 3; done
cp() { rsync -az --exclude __pycache__ --exclude .DS_Store -e "${S[*]}" "$@"; local c=$?; [ $c = 24 ] && return 0; return $c; }
# videos/films without the films themselves: cv.json, the shared drawings and their folders
kin() { for p in videos/films/*; do b=${p##*/}; [[ $b = checks || $b =~ ^[a-z]+-[0-9][0-9]$ ]] || echo "$p"; done; }
W=(--exclude /q --exclude /part --exclude /part-review --exclude /stills --exclude /voice/pool --exclude '*.mp4' --exclude '*.log' --exclude 'deck*.html' --exclude commands.ok)
{ cp build/engine/ "$H:$D/build/engine/" && cp $(kin) "$H:$D/videos/films/" && cp --delete "videos/films/$id/" "$H:$D/videos/films/$id/" && { [ ! -e "videos/films/checks/$id.txt" ] || cp "videos/films/checks/$id.txt" "$H:$D/videos/films/checks/"; } && cp "${W[@]}" "build/films/$id/" "$H:$D/build/films/$id/"; } || exit 255
Q=$(printf '%q ' "$@")
"${S[@]}" $H "cd $D && export PATH=/opt/homebrew/bin:\$PATH CV_JOBS=${FAR_JOBS:-10} NODE_PATH=\$HOME/.cache/explainer-video/node_modules && nice -n ${FAR_NICE:-4} caffeinate -is python3 build/engine/engine/cv.py videos/films/$id $Q" 2>&1 | sed -E "s#/Users/[a-z0-9._-]+/$D#$PWD#g; s#/Users/[a-z0-9._-]+/#~/#g"; c=${PIPESTATUS[0]}; [ "$c" = 255 ] && exit 255
cp "${W[@]}" "$H:$D/build/films/$id/" "build/films/$id/" || exit 255
case " $* " in *" publish "*) cp "$H:$D/web/video/film/$id.*" web/video/film/ && "${S[@]}" $H "rm -rf $D/build/films/$id/part $D/build/films/$id/$id.mp4 $D/web/video/film/$id.*" || exit 255;; esac
case " $* " in *" signs "*) cp "$H:$D/videos/films/$id/parts-cues.js" "videos/films/$id/" || exit 255;; esac      # signs.txt -> parts-cues.js
case " $* " in *" record "*) cp "$H:$D/videos/films/checks/$id.txt" videos/films/checks/ || exit 255;; esac
exit "$c"
