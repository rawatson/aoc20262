"""Documentation generator for root README.md and per-day writeup templates."""

from __future__ import annotations

from pathlib import Path

from . import MAX_DAYS, YEAR
from .client import REPO_ROOT, load_progress

TABLE_START = "<!-- PROGRESS_TABLE_START -->"
TABLE_END = "<!-- PROGRESS_TABLE_END -->"


def _fmt_ms(ms: float | None) -> str:
    if ms is None:
        return "—"
    if ms < 1.0:
        return f"{ms * 1000:.0f} µs"
    if ms < 1000.0:
        return f"{ms:.2f} ms"
    return f"{ms / 1000.0:.2f} s"


def render_progress_table() -> str:
    progress = load_progress()
    days_map = progress.get("days", {})
    max_days = int(progress.get("max_days", MAX_DAYS))

    total_stars = 0
    rows = [
        "| Day | Puzzle | Part 1 | Part 2 | Runtime (P1 / P2) | Solution & Writeup |",
        "|---:|---|:---:|:---:|---:|---|",
    ]
    for day in range(1, max_days + 1):
        key = f"{day:02d}"
        info = days_map.get(key, {})
        title = info.get("title") or "—"
        p1 = bool(info.get("part1_solved"))
        p2 = bool(info.get("part2_solved"))
        total_stars += int(p1) + int(p2)

        p1_icon = "⭐" if p1 else "·"
        p2_icon = "⭐" if p2 else "·"
        runtime = f"{_fmt_ms(info.get('part1_ms'))} / {_fmt_ms(info.get('part2_ms'))}"

        day_dir = REPO_ROOT / "days" / f"day{day:02d}"
        links: list[str] = []
        if (day_dir / "solution.py").exists():
            links.append(f"[solution.py](days/day{day:02d}/solution.py)")
        if (day_dir / "README.md").exists():
            links.append(f"[notes](days/day{day:02d}/README.md)")
        link_str = " · ".join(links) if links else "—"

        rows.append(
            f"| {day:02d} | [{title}](https://adventofcode.com/{YEAR}/day/{day}) "
            f"| {p1_icon} | {p2_icon} | {runtime} | {link_str} |"
        )

    header = f"**Stars collected:** {total_stars} / {max_days * 2} ⭐\n\n"
    return header + "\n".join(rows)


def update_root_readme() -> Path:
    readme_path = REPO_ROOT / "README.md"
    table_block = f"{TABLE_START}\n{render_progress_table()}\n{TABLE_END}"

    if readme_path.exists():
        content = readme_path.read_text(encoding="utf-8")
        if TABLE_START in content and TABLE_END in content:
            before = content.split(TABLE_START, 1)[0]
            after = content.split(TABLE_END, 1)[1]
            readme_path.write_text(before + table_block + after, encoding="utf-8")
            return readme_path

    default_readme = f"""# Advent of Code {YEAR} — Automated Solver Harness (Gemini 4 Neon)

Automated Python 3 harness and documented solutions for [Advent of Code {YEAR}](https://adventofcode.com/{YEAR}), powered by **Gemini 4 Neon** via an Antigravity Scheduled Automation.

> **AoC Policy Note:** Per [Advent of Code's copying policy](https://adventofcode.com/{YEAR}/about#faq_copying), personal puzzle inputs, session cookies (`.env`), and cached puzzle HTML/prose (`.cache/`) are strictly gitignored and never pushed to this repository.

## Progress

{table_block}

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
"""
    readme_path.write_text(default_readme, encoding="utf-8")
    return readme_path


SOLUTION_TEMPLATE = '''"""Advent of Code {year} — Day {day:02d}: {title}."""

from __future__ import annotations


def parse(raw: str) -> list[str]:
    return [line.strip() for line in raw.strip().splitlines() if line.strip()]


def part1(raw: str) -> int | str:
    data = parse(raw)
    raise NotImplementedError("Implement part1")


def part2(raw: str) -> int | str:
    data = parse(raw)
    raise NotImplementedError("Implement part2")


EXAMPLE_INPUT = """
""".strip("\\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    # assert part1(EXAMPLE_INPUT) == ...
    # assert part2(EXAMPLE_INPUT) == ...
    pass


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
'''


DAY_README_TEMPLATE = """# Day {day:02d}: {title}

- **Puzzle:** [Advent of Code {year} — Day {day}](https://adventofcode.com/{year}/day/{day})
- **Code:** [solution.py](solution.py)

## Part 1

### Approach
_Describe the algorithm, key observations, and edge cases._

### Complexity
- **Time:** `O(...)`
- **Space:** `O(...)`

## Part 2

### Approach
_Describe what changed in Part 2 and how the solution adapts._

### Complexity
- **Time:** `O(...)`
- **Space:** `O(...)`

## Verification
- Example tests: `python3 aoc.py test {day}`
- Site validation: `python3 aoc.py submit {day} 1` & `python3 aoc.py submit {day} 2`
"""


def scaffold_day(day: int, title: str = "") -> tuple[Path, Path]:
    day_dir = REPO_ROOT / "days" / f"day{day:02d}"
    day_dir.mkdir(parents=True, exist_ok=True)
    sol_path = day_dir / "solution.py"
    doc_path = day_dir / "README.md"
    display_title = title or f"Day {day}"
    if not sol_path.exists():
        sol_path.write_text(
            SOLUTION_TEMPLATE.format(year=YEAR, day=day, title=display_title),
            encoding="utf-8",
        )
    if not doc_path.exists():
        doc_path.write_text(
            DAY_README_TEMPLATE.format(year=YEAR, day=day, title=display_title),
            encoding="utf-8",
        )
    return sol_path, doc_path
