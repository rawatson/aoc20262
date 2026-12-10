# Day 10: Icy Expanse

- **Puzzle:** [Advent of Code 2026 — Day 10](https://adventofcode.com/2026/day/10)
- **Code:** [solution.py](solution.py)

## Overview

Each input block describes a labyrinth region containing paths (`.`), walls/crystals (`#`), robots (`@`), and shelters (`S`). Inspecting the connected components reveals that every robot occupies its own isolated tree component containing exactly one shelter (so robots never collide). Both parts ask for the product of the minimum instruction counts across all regions.

## Part 1 — Individual Robot Navigation

### Approach
Because each robot lives in its own isolated connected component with a single shelter, individual robot moves are completely independent. For each region:
1. Decompose the grid into connected walkable components (`extract_components`) and build a compact transition table `nxt[u][d]` per component.
2. Run BFS from each shelter to compute exact shortest-path distance `d(start, goal)` for every robot in the region and sum them.
3. Return the product of the per-region sums.

### Complexity
- **Time:** `O(R * C)` across all regions (~`2.7 ms`).
- **Space:** `O(R * C)` for component indexing and BFS queues.

## Part 2 — Synchronized Broadcast Mode (Pairwise PDB A*)

### Approach
In broadcast mode, a single directional instruction (`U/D/L/R`) moves **every** robot in a region simultaneously (each robot moves if the adjacent cell is walkable, or stays put if blocked). All robots must stand on shelters simultaneously at the end.

The joint state space can be enormous (e.g., `12` robots × `17` cells = `17^12 ≈ 5.8 × 10^14` states in Region 2), so naive BFS is infeasible. We solve every region optimally with **A\*** using exact **admissible and consistent** pattern-database (PDB) heuristics:

1. **Multi-robot regions (`k >= 2`, compact components):**
   For every unordered pair `(i, j)` (`0 <= i < j < k`), precompute the exact joint broadcast distance table `D_{i,j}(u, v)` to `(goal_i, goal_j)` via a single **backward BFS** over reversed transitions (`rev[w][d] = {u : nxt[u][d] == w}`).
   Use the max-pairwise heuristic:
   `h2(s) = max_{i < j} D_{i,j}(s[i], s[j])`
   Because any valid `k`-robot broadcast plan also solves every pair `(i, j)`, `h2` is provably admissible and consistent, pruning the `5.8 × 10^14`-state 12-robot region down to just **501 A\* node expansions** (`~12 ms`).
2. **Large 2-robot regions (`n1 * n2 > 50,000`, e.g., Region 5 with `1,151` cells each):**
   Avoid constructing the full `n1 × n2` reverse table and run forward A\* directly with the single-robot lower bound `h1(u, v) = max(d1[u], d2[v])`, which solves Region 5 optimally in `~135 ms`.

### Edge Cases
- Self-loop transitions (where every robot is blocked by a wall and `nst == st`) are skipped immediately.
- States where any pairwise PDB entry is unreachable (`INF`) are pruned immediately during expansion.
- Explicitly asserts each isolated component contains exactly one `@` and one `S`.

### Complexity
- **Precomputation:** `O(k^2 * m^2)` for `k` components of size `m` (`~35 ms` total across Regions 1–4).
- **Search:** Exact optimal A\* expansion count is tiny in practice (`125`, `501`, `168`, `690` pops for Regions 1–4; `~167 ms` total across all 5 regions).

## Verification

- **Example tests (`python3 aoc.py test 10`):** Passed Part 1 (`[28, 36, 48]`, product `48384`) and Part 2 (`[21, 16, 34]`, product `11424`).
- **Site validation (`adventofcode.com`):**
  - Part 1: Verified ⭐ (`~2.69 ms`)
  - Part 2: Verified ⭐ (`~167.5 ms`)
