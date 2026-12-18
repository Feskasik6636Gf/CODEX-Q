#!/bin/sh
# Assemble by zero-based frame number to keep the audio on a single clock.
set -eu
python3 film/conform.py
