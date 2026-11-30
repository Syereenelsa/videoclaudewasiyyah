#!/usr/bin/env bash
# Time-stretch the cleaned voice-over to the film speed (pitch preserved).
# SPEED = TOTAL / TARGET in tools/build.py (156.96 / 150).
set -e
cd "$(dirname "$0")/.."
ffmpeg -y -i assets/voice_1x.wav -af "atempo=1.0464" -ar 24000 -ac 1 assets/voice.wav
