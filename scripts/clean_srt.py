from pathlib import Path
import re

SRT_DIR = Path("transcripts")
OUT_DIR = Path("clean_transcripts")
OUT_DIR.mkdir(exist_ok=True)

timestamp_re = re.compile(
    r"\d{2}:\d{2}:\d{2},\d{3}\s+-->\s+\d{2}:\d{2}:\d{2},\d{3}"
)

def clean_srt(srt_text: str) -> str:
    lines = srt_text.splitlines()
    paragraphs = []
    current = []

    for line in lines:
        line = line.strip()

        # skip empty index lines like "1", "2", etc.
        if line.isdigit():
            continue

        # skip timestamp lines
        if timestamp_re.match(line):
            continue

        if not line:
            # blank line = paragraph break
            if current:
                paragraphs.append(" ".join(current))
                current = []
        else:
            current.append(line)

    if current:
        paragraphs.append(" ".join(current))

    # join paragraphs with a blank line between them
    return "\n\n".join(paragraphs)

def main():
    srt_files = sorted(SRT_DIR.glob("*.srt"))
    print(f"Found {len(srt_files)} SRT files in {SRT_DIR}")

    for i, srt_path in enumerate(srt_files, start=1):
        out_path = OUT_DIR / (srt_path.stem + ".txt")
        print(f"[{i}/{len(srt_files)}] Cleaning {srt_path.name} -> {out_path.name}")

        text = srt_path.read_text(encoding="utf-8", errors="ignore")
        cleaned = clean_srt(text)
        out_path.write_text(cleaned, encoding="utf-8")

    print("\nDone. Clean transcripts are in:", OUT_DIR.resolve())

if __name__ == "__main__":
    main()
