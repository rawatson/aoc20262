# Day 06: Obscured Airfield

- **Puzzle:** [Advent of Code 2026 — Day 6](https://adventofcode.com/2026/day/6)
- **Code:** [solution.py](solution.py)

## Overview

Given an undirected adjacency list of an `N × N` orthogonal grid graph (`41 × 41` for the full input), reconstruct the 2D grid layout to identify its center node (Part 1) and align it to global coordinates using three anchor nodes (Part 2).

## Part 1 — Center of the Unfolded Grid

### Approach
In any `N × N` grid graph (`N >= 2`), vertex degrees uniquely classify positions:
- 4 corners have degree `2`,
- `4(N - 2)` border non-corners have degree `3`,
- `(N - 2)^2` interior nodes have degree `4`.

We unfold the grid deterministically in linear time:
1. Place any degree-`2` corner at `(0, 0)` and one of its neighbors at `(0, 1)`.
2. Walk along the top border `(0, 2..N-1)` by repeatedly picking the unique unvisited neighbor with degree `<= 3`.
3. For each subsequent row `r = 1..N-1`:
   - `(r, 0)` is the unique unvisited neighbor of `(r - 1, 0)`.
   - Each interior/right cell `(r, c)` (`c >= 1`) is the unique unvisited common neighbor of `(r - 1, c)` and `(r, c - 1)`.
4. Return `grid[N // 2][N // 2]`. (The center is invariant under all rotations and reflections.)

### Complexity
- **Time:** `O(V)` where `V = N^2` (each vertex has degree `<= 4`; ~`1.4 ms` for `V = 1,681`).
- **Space:** `O(V)` for the adjacency map and reconstructed grid.

## Part 2 — Orienting the Grid via Anchor Coordinates

### Approach
Our unfolded grid is unique up to the 8 orthogonal symmetries of the square (the dihedral group `D4`: 4 rotations × 2 reflections) plus an integer translation `(tx, ty)`.

Given three non-collinear anchor lights (`1`, `2`, `3`) with target `(x, y)` coordinates:
1. Build an inverse lookup `pos[id] = (r, c)` from the unfolded grid.
2. Test all 8 `D4` linear maps `(a, b, d, e)`: solve `(tx, ty)` from the first anchor, and verify that the remaining two anchors map exactly to their target coordinates.
3. Assert a unique match, then apply that rigid transform to the target light ID (`2026`) and format as `x,y`.

### Edge Cases
- Because the grid can be reconstructed in any of 8 valid orientations, testing all of `D4` ensures orientation-independence regardless of which corner or edge direction was chosen during unfolding.
- Asserting uniqueness at every grid-fill step and during `D4` matching immediately catches malformed or ambiguous graphs.

### Complexity
- **Time:** `O(V)` (reconstructing the grid dominates; checking all 8 symmetries takes `O(1)` time; ~`1.5 ms` total).
- **Space:** `O(V)` for the coordinate lookup table.

## Verification

- **Example tests (`python3 aoc.py test 6`):** Passed (Part 1 center `6`; Part 2 aligned light `7` at `(12, 22)`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~1.36 ms`)
  - Part 2: Verified ⭐ (`~1.47 ms`)
