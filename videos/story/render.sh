#!/bin/bash
# Voice and render one story video, and put it in web/video/story/.
# Usage: videos/story/render.sh <slug> [poster_seconds]     (the story is content/story/<slug>.json; see brief/STORY.md)
# Needs: Google Chrome, ffmpeg, the renderer copy of the explainer-video skill with --vtt (EV_HOME, default
#        ~/.cache/explainer-video), and a Python with mlx_audio for the Algieba voice (VOICE_PY).
set -e
cd "$(dirname "$0")/../.."
SLUG=$1; PAT=${2:-}
R=${EV_HOME:-$HOME/.cache/explainer-video}
SK=${EV_SKILL:-$HOME/.claude/skills/explainer-video}
PY=${VOICE_PY:-$HOME/voice-samples/.venv/bin/python}
PYS=${SITE_PY:-/Library/Frameworks/Python.framework/Versions/3.14/bin/python3}
OUT=web/video/story; W=videos/story; mkdir -p "$OUT" "$W/clips/$SLUG" "$W/stills/$SLUG"
grep -q -- "--vtt" "$R/video/render.mjs" || { echo "FAIL: this render.mjs has no --vtt option"; exit 1; }

# ENCODE_ONLY=1: the raw video of an earlier run exists; only encode it again and make the captions and the poster
if [ -z "$ENCODE_ONLY" ]; then
# 1. the deck from the story file (it stops on a digit in the voice, or a sentence over 25 words)
"$PYS" site/storydeck.py "$SLUG"
cd "$W"
# 2. stills: one for each step, at its last beat, to look at before the voice is made
NODE_PATH=$R/node_modules node "$R/video/render.mjs" "$SLUG.html" --stills > /dev/null
rm -rf "stills/$SLUG/steps"; mv "$SLUG.stills" "stills/$SLUG/steps"
# 3. one voice clip for each sentence (a clip that exists is kept)
node "$R/video/render.mjs" "$SLUG.html" --lines > "clips/$SLUG/lines.tsv"
"$PY" "$SK/scripts/voice_lines.py" "clips/$SLUG" < "clips/$SLUG/lines.tsv" 2>&1 | grep -v -i warning | tail -2
# 4. render with the voice; the captions are a WebVTT track, then level the sound
node "$R/video/render.mjs" "$SLUG.html" "stills/$SLUG/raw.mp4" --voice "clips/$SLUG" --vtt "stills/$SLUG/raw.vtt"
cd ../..
fi
# The MP4 goes to the GitHub release "videos" as story-<slug>.mp4 (tools/ship.sh), not to the asset store, and it
# stays under 25 MiB anyway, so a later move to the assets (25 MiB a file) needs no new render. The frames are flat drawings that change little, so CRF 30 with the
# animation tune keeps text sharp at about 12 MiB for 9 minutes; speech needs 64 kbit/s mono.
# A long story (over about 18 minutes) needs a higher CRF to stay under the limit: try 30, then 33, then 36.
for CRF in 30 33 36; do
  ffmpeg -loglevel error -y -i "$W/stills/$SLUG/raw.mp4" -c:v libx264 -preset slow -tune animation -crf $CRF -pix_fmt yuv420p \
    -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 64k -ac 1 -ar 48000 -movflags +faststart "$OUT/$SLUG.mp4"
  SZ=$(stat -f %z "$OUT/$SLUG.mp4" 2>/dev/null || stat -c %s "$OUT/$SLUG.mp4")
  [ "$SZ" -lt 25000000 ] && break
  echo "$SLUG.mp4 is $SZ bytes at CRF $CRF: over the 25 MiB limit" >&2
done
[ "$SZ" -lt 25000000 ] || exit 1
# the caption lines, made again here (a writer can delete the file while this render runs)
"$PYS" site/storydeck.py "$SLUG" > /dev/null
# the cues keep their times and get the caption text (digits and code as written), when the counts agree
python3 - "$W/stills/$SLUG/raw.vtt" "$W/$SLUG.captions.json" "$OUT/$SLUG.vtt" <<'PY'
import json, re, sys
vtt, caps, out = open(sys.argv[1]).read(), json.load(open(sys.argv[2])), sys.argv[3]
blocks = vtt.strip().split("\n\n"); cues = [b for b in blocks[1:] if "-->" in b]
if len(cues) == len(caps):
    cues = [b.split("\n")[0] + "\n" + c for b, c in zip(cues, caps)]
    vtt = "WEBVTT\n\n" + "\n\n".join(cues) + "\n"
else:
    print(f"captions: {len(caps)} lines for {len(cues)} cues, the spoken text stays", file=sys.stderr)
open(out, "w").write(vtt)
PY
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$SLUG.mp4")
T=${PAT:-$(python3 -c "print(round($D*0.3,2))")}
ffmpeg -loglevel error -y -ss "$T" -i "$OUT/$SLUG.mp4" -frames:v 1 -vf scale=1280:-1 -q:v 3 "$OUT/$SLUG.jpg"
printf '{"secs": %s, "res": "1920,1080"}\n' "$(python3 -c "print(round($D))")" > "$OUT/$SLUG.json"
ffmpeg -loglevel error -y -i "$OUT/$SLUG.mp4" -vf "fps=1/10,scale=480:-1,tile=4x6" -frames:v 1 "$W/stills/$SLUG/frames.png"
echo "$SLUG ${D%.*}s  look at: $W/stills/$SLUG/steps/ and frames.png"
