# Let:
# - n = number of courses
# - mains = list of required main courses
# - prereqs = list of prerequisite lists
# - res = either "-1" or a list of courses in valid order

# 1. Result structure constraint: res must be either a list or "-1".
assert (res == "-1") or isinstance(res, list)

if res != "-1":
    order = res

    # 2. All items must be valid course numbers.
    assert all(1 <= x <= n for x in order)

    # 3. No course may appear more than once.
    assert len(order) == len(set(order))

    # 4. All main courses must be included.
    assert all(m in order for m in mains)

    # 5. Order must respect prerequisites: each prerequisite must appear earlier.
    pos = {course: i for i, course in enumerate(order)}
    for v, prereq_list in enumerate(prereqs, start=1):
        for u in prereq_list:
            if v in order and u in order:
                assert pos[u] < pos[v]

    # 6. Order must contain the minimal set (no extra unnecessary courses).
    #    i.e., order must represent exactly the closure of mains under prerequisites.
    needed = set(mains)
    changed = True
    while changed:
        changed = False
        for v, prereq_list in enumerate(prereqs, start=1):
            if v in needed:
                for u in prereq_list:
                    if u not in needed:
                        needed.add(u)
                        changed = True
    assert set(order) == needed

# 7. If res == "-1", then no valid ordering exists that covers all required courses.
