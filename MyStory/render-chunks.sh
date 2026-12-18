#!/usr/bin/env bash
# Resumable silent render: renders the composition in frame chunks to out/chunks/,
# skipping chunks already finished, then joins them into out/silent.mp4.
# Narration is mixed separately (out/narration.wav) and muxed afterwards.
# Usage: bash scripts/render-chunks.sh [workers] [chunk_frames]
set -euo pipefail
cd "$(dirname "$0")/.."
WORKERS="${1:-4}"
CHUNK="${2:-3000}"
TOTAL=$(node -e 'console.log(require("./src/data/timeline.json").total)')
mkdir -p out/chunks
: > out/chunks/list.txt
i=0
for ((a = 0; a < TOTAL; a += CHUNK)); do
  b=$((a + CHUNK - 1)); ((b >= TOTAL)) && b=$((TOTAL - 1))
  f=$(printf 'out/chunks/c%02d.mp4' "$i")
  if [[ ! -s "$f" ]]; then
    echo "chunk $i: frames $a-$b"
    npx remotion render FamilyStory "$f.part.mp4" --codec=h264 --crf=18 --concurrency="$WORKERS" \
      --muted --gl=angle --frames="$a-$b" --log=error
    mv "$f.part.mp4" "$f"
  fi
  echo "file '$(basename "$f")'" >> out/chunks/list.txt
  i=$((i + 1))
done
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/silent.mp4
echo "silent.mp4: $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/silent.mp4) s"
