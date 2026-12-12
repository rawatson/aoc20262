# Advent of Code 2026 — Automated Solver Harness (Gemini 4 Neon)

Automated Python 3 harness and documented solutions for [Advent of Code 2026](https://adventofcode.com/2026), powered by **Gemini 4 Neon** via an Antigravity Scheduled Automation.

> **AoC Policy Note:** Per [Advent of Code's copying policy](https://adventofcode.com/2026/about#faq_copying), personal puzzle inputs, session cookies (`.env`), and cached puzzle HTML/prose (`.cache/`) are strictly gitignored and never pushed to this repository.

## Progress

<!-- PROGRESS_TABLE_START -->
**Stars collected:** 24 / 24 ⭐

| Day | Puzzle | Part 1 | Part 2 | Runtime (P1 / P2) | Solution & Writeup |
|---:|---|:---:|:---:|---:|---|
| 01 | [Dusty Shed](https://adventofcode.com/2026/day/1) | ⭐ | ⭐ | 196 µs / 178 µs | [solution.py](days/day01/solution.py) · [notes](days/day01/README.md) |
| 02 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | ⭐ | ⭐ | 39 µs / 21 µs | [solution.py](days/day02/solution.py) · [notes](days/day02/README.md) |
| 03 | [Foggy Forest](https://adventofcode.com/2026/day/3) | ⭐ | ⭐ | 851 µs / 44.61 ms | [solution.py](days/day03/solution.py) · [notes](days/day03/README.md) |
| 04 | [Perilous Pier](https://adventofcode.com/2026/day/4) | ⭐ | ⭐ | 1.76 ms / 47.52 ms | [solution.py](days/day04/solution.py) · [notes](days/day04/README.md) |
| 05 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | ⭐ | ⭐ | 60 µs / 6.27 ms | [solution.py](days/day05/solution.py) · [notes](days/day05/README.md) |
| 06 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | ⭐ | ⭐ | 1.37 ms / 1.36 ms | [solution.py](days/day06/solution.py) · [notes](days/day06/README.md) |
| 07 | [Lava Flows](https://adventofcode.com/2026/day/7) | ⭐ | ⭐ | 1.20 ms / 9.05 ms | [solution.py](days/day07/solution.py) · [notes](days/day07/README.md) |
| 08 | [Word Pass](https://adventofcode.com/2026/day/8) | ⭐ | ⭐ | 19 µs / 27 µs | [solution.py](days/day08/solution.py) · [notes](days/day08/README.md) |
| 09 | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | ⭐ | ⭐ | 25.55 ms / 33.20 ms | [solution.py](days/day09/solution.py) · [notes](days/day09/README.md) |
| 10 | [Icy Expanse](https://adventofcode.com/2026/day/10) | ⭐ | ⭐ | 2.51 ms / 164.32 ms | [solution.py](days/day10/solution.py) · [notes](days/day10/README.md) |
| 11 | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | ⭐ | ⭐ | 97 µs / 64.41 ms | [solution.py](days/day11/solution.py) · [notes](days/day11/README.md) |
| 12 | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | ⭐ | ⭐ | 242.15 ms / 0 µs | [solution.py](days/day12/solution.py) · [notes](days/day12/README.md) |
<!-- PROGRESS_TABLE_END -->

## Harness Commands

```bash
# Check unlocked days and solved status
python3 aoc.py status

# Fetch & cache puzzle prompt + personal input for a day
python3 aoc.py fetch 1

# Create days/dayXX/solution.py and README.md templates
python3 aoc.py scaffold 1

# Run example tests from days/dayXX/solution.py
python3 aoc.py test 1

# Run solution on personal input with timing
python3 aoc.py run 1

# Validate & submit answer on adventofcode.com (unlocks Part 2 automatically)
python3 aoc.py submit 1 1
python3 aoc.py submit 1 2

# Refresh README progress table
python3 aoc.py docs

# Commit & push a completed day to GitHub
python3 aoc.py publish 1
```

## Setup

1. Copy `.env.example` to `.env` and paste your `adventofcode.com` `session` cookie (`chmod 600 .env`).
2. Run `python3 aoc.py status` to verify authentication and unlocked puzzles.
