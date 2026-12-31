#!/usr/bin/env python3
"""Speak text in a cloned voice (algieba or despina).
usage: speak.py VOICE OUT.wav [--text "..." | --file text.txt] [--tempo 0.94]
Works on a Mac with MLX (fast) or anywhere with torch + qwen-tts (CPU, slow)."""
import argparse, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("voice", choices=["algieba", "despina"])
ap.add_argument("out")
ap.add_argument("--text"); ap.add_argument("--file")
ap.add_argument("--tempo", type=float, default=1.0)
a = ap.parse_args()
text = a.text or open(a.file).read()
here = os.path.dirname(os.path.abspath(__file__))
ref = os.path.join(here, "..", "refs", a.voice + ".wav")
ref_text = open(os.path.join(here, "..", "refs", "ref_text.txt")).read().strip()
parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
chunks, sr = [], 24000

def add(x, rate):
    global sr
    sr = rate
    chunks.extend([np.asarray(x, dtype=np.float32).squeeze(), np.zeros(int(rate * .25), dtype=np.float32)])

try:  # Mac, Apple silicon
    from mlx_audio.tts.utils import load_model
    m = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16")
    for p in parts:
        for r in m.generate(text=p, ref_audio=ref, ref_text=ref_text):
            add(np.array(r.audio), getattr(r, "sample_rate", 24000))
except ImportError:  # cloud / Linux CPU
    import torch
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base", device_map="cpu", dtype=torch.float32)
    for p in parts:
        w, rate = m.generate_voice_clone(text=p, language="English", ref_audio=ref, ref_text=ref_text)
        add(w[0], rate)
        print("done:", p[:40], flush=True)

raw = tempfile.mktemp(suffix=".wav")
sf.write(raw, np.concatenate(chunks), sr)
if a.tempo != 1.0:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter:a", f"atempo={a.tempo}", a.out], check=True)
else:
    os.replace(raw, a.out)
print("saved", a.out)
