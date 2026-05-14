# thoughtfish

Analyze your chess thoughts against PGN review labels to find thinking gaps.

`thoughtfish` is a local-first chess improvement workflow for creating a ChatGPT-ready review prompt from:

- your spoken-thought transcript
- a Chess.com analyzed PGN export

This first version uses your ChatGPT Plus subscription manually: the tool writes `review_prompt.md`, and you paste that file into ChatGPT.

Audio transcription runs locally with OpenAI Whisper. No API key is needed unless you later choose to automate report generation.

## Setup

**1. Install ffmpeg** (required by Whisper):
```bash
brew install ffmpeg
```

**2. Install Python dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

```bash
# Basic transcription (prints to terminal)
python transcribe.py meeting.mp3

# Save to file
python transcribe.py meeting.mp3 --output transcript.txt

# With timestamps [MM:SS]
python transcribe.py meeting.mp3 --timestamps

# Use a more accurate model
python transcribe.py meeting.mp3 --model medium

# Specify language (skips auto-detection, slightly faster)
python transcribe.py meeting.mp3 --language en

# Combine options
python transcribe.py interview.m4a --model medium --timestamps --output interview.txt
```

## Supported formats

mp3, mp4, m4a, wav, flac, ogg, webm

## Model sizes

| Model  | Size   | Speed  | Accuracy |
|--------|--------|--------|----------|
| tiny   | ~75MB  | Fast   | Low      |
| base   | ~150MB | Good   | Good     |
| small  | ~500MB | Medium | Better   |
| medium | ~1.5GB | Slow   | High     |
| large  | ~3GB   | Slowest| Best     |

**Recommendation:** Start with `base` (default). Use `medium` for important recordings like interviews.

The model downloads automatically on first use.

## Chess Thought Review Workflow

Create one folder per reviewed game:

```text
games/
  2026-05-14-game-001/
    game.pgn
    thoughts.m4a
```

Export `game.pgn` from Chess.com after running Game Review / analysis so it includes labels such as `Blunder`, `Mistake`, `GreatFind`, or `Brilliant`.

Run the full local pipeline:

```bash
python -m chess_review run games/2026-05-14-game-001
```

That creates:

```text
games/2026-05-14-game-001/
  transcript.txt
  transcript.json
  parsed_game.json
  review_input.json
  review_prompt.md
```

Then open `review_prompt.md`, paste it into ChatGPT, and save the response as `report.md` in the same folder.

If you already have a transcript, add it as `transcript.txt` and skip audio transcription:

```bash
python -m chess_review parse games/2026-05-14-game-001
python -m chess_review prompt games/2026-05-14-game-001
```

Useful commands:

```bash
# Only transcribe audio
python -m chess_review transcribe games/2026-05-14-game-001 --model medium

# Only parse Chess.com PGN labels
python -m chess_review parse games/2026-05-14-game-001

# Only generate the ChatGPT prompt
python -m chess_review prompt games/2026-05-14-game-001
```
