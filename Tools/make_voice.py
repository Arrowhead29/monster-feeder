#!/usr/bin/env python3
"""Makes the monster's lines with a free text-to-speech voice, for any clip that doesn't exist yet.

    pip install "sherpa-onnx<1.13" soundfile pyworld   (2.x no longer speaks this model; ffmpeg is needed too)
    python3 Tools/make_voice.py <folder holding the Kokoro v0.19 model> [clip names to redo...]

The model (Apache 2.0) is kokoro-int8-en-v0_19 from github.com/k2-fsa/sherpa-onnx, release "tts-models".
Clips that are already there are left alone, so a recording of your own is never overwritten.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy
import sherpa_onnx
import soundfile
from goofy import STYLES, goofy

voice = Path(__file__).resolve().parent.parent / "Voice"
sys.path.insert(0, str(voice))
from lines import LINES  # noqa: E402

model, redo = Path(sys.argv[1]), set(sys.argv[2:])
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=str(next(model.glob("model*.onnx"))), voices=str(model / "voices.bin"),
        tokens=str(model / "tokens.txt"), data_dir=str(model / "espeak-ng-data")), num_threads=2)))
# How he sounds. The other styles are in goofy.py.
STYLE = STYLES["silly"]
for name, text in LINES.items():
    out = voice / f"{name}.mp3"
    if out.exists() and name not in redo:
        continue
    audio = tts.generate(text, sid=6, speed=0.95)
    samples = goofy(audio.samples, audio.sample_rate, **STYLE)
    samples = samples / max(1e-6, numpy.abs(samples).max()) * 0.85
    with tempfile.NamedTemporaryFile(suffix=".wav") as raw:
        soundfile.write(raw.name, samples, audio.sample_rate)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw.name, "-af",
                        f"{trim},areverse,{trim},areverse,"
                        "acompressor=threshold=-20dB:ratio=3:makeup=2,loudnorm=I=-15:TP=-1.5,"
                        "aresample=24000,apad=pad_dur=0.04",
                        "-ac", "1", "-b:a", "40k", str(out)], check=True)
    print(name, "-", text)
