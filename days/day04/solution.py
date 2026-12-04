"""Advent of Code 2026 — Day 04: Perilous Pier."""

from __future__ import annotations


def parse(raw: str) -> list[str]:
    """Return non-empty barcode strings."""
    return [line.strip() for line in raw.strip().splitlines() if line.strip()]


def min_period_direct(barcode: str) -> int:
    """Direct O(N^2) check for short barcodes: smallest period p matching all known colors."""
    n = len(barcode)
    if n == 0:
        return 0
    for p in range(1, n + 1):
        valid = True
        for offset in range(p):
            seen: str | None = None
            for i in range(offset, n, p):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return p
    return n


def min_period_fast(barcode: str) -> int:
    """Find the shortest valid period using packed-bigint convolution + harmonic sieve.

    A period p is invalid iff some conflicting pair of known colors at positions (i, j)
    with s[i] != s[j] satisfies p | (j - i). For each color c, convolving the reversed
    indicator of c with the indicator of all higher-ordered colors via Python big-integer
    multiplication detects every conflict distance d = |j - i| in O(|Sigma| * N log N).
    """
    n = len(barcode)
    if n == 0:
        return 0
    if n <= 64:
        return min_period_direct(barcode)

    colors = sorted(set(barcode) - {"?"})
    if len(colors) <= 1:
        return 1

    # Choose lane width W bytes so 2^(8*W) > n, guaranteeing zero carry between lanes.
    w = (n.bit_length() // 8) + 1
    bad = bytearray(n)  # bad[d] == 1 iff some indices (i, j) with |j - i| == d conflict
    base = n - 1
    out_len = 2 * n * w

    for ci in range(len(colors) - 1):
        c = colors[ci]
        higher = set(colors[ci + 1 :])
        rev_a = bytearray(n * w)
        b = bytearray(n * w)
        for i, ch in enumerate(barcode):
            if ch == c:
                rev_a[(n - 1 - i) * w] = 1
            elif ch in higher:
                b[i * w] = 1

        prod = int.from_bytes(rev_a, "little") * int.from_bytes(b, "little")
        out = prod.to_bytes(out_len, "little")

        if w == 2:
            for d in range(1, n):
                if bad[d]:
                    continue
                hi = 2 * (base + d)
                lo = 2 * (base - d)
                if out[hi] or out[hi + 1] or out[lo] or out[lo + 1]:
                    bad[d] = 1
        else:
            for d in range(1, n):
                if bad[d]:
                    continue
                hi = (base + d) * w
                lo = (base - d) * w
                if any(out[hi : hi + w]) or any(out[lo : lo + w]):
                    bad[d] = 1

    # Harmonic sieve: period p is valid iff no multiple d = k * p is a conflict distance.
    for p in range(1, n + 1):
        for d in range(p, n, p):
            if bad[d]:
                break
        else:
            return p
    return n


def part1(raw: str) -> int:
    """Sum the minimum repeating instruction length for each barcode line."""
    return sum(min_period_fast(line) for line in parse(raw))


def part2(raw: str) -> int:
    """Minimum repeating instruction length after concatenating all lines into one barcode."""
    giant = "".join(parse(raw))
    return min_period_fast(giant)


EXAMPLE_PART1 = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
""".strip("\n")

EXAMPLE_PART2 = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
""".strip("\n")


def test_examples() -> None:
    """Verify against the puzzle's worked examples."""
    assert min_period_direct("rgbrgbrgbr") == 3
    assert min_period_direct("?rv") == 2
    assert min_period_direct("o??v???y") == 5
    assert min_period_direct("??bg?v??") == 4
    assert min_period_direct("??b?????") == 1
    assert min_period_direct("???") == 1
    assert min_period_direct("r?g") == 3
    assert part1(EXAMPLE_PART1) == 16

    giant_example = "".join(parse(EXAMPLE_PART2))
    assert len(giant_example) == 70
    assert min_period_direct(giant_example) == 16
    assert min_period_fast(giant_example) == 16
    assert part2(EXAMPLE_PART2) == 16


if __name__ == "__main__":
    test_examples()
    print("Example tests passed.")
