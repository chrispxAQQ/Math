#!/usr/bin/env python3
"""
Math helpers for the "math-variant-practice" skill.

Covers the two families seen most often in Alyssa's homework so far:
  1. Page-number / consecutive-number digit counting.
  2. Rounding boundary values (least / greatest number that rounds to a target).

Use this to verify answers deterministically instead of recomputing by hand.
Importable:
    from verify_math import digits_to_pages, pages_to_digits, round_range
CLI:
    python3 verify_math.py digits-to-pages 3009          -> 1029
    python3 verify_math.py pages-to-digits 420           -> 1152
    python3 verify_math.py round 10000 hundred least     -> 9950
    python3 verify_math.py round 876000 thousand greatest -> 876499
"""
import sys


def pages_to_digits(n: int) -> int:
    """Total digits needed to number pages 1..n (1-digit, 2-digit, ...)."""
    total = 0
    for p in range(1, n + 1):
        total += len(str(p))
    return total


def digits_to_pages(D: int):
    """Given a total digit count D, return the page number N it corresponds to,
    or None if D does not land exactly on a page boundary."""
    n = 1
    while pages_to_digits(n) < D:
        n += 1
    return n if pages_to_digits(n) == D else None


def round_range(target: int, place: str, mode: str):
    """Numbers that round to `target` at `place` (hundred/thousand/ten).
    mode='least' -> smallest such number; mode='greatest' -> largest such number.
    Returns the integer boundary value."""
    step = {"ten": 10, "hundred": 100, "thousand": 1000, "ten_thousand": 10000}.get(place)
    if step is None:
        raise ValueError(f"unknown place: {place}")
    half = step // 2
    lo = target - half          # inclusive lower bound
    hi = target + half - 1      # inclusive upper bound
    return lo if mode == "least" else hi


def _cli():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "digits-to-pages":
        print(digits_to_pages(int(sys.argv[2])))
    elif cmd == "pages-to-digits":
        print(pages_to_digits(int(sys.argv[2])))
    elif cmd == "round":
        # round <target> <place> <least|greatest>
        print(round_range(int(sys.argv[2]), sys.argv[3], sys.argv[4]))
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    _cli()
