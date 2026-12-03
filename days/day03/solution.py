"""Advent of Code 2026 — Day 03: Foggy Forest."""

from __future__ import annotations


def parse(raw: str) -> list[str]:
    """Return non-empty grid lines."""
    return [line.strip() for line in raw.strip().splitlines() if line.strip()]


def _build_row_masks(grid: list[str]) -> list[int]:
    """Encode each row as a bitmask where bit c is 1 iff grid[r][c] == '#'."""
    masks: list[int] = []
    for line in grid:
        mask = 0
        for c, ch in enumerate(line):
            if ch == "#":
                mask |= 1 << c
        masks.append(mask)
    return masks


def part1(raw: str) -> int:
    """Count grid-aligned squares whose four corners are all trees ('#')."""
    grid = parse(raw)
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    row_masks = _build_row_masks(grid)

    total = 0
    max_d = min(rows, cols) - 1
    for d in range(1, max_d + 1):
        for r in range(rows - d):
            common = row_masks[r] & row_masks[r + d]
            if common:
                total += (common & (common >> d)).bit_count()
    return total


def part2(raw: str) -> int:
    """Count all squares (axis-aligned or rotated) with trees ('#') at all four corners.

    Every lattice square has a unique lexicographically smallest corner A = (r, c)
    (minimum row, breaking ties by minimum column). Its two adjacent edges from A
    are uniquely parameterized by u = (dr, dc) with dr >= 0, dc >= 1 and its 90-degree
    clockwise perpendicular v = (dc, -dr), yielding corners:
      A = (r, c)
      B = (r + dr, c + dc)
      D = (r + dc, c - dr)
      C = (r + dr + dc, c + dc - dr)
    """
    grid = parse(raw)
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    row_masks = _build_row_masks(grid)

    total = 0
    max_span = min(rows, cols) - 1
    for span in range(1, max_span + 1):
        row_limit = rows - span
        # Case dr == 0 (axis-aligned squares of side dc = span)
        for r in range(row_limit):
            common = row_masks[r] & row_masks[r + span]
            if common:
                total += (common & (common >> span)).bit_count()

        # Tilted squares: dr >= 1, dc >= 1, dr + dc == span
        for dr in range(1, span):
            dc = span - dr
            shift_c = dc - dr
            if shift_c >= 0:
                for r in range(row_limit):
                    m = row_masks[r] & (row_masks[r + dr] >> dc)
                    if m:
                        m &= (row_masks[r + dc] << dr) & (row_masks[r + span] >> shift_c)
                        if m:
                            total += m.bit_count()
            else:
                lshift_c = -shift_c
                for r in range(row_limit):
                    m = row_masks[r] & (row_masks[r + dr] >> dc)
                    if m:
                        m &= (row_masks[r + dc] << dr) & (row_masks[r + span] << lshift_c)
                        if m:
                            total += m.bit_count()
    return total


EXAMPLES_PART1: list[tuple[str, int]] = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

EXAMPLES_PART2: list[tuple[str, int]] = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("\n".join(["#######"] * 7), 196),
]


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    for idx, (sample, expected) in enumerate(EXAMPLES_PART1, start=1):
        got = part1(sample)
        assert got == expected, f"Part 1 example #{idx}: expected {expected}, got {got}"
    for idx, (sample, expected) in enumerate(EXAMPLES_PART2, start=1):
        got = part2(sample)
        assert got == expected, f"Part 2 example #{idx}: expected {expected}, got {got}"


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
