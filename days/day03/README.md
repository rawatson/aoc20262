# Day 03: Foggy Forest

- **Puzzle:** [Advent of Code 2026 — Day 3](https://adventofcode.com/2026/day/3)
- **Code:** [solution.py](solution.py)

## Overview

Given a 2D grid of trees (`#`) and empty ground (`.`), count all sets of four trees forming the corners of a square — axis-aligned only in Part 1, and at any lattice rotation in Part 2.

## Part 1 — Axis-Aligned Squares

### Approach
Encode each row `r` as a Python integer bitmask `row_masks[r]` where bit `c` is `1` iff `(r, c)` contains a tree.

For each side length `d` (`1 <= d < min(R, C)`) and each top row `r` (`0 <= r < R - d`):
1. Compute `common = row_masks[r] & row_masks[r + d]`, marking columns that have trees on both top and bottom rows.
2. Count columns `c` where both bit `c` and bit `c + d` are set via `(common & (common >> d)).bit_count()`.

Using arbitrary-precision integer bit operations checks an entire row of candidate columns simultaneously.

### Complexity
- **Time:** `O(R * min(R, C) * (C / w))` bit-word operations (where `w` is machine word size); ~`0.9 ms` on a `141 × 141` grid.
- **Space:** `O(R * C / w)` for the row bitmasks.

## Part 2 — All Lattice Squares (Axis-Aligned & Rotated)

### Approach
Every lattice square has a unique lexicographically smallest corner `A = (r, c)` (smallest row, breaking ties by smallest column). Its two incident edges from `A` are uniquely parameterized by an integer vector `u = (dr, dc)` with `dr >= 0`, `dc >= 1` and its 90-degree clockwise perpendicular `v = (dc, -dr)`:

- `A = (r, c)`
- `B = (r + dr, c + dc)`
- `D = (r + dc, c - dr)`
- `C = (r + dr + dc, c + dc - dr)`

This bijection counts every square **exactly once** (no deduplication or division by 4 needed), with bounding-box span `span = dr + dc < min(R, C)`.

For each `(dr, dc)` and top row `r < R - span`, all valid columns `c` are counted in parallel with four bit-shifted row masks:
- `row_masks[r]`
- `row_masks[r + dr] >> dc` (automatically enforces `c + dc < C`)
- `row_masks[r + dc] << dr` (automatically enforces `c - dr >= 0`)
- `row_masks[r + span]` shifted right by `dc - dr` (or left by `dr - dc`)

Short-circuiting when the first two masks have zero intersection skips empty combinations quickly.

### Edge Cases
- Axis-aligned squares correspond to `dr = 0`, `dc = span`, handled in the fast path.
- Bit-shift alignment naturally constrains `c` to `[dr, C - 1 - dc]` without out-of-bounds false positives.
- Works equally well on sparse and 100%-dense grids (verified against the `7 × 7` all-trees example yielding `196`).

### Complexity
- **Time:** `O(R * min(R, C)^2 * (C / w))`; ~`44 ms` on a `141 × 141` grid.
- **Space:** `O(R * C / w)` for the row bitmasks.

## Verification

- **Example tests (`python3 aoc.py test 3`):** Passed all 10 Part 1 examples and all 8 Part 2 examples.
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~0.86 ms`)
  - Part 2: Verified ⭐ (`~44.5 ms`)
