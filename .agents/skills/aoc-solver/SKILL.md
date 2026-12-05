---
name: aoc-solver
description: End-to-end Advent of Code 2026 daily solving, validation, documentation, and GitHub publishing workflow using the local harness (`aoc.py`).
---

# Advent of Code 2026 Daily Solver Procedure

> **Strict Integrity Rule:** Solve every puzzle independently from first principles. **Never** use `search_web`, `browser`, `curl`, or any other tool to search the web or look up external hints, discussions, or other people's solutions. Only interact with `adventofcode.com` through `python3 aoc.py` (and push your own repo via `python3 aoc.py publish`).

Follow these exact steps whenever solving a newly unlocked Advent of Code 2026 puzzle (or catching up on any unsolved unlocked days).

## 1. Check Unlocked & Unsolved Days

```bash
python3 aoc.py status
```

Inspect `NEXT_UNSOLVED`. If `ALL_UNLOCKED_SOLVED: true`, stop and report that all unlocked days are already solved and pushed.

For each unlocked day with an unsolved Part 1 or Part 2:

## 2. Fetch Puzzle & Input

```bash
python3 aoc.py fetch <day>
```

This caches the personal input at `.cache/year2026/dayXX/input.txt` and converts the puzzle prompt to `.cache/year2026/dayXX/puzzle.md` (both gitignored). Read the printed puzzle statement carefully.

If the day has not been scaffolded yet:

```bash
python3 aoc.py scaffold <day>
```

## 3. Solve & Validate Part 1

1. Implement `parse(raw)` and `part1(raw)` in `days/dayXX/solution.py` using clean, idiomatic Python 3 (stdlib preferred).
2. Add the puzzle's worked example(s) to `test_examples()` in `days/dayXX/solution.py` and run:
   ```bash
   python3 aoc.py test <day>
   ```
3. Inspect the personal input structure (`.cache/year2026/dayXX/input.txt`) for edge cases (empty lines, negative numbers, large ranges, grid dimensions, etc.) and run:
   ```bash
   python3 aoc.py run <day> --part 1
   ```
4. Validate & submit Part 1 on `adventofcode.com`:
   ```bash
   python3 aoc.py submit <day> 1 --wait
   ```
5. If `submit` returns `WRONG`, carefully review the hint (`too_high` / `too_low`), re-read the puzzle statement, inspect edge cases in the input, fix the bug, re-verify tests, and re-submit.

## 4. Unlock, Solve & Validate Part 2 (Bonus Star)

A successful Part 1 submission automatically refreshes `.cache/year2026/dayXX/puzzle.md` with Part 2. Read Part 2 via:

```bash
python3 aoc.py fetch <day> --refresh
```

1. Implement `part2(raw)` in `days/dayXX/solution.py` (sharing clean helpers with `part1`).
2. Add Part 2's worked example(s) to `test_examples()` and run:
   ```bash
   python3 aoc.py test <day>
   ```
3. Run on personal input and check runtime (target well under 1–2 seconds; optimize algorithmic complexity if slow):
   ```bash
   python3 aoc.py run <day> --part both
   ```
4. Validate & submit Part 2:
   ```bash
   python3 aoc.py submit <day> 2 --wait
   ```
   *(Note: For Day 12 Part 2, if the form is a finale button with a hidden answer once all prior stars are earned, `python3 aoc.py submit 12 2` handles it automatically.)*

## 5. Document & Publish to GitHub

1. Write a clear, concise solution writeup in `days/dayXX/README.md` covering:
   - Part 1 approach, key insight, edge cases, and time/space complexity
   - Part 2 approach, how it differs from Part 1, and time/space complexity
   - Verified status and observed runtimes
   - **Never** copy verbatim puzzle prose or paste your personal puzzle input.
2. Re-run `python3 aoc.py test <day>` and `python3 aoc.py run <day> --part both` to record final runtimes.
3. Update root README, commit, and push to GitHub:
   ```bash
   python3 aoc.py publish <day>
   ```
