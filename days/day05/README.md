# Day 05: Rhythmic Factory

- **Puzzle:** [Advent of Code 2026 — Day 5](https://adventofcode.com/2026/day/5)
- **Code:** [solution.py](solution.py)

## Overview

Starting from `0` on a digital display, each button applies a deterministic integer transformation (append digits, multiply, floor-divide, digit substitution, decimal-to-octal reinterpretation, or backspace). Both parts ask for the sum of all distinct reachable display values.

## Part 1 — Reachable Within 3 Presses

### Approach
1. Parse each bracketed button specification into a pure state-transition function `int -> int`.
2. Run a breadth-first search (BFS) from `0` for `3` layers, expanding only newly discovered values at each step.
3. Return the sum of the visited set.

### Complexity
- **Time:** `O(B^D)` worst-case for `B` buttons and depth `D = 3` (even smaller after deduplication; `< 0.1 ms`).
- **Space:** `O(|V|)` for the visited set of reachable states.

## Part 2 — All Reachable 4-Digit Values

### Approach
With the screen capped at four decimal digits (`0..9999`), any transition producing a value `> 9999` is ignored (leaves the current state unchanged). The entire reachable state graph has at most `M = 10,000` vertices.

Run an unbounded BFS from `0` that skips transitions exceeding `9999`, collecting all reachable integers into a `set` and summing them.

### Edge Cases
- Appending digits when the display shows `0` replaces `0` rather than creating a leading zero.
- Backspace on a single-digit value (`v < 10`) yields `0` via `v // 10`.
- Digit substitution (`A->B`) operates on the decimal string representation and parses back to `int`, naturally handling `0->B` and stripping any resulting leading zeros.
- Octal conversion (`oct`) converts `v` to octal digits (`format(v, "o")`) and parses those digits back in base 10; values `>= 4096` produce 5+ octal digits (`>= 10000`) and are blocked by the 4-digit cap.

### Complexity
- **Time:** `O(M * B)` where `M <= 10,000` states and `B` is the number of buttons (~`6.4 ms`).
- **Space:** `O(M)` for the visited set and BFS queue.

## Verification

- **Example tests (`python3 aoc.py test 5`):** Passed (exact 22-value Part 1 set summing to `4268`, and Part 2 sum `35332647`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~0.06 ms`)
  - Part 2: Verified ⭐ (`~6.47 ms`)
