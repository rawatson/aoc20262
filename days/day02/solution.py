"""Advent of Code 2026 — Day 02: Fulminating Farmland."""

from __future__ import annotations

COLORS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}
CYCLE_LEN = len(COLORS)


def parse(raw: str) -> str:
    """Return the cleaned sequence of waypoint color instructions."""
    return "".join(raw.split())


def part1(raw: str) -> int:
    """Total forward distance traveled starting at 'r' across the repeating roygbv cycle."""
    program = parse(raw)
    cur = 0  # starts at 'r'
    total = 0
    for ch in program:
        nxt = COLOR_INDEX[ch]
        total += (nxt - cur - 1) % CYCLE_LEN + 1
        cur = nxt
    return total


def part2(raw: str) -> int:
    """Total distance when greedily picking the furthest available waypoint color each step."""
    program = parse(raw)
    counts = [0] * CYCLE_LEN
    for ch in program:
        counts[COLOR_INDEX[ch]] += 1

    cur = 0  # starts at 'r'
    total = 0
    while True:
        for dist in range(CYCLE_LEN, 0, -1):
            nxt = (cur + dist) % CYCLE_LEN
            if counts[nxt]:
                # First move to nxt travels `dist`; remaining occurrences each travel CYCLE_LEN.
                total += dist + CYCLE_LEN * (counts[nxt] - 1)
                counts[nxt] = 0
                cur = nxt
                break
        else:
            break
    return total


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    # Part 1 examples
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35

    # Part 2 examples
    assert part2("rybryb") == 32
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103
    # Edge cases: no 'r' in program, single color, empty
    assert part2("vvv") == 5 + 6 + 6
    assert part2("") == 0


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
