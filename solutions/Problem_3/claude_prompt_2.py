"""Solution variant for Problem 3 — Claude prompt 2."""

from __future__ import annotations


def solve(input_data: str) -> str:
    """Two-scan approach using left/right run lengths."""
    lines = input_data.strip().splitlines()
    n = int(lines[0])
    s = lines[1].strip()
    total = s.count("G")
    if total == 0:
        return "0"
    if total == n:
        return str(n)

    left = [0] * n
    right = [0] * n
    run = 0
    for i, ch in enumerate(s):
        run = run + 1 if ch == "G" else 0
        left[i] = run
    run = 0
    for i in range(n - 1, -1, -1):
        run = run + 1 if s[i] == "G" else 0
        right[i] = run

    best = max(left)
    for i, ch in enumerate(s):
        if ch != "S":
            continue
        merged = (left[i - 1] if i > 0 else 0) + (right[i + 1] if i + 1 < n else 0)
        if merged < total:
            merged += 1
        if merged > best:
            best = merged
    return str(best)
