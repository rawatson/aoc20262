# Day 04: Perilous Pier

- **Puzzle:** [Advent of Code 2026 — Day 4](https://adventofcode.com/2026/day/4)
- **Code:** [solution.py](solution.py)

## Overview

Given strings over a 6-color alphabet (`r, o, y, g, b, v`) with wildcard positions (`?`), find the shortest repeating instruction length (period `p >= 1`) that can generate each string while matching every known color.

## Part 1 — Per-Line Shortest Wildcard Period

### Approach
A candidate period `p` (`1 <= p <= N`) is valid for a barcode `s` if and only if every residue class `offset (mod p)` contains at most one distinct non-`?` color across indices `offset, offset + p, offset + 2p, ...`.

Note that checking only adjacent steps `s[i]` vs `s[i - p]` is insufficient when a wildcard sits between two conflicting known colors (e.g. `r?g` has conflict at `0` vs `2` for `p = 2`). Tracking the first non-`?` symbol seen per residue class handles arbitrary wildcard gaps cleanly.

Because each line in Part 1 is short (`N <= 8`), direct residue-class checking solves all 4,026 lines in ~`1.7 ms`.

### Complexity
- **Time:** `O(sum(L_i^2))` across all barcode lines.
- **Space:** `O(1)` auxiliary space per line.

## Part 2 — Single Concatenated Giant Barcode

### Approach
Removing all newlines yields a single barcode of length `N = 20,000`. Checking periods directly can degrade toward `O(N^2)` in the worst case, so we exploit a classic equivalence:

> A period `p` is **invalid** if and only if there exists a conflicting pair `(i, j)` with known colors `s[i] != s[j]` such that `p` divides `|j - i|`.

To find every conflict distance `d = |j - i|` in sub-quadratic time using only Python's standard library:
1. Order the present colors `c_0 < c_1 < ... < c_{k-1}` (`k <= 6`). Any unordered conflict pair `{i, j}` has one smaller color `c_a` and one larger color `c_b` (`a < b`).
2. For each `c_a` (`a = 0..k-2`), pack the reversed indicator array of `c_a` and the forward indicator array of `{c_b : b > a}` into little-endian byte arrays with lane width `W` bytes (`2^(8W) > N`, so `W = 2` for `N = 20,000`, guaranteeing zero carry between lanes).
3. Multiply the two big integers (`int.from_bytes * int.from_bytes`), leveraging CPython's sub-quadratic Karatsuba/Toom-Cook integer multiplication. Nonzero counts at lanes `(N - 1) + d` or `(N - 1) - d` mark `bad[d] = 1`.
4. Run a harmonic sieve: test `p = 1..N` and return the first `p` with no `bad[k * p] == 1` (`k >= 1`).

### Edge Cases
- All-wildcard or single-color barcodes immediately return period `1` (or `0` for empty input).
- Lane width `W = (N.bit_length() // 8) + 1` scales safely beyond `N = 65,535` without overflow.
- Alphabet colors are discovered dynamically rather than hard-coded.

### Complexity
- **Time:** `O((|Sigma| - 1) * M(N log N) + N log N)`, where `M(b)` is big-integer multiplication complexity (~`47 ms` for `N = 20,000`).
- **Space:** `O(N * W)` for the packed byte buffers and conflict distance array.

## Verification

- **Example tests (`python3 aoc.py test 4`):** Passed all Part 1 individual examples (`16` total), wildcard-gap edge case (`r?g -> 3`), and Part 2 concatenated example (`16`, verified against both direct and fast solvers).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~1.75 ms`)
  - Part 2: Verified ⭐ (`~47.5 ms`)
