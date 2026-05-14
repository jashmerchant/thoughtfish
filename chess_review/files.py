from __future__ import annotations

from pathlib import Path


AUDIO_EXTENSIONS = {".mp3", ".mp4", ".m4a", ".wav", ".flac", ".ogg", ".webm"}


def resolve_game_dir(path: str | Path) -> Path:
    game_dir = Path(path).expanduser().resolve()
    if not game_dir.exists():
        raise FileNotFoundError(f"Game folder does not exist: {game_dir}")
    if not game_dir.is_dir():
        raise NotADirectoryError(f"Expected a game folder, got: {game_dir}")
    return game_dir


def find_single_file(game_dir: Path, suffixes: set[str], preferred_names: list[str]) -> Path:
    preferred = [game_dir / name for name in preferred_names]
    for candidate in preferred:
        if candidate.exists():
            return candidate

    matches = sorted(
        path for path in game_dir.iterdir()
        if path.is_file() and path.suffix.lower() in suffixes
    )
    if not matches:
        raise FileNotFoundError(
            f"No file with suffix {', '.join(sorted(suffixes))} found in {game_dir}"
        )
    if len(matches) > 1:
        names = ", ".join(path.name for path in matches)
        raise ValueError(f"Found multiple matching files in {game_dir}: {names}")
    return matches[0]


def find_pgn(game_dir: Path) -> Path:
    return find_single_file(game_dir, {".pgn"}, ["game.pgn", "chesscom_analysis.pgn"])


def find_audio(game_dir: Path) -> Path:
    return find_single_file(
        game_dir,
        AUDIO_EXTENSIONS,
        ["thoughts.m4a", "thoughts.mp3", "audio.m4a", "audio.mp3", "recording.m4a"],
    )
