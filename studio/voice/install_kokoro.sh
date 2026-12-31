#!/usr/bin/env bash
# What the free English voice (studio/voice/kokoro_en.py) needs on a GitHub runner.
set -e
command -v ffmpeg >/dev/null && command -v espeak-ng >/dev/null || { sudo apt-get update -q; sudo apt-get install -yq espeak-ng ffmpeg > /dev/null; }
# torch is pinned: newer versions dropped torch.jit.script, which the English word reader needs
pip install -q "torch==2.7.1" --index-url https://download.pytorch.org/whl/cpu
pip install -q "kokoro>=0.9.4" soundfile faster-whisper
