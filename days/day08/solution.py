"""Advent of Code 2026 — Day 08: Word Pass."""

from __future__ import annotations

from math import isqrt


def parse(raw: str) -> tuple[str, int, int]:
    """Parse (seed, password_start_1based, password_length)."""
    seed = ""
    start = 0
    length = 0
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        key, val = line.split(":", 1)
        key = key.strip().lower()
        val = val.strip()
        if key == "seed":
            seed = val
        elif key == "password start":
            start = int(val)
        elif key == "password length":
            length = int(val)
    if not seed or start <= 0 or length <= 0:
        raise ValueError(f"Incomplete parameters: seed={seed!r}, start={start}, length={length}")
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    """Return the 1-indexed character at `pos` in the extended string in O(log log pos).

    After step N >= 1, string length is L_N = L_0 + N*(N+1)//2.
    Step N appends positions [N .. 2N-1] in reverse order to (L_{N-1}, L_N],
    so position p = L_{N-1} + k (1 <= k <= N) maps back to p' = 2N - k.
    """
    l0 = len(seed)
    p = pos
    while p > l0:
        rem = p - l0
        # Find smallest N >= 1 with N*(N + 1)//2 >= rem
        # Solve N^2 + N >= 2*rem  =>  N = ceil((-1 + sqrt(1 + 8*rem)) / 2)
        s = isqrt(8 * rem)
        # Adjust using exact integer inequality
        n = (s - 1) // 2
        while n * (n + 1) // 2 < rem:
            n += 1
        while n > 1 and (n - 1) * n // 2 >= rem:
            n -= 1
        prev_len = l0 + (n - 1) * n // 2
        k = p - prev_len  # 1 <= k <= n
        p = 2 * n - k
    return seed[p - 1]


def extract_password(seed: str, start: int, length: int) -> str:
    """Extract `length` characters starting at 1-indexed position `start`."""
    return "".join(char_at(seed, start + i) for i in range(length))


def simulate(seed: str, min_len: int) -> str:
    """Direct simulation helper for testing small lengths."""
    s = seed
    n = 1
    while len(s) < min_len:
        s += s[n - 1 : 2 * n - 1][::-1]
        n += 1
    return s


def part1(raw: str) -> str:
    """Compute the password for the given seed, start, and length."""
    seed, start, length = parse(raw)
    return extract_password(seed, start, length)


PART2_OFFSET = 100_000_000_000_000


def part2(raw: str) -> str:
    """Compute the password after adding 10^14 to the 1-indexed password start."""
    seed, start, length = parse(raw)
    return extract_password(seed, start + PART2_OFFSET, length)


EXAMPLE_INPUT = """
Seed: abcde
Password start: 60
Password length: 8
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples and direct simulation."""
    assert part1(EXAMPLE_INPUT) == "dceacbed"
    assert part2(EXAMPLE_INPUT) == "edebcaac"
    sim = simulate("abcde", 200)
    for pos in range(1, 201):
        assert char_at("abcde", pos) == sim[pos - 1], f"Mismatch at pos={pos}"


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
