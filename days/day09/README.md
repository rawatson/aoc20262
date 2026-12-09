# Day 09: Peaceful Parlor

- **Puzzle:** [Advent of Code 2026 — Day 9](https://adventofcode.com/2026/day/9)
- **Code:** [solution.py](solution.py)

## Overview

A `140 × 140` grid mainboard contains obstructions (`#`), known degree-2 trace tiles (`|`, `-`, `F`, `7`, `L`, `J`), and damaged traces (`.`). Every non-obstruction cell must connect to exactly two orthogonal neighbors; each resolved tile contributes `base_time * (1 + row + 1000 * col)` microseconds to the total print time.

## Part 1 — Local Degree-2 Constraint Propagation

### Approach
Model each non-obstruction cell's 4 orthogonal incident edges (`N, E, S, W`) as tri-state values (`-1` unknown, `0` absent, `1` present):
1. Initialize boundary edges and edges into `#` as `0`, and initialize all four edges of every undamaged tile according to its 2-direction bitmask.
2. Repeatedly pop affected cells from a work queue and apply the two local degree-2 forcing rules:
   - If `yes == 2`: force all remaining unknown incident edges to `0`.
   - If `yes + unknown == 2`: force all remaining unknown incident edges to `1`.
3. When propagation reaches a fixed point, every cell with all 4 edges determined maps directly to a unique trace tile via its 4-bit mask. Sum `base_time * (1 + r + 1000 * c)` over all resolved cells (resolving `16,906` of `18,992` non-obstruction cells on the full board).

> **Note:** Part 1 specifically scores only tiles deducible via local degree-2 propagation (verified cell-for-cell against the third worked example, which leaves tiles unresolved even where multi-step global lookahead could eliminate them).

### Complexity
- **Time:** `O(R * C)` — each grid edge transitions from `-1` to `0` or `1` at most once (~`25 ms`).
- **Space:** `O(R * C)` for cell IDs, neighbor tables, and directional edge states.

## Part 2 — Single Connected Circuit (Subtour Elimination)

### Approach
Adding the requirement that all `N` non-obstruction cells form **one single closed loop** introduces an `O(1)`-per-edge subtour-elimination rule on top of the exact same queue-driven propagator:
1. Maintain chain endpoints in two flat arrays `end[x]` (other endpoint of the open path ending at `x`) and `clen[x]` (vertex count of that path).
2. Whenever an edge `u -- v` is set to `1`:
   - If `end[u] == v`, the edge closes a cycle; accept only if `clen[u] == N`.
   - Otherwise merge the two open paths into a single path between `eu = end[u]` and `ev = end[v]` of length `new_len = clen[u] + clen[v]`.
   - **No-premature-loop forcing:** If `3 <= new_len < N` and `eu` and `ev` are orthogonally adjacent with an unknown edge between them, immediately force that edge to `0` (closing it would create a premature subtour).
3. After propagation converges, walk the resulting degree-2 graph from cell `0` to verify it visits all `N` cells in a single closed cycle.

On both worked examples and the full `18,992`-cell board, local degree-2 forcing plus no-premature-loop forcing resolves **100% of the board** without any backtracking.

### Edge Cases
- Checking `3 <= new_len < N` (rather than `new_len < N`) is essential: when a 2-cell chain (`new_len == 2`) is first formed by adding `u -- v`, `eu` and `ev` are `u` and `v` themselves, so their connecting edge is the chain edge rather than a closing shortcut.
- Explicitly verifying the final cycle visits all `N` cells catches any subtle disconnect or multi-loop configuration.

### Complexity
- **Time:** `O(R * C)` amortized — each edge is assigned at most once and each endpoint merge does `O(1)` work (~`33 ms` on `140 × 140`).
- **Space:** `O(R * C)` for edge states and endpoint arrays.

## Verification

- **Example tests (`python3 aoc.py test 9`):** Passed all 3 worked examples for both Part 1 (`290521`, `50104`, `1853455`) and Part 2 (`662985`, `50104`, `2663193`) with exact rendered-grid assertions.
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~25.6 ms`)
  - Part 2: Verified ⭐ (`~33.3 ms`)
