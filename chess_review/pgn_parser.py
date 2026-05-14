from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


HEADER_RE = re.compile(r'^\[(?P<key>[A-Za-z0-9_]+)\s+"(?P<value>.*)"\]\s*$', re.MULTILINE)
MOVE_RE = re.compile(
    r"(?P<number>\d+)\.(?P<dots>\.\.)?\s*"
    r"(?P<san>[^\s{}()]+)"
    r"(?P<tail>(?:\s+\$\d+)?(?:\s*\{[^}]*\})*)"
)
NAG_RE = re.compile(r"\$(\d+)")
CLOCK_RE = re.compile(r"\[%clk\s+([^\]]+)\]")
LABEL_RE = re.compile(r"type;([^;}\]]+)")
COMMENT_RE = re.compile(r"\{([^}]*)\}")

BAD_LABELS = {"Blunder", "Mistake", "Inaccuracy", "MissedWin"}
GOOD_LABELS = {"GreatFind", "Brilliant", "Best", "Excellent", "Good"}
INTERESTING_LABELS = BAD_LABELS | GOOD_LABELS


def parse_headers(pgn_text: str) -> dict[str, str]:
    return {match.group("key"): match.group("value") for match in HEADER_RE.finditer(pgn_text)}


def strip_headers(pgn_text: str) -> str:
    return HEADER_RE.sub("", pgn_text)


def strip_variations(text: str) -> str:
    """Remove parenthesized PGN variations so suggested lines do not become game moves."""
    output = []
    depth = 0
    for char in text:
        if char == "(":
            depth += 1
            continue
        if char == ")" and depth:
            depth -= 1
            continue
        if depth == 0:
            output.append(char)
    return "".join(output)


def parse_moves(pgn_text: str) -> list[dict[str, Any]]:
    body = strip_variations(strip_headers(pgn_text))
    moves: list[dict[str, Any]] = []

    for match in MOVE_RE.finditer(body):
        tail = match.group("tail") or ""
        comments = " ".join(comment.group(1) for comment in COMMENT_RE.finditer(tail))
        label_match = LABEL_RE.search(comments)
        clock_match = CLOCK_RE.search(comments)
        nag_match = NAG_RE.search(tail)

        move_number = int(match.group("number"))
        side = "black" if match.group("dots") else "white"
        san = match.group("san")

        if san in {"1-0", "0-1", "1/2-1/2", "*"}:
            continue

        label = label_match.group(1) if label_match else None
        move_ref = f"{move_number}{'...' if side == 'black' else '.'} {san}"

        moves.append(
            {
                "move_number": move_number,
                "side": side,
                "move_ref": move_ref,
                "san": san,
                "nag": f"${nag_match.group(1)}" if nag_match else None,
                "clock": clock_match.group(1) if clock_match else None,
                "label": label,
                "comments": comments or None,
            }
        )

    return moves


def build_parsed_game(pgn_text: str) -> dict[str, Any]:
    headers = parse_headers(pgn_text)
    moves = parse_moves(pgn_text)
    label_counts = Counter(move["label"] for move in moves if move["label"])

    critical_moments = [
        move for move in moves
        if move["label"] in INTERESTING_LABELS or move["nag"] in {"$1", "$2", "$3", "$4", "$6"}
    ]

    return {
        "headers": headers,
        "moves": moves,
        "label_counts": dict(sorted(label_counts.items())),
        "critical_moments": critical_moments,
    }


def parse_pgn_file(pgn_path: Path, output_path: Path | None = None) -> dict[str, Any]:
    pgn_text = pgn_path.read_text(encoding="utf-8")
    parsed = build_parsed_game(pgn_text)
    if output_path:
        output_path.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
    return parsed
