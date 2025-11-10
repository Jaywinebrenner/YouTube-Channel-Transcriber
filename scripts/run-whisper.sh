#!/usr/bin/env bash
set -e

MODELS_DIR="whisper.cpp/models"
MODEL="$MODELS_DIR/ggml-base.en.bin"
IN_DIR="tmp"
OUT_DIR="transcripts"

mkdir -p "$OUT_DIR"

for f in "$IN_DIR"/*.mp3; do
  [ -e "$f" ] || continue
  id="$(basename "$f" .mp3)"
  wav="tmp/${id}.wav"

  echo "Processing $id"

  # convert to 16k mono wav
  ffmpeg -y -i "$f" -ar 16000 -ac 1 "$wav"

  # run whisper.cpp with SRT output
  ./whisper.cpp/build/bin/whisper-cli \
    -m "$MODEL" \
    -f "$wav" \
    -osrt

  # whisper.cpp will create tmp/${id}.wav.srt
  mv "${wav}.srt" "transcripts/${id}.srt"
done

echo "Done. SRT files in $OUT_DIR"
