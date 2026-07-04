#!/usr/bin/env python3
"""Transcribe an audio/video file to text using faster-whisper."""
import argparse
import json
import sys
from pathlib import Path


def format_timestamp(seconds: float, comma: bool = False) -> str:
    ms = int(round(seconds * 1000))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    sep = "," if comma else "."
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{sep}{ms:03d}"


def build_output(segments, info, fmt: str) -> str:
    if fmt == "txt":
        return " ".join(s.text.strip() for s in segments)

    if fmt == "json":
        return json.dumps(
            {
                "language": info.language,
                "duration": info.duration,
                "segments": [
                    {"start": s.start, "end": s.end, "text": s.text.strip()}
                    for s in segments
                ],
            },
            ensure_ascii=False,
            indent=2,
        )

    # srt / vtt
    lines = ["WEBVTT", ""] if fmt == "vtt" else []
    for i, s in enumerate(segments, start=1):
        comma = fmt == "srt"
        start = format_timestamp(s.start, comma=comma)
        end = format_timestamp(s.end, comma=comma)
        if fmt == "srt":
            lines.append(str(i))
        lines.append(f"{start} --> {end}")
        lines.append(s.text.strip())
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio/video with faster-whisper")
    parser.add_argument("audio", help="Path to the audio/video file")
    parser.add_argument("--model", default="small", help="Whisper model size (tiny, base, small, medium, large-v3)")
    parser.add_argument("--language", default=None, help="Language code (e.g. it, en); auto-detected if omitted")
    parser.add_argument("--format", choices=["txt", "srt", "vtt", "json"], default="txt")
    parser.add_argument("--output", default=None, help="Output file path (defaults to stdout)")
    args = parser.parse_args()

    audio_path = Path(args.audio)
    if not audio_path.exists():
        sys.exit(f"Error: file not found: {audio_path}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed. Run: pip3 install faster-whisper")

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(audio_path), language=args.language)
    output = build_output(list(segments), info, args.format)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Wrote {args.format} transcript to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
