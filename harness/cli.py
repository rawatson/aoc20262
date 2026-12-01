"""Command-line interface for the Advent of Code 2026 harness."""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import time
from pathlib import Path
from types import ModuleType

from . import MAX_DAYS, YEAR
from .client import (
    REPO_ROOT,
    day_cache_dir,
    fetch_day_page,
    fetch_input,
    load_day_state,
    now_et,
    save_day_state,
    submit_answer,
    unlocked_days,
)
from .docs import scaffold_day, update_root_readme


def _load_solution_module(day: int) -> ModuleType:
    sol_path = REPO_ROOT / "days" / f"day{day:02d}" / "solution.py"
    if not sol_path.exists():
        raise FileNotFoundError(f"Solution not found: {sol_path}. Run `python3 aoc.py scaffold {day}` first.")
    spec = importlib.util.spec_from_file_location(f"aoc_day{day:02d}", sol_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to import {sol_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _resolve_day(day_arg: int | None) -> int:
    if day_arg is not None:
        if not (1 <= day_arg <= MAX_DAYS):
            raise ValueError(f"Day must be between 1 and {MAX_DAYS}, got {day_arg}")
        return day_arg
    unlocked = unlocked_days()
    if not unlocked:
        raise RuntimeError(f"No AoC {YEAR} days are unlocked yet (current ET: {now_et().isoformat()}).")
    # Default to the first unlocked day that isn't fully solved, or the latest unlocked day
    for d in unlocked:
        st = load_day_state(d)
        if not (st["part1"]["solved"] and st["part2"]["solved"]):
            return d
    return unlocked[-1]


def cmd_status(_args: argparse.Namespace) -> int:
    et = now_et()
    unlocked = unlocked_days(et)
    print(f"Advent of Code {YEAR} — Current Eastern Time: {et.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"Unlocked days: {unlocked[0]}..{unlocked[-1]}" if unlocked else "Unlocked days: none")
    print()

    next_target: tuple[int, int] | None = None
    for d in range(1, MAX_DAYS + 1):
        st = load_day_state(d)
        is_unlocked = d in unlocked
        p1 = st["part1"]["solved"]
        p2 = st["part2"]["solved"]
        title = st.get("title") or ("(unfetched)" if is_unlocked else "(locked)")
        status_p1 = "★" if p1 else ("○" if is_unlocked else "·")
        status_p2 = "★" if p2 else ("○" if is_unlocked else "·")
        print(f"  Day {d:02d} [{status_p1}{status_p2}] {title}")
        if is_unlocked and next_target is None:
            if not p1:
                next_target = (d, 1)
            elif not p2:
                next_target = (d, 2)

    print()
    if next_target:
        print(f"NEXT_UNSOLVED: day={next_target[0]} part={next_target[1]}")
    else:
        print("ALL_UNLOCKED_SOLVED: true")
    return 0


def cmd_fetch(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    parsed = fetch_day_page(day, refresh=args.refresh)
    input_path = fetch_input(day, force=args.force_input)
    md_path = day_cache_dir(day) / "puzzle.md"

    print(f"Day {day:02d}: {parsed.title}")
    print(f"Cached puzzle: {md_path}")
    print(f"Cached input:  {input_path} ({input_path.stat().st_size} bytes, {len(input_path.read_text(encoding='utf-8').splitlines())} lines)")
    print(f"Parts unlocked: {len(parsed.articles_md)} | Verified answers: {len(parsed.solved_answers)}")
    if parsed.form_level is not None:
        hidden_note = f" (button-only hidden answer={parsed.form_hidden_answer!r})" if parsed.form_hidden_answer is not None else ""
        print(f"Active form: Part {parsed.form_level}{hidden_note}")
    if not args.quiet:
        print("\n" + "=" * 72 + "\n")
        print(md_path.read_text(encoding="utf-8"))
    return 0


def cmd_scaffold(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    st = load_day_state(day)
    sol_path, doc_path = scaffold_day(day, title=st.get("title", ""))
    print(f"Solution: {sol_path}")
    print(f"Writeup:  {doc_path}")
    return 0


def cmd_test(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    mod = _load_solution_module(day)
    if not hasattr(mod, "test_examples"):
        raise RuntimeError(f"days/day{day:02d}/solution.py has no test_examples() function")
    mod.test_examples()
    print(f"Day {day:02d}: example tests PASSED.")
    return 0


def _run_part(day: int, part: int) -> tuple[str, float]:
    mod = _load_solution_module(day)
    fn_name = f"part{part}"
    if not hasattr(mod, fn_name):
        raise RuntimeError(f"days/day{day:02d}/solution.py missing {fn_name}(raw)")
    input_path = fetch_input(day)
    raw = input_path.read_text(encoding="utf-8")

    t0 = time.perf_counter()
    result = getattr(mod, fn_name)(raw)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    state = load_day_state(day)
    state[f"part{part}"]["runtime_ms"] = round(elapsed_ms, 3)
    save_day_state(day, state)
    return str(result), elapsed_ms


def cmd_run(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    parts = [1, 2] if args.part == "both" else [int(args.part)]
    for p in parts:
        try:
            ans, ms = _run_part(day, p)
            print(f"Day {day:02d} Part {p}: {ans}  ({ms:.3f} ms)")
        except NotImplementedError:
            print(f"Day {day:02d} Part {p}: <not implemented>")
    return 0


def cmd_submit(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    part = args.part

    if args.answer is not None:
        ans = args.answer
    else:
        # Check if this is a button-only finale form (e.g., Day 12 Part 2)
        parsed = fetch_day_page(day, refresh=False)
        if parsed.form_level == part and parsed.form_hidden_answer is not None:
            ans = parsed.form_hidden_answer
        else:
            ans, ms = _run_part(day, part)
            print(f"Computed Day {day:02d} Part {part}: {ans} ({ms:.3f} ms)")

    res = submit_answer(day, part, ans, wait_on_rate_limit=args.wait)
    print(f"[{res.status}] {res.message}")
    if res.hint:
        print(f"Hint: {res.hint}")
    if res.wait_seconds is not None:
        print(f"Wait seconds: {res.wait_seconds}")

    if res.status in ("CORRECT", "ALREADY_SOLVED"):
        update_root_readme()
        return 0
    return 1


def cmd_docs(_args: argparse.Namespace) -> int:
    path = update_root_readme()
    print(f"Updated {path}")
    return 0


def _git(*cmd: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *cmd],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def cmd_publish(args: argparse.Namespace) -> int:
    day = _resolve_day(args.day)
    update_root_readme()

    # Safety check: ensure no secrets or AoC inputs/cache are ever tracked
    tracked = _git("ls-files").stdout.splitlines()
    forbidden = [
        f for f in tracked
        if f == ".env" or f.startswith(".cache/") or f.endswith("input.txt") or f.endswith("puzzle.md")
    ]
    if forbidden:
        raise RuntimeError(f"Refusing to publish: forbidden files are tracked by git: {forbidden}")

    paths_to_add = [f"days/day{day:02d}", "README.md", "progress.json"]
    existing = [p for p in paths_to_add if (REPO_ROOT / p).exists()]
    if args.all:
        _git("add", "-A")
    else:
        _git("add", *existing)

    # Double-check staged files
    staged = _git("diff", "--cached", "--name-only").stdout.splitlines()
    if not staged:
        print("Nothing staged to commit.")
        return 0

    for f in staged:
        if f == ".env" or f.startswith(".cache/") or f.endswith("input.txt") or f.endswith("puzzle.md"):
            _git("reset", "HEAD", "--", f)
            raise RuntimeError(f"Blocked forbidden staged file: {f}")

    st = load_day_state(day)
    title = st.get("title") or f"Day {day:02d}"
    stars = ("★★" if st["part1"]["solved"] and st["part2"]["solved"] else "★" if st["part1"]["solved"] else "")
    msg = args.message or f"Solve Day {day:02d}: {title} {stars}".strip()

    _git("commit", "-m", msg)
    print(f"Committed: {msg}")

    if not args.no_push:
        branch = _git("branch", "--show-current").stdout.strip() or "main"
        res = _git("push", "-u", "origin", branch, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"git push failed:\n{res.stderr}")
        print(f"Pushed to origin/{branch}.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aoc.py", description=f"Advent of Code {YEAR} solver harness")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show unlocked days and solved progress")
    p_status.set_defaults(func=cmd_status)

    p_fetch = sub.add_parser("fetch", help="Fetch and cache puzzle prose & personal input")
    p_fetch.add_argument("day", type=int, nargs="?", default=None)
    p_fetch.add_argument("--refresh", action="store_true", help="Re-fetch puzzle HTML from site")
    p_fetch.add_argument("--force-input", action="store_true", help="Re-fetch personal input")
    p_fetch.add_argument("--quiet", action="store_true", help="Do not print puzzle markdown to stdout")
    p_fetch.set_defaults(func=cmd_fetch)

    p_scaf = sub.add_parser("scaffold", help="Create days/dayXX/solution.py and README.md templates")
    p_scaf.add_argument("day", type=int, nargs="?", default=None)
    p_scaf.set_defaults(func=cmd_scaffold)

    p_test = sub.add_parser("test", help="Run sample tests in days/dayXX/solution.py")
    p_test.add_argument("day", type=int, nargs="?", default=None)
    p_test.set_defaults(func=cmd_test)

    p_run = sub.add_parser("run", help="Run solution on cached personal input")
    p_run.add_argument("day", type=int, nargs="?", default=None)
    p_run.add_argument("--part", choices=["1", "2", "both"], default="both")
    p_run.set_defaults(func=cmd_run)

    p_sub = sub.add_parser("submit", help="Run and submit answer to adventofcode.com")
    p_sub.add_argument("day", type=int)
    p_sub.add_argument("part", type=int, choices=[1, 2])
    p_sub.add_argument("--answer", type=str, default=None, help="Explicit answer override")
    p_sub.add_argument("--wait", action="store_true", help="Wait and retry once if rate-limited")
    p_sub.set_defaults(func=cmd_submit)

    p_docs = sub.add_parser("docs", help="Regenerate progress table in root README.md")
    p_docs.set_defaults(func=cmd_docs)

    p_pub = sub.add_parser("publish", help="Update docs, commit, and push day solution to GitHub")
    p_pub.add_argument("day", type=int, nargs="?", default=None)
    p_pub.add_argument("-m", "--message", type=str, default=None)
    p_pub.add_argument("--all", action="store_true", help="Stage all non-ignored files")
    p_pub.add_argument("--no-push", action="store_true", help="Commit locally without pushing")
    p_pub.set_defaults(func=cmd_publish)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
