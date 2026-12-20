#!/bin/bash
# Rebuild the production workspace in a fresh cloud session (~2 min). Run from repo root.
set -e
W=${W:-/home/claude/work}; mkdir -p $W/a2
pip install -q kokoro-onnx soundfile opencv-python-headless scipy 2>/dev/null || true
[ -f $W/kokoro-v1.0.int8.onnx ] || curl -sL -o $W/kokoro-v1.0.int8.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
[ -f $W/voices-v1.0.bin ] || curl -sL -o $W/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if [ ! -d $W/a2/broll ]; then cat v2/q_* > $W/v2.zip; cat v1/part_* > $W/v1.zip; unzip -q -o $W/v2.zip -d $W/a2; unzip -q -n $W/v1.zip -d $W/a2; fi
echo "Render: A2=$W/a2 MODELS=$W python3 engine/make_short.py engine/eps/<spec>.json out.mp4"
# New format (Mind Mechanics): Chatterbox voices (MIT). Weights come from Hugging Face on first use (~3 GB with torch).
pip install -q --break-system-packages chatterbox-tts 2>/dev/null || pip install -q chatterbox-tts || true
echo "New format: python3 engine/voice_lines.py engine/stories/<draft>.json engine/stories/<final>.json && A2=$W/a2 MODELS=$W python3 engine/make_story2.py engine/stories/<final>.json out.mp4"
echo "Voice refs: assets/voice_refs/ (stick_ref = narrator, spencer_ref = male character, ref_af_bella = female character)"
