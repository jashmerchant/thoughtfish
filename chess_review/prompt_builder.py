from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PROMPT_TEMPLATE = """# Chess Thought Review Prompt

You are my chess thinking-process coach.

I am trying to improve from roughly 1800 rapid toward 2000+ on Chess.com. I record my thoughts out loud while playing, then export the Chess.com analyzed PGN after the game. Your job is not to replace the engine or summarize every move. Your job is to compare what happened on the board with what my transcript shows I was paying attention to.

## Instructions

- Use the Chess.com labels as board-quality signals.
- Use the transcript as evidence of my thinking process.
- Focus on why my mind allowed mistakes, not just which moves were bad.
- Do not invent engine lines that are not in the data.
- If transcript evidence is weak or missing, say that clearly.
- Be concrete and trainable.

For each important critical moment, give:

1. Board event
2. What my transcript suggests I was thinking
3. What was missing from my thought process
4. Thinking gap category
5. The question I should have asked
6. One trainable habit

Then end with:

- Top 3 recurring thinking patterns
- One focus sentence for my next game
- 3 training actions for this week

## Game Metadata

```json
{metadata}
```

## Chess.com Label Counts

```json
{label_counts}
```

## Critical Moments

```json
{critical_moments}
```

## Transcript

```text
{transcript}
```
"""


def _compact_headers(headers: dict[str, str]) -> dict[str, str]:
    keys = [
        "Event",
        "Site",
        "Date",
        "White",
        "Black",
        "Result",
        "WhiteElo",
        "BlackElo",
        "TimeControl",
        "Termination",
        "ECO",
        "ECOUrl",
        "Link",
    ]
    return {key: headers[key] for key in keys if key in headers}


def build_review_input(parsed_game: dict[str, Any], transcript: str) -> dict[str, Any]:
    moments = parsed_game.get("critical_moments", [])
    compact_moments = [
        {
            "move": move.get("move_ref"),
            "side": move.get("side"),
            "san": move.get("san"),
            "label": move.get("label"),
            "nag": move.get("nag"),
            "clock": move.get("clock"),
        }
        for move in moments
    ]

    return {
        "metadata": _compact_headers(parsed_game.get("headers", {})),
        "label_counts": parsed_game.get("label_counts", {}),
        "critical_moments": compact_moments,
        "transcript": transcript.strip(),
    }


def build_prompt(review_input: dict[str, Any]) -> str:
    return PROMPT_TEMPLATE.format(
        metadata=json.dumps(review_input["metadata"], indent=2),
        label_counts=json.dumps(review_input["label_counts"], indent=2),
        critical_moments=json.dumps(review_input["critical_moments"], indent=2),
        transcript=review_input["transcript"],
    )


def write_review_prompt(parsed_game: dict[str, Any], transcript_path: Path, output_path: Path) -> str:
    transcript = transcript_path.read_text(encoding="utf-8")
    review_input = build_review_input(parsed_game, transcript)

    input_path = output_path.with_name("review_input.json")
    input_path.write_text(json.dumps(review_input, indent=2), encoding="utf-8")

    prompt = build_prompt(review_input)
    output_path.write_text(prompt, encoding="utf-8")
    return prompt
