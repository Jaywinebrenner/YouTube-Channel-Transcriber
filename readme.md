# 🎬 Video Transcriber App

## What It Does

This app turns an entire YouTube channel (**GeochronActual**) into clean, metadata-rich text files ready for our chatbot’s vector store.

### High-Level Flow
1. Use **`yt-dlp`** to download the audio for every video on a YouTube channel into `tmp/` as `.mp3`.
2. Use **`faster-whisper`** (local Whisper, no API cost) to transcribe all audio into `.srt` subtitle files in `transcripts/`.
3. Run a cleaning script to:
   - Strip timestamps and SRT noise.
   - Add a metadata header (`Title`, `YouTube URL`, `Type`, `VideoID`).
   - Save final, readable `.txt` files in `clean_transcripts/` for the vector store.

All transcription runs **locally** on the machine — no OpenAI Whisper API calls and no per-minute charges.

---

## 🧰 How I Run It (Terminal Commands)

From inside the `geochron-video-transcriber` project:

### 1. One-time Setup
```bash
# Install system tools
brew install yt-dlp ffmpeg

# Set up Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install Python deps
pip install faster-whisper
```

### 2. Download Audio for the Entire YouTube Channel
```bash
mkdir -p tmp

yt-dlp \
  -f bestaudio \
  -x --audio-format mp3 \
  -o "tmp/%(id)s.%(ext)s" \
  "https://www.youtube.com/channel/YOUR_CHANNEL_ID"
```

This saves each video’s audio as:
```
tmp/<video_id>.mp3
```

### 3. Transcribe All Audio with Local Whisper
```bash
source .venv/bin/activate
python3 local_transcribe.py
```

**`local_transcribe.py`:**
- Converts each `.mp3` → `.wav` with `ffmpeg`.
- Runs **Whisper / faster-whisper** on the WAV.
- Writes `.srt` files into:
```
transcripts/<video_id>.srt
```

### 4. Clean and Format Transcripts for the Vector Store
```bash
source .venv/bin/activate
python3 scripts/clean_srt.py
```

**`clean_srt.py`:**
- Removes SRT indices and timestamps.
- Adds a header like:
  ```
  Title: How to Set Up Your Geochron Atlas 2
  Source: https://www.youtube.com/watch?v=<VideoID>
  Type: video_transcript
  VideoID: <VideoID>
  ```
- Saves the final text files into:
```
clean_transcripts/*.txt
```

