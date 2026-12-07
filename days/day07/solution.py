"""Advent of Code 2026 — Day 07: Lava Flows."""

from __future__ import annotations

import re
from collections import defaultdict, deque
from fractions import Fraction
from typing import TypeAlias

Coord: TypeAlias = tuple[Fraction, Fraction]
Rule: TypeAlias = tuple

_RE_AT = re.compile(r"^([A-Z]+) is at ([+-]?\d+),([+-]?\d+)$")
_RE_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
_RE_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(raw: str) -> list[Rule]:
    """Parse location instruction rules."""
    rules: list[Rule] = []
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := _RE_AT.match(line):
            rules.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := _RE_FROM.match(line):
            rules.append(("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := _RE_BETWEEN.match(line):
            rules.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return rules


def propagate(rules: list[Rule]) -> dict[str, Coord]:
    """Iteratively deduce directly solvable coordinates via bidirectional propagation."""
    known: dict[str, Coord] = {}

    def assign(name: str, val: Coord) -> bool:
        if name in known:
            if known[name] != val:
                raise ValueError(f"Conflicting coordinates for {name}: {known[name]} vs {val}")
            return False
        known[name] = val
        return True

    for rule in rules:
        if rule[0] == "at":
            _, name, x, y = rule
            assign(name, (Fraction(x), Fraction(y)))

    changed = True
    while changed:
        changed = False
        for rule in rules:
            kind = rule[0]
            if kind == "from":
                _, dst, dx, dy, src = rule
                if src in known and dst not in known:
                    sx, sy = known[src]
                    changed |= assign(dst, (sx + dx, sy + dy))
                elif dst in known and src not in known:
                    dx_val, dy_val = known[dst]
                    changed |= assign(src, (dx_val - dx, dy_val - dy))
            elif kind == "between":
                _, mid, a, b = rule
                if a in known and b in known and mid not in known:
                    ax, ay = known[a]
                    bx, by = known[b]
                    changed |= assign(mid, ((ax + bx) / 2, (ay + by) / 2))
                elif mid in known and a in known and b not in known:
                    mx, my = known[mid]
                    ax, ay = known[a]
                    changed |= assign(b, (2 * mx - ax, 2 * my - ay))
                elif mid in known and b in known and a not in known:
                    mx, my = known[mid]
                    bx, by = known[b]
                    changed |= assign(a, (2 * mx - bx, 2 * my - by))
    return known


def _solve_linear_target(rules: list[Rule], known: dict[str, Coord], target: str) -> Coord:
    """Solve for `target` in the remaining linear system via sparse exact-Fraction RREF."""
    if target in known:
        return known[target]

    # Build remaining linear equations: sum(coeff * var) = (rx, ry)
    rem_eqs: list[tuple[dict[str, Fraction], Fraction, Fraction]] = []
    for rule in rules:
        kind = rule[0]
        if kind == "at":
            continue
        coeffs: dict[str, Fraction] = defaultdict(Fraction)
        rx = Fraction(0)
        ry = Fraction(0)
        if kind == "from":
            _, dst, dx, dy, src = rule
            if dst in known and src in known:
                continue
            rx, ry = Fraction(dx), Fraction(dy)
            if dst in known:
                rx -= known[dst][0]
                ry -= known[dst][1]
            else:
                coeffs[dst] += 1
            if src in known:
                rx += known[src][0]
                ry += known[src][1]
            else:
                coeffs[src] -= 1
        elif kind == "between":
            _, mid, a, b = rule
            if mid in known and a in known and b in known:
                continue
            for name, c in ((mid, 2), (a, -1), (b, -1)):
                if name in known:
                    rx -= c * known[name][0]
                    ry -= c * known[name][1]
                else:
                    coeffs[name] += c
        cleaned = {k: v for k, v in coeffs.items() if v != 0}
        if cleaned:
            rem_eqs.append((cleaned, rx, ry))

    # Extract connected component containing `target`
    var_to_eqs: dict[str, list[int]] = defaultdict(list)
    for idx, (coeffs, _, _) in enumerate(rem_eqs):
        for v in coeffs:
            var_to_eqs[v].append(idx)

    if target not in var_to_eqs:
        raise ValueError(f"Target {target!r} has no equations in system")

    comp_vars: set[str] = {target}
    comp_eq_idxs: set[int] = set()
    queue: deque[str] = deque([target])
    while queue:
        v = queue.popleft()
        for ei in var_to_eqs[v]:
            if ei not in comp_eq_idxs:
                comp_eq_idxs.add(ei)
                for nv in rem_eqs[ei][0]:
                    if nv not in comp_vars:
                        comp_vars.add(nv)
                        queue.append(nv)

    # Peel non-target variables that appear in only 1 active equation (they cannot constrain others).
    active_eqs: dict[int, tuple[dict[str, Fraction], Fraction, Fraction]] = {
        ei: rem_eqs[ei] for ei in comp_eq_idxs
    }
    var_eq_sets: dict[str, set[int]] = defaultdict(set)
    for ei, (coeffs, _, _) in active_eqs.items():
        for v in coeffs:
            var_eq_sets[v].add(ei)

    peel_q: deque[str] = deque(
        v for v, eqs in var_eq_sets.items() if v != target and len(eqs) == 1
    )
    while peel_q:
        v = peel_q.popleft()
        eqs = var_eq_sets.get(v)
        if not eqs or len(eqs) != 1:
            continue
        ei = next(iter(eqs))
        coeffs, _, _ = active_eqs.pop(ei)
        for u in coeffs:
            var_eq_sets[u].discard(ei)
            if u != target and len(var_eq_sets[u]) == 1:
                peel_q.append(u)

    # Sparse exact Gaussian elimination (RREF) over remaining equations.
    # Place `target` last so any elimination eliminates other variables first if needed,
    # while full RREF isolates `target` cleanly regardless of variable order.
    rem_vars = sorted(v for v, eqs in var_eq_sets.items() if eqs)
    vidx = {v: i for i, v in enumerate(rem_vars)}
    t_col = vidx[target]

    # Each row: (sparse dict col -> Fraction, rhs_x, rhs_y)
    rows: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []
    for coeffs, rx, ry in active_eqs.values():
        rows.append(({vidx[v]: c for v, c in coeffs.items()}, rx, ry))

    # Maintain inverted column -> row indices for fast sparse elimination
    col_rows: dict[int, set[int]] = defaultdict(set)
    for r_i, (r_dict, _, _) in enumerate(rows):
        for c in r_dict:
            col_rows[c].add(r_i)

    used_rows: set[int] = set()
    pivot_row_for_col: dict[int, int] = {}

    # Eliminate columns in order of fewest row occurrences (Markowitz heuristic) for minimal fill-in,
    # keeping target column for last so non-target pivots stay maximally sparse.
    col_order = [c for c in range(len(rem_vars)) if c != t_col]
    col_order.sort(key=lambda c: len(col_rows[c]))
    col_order.append(t_col)

    for col in col_order:
        candidates = [r_i for r_i in col_rows[col] if r_i not in used_rows]
        if not candidates:
            continue
        # Pick sparsest pivot row
        piv = min(candidates, key=lambda r_i: len(rows[r_i][0]))
        used_rows.add(piv)
        pivot_row_for_col[col] = piv

        p_dict, p_rx, p_ry = rows[piv]
        pv = p_dict[col]
        if pv != 1:
            p_dict = {c: v / pv for c, v in p_dict.items()}
            p_rx /= pv
            p_ry /= pv
            rows[piv] = (p_dict, p_rx, p_ry)

        # Eliminate `col` from all other rows containing it
        others = [r_i for r_i in list(col_rows[col]) if r_i != piv]
        for r_i in others:
            r_dict, r_rx, r_ry = rows[r_i]
            factor = r_dict[col]
            for c, p_val in p_dict.items():
                new_val = r_dict.get(c, Fraction(0)) - factor * p_val
                if new_val == 0:
                    if c in r_dict:
                        del r_dict[c]
                        col_rows[c].discard(r_i)
                else:
                    if c not in r_dict:
                        col_rows[c].add(r_i)
                    r_dict[c] = new_val
            rows[r_i] = (r_dict, r_rx - factor * p_rx, r_ry - factor * p_ry)

        # Early exit as soon as target is isolated in its own singleton row
        if t_col in pivot_row_for_col:
            tr = pivot_row_for_col[t_col]
            if len(rows[tr][0]) == 1 and t_col in rows[tr][0]:
                return (rows[tr][1], rows[tr][2])

    if t_col not in pivot_row_for_col:
        raise ValueError(f"Target {target!r} is underdetermined (no pivot row)")
    tr = pivot_row_for_col[t_col]
    r_dict, rx, ry = rows[tr]
    if list(r_dict.keys()) != [t_col]:
        raise ValueError(f"Target {target!r} is not uniquely determined (depends on other variables)")
    return (rx, ry)


def solve_target(raw: str, target: str) -> str:
    """Solve for a named location and return its integer coordinates as 'x,y'."""
    rules = parse(raw)
    known = propagate(rules)
    coord = _solve_linear_target(rules, known, target)
    x, y = coord
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Expected integer coordinates for {target}, got {coord}")
    return f"{x.numerator},{y.numerator}"


def part1(raw: str) -> str:
    """Find the coordinates of SHOVEL."""
    return solve_target(raw, "SHOVEL")


def part2(raw: str) -> str:
    """Find the coordinates of X."""
    return solve_target(raw, "X")


EXAMPLE_INPUT = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".strip("\n")

COUPLED_SYSTEM_EXAMPLE = """
A is at 0,0
B is between A and C
C is +10,+20 from B
X is between B and C
FREEA is +1,+1 from FREEB
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples and a coupled linear system test."""
    assert part1(EXAMPLE_INPUT) == "10185,13797"
    # In COUPLED_SYSTEM_EXAMPLE: 2B = A + C = C and C - B = (10,20) => B=(10,20), C=(20,40), X=(15,30)
    assert part2(COUPLED_SYSTEM_EXAMPLE) == "15,30"


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
