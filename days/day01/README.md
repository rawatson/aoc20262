# Day 01: Dusty Shed

- **Puzzle:** [Advent of Code 2026 — Day 1](https://adventofcode.com/2026/day/1)
- **Code:** [solution.py](solution.py)

## Overview

Given a newline-separated list of integer container IDs, both parts ask for the product of the top-`k` (`k = 3`) extreme IDs by occurrence frequency.

## Part 1 — Three Most Common IDs

### Approach
1. Parse each non-empty line into an integer ID.
2. Build a frequency map with `collections.Counter`.
3. Select the 3 IDs with the highest counts using `heapq.nlargest(3, counts, key=counts.__getitem__)` and return their product via `math.prod`.

### Complexity
- **Time:** `O(N + U log 3) = O(N)`, where `N` is the number of entries and `U` is the number of unique IDs.
- **Space:** `O(U)` for the frequency counter.

## Part 2 — Three Least Common IDs

### Approach
1. Reuse the same parsing and `collections.Counter` frequency tally from Part 1.
2. Select the 3 IDs with the lowest counts using `heapq.nsmallest(3, counts, key=counts.__getitem__)` and return their product via `math.prod`.

### Complexity
- **Time:** `O(N + U log 3) = O(N)`
- **Space:** `O(U)`

## Verification

- **Example tests (`python3 aoc.py test 1`):** Passed (Part 1 = `186276`, Part 2 = `193050`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~0.23 ms`)
  - Part 2: Verified ⭐ (`~0.18 ms`)
