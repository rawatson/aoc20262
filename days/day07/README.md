# Day 07: Lava Flows

- **Puzzle:** [Advent of Code 2026 — Day 7](https://adventofcode.com/2026/day/7)
- **Code:** [solution.py](solution.py)

## Overview

A list of 2D coordinate relationships defines a system of linear equations over named points:
- Absolute coordinates: `A = (x, y)`
- Relative offset: `Y - X = (dx, dy)`
- Midpoint constraint: `2Z - X - Y = (0, 0)`

Because `x` and `y` share the exact same left-hand-side coefficient matrix and never couple with each other, both coordinates can be solved simultaneously in a single augmented linear system.

## Part 1 — Locating `SHOVEL`

### Approach
Run iterative **bidirectional constraint propagation** starting from all `at` rules:
- For `Y - X = (dx, dy)`, knowing either endpoint immediately determines the other.
- For `2Z = X + Y`, knowing any two of `{X, Y, Z}` determines the third.

Using exact `fractions.Fraction` arithmetic avoids floating-point rounding drift during midpoint halving. Propagation resolves `SHOVEL` directly in ~`1.2 ms`.

### Complexity
- **Time:** `O(R * D)` where `R` is the number of rules and `D` is the propagation depth (~`1.2 ms`).
- **Space:** `O(V + R)` for known coordinates and parsed rules.

## Part 2 — Locating `X` in an Underdetermined Coupled System

### Approach
Unlike `SHOVEL`, `X` lies inside a coupled linear component (`628` remaining variables and `525` equations after propagation — globally underdetermined with `103` free variables, yet `X` itself is uniquely determined).

To isolate `X` quickly and exactly using only Python's standard library:
1. Substitute all propagation-solved variables into the remaining equations and extract the connected component containing `X`.
2. **Leaf peeling:** Iteratively remove any non-target variable that appears in only a single active equation (along with its equation), since such a variable acts as a free sink and cannot constrain any other variable.
3. **Sparse exact RREF:** Represent each equation as a sparse `{col: Fraction}` dict paired with `(rhs_x, rhs_y)` and maintain an inverted `col -> rows` index. Eliminate non-target variables first in ascending column-degree order (Markowitz-style heuristic, selecting the sparsest pivot row) and exit as soon as `X` is isolated in a singleton pivot row.

### Edge Cases
- Globally underdetermined components: full RREF (or isolating `X`'s pivot row after eliminating all other variables) cleanly extracts `X` even when unrelated variables remain free, while explicitly erroring if `X` depends on any free variable.
- Exact `Fraction` arithmetic guarantees no precision loss across multi-step elimination and verifies integer denominators before formatting `x,y`.

### Complexity
- **Time:** `O(V + R)` for propagation and peeling, plus sparse Gaussian elimination over the reduced core (~`9.4 ms` total).
- **Space:** `O(V + nnz)` for the sparse matrix representation.

## Verification

- **Example tests (`python3 aoc.py test 7`):** Passed (Part 1 worked example `10185,13797` and a coupled linear-system unit test with free variables `15,30`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~1.22 ms`)
  - Part 2: Verified ⭐ (`~9.41 ms`)
