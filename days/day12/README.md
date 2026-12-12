# Day 12: Unfathomable Workshop

- **Puzzle:** [Advent of Code 2026 — Day 12](https://adventofcode.com/2026/day/12)
- **Code:** [solution.py](solution.py)

## Overview

A schematic defines `36` room types (`19 × 19` each), where every room has both a **recursive** grid (sub-room references) and a **mundane** maze grid (walls `#`, floors `.`, with a single center doorway on each of the four outer sides `N, E, S, W`). Starting from room `T`, performing `8` recursive expansions followed by mundane deployment creates a massive `19^10 × 19^10` (`~6.13 × 10^12` square) labyrinth.

## Part 1 — Shortest Crossing Across 8 Recursive Expansions

### Approach
Materializing a `19^10 × 19^10` grid is impossible, so we summarize every room type at each recursion depth `k = 0..9` by a compact **4-port distance graph** between its four outer center doorways `{N, E, S, W}`:

1. **Level `0` (mundane base case):** For each of the 36 room types, run BFS from its four outer doorways `(0, mid), (mid, M-1), (M-1, mid), (mid, 0)` to compute the shortest pairwise distances `D_0[room][(s1, s2)]`.
2. **Boundary-isolation invariant:** Checking all `4 * M` outer boundary ports of every room at level `1` confirms **zero** connections (neither cross-side nor same-side) involving any non-center doorway. Furthermore, at every expansion level `k`, each room's set of active center-port pairs is a monotone subset (`<=`) of level `k - 1` (verified at runtime). By induction, **only** the four center doorways of each room block can ever participate in a crossing at any depth `k >= 0`.
3. **Bottom-up lifting (`k = 1..9`):** At each level `k`, for each room `R`, build the `M × M` grid of sub-rooms using `D_{k-1}` as internal edge weights (with cost `1` to step between adjacent sub-room doorways) and run Dijkstra from the four outer center ports `(0, mid, N)`, `(mid, M-1, E)`, `(M-1, mid, S)`, `(mid, 0, W)` to compute `D_k[R]`.
4. **Answer:** `D_9['T'][('W', 'E')]` (`level 1` = `0` recursive expansions, `level 9` = `8` recursive expansions + mundane deployment).

### Complexity
- **Time:** `O(E_levels * R_types * 4 * M^2 log(M^2))` where `E_levels = 9`, `R_types = 36`, `M = 19` (~`245 ms` in pure Python).
- **Space:** `O(R_types * M^2)` for the per-level port tables and Dijkstra state.

## Part 2 — Finale Star

With all 23 prior stars collected across Days 1–11 and Day 12 Part 1, submitting the Day 12 finale button awards the 24th gold star and completes **Advent of Code 2026 (24 / 24 ⭐)**.

## Verification

- **Example tests (`python3 aoc.py test 12`):** Passed (`expansions=0 -> 40`, `expansions=8 -> 19472200`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~244 ms`)
  - Part 2: Verified ⭐ (24 / 24 stars complete!)
