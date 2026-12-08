# Day 08: Word Pass

- **Puzzle:** [Advent of Code 2026 — Day 8](https://adventofcode.com/2026/day/8)
- **Code:** [solution.py](solution.py)

## Overview

Starting from a short seed string of length `L_0`, step `N >= 1` appends the 1-indexed slice `[N .. 2N - 1]` **reversed** to the end of the string. Both parts ask for a substring of length `K` starting at a 1-indexed position `P` (`P ~ 10^3` in Part 1, `P ~ 10^14` in Part 2).

## Part 1 & Part 2 — Backward Index Tracing in `O(log log P)`

### Approach
Rather than materializing the extended string (impossible at `P ~ 10^14`), we trace each target 1-indexed position `p` backward until `p <= L_0`:

1. **String length after step `N`:**
   Because step `N` appends `N` characters, the cumulative length after step `N` is:
   `L_N = L_0 + N * (N + 1) / 2`.
2. **Locating the creating step `N`:**
   For `p > L_0`, let `rem = p - L_0`. The step `N` that appended position `p` is the smallest integer `N >= 1` satisfying `N * (N + 1) // 2 >= rem`. We compute `N` with exact integer arithmetic using `math.isqrt(8 * rem)` plus tiny integer adjustments, avoiding floating-point precision loss at `10^14+`.
3. **Inverting the reversed copy:**
   Position `p` sits at offset `k = p - L_{N-1}` (`1 <= k <= N`) inside the block appended at step `N`. Because that block is the reverse of `[N .. 2N - 1]`, it came directly from:
   `p' = 2 * N - k`.
4. **Super-exponential convergence:**
   Since `N ≈ sqrt(2p)` and `p' < 2N ≈ 2 * sqrt(2p)`, every iteration takes a square root of `p`. Even at `p ≈ 10^14`, `p` reaches `<= L_0` in ~5 iterations (`~30 µs` for a 16-character password).

Part 1 evaluates `[start .. start + length - 1]`; Part 2 simply adds `10^14` to `start` using the exact same `extract_password` function.

### Edge Cases
- Exact `math.isqrt` integer-inequality adjustment prevents rounding errors when `8 * rem` exceeds IEEE-754 double precision (`2^53`).
- Verified exhaustively against direct string simulation across all positions `1..200` on the example seed.

### Complexity
- **Time:** `O(K * log log P)` for a password of length `K` at start position `P` (`~20 µs` for Part 1, `~35 µs` for Part 2).
- **Space:** `O(K)` for the output password string.

## Verification

- **Example tests (`python3 aoc.py test 8`):** Passed (Part 1: `dceacbed`, Part 2: `edebcaac`, plus exhaustive 1..200 agreement with direct simulation).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~20 µs`)
  - Part 2: Verified ⭐ (`~37 µs`)
