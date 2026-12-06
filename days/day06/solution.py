"""Advent of Code 2026 — Day 06: Obscured Airfield."""

from __future__ import annotations

from collections import defaultdict
from math import isqrt

# All 8 orthogonal symmetries of the square grid (dihedral group D4):
# maps (r, c) -> (a*r + b*c, d*r + e*c).
D4_MATRICES: tuple[tuple[int, int, int, int], ...] = (
    (1, 0, 0, 1),
    (1, 0, 0, -1),
    (-1, 0, 0, 1),
    (-1, 0, 0, -1),
    (0, 1, 1, 0),
    (0, 1, -1, 0),
    (0, -1, 1, 0),
    (0, -1, -1, 0),
)

PART2_ANCHORS: dict[int, tuple[int, int]] = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}
PART2_TARGET_ID = 2026


def parse(raw: str) -> dict[int, set[int]]:
    """Parse undirected light adjacency list from 'u-v1,v2,...' lines."""
    adj: dict[int, set[int]] = defaultdict(set)
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        lhs, rhs = line.split("-", 1)
        u = int(lhs.strip())
        for tok in rhs.split(","):
            tok = tok.strip()
            if tok:
                v = int(tok)
                adj[u].add(v)
                adj[v].add(u)
    return dict(adj)


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    """Unfold an N x N orthogonal grid graph into a 2D array of light IDs."""
    total = len(adj)
    n = isqrt(total)
    if n * n != total:
        raise ValueError(f"Expected a square number of nodes, got {total}")
    if n == 1:
        return [[next(iter(adj))]]

    corners = [u for u, ns in adj.items() if len(ns) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corner nodes of degree 2, found {len(corners)}")

    grid: list[list[int]] = [[-1] * n for _ in range(n)]
    used: set[int] = set()

    # Place top-left corner and walk row 0 along boundary nodes (degree <= 3).
    start = min(corners)
    first_neighbors = sorted(adj[start])
    grid[0][0] = start
    used.add(start)

    grid[0][1] = first_neighbors[0]
    used.add(grid[0][1])
    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [v for v in adj[prev] if v not in used and len(adj[v]) <= 3]
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous top-edge step at (0, {c}): {candidates}")
        grid[0][c] = candidates[0]
        used.add(candidates[0])

    # Fill remaining rows deterministically from above and left neighbors.
    for r in range(1, n):
        above_left = grid[r - 1][0]
        cands0 = [v for v in adj[above_left] if v not in used]
        if len(cands0) != 1:
            raise ValueError(f"Ambiguous left-edge step at ({r}, 0): {cands0}")
        grid[r][0] = cands0[0]
        used.add(cands0[0])

        for c in range(1, n):
            common = (adj[grid[r - 1][c]] & adj[grid[r][c - 1]]) - used
            if len(common) != 1:
                raise ValueError(f"Ambiguous interior cell at ({r}, {c}): {common}")
            cell = next(iter(common))
            grid[r][c] = cell
            used.add(cell)

    if len(used) != total:
        raise ValueError(f"Placed {len(used)} of {total} nodes")
    return grid


def locate_light(
    raw: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> tuple[int, int]:
    """Orient the unfolded grid to match anchor coordinates and locate target_id."""
    grid = reconstruct_grid(parse(raw))
    pos = {
        grid[r][c]: (r, c)
        for r in range(len(grid))
        for c in range(len(grid[r]))
    }

    anchor_items = list(anchors.items())
    ref_id, (ref_x, ref_y) = anchor_items[0]
    ref_r, ref_c = pos[ref_id]

    matches: list[tuple[int, int, int, int, int, int]] = []
    for a, b, d, e in D4_MATRICES:
        tx = ref_x - (a * ref_r + b * ref_c)
        ty = ref_y - (d * ref_r + e * ref_c)
        if all(
            (a * pos[aid][0] + b * pos[aid][1] + tx, d * pos[aid][0] + e * pos[aid][1] + ty) == target_xy
            for aid, target_xy in anchor_items[1:]
        ):
            matches.append((a, b, d, e, tx, ty))

    if len(matches) != 1:
        raise ValueError(f"Expected unique D4 alignment for anchors, found {len(matches)}")

    a, b, d, e, tx, ty = matches[0]
    tr, tc = pos[target_id]
    return (a * tr + b * tc + tx, d * tr + e * tc + ty)


def part1(raw: str) -> int:
    """Return the ID of the light in the exact center of the unfolded square grid."""
    grid = reconstruct_grid(parse(raw))
    mid = len(grid) // 2
    return grid[mid][mid]


def part2(raw: str) -> str:
    """Return 'x,y' coordinates of light 2026 after aligning lights 1, 2, and 3."""
    x, y = locate_light(raw, PART2_ANCHORS, PART2_TARGET_ID)
    return f"{x},{y}"


EXAMPLE_INPUT = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    assert part1(EXAMPLE_INPUT) == 6
    example_anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
    assert locate_light(EXAMPLE_INPUT, example_anchors, target_id=7) == (12, 22)


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
