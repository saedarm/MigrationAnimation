#!/usr/bin/env bash
# One-time setup of the local speech tools in a durable venv (~/.cache/family-migration-story/venv):
#   piper-tts       local TTS for English and ~40 other languages, MIT; the voice (~120 MB) downloads on first use
#   faster-whisper  local speech recognition, used to check every narrated line (model ~0.5 GB on first use)
#   yazgi-tts-1     Turkish TTS, only with --turkish (weights ~1.2 GB on first use)
# usage: bash setup_tts.sh [--turkish]     (needs uv: https://docs.astral.sh/uv/ ; works in Git Bash on Windows)
set -euo pipefail
V="$HOME/.cache/family-migration-story/venv"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) PY="$V/Scripts/python.exe" ;; *) PY="$V/bin/python" ;; esac
mods="piper_tts, faster_whisper"; pkgs=(piper-tts faster-whisper soundfile numpy)
if [[ "${1:-}" == "--turkish" ]]; then
  mods="$mods, yazgi_tts"
  pkgs+=("yazgi-tts[hub] @ https://huggingface.co/erkamk/yazgi-tts-1/resolve/main/dist/yazgi_tts-0.1.0-py3-none-any.whl")
fi
if [[ -x "$PY" ]] && "$PY" -c "import $mods" 2>/dev/null; then
  echo "already set up: $V"; exit 0
fi
command -v uv >/dev/null || { echo "uv is required: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
mkdir -p "$HOME/.cache/family-migration-story"
[[ -x "$PY" ]] || uv venv --python 3.12 "$V"
uv pip install --python "$PY" "${pkgs[@]}"
"$PY" -c "import $mods; print('ok')"
echo "venv ready: $V"
