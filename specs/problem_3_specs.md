# Let:
# - n be the number of trophies
# - s be a string of length n containing only 'G' or 'S'
# - res be the maximum length of a contiguous segment of 'G'
#   after performing at most one swap of any two characters.

num_g = s.count("G")
num_s = s.count("S")
max_original_run = max((len(run) for run in s.split("S")), default=0)

# 1. The result must be within the valid range of segment lengths.
assert 0 <= res <= n

# 2. If all trophies are silver, no swap can create golden trophies.
assert not (num_g == 0) or res == 0

# 3. If all trophies are golden, the result equals n.
assert not (num_g == n) or res == n

# 4. The result must be at least the longest existing contiguous golden segment.
assert res >= max_original_run

# 5. After one swap, the run length cannot exceed total golden trophies.
assert res <= num_g

# 6. If there is at least one silver trophy and at least one golden trophy,
#    swapping can increase the run length by at most one.
if num_g > 0 and num_s > 0:
    assert res <= max_original_run + 1

# 7. If there is exactly one golden trophy and n > 1,
#    swapping positions can make a run of length 1 or 2.
assert not (num_g == 1 and n > 1) or res <= 2

# 8. The result must be strictly positive if any golden trophy exists.
assert not (num_g > 0) or res > 0
