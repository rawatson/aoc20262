"""Advent of Code 2026 — Day 12: Unfathomable Workshop."""

from __future__ import annotations

import heapq
import re
from collections import deque
from typing import TypeAlias

RoomData: TypeAlias = tuple[list[str], list[str]]  # (recursive_grid, mundane_grid)
PortGraph: TypeAlias = dict[tuple[str, str], int]

SIDES: tuple[str, ...] = ("N", "E", "S", "W")
OPP: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
STEP_DIR: dict[str, tuple[int, int]] = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}
INF = 10**30

_RE_ROOM = re.compile(
    r'Room "([^"]+)":\s*\n\s*\n(.*?)\n\s*\n(.*?)(?=\n\s*\nRoom "|\Z)',
    re.DOTALL,
)


def parse(raw: str) -> dict[str, RoomData]:
    """Parse room schematics mapping room name -> (recursive_grid, mundane_grid)."""
    rooms: dict[str, RoomData] = {}
    for m in _RE_ROOM.finditer(raw):
        name = m.group(1)
        rec = [line.strip() for line in m.group(2).strip().splitlines() if line.strip()]
        mun = [line.strip() for line in m.group(3).strip().splitlines() if line.strip()]
        rooms[name] = (rec, mun)
    if not rooms:
        raise ValueError("No room definitions found")
    return rooms


def _mundane_port_graph(mun: list[str]) -> PortGraph:
    """Compute shortest distances between the 4 outer doorways (N, E, S, W) of a mundane room."""
    m = len(mun)
    doors: dict[str, tuple[int, int]] = {}
    for side, candidates in (
        ("N", [(0, c) for c in range(m) if mun[0][c] == "."]),
        ("S", [(m - 1, c) for c in range(m) if mun[m - 1][c] == "."]),
        ("W", [(r, 0) for r in range(m) if mun[r][0] == "."]),
        ("E", [(r, m - 1) for r in range(m) if mun[r][m - 1] == "."]),
    ):
        if len(candidates) != 1:
            raise ValueError(f"Expected 1 doorway on side {side}, found {candidates}")
        doors[side] = candidates[0]

    res: PortGraph = {}
    for s1, start in doors.items():
        dist = {start: 0}
        q: deque[tuple[int, int]] = deque([start])
        while q:
            r, c = q.popleft()
            d = dist[(r, c)] + 1
            for dr, dc in STEP_DIR.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < m and mun[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = d
                    q.append((nr, nc))
        for s2, end in doors.items():
            if s1 != s2 and end in dist:
                res[(s1, s2)] = dist[end]
    return res


def _expand_once(rooms: dict[str, RoomData], child_dp: dict[str, PortGraph]) -> dict[str, PortGraph]:
    """Lift each room's 4-port center-doorway distance table one recursion level up."""
    m = len(next(iter(rooms.values()))[0])
    mid = m // 2
    centers: dict[str, tuple[int, int, str]] = {
        "N": (0, mid, "N"),
        "S": (m - 1, mid, "S"),
        "W": (mid, 0, "W"),
        "E": (mid, m - 1, "E"),
    }

    # Build adjacency lists per room at child level for fast inner Dijkstra
    child_adj: dict[str, dict[str, list[tuple[str, int]]]] = {}
    for rname, pg in child_dp.items():
        adj: dict[str, list[tuple[str, int]]] = {s: [] for s in SIDES}
        for (s1, s2), w in pg.items():
            adj[s1].append((s2, w))
        child_adj[rname] = adj

    next_dp: dict[str, PortGraph] = {}
    for name, (rec, _) in rooms.items():
        res: PortGraph = {}
        for s1, start_node in centers.items():
            dist: dict[tuple[int, int, str], int] = {start_node: 0}
            pq: list[tuple[int, int, int, str]] = [(0, start_node[0], start_node[1], start_node[2])]
            while pq:
                d, r, c, side = heapq.heappop(pq)
                if d > dist[(r, c, side)]:
                    continue
                rm = rec[r][c]
                for s2, w in child_adj[rm][side]:
                    nd = d + w
                    v = (r, c, s2)
                    if nd < dist.get(v, INF):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, r, c, s2))
                dr, dc = STEP_DIR[side]
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < m:
                    opp = OPP[side]
                    v = (nr, nc, opp)
                    nd = d + 1
                    if nd < dist.get(v, INF):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, nr, nc, opp))
            for s2, end_node in centers.items():
                if s1 != s2 and end_node in dist:
                    res[(s1, s2)] = dist[end_node]
        next_dp[name] = res
    return next_dp


def shortest_crossing(raw: str, expansions: int, root: str = "T") -> int:
    """Fewest steps from leftmost column to rightmost column after `expansions` recursive steps.

    Level 0 is mundane mode; level 1 is deploying `root`'s recursive template in mundane mode
    (0 recursive expansions); level `1 + expansions` corresponds to `expansions` recursive
    expansions followed by mundane deployment.
    """
    rooms = parse(raw)
    dp: dict[str, PortGraph] = {name: _mundane_port_graph(mun) for name, (_, mun) in rooms.items()}
    prev_connectivity = {name: set(pg.keys()) for name, pg in dp.items()}

    for _lvl in range(1, expansions + 2):
        dp = _expand_once(rooms, dp)
        # Monotonicity invariant: each level's active center-port pairs are a subset of the previous level,
        # ensuring non-center outer ports (which had zero connections at level 1) remain disconnected forever.
        for name, pg in dp.items():
            cur_keys = set(pg.keys())
            if not cur_keys <= prev_connectivity[name]:
                raise ValueError(
                    f"Connectivity monotonicity broken for room {name!r}: {cur_keys - prev_connectivity[name]}"
                )
            prev_connectivity[name] = cur_keys

    ans = dp[root].get(("W", "E"))
    if ans is None:
        raise ValueError(f"No W->E crossing found for root room {root!r}")
    return ans


def part1(raw: str) -> int:
    """Fewest steps across room 'T' after 8 recursive expansions + mundane deployment."""
    return shortest_crossing(raw, expansions=8, root="T")


def part2(_raw: str) -> str:
    """Day 12 finale star (button-only submission once all 23 prior stars are collected)."""
    return "0"


EXAMPLE_INPUT = """
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    assert shortest_crossing(EXAMPLE_INPUT, expansions=0) == 40
    assert part1(EXAMPLE_INPUT) == 19472200


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
