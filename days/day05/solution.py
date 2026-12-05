"""Advent of Code 2026 — Day 05: Rhythmic Factory."""

from __future__ import annotations

import re
from collections import deque
from typing import Callable

ButtonFn = Callable[[int], int]
MAX_DISPLAY_VALUE = 9999  # At most four decimal digits


def _make_button(label: str) -> ButtonFn:
    """Compile a single fancy-microwave button label into a state transition function."""
    if label == "oct":
        return lambda v: int(format(v, "o"))
    if label == "bksp":
        return lambda v: v // 10
    if label.startswith("*"):
        factor = int(label[1:])
        return lambda v, f=factor: v * f
    if label.startswith("/"):
        divisor = int(label[1:])
        return lambda v, d=divisor: v // d
    if "->" in label:
        src, dst = label.split("->", 1)
        return lambda v, s=src, d=dst: int(str(v).replace(s, d))
    if label.isdigit():
        suffix = label
        val_zero = int(label)
        return lambda v, s=suffix, z=val_zero: z if v == 0 else int(f"{v}{s}")
    raise ValueError(f"Unknown button label: [{label}]")


def parse(raw: str) -> list[tuple[str, ButtonFn]]:
    """Parse bracketed button labels like '[9] [*9] [/2] [1->9] [oct] [bksp]'."""
    labels = re.findall(r"\[([^\]]+)\]", raw)
    return [(lbl, _make_button(lbl)) for lbl in labels]


def reachable_within(
    buttons: list[ButtonFn],
    max_presses: int | None,
    max_value: int | None = None,
) -> set[int]:
    """BFS from 0 returning all distinct reachable values under optional press/display caps."""
    seen: set[int] = {0}
    if max_presses is None:
        queue: deque[int] = deque([0])
        while queue:
            val = queue.popleft()
            for fn in buttons:
                nxt = fn(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return seen

    frontier: set[int] = {0}
    for _ in range(max_presses):
        nxt_frontier: set[int] = set()
        for val in frontier:
            for fn in buttons:
                nxt = fn(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in seen:
                    seen.add(nxt)
                    nxt_frontier.add(nxt)
        if not nxt_frontier:
            break
        frontier = nxt_frontier
    return seen


def part1(raw: str) -> int:
    """Sum all distinct numbers reachable in at most 3 button presses."""
    buttons = [fn for _, fn in parse(raw)]
    return sum(reachable_within(buttons, max_presses=3, max_value=MAX_DISPLAY_VALUE))


def part2(raw: str) -> int:
    """Sum all distinct 4-digit numbers (0..9999) reachable in any number of presses."""
    buttons = [fn for _, fn in parse(raw)]
    return sum(reachable_within(buttons, max_presses=None, max_value=MAX_DISPLAY_VALUE))


EXAMPLE_INPUT = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    buttons = [fn for _, fn in parse(EXAMPLE_INPUT)]
    reached = reachable_within(buttons, max_presses=3, max_value=MAX_DISPLAY_VALUE)
    expected_set = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49,
        81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    }
    assert reached == expected_set, f"Mismatch: extra={reached - expected_set}, missing={expected_set - reached}"
    assert part1(EXAMPLE_INPUT) == 4268
    assert part2(EXAMPLE_INPUT) == 35332647


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
