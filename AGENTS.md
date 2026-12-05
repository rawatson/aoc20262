# Advent of Code 2026 — Agent Guidelines

This workspace contains the automated Python 3 solver harness for **Advent of Code 2026** (Days 1–12, Parts 1 & 2).

## Rules

1. **No web search or external solution lookups.** Solve every puzzle strictly from first principles using only the fetched puzzle prompt, personal input, and local Python tooling. Never call `search_web`, `browser`, or fetch external URLs (Reddit, GitHub, blogs, etc.) for hints, algorithms, or solutions — the only network hosts used during solving are `adventofcode.com` (via `python3 aoc.py`) and `github.com` (only to push your own commits via `python3 aoc.py publish`).
2. **Always use the harness (`python3 aoc.py ...`)** for fetching puzzles, running solutions, validating/submitting answers on `adventofcode.com`, updating docs, and publishing to GitHub.
3. **Never commit or push** `.env`, `.cache/`, puzzle inputs (`input.txt`), or verbatim puzzle text (`puzzle.md`, `page.html`). Only commit solution code, tests, `progress.json`, `README.md`, and your own original solution writeups (`days/dayXX/README.md`).
4. **Always test examples first** (`python3 aoc.py test <day>`) before submitting to `adventofcode.com`. Never brute-force guesses against the site; if an answer is rejected, diagnose the bug, update tests, respect any rate-limit cooldown, and verify before re-submitting.
5. **Always solve both Part 1 and Part 2** (the bonus/second star), document both parts clearly in `days/dayXX/README.md` (approach, edge cases, time/space complexity, runtime — without quoting puzzle prose or inputs), regenerate the root progress table (`python3 aoc.py docs`), and commit & push via `python3 aoc.py publish <day>`.
6. For the full daily solving workflow, follow `.agents/skills/aoc-solver/SKILL.md`.
