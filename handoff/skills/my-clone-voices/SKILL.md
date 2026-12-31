---
name: "my-clone-voices"
description: Generate speech in Arunav's two cloned voices, Algieba (male) and Despina (female). Use when he asks for voiceover, narration, audio or "speak this" in the Algieba or Despina voice, or for an explainer-video voice.
---

# Cloned voices: Algieba and Despina

Two voices cloned from Gemini TTS reference clips with Qwen3-TTS Base. Everything needed is in this folder.

- Algieba: male, low-to-mid pitch, calm. Despina: female.
- Reference clips: `refs/algieba.wav`, `refs/despina.wav`. Their exact transcript: `refs/ref_text.txt`.

## Make audio

```bash
python scripts/speak.py algieba out.wav --text "Your script here"
python scripts/speak.py despina out.wav --file script.txt --tempo 0.94   # optional: slower
```

- Default is normal speed (`--tempo 1.0`, no change). Only slow it down when he asks: `--tempo 0.94` is slightly slower, `0.90` is more unhurried.
- Long text is split into sentences and joined, so no length limit.
- Send the finished WAV to him with SendUserFile (or the equivalent file delivery tool).

## Where it runs

- **Mac with MLX** (his M2 Max, `~/voice-samples/.venv`): fast, uses the 1.7B model.
- **Cloud workspace / no MLX**: falls back to `qwen-tts` on CPU with the 0.6B model. It is slow (minutes for a short clip) and needs `pip install --break-system-packages qwen-tts soundfile`. Needs ffmpeg. Tell him it will take a few minutes, and generate in the background for long scripts.
- If neither is possible, say so plainly and offer to give him the command to run on his Mac instead.

## Notes

- The clone is close to the Gemini voice, not identical. Listen before using a long output.
- Not verified: whether Google's terms allow using a clone of Gemini output commercially. Mention this if he plans public or paid use.
