"""Advent of Code 2026 — Day 10: Icy Expanse."""

from __future__ import annotations

import heapq
from collections import deque
from math import prod

DIRS: tuple[tuple[int, int], ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))
INF = 10**9


def parse(raw: str) -> list[list[str]]:
    """Split input into regions separated by blank lines."""
    blocks = [b.strip() for b in raw.strip().split("\n\n") if b.strip()]
    return [[line.strip() for line in block.splitlines() if line.strip()] for block in blocks]


def extract_components(grid: list[str]) -> list[tuple[int, int, list[list[int]]]]:
    """Decompose a region into isolated robot components.

    Each component returns (start_idx, goal_idx, nxt_table) where nxt_table[u][d]
    is the resulting cell index when moving in direction d (staying at u if blocked).
    """
    rows, cols = len(grid), len(grid[0])
    seen = [[False] * cols for _ in range(rows)]
    comps: list[tuple[int, int, list[list[int]]]] = []

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#" or seen[r][c]:
                continue
            q: deque[tuple[int, int]] = deque([(r, c)])
            seen[r][c] = True
            cells: list[tuple[int, int]] = []
            while q:
                cr, cc = q.popleft()
                cells.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and not seen[nr][nc]:
                        seen[nr][nc] = True
                        q.append((nr, nc))

            idx = {p: i for i, p in enumerate(cells)}
            bots = [idx[p] for p in cells if grid[p[0]][p[1]] == "@"]
            shelters = [idx[p] for p in cells if grid[p[0]][p[1]] == "S"]
            if len(bots) != 1 or len(shelters) != 1:
                raise ValueError(
                    f"Expected 1 robot and 1 shelter per isolated component, found {len(bots)} bots, {len(shelters)} shelters"
                )

            n = len(cells)
            nxt = [[i, i, i, i] for i in range(n)]
            for i, (cr, cc) in enumerate(cells):
                for d, (dr, dc) in enumerate(DIRS):
                    np = (cr + dr, cc + dc)
                    if np in idx:
                        nxt[i][d] = idx[np]
            comps.append((bots[0], shelters[0], nxt))
    return comps


def _single_distances(goal: int, nxt: list[list[int]]) -> list[int]:
    """Exact shortest path distance from every cell in a component to its shelter."""
    n = len(nxt)
    dist = [INF] * n
    dist[goal] = 0
    q: deque[int] = deque([goal])
    while q:
        u = q.popleft()
        du = dist[u] + 1
        for d in range(4):
            v = nxt[u][d]
            if dist[v] == INF:
                dist[v] = du
                q.append(v)
    return dist


def _pairwise_broadcast_distances(
    g1: int,
    nxt1: list[list[int]],
    g2: int,
    nxt2: list[list[int]],
) -> tuple[list[int], int]:
    """Backward BFS computing exact joint broadcast distance to (g1, g2) for all pairs (u1, u2)."""
    n1, n2 = len(nxt1), len(nxt2)
    rev1: list[list[list[int]]] = [[[] for _ in range(4)] for _ in range(n1)]
    for u in range(n1):
        for d in range(4):
            rev1[nxt1[u][d]][d].append(u)

    rev2: list[list[list[int]]] = [[[] for _ in range(4)] for _ in range(n2)]
    for u in range(n2):
        for d in range(4):
            rev2[nxt2[u][d]][d].append(u)

    dist = [INF] * (n1 * n2)
    dist[g1 * n2 + g2] = 0
    q: deque[tuple[int, int]] = deque([(g1, g2)])
    while q:
        u1, u2 = q.popleft()
        nd = dist[u1 * n2 + u2] + 1
        for d in range(4):
            p1s = rev1[u1][d]
            if not p1s:
                continue
            p2s = rev2[u2][d]
            if not p2s:
                continue
            for p1 in p1s:
                base = p1 * n2
                for p2 in p2s:
                    key = base + p2
                    if dist[key] == INF:
                        dist[key] = nd
                        q.append((p1, p2))
    return dist, n2


def region_min_individual_steps(grid: list[str]) -> int:
    """Minimum single-robot instructions to move every robot '@' onto its shelter 'S'."""
    comps = extract_components(grid)
    return sum(_single_distances(goal, nxt)[start] for start, goal, nxt in comps)


