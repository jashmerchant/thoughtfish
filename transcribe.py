#!/usr/bin/env python3
"""
audio-transcriber — Transcribe audio files to text using OpenAI Whisper (local).

Usage:
    python transcribe.py <audio_file> [options]

Examples:
    python transcribe.py meeting.mp3
    python transcribe.py interview.m4a --model medium
    python transcribe.py lecture.wav --output transcript.txt --language en

Supported formats: mp3, mp4, m4a, wav, flac, ogg, webm
"""

import argparse
import sys
import os
import time
from pathlib import Path


def check_dependencies():
    """Check that required packages are installed."""
    missing = []
    try:
        import whisper
    except ImportError:
        missing.append("openai-whisper")
    try:
        import torch
    except ImportError:
        missing.append("torch")

    if missing:
        print("Missing required packages. Install them with:")
        print(f"  pip install {' '.join(missing)}")
        if "openai-whisper" in missing:
            print("\nNote: openai-whisper also requires ffmpeg.")
            print("Install ffmpeg with: brew install ffmpeg")
        sys.exit(1)


def transcribe(audio_path: str, model_name: str = "base", language: str = None) -> dict:
    """
    Transcribe an audio file using Whisper.

    Args:
        audio_path: Path to the audio file
        model_name: Whisper model size (tiny, base, small, medium, large)
        language: Language code (e.g. 'en', 'es'). None = auto-detect.

    Returns:
        dict with 'text' (full transcript) and 'segments' (timestamped chunks)
    """
    import whisper

    # Validate file exists
    path = Path(audio_path)
    if not path.exists():
        print(f"Error: File not found: {audio_path}")
        sys.exit(1)

    supported = {".mp3", ".mp4", ".m4a", ".wav", ".flac", ".ogg", ".webm"}
    if path.suffix.lower() not in supported:
        print(f"Warning: '{path.suffix}' may not be supported. Supported: {', '.join(supported)}")

    print(f"Loading Whisper model '{model_name}'...")
    print("(First run downloads the model — this may take a minute)\n")

    model = whisper.load_model(model_name)

    print(f"Transcribing: {path.name}")
    start = time.time()

    options = {}
    if language:
        options["language"] = language

    result = model.transcribe(str(path), **options)

    elapsed = time.time() - start
    print(f"Done in {elapsed:.1f}s\n")

    return result


def format_with_timestamps(segments: list) -> str:
    """Format transcript with [MM:SS] timestamps per segment."""
    lines = []
    for seg in segments:
        start = int(seg["start"])
        minutes, seconds = divmod(start, 60)
        timestamp = f"[{minutes:02d}:{seconds:02d}]"
        lines.append(f"{timestamp} {seg['text'].strip()}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe audio files to text using OpenAI Whisper (local)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Model sizes (accuracy vs speed tradeoff):
  tiny    — fastest, least accurate (~75MB)
  base    — good balance, default (~150MB)
  small   — better accuracy (~500MB)
  medium  — high accuracy (~1.5GB)
  large   — best accuracy (~3GB)

Examples:
  python transcribe.py meeting.mp3
  python transcribe.py interview.m4a --model medium --timestamps
  python transcribe.py lecture.wav --output transcript.txt
        """
    )

    parser.add_argument("audio", help="Path to audio file")
    parser.add_argument(
        "--model", "-m",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base)"
    )
    parser.add_argument(
        "--output", "-o",
        help="Save transcript to this file (default: print to terminal)"
    )
    parser.add_argument(
        "--timestamps", "-t",
        action="store_true",
        help="Include [MM:SS] timestamps in output"
    )
    parser.add_argument(
        "--language", "-l",
        help="Language code e.g. 'en', 'es', 'fr' (default: auto-detect)"
    )

    args = parser.parse_args()

    check_dependencies()

    result = transcribe(args.audio, model_name=args.model, language=args.language)

    # Format output
    if args.timestamps:
        transcript = format_with_timestamps(result["segments"])
    else:
        transcript = result["text"].strip()

    # Detected language info
    detected_lang = result.get("language", "unknown")
    print(f"Detected language: {detected_lang}")
    print(f"Transcript length: {len(transcript.split())} words\n")
    print("=" * 60)

    # Output
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(transcript, encoding="utf-8")
        print(f"Transcript saved to: {output_path}")
        print("=" * 60)
    else:
        print(transcript)
        print("=" * 60)
        print("\nTip: Use --output transcript.txt to save to a file")


if __name__ == "__main__":
    main()
