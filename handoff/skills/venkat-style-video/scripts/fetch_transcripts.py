#!/usr/bin/env python3
"""Fetch YouTube transcripts (with timestamps + title metadata) for style analysis.

Usage:
  python3 -m venv "$SCRATCH/venv"
  "$SCRATCH/venv/bin/pip" install -q youtube-transcript-api yt-dlp
  "$SCRATCH/venv/bin/python" -I fetch_transcripts.py <out_dir> <url-or-id> [<url-or-id> ...]

Writes <out_dir>/<video_id>.txt: first line is JSON metadata, then one
"[mm:ss] text" line per caption. Picks whichever English track (manual or
auto-generated) has more words, because some manual tracks cover only a
fraction of a long talk.
"""
import json
import os
import re
import sys

from youtube_transcript_api import YouTubeTranscriptApi

try:
    import yt_dlp
except ImportError:  # metadata is optional
    yt_dlp = None


def video_id(arg: str) -> str:
    m = re.search(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})", arg)
    return m.group(1) if m else arg


def metadata(vid: str) -> dict:
    if not yt_dlp:
        return {}
    try:
        opts = {"quiet": True, "skip_download": True, "no_warnings": True}
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
        return {k: info.get(k) for k in ("title", "channel", "duration", "upload_date")}
    except Exception as e:  # noqa: BLE001
        return {"meta_error": str(e)[:200]}


def best_track(api: YouTubeTranscriptApi, vid: str):
    best, best_words, kind = None, -1, None
    for t in api.list(vid):
        if not t.language_code.startswith("en"):
            continue
        data = t.fetch()
        words = sum(len(s.text.split()) for s in data)
        if words > best_words:
            best, best_words = data, words
            kind = "auto" if t.is_generated else "manual"
    return best, best_words, kind


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    api = YouTubeTranscriptApi()
    for arg in sys.argv[2:]:
        vid = video_id(arg)
        meta = metadata(vid)
        try:
            data, words, kind = best_track(api, vid)
            if data is None:
                print(vid, "ERR no English captions")
                continue
            meta.update({"id": vid, "track": kind, "words": words})
            lines = [f"[{int(s.start) // 60:02d}:{int(s.start) % 60:02d}] {s.text}" for s in data]
            with open(os.path.join(out, f"{vid}.txt"), "w") as f:
                f.write(json.dumps(meta) + "\n" + "\n".join(lines))
            dur = meta.get("duration") or 0
            print(f"{vid}  {kind:6} {words:>6} words  {dur // 60:>4} min  {meta.get('title')}")
        except Exception as e:  # noqa: BLE001
            print(vid, "ERR", type(e).__name__, str(e)[:300])


if __name__ == "__main__":
    main()