def region_min_broadcast_steps(grid: list[str]) -> int:
    """Minimum broadcast instructions so all robots in the region simultaneously occupy shelters.

    Uses A* with an admissible, consistent pattern-database heuristic:
    - For 2 large components: max single-robot distance h1(u, v) = max(d1[u], d2[v]).
    - For k >= 2 compact components: exact pairwise broadcast distance PDB
      h2(state) = max_{i < j} D_{i,j}(state[i], state[j]).
    """
    comps = extract_components(grid)
    k = len(comps)
    starts = tuple(c[0] for c in comps)
    goals = tuple(c[1] for c in comps)
    nxts = [c[2] for c in comps]

    if k == 0:
        return 0
    if k == 1:
        return _single_distances(goals[0], nxts[0])[starts[0]]

    # Specialized fast path for 2 large components (avoids allocating O(n1 * n2) reverse table).
    if k == 2 and len(nxts[0]) * len(nxts[1]) > 50_000:
        n2 = len(nxts[1])
        nxt0, nxt1 = nxts[0], nxts[1]
        d0 = _single_distances(goals[0], nxt0)
        d1 = _single_distances(goals[1], nxt1)
        g0, g1 = goals
        s0, s1 = starts
        h0 = d0[s0] if d0[s0] >= d1[s1] else d1[s1]
        pq: list[tuple[int, int, int, int]] = [(h0, 0, s0, s1)]
        best: dict[int, int] = {s0 * n2 + s1: 0}
        while pq:
            _, g, u0, u1 = heapq.heappop(pq)
            key = u0 * n2 + u1
            if g > best[key]:
                continue
            if u0 == g0 and u1 == g1:
                return g
            ng = g + 1
            for d in range(4):
                v0, v1 = nxt0[u0][d], nxt1[u1][d]
                if v0 == u0 and v1 == u1:
                    continue
                nk = v0 * n2 + v1
                if ng < best.get(nk, INF):
                    best[nk] = ng
                    nh = d0[v0] if d0[v0] >= d1[v1] else d1[v1]
                    heapq.heappush(pq, (ng + nh, ng, v0, v1))
        raise ValueError("No broadcast solution found for 2-robot region")

    # Precompute exact pairwise broadcast distance tables for all pairs (i, j).
    pair_tables = [
        (i, j, *_pairwise_broadcast_distances(goals[i], nxts[i], goals[j], nxts[j]))
        for i in range(k)
        for j in range(i + 1, k)
    ]

    def heuristic(state: tuple[int, ...]) -> int:
        h = 0
        for i, j, dt, n2 in pair_tables:
            v = dt[state[i] * n2 + state[j]]
            if v > h:
                h = v
        return h

    h_start = heuristic(starts)
    if h_start >= INF:
        raise ValueError("Region is unsolvable in broadcast mode")

    pq_k: list[tuple[int, int, tuple[int, ...]]] = [(h_start, 0, starts)]
    best_k: dict[tuple[int, ...], int] = {starts: 0}
    while pq_k:
        _, g, st = heapq.heappop(pq_k)
        if g > best_k[st]:
            continue
        if st == goals:
            return g
        ng = g + 1
        for d in range(4):
            nst = tuple(nxts[i][st[i]][d] for i in range(k))
            if nst == st:
                continue
            if ng < best_k.get(nst, INF):
                nh = heuristic(nst)
                if nh < INF:
                    best_k[nst] = ng
                    heapq.heappush(pq_k, (ng + nh, ng, nst))
    raise ValueError("No broadcast solution found")


def part1(raw: str) -> int:
    """Multiply the minimum individual-robot instructions across all regions."""
    return prod(region_min_individual_steps(region) for region in parse(raw))


def part2(raw: str) -> int:
    """Multiply the minimum broadcast instructions across all regions."""
    return prod(region_min_broadcast_steps(region) for region in parse(raw))


EXAMPLE_INPUT = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    regions = parse(EXAMPLE_INPUT)
    assert [region_min_individual_steps(r) for r in regions] == [28, 36, 48]
    assert part1(EXAMPLE_INPUT) == 48384
    assert [region_min_broadcast_steps(r) for r in regions] == [21, 16, 34]
    assert part2(EXAMPLE_INPUT) == 21 * 16 * 34


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
