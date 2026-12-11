# Day 11: Sprawling Warehouse

- **Puzzle:** [Advent of Code 2026 — Day 11](https://adventofcode.com/2026/day/11)
- **Code:** [solution.py](solution.py)

## Overview

A single-accumulator (`acc`) program consists of `151` sequential piecewise-affine integer transformations:
- `acc = acc + X` (translation) or `acc = X - acc` (reflection),
- optionally guarded by `if acc < Y` or `if acc > Y`.

## Part 1 — Forward Evaluation

### Approach
Parse each line into a typed `Instruction(kind, x, cond_op, cond_y)` and execute all instructions sequentially from `acc = 2026`.

### Complexity
- **Time:** `O(L)` for `L = 151` instructions (~`0.10 ms`).
- **Space:** `O(L)` for the parsed instruction list.

## Part 2 — Exact Backward Preimage Interval Propagation

### Approach
To count every integer `a ∈ Z` (including negative values) whose program output equals `2026`, we compute the exact preimage set `f^{-1}({2026})` by stepping **backward** through the instructions while maintaining a sorted list of disjoint closed integer intervals `[lo, hi]`:

1. Start from `ivs = [(2026, 2026)]`.
2. For each instruction in reverse order:
   - **Unconditional `acc + X`:** map `[lo, hi] -> [lo - X, hi - X]` (already sorted & disjoint).
   - **Unconditional `X - acc`:** map `[lo, hi] -> [X - hi, X - lo]` in reversed list order (preserves sorted order without sorting).
   - **Conditional (`if acc < Y` or `if acc > Y`):** every target interval `[lo, hi]` splits into up to two preimage branches:
     - the **taken branch** (invert the affine map, then intersect with `(-inf, Y - 1]` or `[Y + 1, +inf)`), and
     - the **not-taken branch** (intersect `[lo, hi]` directly with `[Y, +inf)` or `(-inf, Y]`).
   - Coalesce overlapping and adjacent (`next_lo <= cur_hi + 1`) intervals after each conditional step.
3. Because every branch has slope `±1`, the preimage of a bounded set is always a finite union of bounded closed intervals; the final answer is simply `sum(hi - lo + 1 for lo, hi in ivs)`.

Across all `151` instructions, coalescing keeps the active set compact (`97,012` final disjoint intervals covering `151,371,638,198,060` integers) and completes in ~`65–74 ms`.

### Edge Cases
- Adjacent intervals (`hi + 1 == next_lo`) are merged alongside overlapping ones to minimize interval count.
- Strict inequalities `< Y` and `> Y` map cleanly to integer half-lines `<= Y - 1` / `>= Y` and `>= Y + 1` / `<= Y`.
- Spot-checked 201 intervals across the full result by running the program forward on interior points (`== 2026`) and adjacent exterior points (`lo - 1`, `hi + 1`, `!= 2026`).

### Complexity
- **Time:** `O(sum_t M_t log M_t)` where `M_t` is the number of disjoint intervals at reverse step `t` (~`65–74 ms`).
- **Space:** `O(max_t M_t)` for the interval list.

## Verification

- **Example tests (`python3 aoc.py test 11`):** Passed Part 1 (`3545`) and Part 2 (`40`, verifying the exact 40-element preimage list).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~0.10 ms`)
  - Part 2: Verified ⭐ (`~65 ms`)
