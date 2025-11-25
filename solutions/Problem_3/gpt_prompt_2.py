"""Solution variant for Problem 3 — GPT prompt 2."""

from __future__ import annotations


def solve(input_data: str) -> str:
    """Sliding window with <=1 silver inside window."""
    lines = input_data.strip().splitlines()
    n = int(lines[0])
    s = lines[1].strip()
    total_g = s.count("G")
    if total_g == 0:
        return "0"
    if total_g == n:
        return str(n)

    best = 0
    l = 0
    g_in_window = 0
    s_in_window = 0
    for r, ch in enumerate(s):
        if ch == "G":
            g_in_window += 1
        else:
            s_in_window += 1
        while s_in_window > 1:
            if s[l] == "G":
                g_in_window -= 1
            else:
                s_in_window -= 1
            l += 1
        spare = 1 if g_in_window < total_g else 0
        best = max(best, g_in_window + spare)
    return str(best)
