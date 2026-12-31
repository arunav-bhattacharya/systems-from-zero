#!/usr/bin/env python3
"""Make one voice clip for each narration line of a deck, in the Algieba voice.
usage: <renderer> deck.html --lines | python voice_lines.py CLIPS_DIR [--refs DIR]

Each input line is "<id><TAB><sentence>", as the renderer prints it with --lines. The clip goes to CLIPS_DIR/<id>.wav.
A clip that exists is not made again, so after a change of the script only the changed lines get a new clip.
The model loads one time for all lines. This script needs a Mac with MLX (mlx_audio); on another computer, use
speak.py of the my-clone-voices skill for each line.
The reference clip and its transcript come from the my-clone-voices skill (--refs, default ~/.claude/skills/my-clone-voices/refs)."""
import argparse, os, sys
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("clips")
ap.add_argument("--refs", default=os.path.expanduser("~/.claude/skills/my-clone-voices/refs"))
a = ap.parse_args()
ref, ref_text = os.path.join(a.refs, "algieba.wav"), open(os.path.join(a.refs, "ref_text.txt")).read().strip()
lines = [l.rstrip("\n").split("\t", 1) for l in sys.stdin if "\t" in l]
todo = [(i, t) for i, t in lines if not os.path.exists(os.path.join(a.clips, i + ".wav"))]
print(f"{len(lines)} lines, {len(todo)} to make")
if not todo:
    sys.exit(0)
try:
    from mlx_audio.tts.utils import load_model
except ImportError:
    sys.exit("mlx_audio is not installed here. Use speak.py of the my-clone-voices skill for each line.")
os.makedirs(a.clips, exist_ok=True)
m = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16")
for i, text in todo:
    parts, rate = [], 24000
    for r in m.generate(text=text, ref_audio=ref, ref_text=ref_text):
        parts.append(np.asarray(r.audio, dtype=np.float32).squeeze()); rate = getattr(r, "sample_rate", 24000)
    tmp = os.path.join(a.clips, i + ".tmp.wav")
    sf.write(tmp, np.concatenate(parts), rate)
    os.replace(tmp, os.path.join(a.clips, i + ".wav"))   # a clip appears only when it is complete
    print(f"{i}  {len(np.concatenate(parts)) / rate:5.1f} s  {text}", flush=True)
