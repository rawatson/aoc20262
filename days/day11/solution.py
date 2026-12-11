"""Advent of Code 2026 — Day 11: Sprawling Warehouse."""

from __future__ import annotations

import re
from typing import NamedTuple

_RE_INST = re.compile(
    r"^acc = (?:acc \+ ([+-]?\d+)|([+-]?\d+) - acc)(?: if acc ([<>]) ([+-]?\d+))?$"
)

TARGET_ITEM = 2026


class Instruction(NamedTuple):
    kind: str  # "add" (acc + x) or "sub" (x - acc)
    x: int
    cond_op: str | None = None  # "<" or ">" or None
    cond_y: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<" and not (acc < self.cond_y):  # type: ignore[operator]
            return acc
        if self.cond_op == ">" and not (acc > self.cond_y):  # type: ignore[operator]
            return acc
        if self.kind == "add":
            return acc + self.x
        return self.x - acc


def parse(raw: str) -> list[Instruction]:
    """Parse logistics software instructions."""
    insts: list[Instruction] = []
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = _RE_INST.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        add_x, sub_x, cond_op, cond_y = m.groups()
        if add_x is not None:
            insts.append(Instruction("add", int(add_x), cond_op, int(cond_y) if cond_y is not None else None))
        else:
            insts.append(Instruction("sub", int(sub_x), cond_op, int(cond_y) if cond_y is not None else None))
    return insts


def run_program(insts: list[Instruction], start: int) -> int:
    """Execute all instructions top-to-bottom starting from acc = start."""
    acc = start
    for inst in insts:
        acc = inst.apply(acc)
    return acc


def _merge_intervals(ivs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort and coalesce overlapping or adjacent closed integer intervals [lo, hi]."""
    if not ivs:
        return []
    ivs.sort()
    out: list[tuple[int, int]] = []
    cur_lo, cur_hi = ivs[0]
    for lo, hi in ivs[1:]:
        if lo <= cur_hi + 1:
            if hi > cur_hi:
                cur_hi = hi
        else:
            out.append((cur_lo, cur_hi))
            cur_lo, cur_hi = lo, hi
    out.append((cur_lo, cur_hi))
    return out


def preimage_intervals(insts: list[Instruction], target: int) -> list[tuple[int, int]]:
    """Compute the exact preimage {a in Z : run_program(insts, a) == target} as disjoint [lo, hi] intervals."""
    ivs: list[tuple[int, int]] = [(target, target)]
    for kind, x, op, y in reversed(insts):
        if op is None:
            if kind == "add":
                ivs = [(lo - x, hi - x) for lo, hi in ivs]
            else:
                ivs = [(x - hi, x - lo) for lo, hi in reversed(ivs)]
            continue

        assert y is not None
        res: list[tuple[int, int]] = []
        if kind == "add":
            if op == "<":
                ym1 = y - 1
                for lo, hi in ivs:
                    a, b = lo - x, hi - x
                    if b > ym1:
                        b = ym1
                    if a <= b:
                        res.append((a, b))
                    c = lo if lo > y else y
                    if c <= hi:
                        res.append((c, hi))
            else:  # ">"
                yp1 = y + 1
                for lo, hi in ivs:
                    a, b = lo - x, hi - x
                    if a < yp1:
                        a = yp1
                    if a <= b:
                        res.append((a, b))
                    d = hi if hi < y else y
                    if lo <= d:
                        res.append((lo, d))
        else:  # "sub"
            if op == "<":
                ym1 = y - 1
                for lo, hi in ivs:
                    a, b = x - hi, x - lo
                    if b > ym1:
                        b = ym1
                    if a <= b:
                        res.append((a, b))
                    c = lo if lo > y else y
                    if c <= hi:
                        res.append((c, hi))
            else:  # ">"
                yp1 = y + 1
                for lo, hi in ivs:
                    a, b = x - hi, x - lo
                    if a < yp1:
                        a = yp1
                    if a <= b:
                        res.append((a, b))
                    d = hi if hi < y else y
                    if lo <= d:
                        res.append((lo, d))
        ivs = _merge_intervals(res)
    return ivs


def part1(raw: str) -> int:
    """Evaluate the logistics software on input 2026."""
    return run_program(parse(raw), TARGET_ITEM)


def part2(raw: str) -> int:
    """Count all integer location IDs whose output equals 2026."""
    ivs = preimage_intervals(parse(raw), TARGET_ITEM)
    return sum(hi - lo + 1 for lo, hi in ivs)


EXAMPLE_INPUT = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    assert part1(EXAMPLE_INPUT) == 3545
    assert part2(EXAMPLE_INPUT) == 40
    insts = parse(EXAMPLE_INPUT)
    ivs = preimage_intervals(insts, TARGET_ITEM)
    vals = [v for lo, hi in ivs for v in range(lo, hi + 1)]
    expected_vals = [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
    ]
    assert vals == expected_vals
    assert all(run_program(insts, v) == TARGET_ITEM for v in vals)


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
