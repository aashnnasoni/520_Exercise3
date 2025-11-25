"""Solution variant for Problem 3 — Claude prompt 1."""

from __future__ import annotations


def solve(input_data: str) -> str:
    """Segment-based merge across single silver."""
    lines = input_data.strip().splitlines()
    n = int(lines[0])
    s = lines[1].strip()
    total_g = s.count("G")
    if total_g == 0:
        return "0"
    if total_g == n:
        return str(n)

    segs = []
    i = 0
    while i < n:
        if s[i] == "G":
            start = i
            while i < n and s[i] == "G":
                i += 1
            segs.append(i - start)
        else:
            i += 1
    best = max(segs) if segs else 0
    for idx in range(len(segs) - 1):
        # segments separated by exactly one S
        gap = 1  # because there is an S between segs[idx] and segs[idx+1]
        merged = segs[idx] + segs[idx + 1]
        if merged < total_g:
            merged += 1
        if merged > best:
            best = merged
    return str(min(best, total_g))
