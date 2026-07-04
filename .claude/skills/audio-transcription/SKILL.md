---
name: audio-transcription
description: Transcribe audio or video files (mp3, wav, m4a, mp4, etc.) to text using a local Whisper model via faster-whisper — no API key needed. Use whenever the user asks to transcribe a recording, get a transcript from audio/video, or generate subtitles (SRT/VTT) from spoken audio.
---

# Audio Transcription

## When to use
Trigger this skill when the user asks to transcribe an audio/video file, get a written transcript of a recording, or produce subtitles from spoken audio.

## Setup (once per environment)
Check whether `faster-whisper` is installed, and install it if missing:
```
python3 -c "import faster_whisper" 2>/dev/null || pip3 install faster-whisper
```
No system `ffmpeg` binary is required — faster-whisper decodes audio via the bundled PyAV library.

## Usage
Run the bundled script on the target file:
```
python3 .claude/skills/audio-transcription/scripts/transcribe.py <audio_file> [--model small] [--language it] [--format txt|srt|vtt|json] [--output <path>]
```
- `--model` (default `small`): CPU-friendly balance of speed/accuracy. Use `tiny`/`base` for a quick draft, `medium`/`large-v3` for higher accuracy if time allows.
- `--language`: auto-detected if omitted; pass a code (e.g. `it`, `en`) to skip detection or force a language.
- `--format` (default `txt`): use `srt`/`vtt` for subtitles, `json` for timestamped segments.
- `--output`: writes the result to a file instead of stdout.
- The first run for a given model size downloads weights from Hugging Face (needs internet); later runs reuse the cache in `~/.cache/huggingface`.

## Steps
1. Confirm the input file exists and identify a reasonable model size for the task (default `small` unless the user needs speed or top accuracy).
2. Ensure `faster-whisper` is installed (see Setup).
3. Run the script, choosing `--format` based on what the user wants (plain text vs. subtitles vs. timestamped JSON).
4. Report the transcript back to the user, mentioning the output file path if one was written.

## Notes
- Long files (>30 min) can take several minutes on CPU — warn the user before running.
- If the file has no audio track or is corrupted, the script raises a clear error; surface it instead of guessing at a fix.
