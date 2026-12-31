#!/bin/bash
# tools/renderq.sh: render many story videos in the background, two at a time.
#   tools/renderq.sh add <slug>...    put stories in the queue (content/story/<slug>.json must exist)
#   tools/renderq.sh start            start two render lanes (each runs videos/story/render.sh on the next slug)
#   tools/renderq.sh status           what is done, what renders now, what waits, what failed
#   tools/renderq.sh stop             the lanes stop after the video that each one renders now
# A slug is done when web/video/story/<slug>.mp4, .jpg, .vtt and .json exist. Logs are in build/renderq/.
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); Q="$R/build/renderq"; mkdir -p "$Q/lock"; touch "$Q/todo"
done_() { local x; for x in mp4 jpg vtt json; do [ -f "$R/web/video/story/$1.$x" ] || return 1; done; }
lane() {
  cd "$R"
  while [ ! -f "$Q/stop" ]; do
    id=""; for x in $(cat "$Q/todo"); do done_ "$x" && continue; mkdir "$Q/lock/$x" 2>/dev/null && { id=$x; break; }; done
    if [ -z "$id" ]; then sleep 20; continue; fi
    t0=$(date +%s)
    if videos/story/render.sh "$id" > "$Q/$id.log" 2>&1; then echo "$(date '+%d %H:%M') OK $id $(( $(date +%s)-t0 ))s" >> "$Q/done.log"
    else echo "$(date '+%d %H:%M') FAIL $id, see $Q/$id.log" >> "$Q/done.log"; rmdir "$Q/lock/$id"; echo "$id" >> "$Q/failed"; sed -i '' "/^$id\$/d" "$Q/todo"; fi
  done
}
case "$1" in
  add) shift; for s in "$@"; do grep -qx "$s" "$Q/todo" || echo "$s" >> "$Q/todo"; done; echo "$(wc -l < "$Q/todo") in the queue" ;;
  start) rm -f "$Q/stop"; for d in "$Q"/lock/*/; do [ -d "$d" ] && ! done_ "$(basename "$d")" && rmdir "$d"; done
         nohup bash "$0" lane > "$Q/lane1.out" 2>&1 & sleep 2; nohup bash "$0" lane > "$Q/lane2.out" 2>&1 & echo "two lanes started" ;;
  lane) lane ;;
  stop) touch "$Q/stop"; echo "the lanes stop after the current videos" ;;
  status) d=0; w=""; n=""; for s in $(cat "$Q/todo"); do if done_ "$s"; then d=$((d+1)); elif [ -d "$Q/lock/$s" ]; then n="$n $s"; else w="$w $s"; fi; done
          echo "done $d | rendering:${n:- none} | waiting: $(echo $w | wc -w)"; [ -f "$Q/failed" ] && echo "failed: $(tr '\n' ' ' < "$Q/failed")"; true ;;
  *) sed -n 2,7p "$0" ;;
esac
