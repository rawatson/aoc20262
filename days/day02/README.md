# Day 02: Fulminating Farmland

- **Puzzle:** [Advent of Code 2026 — Day 2](https://adventofcode.com/2026/day/2)
- **Code:** [solution.py](solution.py)

## Overview

A robot traverses an infinite repeating 6-color waypoint track (`r, o, y, g, b, v`), starting at `r` (index `0`). Each instruction moves the robot strictly forward to the next waypoint of the specified color (`1..6` steps).

## Part 1 — Program Travel Distance

### Approach
Map the six colors to indices `0..5`. Starting from `cur = 0`, each target color `nxt` advances the robot by:

`step = ((nxt - cur - 1) % 6) + 1`

This handles wrap-around cleanly and yields `6` when `nxt == cur` (strictly forward movement). Accumulate `step` across all instructions in a single pass.

### Complexity
- **Time:** `O(N)`, where `N` is the number of instructions.
- **Space:** `O(1)` auxiliary space beyond the input string.

## Part 2 — Greedy Furthest-Step Rearrangement

### Approach
Because the program may be freely reordered under the rule "always choose the available color with the largest forward distance from the current waypoint":
1. Tally how many times each of the 6 colors appears (`counts[0..5]`).
2. Whenever the current color still has remaining instructions, picking it always gives the maximum possible step (`6`) and keeps the robot on the same color — so all copies of a color are consumed consecutively as a single block.
3. Repeatedly scan distances `d = 6, 5, 4, 3, 2, 1` to find the first color `nxt = (cur + d) % 6` with `counts[nxt] > 0`, add `d + 6 * (counts[nxt] - 1)` to the total, set `counts[nxt] = 0`, and advance `cur = nxt`.

### Edge Cases
- Works cleanly when the starting color `r` is absent from the program (`d = 6` skips `r` and selects the furthest available color from `r`).
- Handles empty input or inputs missing one or more colors without extra branches.

### Complexity
- **Time:** `O(N + K^2) = O(N)` where `K = 6` is the cycle length.
- **Space:** `O(K) = O(1)` for the 6-element frequency array.

## Verification

- **Example tests (`python3 aoc.py test 2`):** Passed (Part 1: `16`, `11`, `30`, `35`; Part 2: `32`, `33`, `55`, `103`, plus edge cases).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~0.04 ms`)
  - Part 2: Verified ⭐ (`~0.02 ms`)
