from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path

from .files import find_audio, find_pgn, resolve_game_dir
from .pgn_parser import parse_pgn_file
from .prompt_builder import write_review_prompt


def cmd_transcribe(args: argparse.Namespace) -> None:
    game_dir = resolve_game_dir(args.game_dir)
    audio_path = Path(args.audio).expanduser().resolve() if args.audio else find_audio(game_dir)
    transcript_path = game_dir / "transcript.txt"
    transcript_json_path = game_dir / "transcript.json"

    root_transcriber = importlib.import_module("transcribe")
    root_transcriber.check_dependencies()
    result = root_transcriber.transcribe(
        str(audio_path),
        model_name=args.model,
        language=args.language,
    )

    transcript = root_transcriber.format_with_timestamps(result["segments"])
    transcript_path.write_text(transcript, encoding="utf-8")
    transcript_json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Transcript saved to: {transcript_path}")
    print(f"Timestamped segments saved to: {transcript_json_path}")


def cmd_parse(args: argparse.Namespace) -> None:
    game_dir = resolve_game_dir(args.game_dir)
    pgn_path = Path(args.pgn).expanduser().resolve() if args.pgn else find_pgn(game_dir)
    output_path = game_dir / "parsed_game.json"

    parsed = parse_pgn_file(pgn_path, output_path)
    print(f"Parsed {len(parsed['moves'])} moves")
    print(f"Found {len(parsed['critical_moments'])} critical moments")
    print(f"Parsed game saved to: {output_path}")


def cmd_prompt(args: argparse.Namespace) -> None:
    game_dir = resolve_game_dir(args.game_dir)
    parsed_path = game_dir / "parsed_game.json"
    transcript_path = game_dir / "transcript.txt"

    if not parsed_path.exists():
        pgn_path = Path(args.pgn).expanduser().resolve() if args.pgn else find_pgn(game_dir)
        parsed = parse_pgn_file(pgn_path, parsed_path)
    else:
        parsed = json.loads(parsed_path.read_text(encoding="utf-8"))

    if not transcript_path.exists():
        raise FileNotFoundError(
            f"Missing transcript: {transcript_path}. Run transcribe first or add transcript.txt."
        )

    output_path = game_dir / "review_prompt.md"
    write_review_prompt(parsed, transcript_path, output_path)
    print(f"ChatGPT-ready prompt saved to: {output_path}")
    print(f"Structured prompt input saved to: {game_dir / 'review_input.json'}")


def cmd_run(args: argparse.Namespace) -> None:
    game_dir = resolve_game_dir(args.game_dir)
    transcript_path = game_dir / "transcript.txt"

    if not transcript_path.exists() or args.force_transcribe:
        cmd_transcribe(args)

    cmd_parse(args)
    cmd_prompt(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m chess_review",
        description="Analyze your chess thoughts against PGN review labels to find thinking gaps.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common(subparser: argparse.ArgumentParser) -> None:
        subparser.add_argument("game_dir", help="Folder containing game.pgn and thoughts audio/transcript")
        subparser.add_argument("--pgn", help="Override PGN path")

    transcribe_parser = subparsers.add_parser("transcribe", help="Transcribe the game audio")
    transcribe_parser.add_argument("game_dir", help="Folder containing the game audio")
    transcribe_parser.add_argument("--audio", help="Override audio path")
    transcribe_parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size",
    )
    transcribe_parser.add_argument("--language", default="en", help="Whisper language code")
    transcribe_parser.set_defaults(func=cmd_transcribe)

    parse_parser = subparsers.add_parser("parse", help="Parse Chess.com PGN labels")
    add_common(parse_parser)
    parse_parser.set_defaults(func=cmd_parse)

    prompt_parser = subparsers.add_parser("prompt", help="Create review_prompt.md for ChatGPT")
    add_common(prompt_parser)
    prompt_parser.set_defaults(func=cmd_prompt)

    run_parser = subparsers.add_parser("run", help="Transcribe, parse, and create review_prompt.md")
    add_common(run_parser)
    run_parser.add_argument("--audio", help="Override audio path")
    run_parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size",
    )
    run_parser.add_argument("--language", default="en", help="Whisper language code")
    run_parser.add_argument(
        "--force-transcribe",
        action="store_true",
        help="Regenerate transcript even if transcript.txt already exists",
    )
    run_parser.set_defaults(func=cmd_run)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
