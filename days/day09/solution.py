"""Advent of Code 2026 — Day 09: Peaceful Parlor."""

from __future__ import annotations

from collections import deque

# Orthogonal directions: 0=N, 1=E, 2=S, 3=W
DIRS: tuple[tuple[int, int], ...] = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPP: tuple[int, ...] = (2, 3, 0, 1)

TILE_TO_MASK: dict[str, int] = {
    "|": (1 << 0) | (1 << 2),
    "-": (1 << 1) | (1 << 3),
    "F": (1 << 2) | (1 << 1),
    "7": (1 << 2) | (1 << 3),
    "L": (1 << 0) | (1 << 1),
    "J": (1 << 0) | (1 << 3),
}
MASK_TO_TILE: dict[int, str] = {v: k for k, v in TILE_TO_MASK.items()}

BASE_TIME: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def parse(raw: str) -> list[str]:
    """Return non-empty board rows."""
    return [line.strip() for line in raw.strip().splitlines() if line.strip()]


def solve_board(grid: list[str], single_loop: bool) -> tuple[list[str], int]:
    """Propagate degree-2 constraints (and optional no-subtour constraint for single loop).

    Returns (rendered_grid, total_print_time_microseconds).
    """
    rows, cols = len(grid), len(grid[0])
    cell_id = [[-1] * cols for _ in range(rows)]
    coords: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                cell_id[r][c] = len(coords)
                coords.append((r, c))

    n = len(coords)
    if n == 0:
        return grid[:], 0

    nbr = [[-1, -1, -1, -1] for _ in range(n)]
    for u, (r, c) in enumerate(coords):
        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and cell_id[nr][nc] != -1:
                nbr[u][d] = cell_id[nr][nc]

    # Per-cell directional edge state: -1 unknown, 0 absent, 1 present
    state = [[-1, -1, -1, -1] for _ in range(n)]
    # Chain endpoint tracking for single-loop subtour elimination:
    # For each chain endpoint x, end[x] = other endpoint, clen[x] = vertex count in chain.
    end = list(range(n))
    clen = [1] * n

    queue: deque[int] = deque()
    in_queue = bytearray(n)

    def enqueue(u: int) -> None:
        if not in_queue[u]:
            in_queue[u] = 1
            queue.append(u)

    def set_edge(u: int, d: int, val: int) -> bool:
        cur = state[u][d]
        if cur != -1:
            return cur == val
        v = nbr[u][d]
        state[u][d] = val
        enqueue(u)
        if v != -1:
            opp_val = state[v][OPP[d]]
            if opp_val != -1 and opp_val != val:
                return False
            state[v][OPP[d]] = val
            enqueue(v)

            if single_loop and val == 1:
                eu, ev = end[u], end[v]
                if eu == v:
                    # Closing a cycle: only valid when it spans all n non-obstacle cells.
                    if clen[u] < n:
                        return False
                else:
                    new_len = clen[u] + clen[v]
                    end[eu] = ev
                    end[ev] = eu
                    clen[eu] = new_len
                    clen[ev] = new_len
                    # Forbid closing edge between the two new chain endpoints if length in [3, n-1].
                    if 3 <= new_len < n:
                        for dd in range(4):
                            if nbr[eu][dd] == ev:
                                if state[eu][dd] == 1:
                                    return False
                                if state[eu][dd] == -1:
                                    if not set_edge(eu, dd, 0):
                                        return False
                                break
        return True

    # Initialize grid boundaries, obstructions, and undamaged tiles.
    for u, (r, c) in enumerate(coords):
        for d in range(4):
            if nbr[u][d] == -1:
                if not set_edge(u, d, 0):
                    raise ValueError(f"Boundary conflict at {(r, c)}")
        ch = grid[r][c]
        if ch in TILE_TO_MASK:
            mask = TILE_TO_MASK[ch]
            for d in range(4):
                if not set_edge(u, d, 1 if (mask & (1 << d)) else 0):
                    raise ValueError(f"Initial tile conflict at {(r, c)} ({ch})")

    # Propagate forced edges to fixed point.
    while queue:
        u = queue.popleft()
        in_queue[u] = 0
        cell = state[u]
        yes = 0
        unk_dirs: list[int] = []
        for d in range(4):
            val = cell[d]
            if val == 1:
                yes += 1
            elif val == -1:
                unk_dirs.append(d)

        if yes > 2 or yes + len(unk_dirs) < 2:
            raise ValueError(f"Degree contradiction at {coords[u]}: {cell}")
        if not unk_dirs:
            continue
        if yes == 2:
            for d in unk_dirs:
                if not set_edge(u, d, 0):
                    raise ValueError(f"Contradiction forbidding edge at {coords[u]} dir {d}")
        elif yes + len(unk_dirs) == 2:
            for d in unk_dirs:
                if not set_edge(u, d, 1):
                    raise ValueError(f"Contradiction requiring edge at {coords[u]} dir {d}")

    if single_loop:
        # Verify complete resolution and single connected Hamiltonian cycle.
        if any(-1 in cell for cell in state):
            remaining = sum(1 for cell in state if -1 in cell)
            raise ValueError(f"Board not fully resolved by propagation ({remaining} unknown cells left)")
        visited = bytearray(n)
        curr = 0
        prev = -1
        steps = 0
        while not visited[curr]:
            visited[curr] = 1
            steps += 1
            next_nodes = [nbr[curr][d] for d in range(4) if state[curr][d] == 1]
            if len(next_nodes) != 2:
                raise ValueError(f"Invalid degree at {coords[curr]}")
            nxt = next_nodes[0] if next_nodes[0] != prev else next_nodes[1]
            prev, curr = curr, nxt
        if steps != n or curr != 0:
            raise ValueError(f"Circuit is not a single full loop (visited {steps}/{n})")

    # Render board and compute microsecond print time.
    out_chars = [list(row) for row in grid]
    total_time = 0
    for u, (r, c) in enumerate(coords):
        cell = state[u]
        if -1 not in cell:
            mask = (
                (cell[0] << 0)
                | (cell[1] << 1)
                | (cell[2] << 2)
                | (cell[3] << 3)
            )
            ch = MASK_TO_TILE[mask]
            out_chars[r][c] = ch
            total_time += BASE_TIME[ch] * (1 + r + 1000 * c)
        else:
            out_chars[r][c] = "."

    return ["".join(row) for row in out_chars], total_time


