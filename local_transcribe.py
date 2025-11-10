from pathlib import Path
import subprocess
from faster_whisper import WhisperModel  # pip install faster-whisper

AUDIO_DIR = Path("tmp")
WAV_DIR = Path("tmp_wav")
OUT_DIR = Path("transcripts")

WAV_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

# Model options: "tiny", "base", "small", "medium", "large-v3"
MODEL_NAME = "small"
DEVICE = "cpu"         # use "cuda" if you ever run this on a GPU box
COMPUTE_TYPE = "int8"  # good default for CPU


def format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp: HH:MM:SS,mmm"""
    if seconds < 0:
        seconds = 0
    millis = int(round(seconds * 1000))
    s = millis // 1000
    ms = millis % 1000
    h = s // 3600
    m = (s % 3600) // 60
    s = s % 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def segments_to_srt(segments):
    """Build a single SRT string from faster-whisper segments."""
    lines = []
    idx = 1
    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue

        start = format_timestamp(seg.start)
        end = format_timestamp(seg.end)

        lines.append(str(idx))
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")  # blank line between entries
        idx += 1

    return "\n".join(lines)


def convert_to_wav(mp3_path: Path, wav_path: Path) -> bool:
    """Use ffmpeg to convert mp3 -> 16k mono wav. Returns True if OK."""
    try:
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(mp3_path),
                "-ar",
                "16000",
                "-ac",
                "1",
                str(wav_path),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        print("  ❌ ffmpeg not found. Make sure it is installed and on your PATH.")
        return False

    if result.returncode != 0:
        print(f"  ⚠️ ffmpeg failed for {mp3_path.name}:")
        # print a bit of stderr for debugging
        print("     ", result.stderr.splitlines()[-1] if result.stderr else "no stderr")
        return False

    return True


def main():
    print(f"Loading model '{MODEL_NAME}' on {DEVICE}...")
    model = WhisperModel(MODEL_NAME, device=DEVICE, compute_type=COMPUTE_TYPE)

    audio_files = sorted(list(AUDIO_DIR.glob("*.mp3")))
    print(f"Found {len(audio_files)} audio files in {AUDIO_DIR}")

    for i, audio_path in enumerate(audio_files, start=1):
        vid = audio_path.stem
        out_path = OUT_DIR / f"{vid}.srt"

        if out_path.exists():
            print(f"[{i}/{len(audio_files)}] {vid}: SRT already exists, skipping.")
            continue

        wav_path = WAV_DIR / f"{vid}.wav"

        print(f"[{i}/{len(audio_files)}] Converting {audio_path.name} -> {wav_path.name}")
        ok = convert_to_wav(audio_path, wav_path)
        if not ok:
            print(f"  ⚠️ Skipping {audio_path.name} due to conversion error.")
            continue

        print(f"  🎧 Transcribing {wav_path.name} -> {out_path.name}")
        try:
            segments, info = model.transcribe(
                str(wav_path),
                language="en",   # or None for auto-detect
                beam_size=5,
            )
        except Exception as e:
            print(f"  ⚠️ Error transcribing {wav_path.name}: {e}")
            continue

        srt_text = segments_to_srt(segments)
        out_path.write_text(srt_text, encoding="utf-8")
        print(f"  ✓ Saved {out_path}")

    print("\nDone. SRT files are in:", OUT_DIR.resolve())


if __name__ == "__main__":
    main()
