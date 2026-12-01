"""Advent of Code 2026 — Day 01: Dusty Shed."""

from __future__ import annotations

import heapq
from collections import Counter
from math import prod


def parse(raw: str) -> list[int]:
    """Parse one container ID integer per non-empty line."""
    return [int(line.strip()) for line in raw.strip().splitlines() if line.strip()]


def part1(raw: str) -> int:
    """Multiply the three most frequently occurring container IDs."""
    counts = Counter(parse(raw))
    top_three = heapq.nlargest(3, counts, key=counts.__getitem__)
    return prod(top_three)


def part2(raw: str) -> int:
    """Multiply the three least frequently occurring container IDs."""
    counts = Counter(parse(raw))
    bottom_three = heapq.nsmallest(3, counts, key=counts.__getitem__)
    return prod(bottom_three)


EXAMPLE_INPUT = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    assert part1(EXAMPLE_INPUT) == 186276
    assert part2(EXAMPLE_INPUT) == 193050


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