def part1(raw: str) -> int:
    """Print time of all undamaged + locally deducible traces."""
    _, score = solve_board(parse(raw), single_loop=False)
    return score


def part2(raw: str) -> int:
    """Print time of the fully repaired single-loop mainboard."""
    _, score = solve_board(parse(raw), single_loop=True)
    return score


EXAMPLE_1 = """
...#..
......
F...F.
L..7..
......
...#..
""".strip("\n")

EXAMPLE_1_P1 = """
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
""".strip("\n")

EXAMPLE_1_P2 = """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
""".strip("\n")

EXAMPLE_2 = """
F-7
|#|
L-J
""".strip("\n")

EXAMPLE_3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip("\n")

EXAMPLE_3_P1 = """
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
""".strip("\n")

EXAMPLE_3_P2 = """
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
""".strip("\n")


def test_examples() -> None:
    """Verify against all Part 1 and Part 2 worked examples."""
    for sample, exp_grid, exp_score in (
        (EXAMPLE_1, EXAMPLE_1_P1, 290521),
        (EXAMPLE_2, EXAMPLE_2, 50104),
        (EXAMPLE_3, EXAMPLE_3_P1, 1853455),
    ):
        rendered, score = solve_board(parse(sample), single_loop=False)
        assert "\n".join(rendered) == exp_grid
        assert score == exp_score
        assert part1(sample) == exp_score

    for sample, exp_grid, exp_score in (
        (EXAMPLE_1, EXAMPLE_1_P2, 662985),
        (EXAMPLE_2, EXAMPLE_2, 50104),
        (EXAMPLE_3, EXAMPLE_3_P2, 2663193),
    ):
        rendered, score = solve_board(parse(sample), single_loop=True)
        assert "\n".join(rendered) == exp_grid
        assert score == exp_score
        assert part2(sample) == exp_score


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
