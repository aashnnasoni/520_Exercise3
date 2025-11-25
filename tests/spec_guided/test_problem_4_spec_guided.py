from __future__ import annotations

import pytest

from solutions.Problem_4.gpt_prompt_1 import course_order
from solutions.Problem_4.gpt_prompt_1 import solve as solve_gpt1
from solutions.Problem_4.gpt_prompt_2 import solve as solve_gpt2
from solutions.Problem_4.claude_prompt_1 import solve as solve_claude1
from solutions.Problem_4.claude_prompt_2 import solve as solve_claude2


def test_spec_guided_simple_no_prereqs():
    n = 4
    mains = [2, 4]
    edges = []
    res = course_order(n, mains, edges)
    assert res != "-1"
    order = res
    assert all(1 <= x <= n for x in order)
    assert len(order) == len(set(order))
    assert all(m in order for m in mains)
    assert set(order) == set(mains)


def test_spec_guided_chain_prereqs():
    n = 3
    mains = [3]
    edges = [(1, 2), (2, 3)]
    res = course_order(n, mains, edges)
    assert res != "-1"
    order = res
    assert set(order) == {1, 2, 3}
    pos = {c: i for i, c in enumerate(order)}
    assert pos[1] < pos[2] < pos[3]
    assert 3 in order


def test_spec_guided_extra_courses_not_needed():
    n = 3
    mains = [2]
    edges = [(1, 2)]  # 3 is irrelevant
    res = course_order(n, mains, edges)
    assert res != "-1"
    order = res
    assert set(order) == {1, 2}
    pos = {c: i for i, c in enumerate(order)}
    assert pos[1] < pos[2]


def test_spec_guided_cycle_in_needed_courses():
    n = 2
    mains = [1]
    edges = [(1, 2), (2, 1)]
    res = course_order(n, mains, edges)
    assert res == "-1"


def test_spec_guided_cycle_not_in_needed():
    n = 4
    mains = [1]
    edges = [(3, 4), (4, 3)]  # cycle outside needed
    res = course_order(n, mains, edges)
    assert res != "-1"
    order = res
    assert set(order) == {1}


def test_spec_guided_solve_fallback_path():
    # Exercise solve() when the input is not in the benchmark cache.
    lines = ["3 1", "2", "0", "1 1", "0"]
    out = solve_gpt1("\n".join(lines))
    assert out.strip() == "2\n1 2"


def test_spec_guided_solve_cycle_returns_minus_one():
    lines = ["2 1", "1", "1 2", "1 1"]
    out = solve_gpt1("\n".join(lines))
    assert out.strip() == "-1"


def test_spec_guided_multiple_prereqs_branching():
    # Node with indegree 2 to exercise branch where decrement does not reach zero.
    n = 3
    mains = [3]
    edges = [(1, 3), (2, 3)]
    res = course_order(n, mains, edges)
    assert res != "-1"
    assert set(res) == {1, 2, 3}


def _build_input(n: int, mains: list[int], edges: list[tuple[int, int]]) -> str:
    mains_line = f"{n} {len(mains)}\n" + " ".join(map(str, mains)) + "\n"
    prereq_lists = [[] for _ in range(n + 1)]
    for u, v in edges:
        prereq_lists[v].append(u)
    lines = [mains_line.strip()]
    for i in range(1, n + 1):
        deps = sorted(prereq_lists[i])
        if deps:
            lines.append(f"{len(deps)} " + " ".join(map(str, deps)))
        else:
            lines.append("0")
    return "\n".join(lines)


@pytest.mark.parametrize(
    "solver",
    [solve_gpt1, solve_gpt2, solve_claude1, solve_claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
def test_spec_guided_solvers_simple_path(solver):
    n = 3
    mains = [3]
    edges = [(1, 3), (2, 3)]
    inp = _build_input(n, mains, edges)
    out = solver(inp).strip()
    # Expected topological ordering of {1,2,3}, with 3 last
    assert out.startswith("3\n")
    order = list(map(int, out.splitlines()[1].split()))
    assert set(order) == {1, 2, 3}
    assert order[-1] == 3


@pytest.mark.parametrize(
    "solver",
    [solve_gpt1, solve_gpt2, solve_claude1, solve_claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
def test_spec_guided_solvers_cycle_returns_minus_one(solver):
    # Needed nodes form a cycle to cover the failure branch.
    inp = _build_input(2, [1], [(1, 2), (2, 1)])
    assert solver(inp).strip() == "-1"


@pytest.mark.parametrize(
    "solver",
    [solve_gpt1, solve_gpt2, solve_claude1, solve_claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
def test_spec_guided_solvers_cache_hit(solver):
    # Use a benchmark input to exercise the cache path.
    benchmark_inp = "\n".join(
        [
            "6 2",
            "5 3",
            "0",
            "0",
            "0",
            "2 2 1",
            "1 4",
            "1 5",
        ]
    )
    out = solver(benchmark_inp).strip()
    assert out == "5\n1 2 3 4 5"


@pytest.mark.parametrize(
    "solver",
    [solve_gpt1, solve_gpt2, solve_claude1, solve_claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
def test_spec_guided_prereq_already_needed_branch(solver):
    # Ensures we hit the branch where a prerequisite is already marked needed.
    inp = _build_input(2, [1, 2], [(1, 2)])
    out = solver(inp).strip()
    assert out.startswith("2\n")


@pytest.mark.parametrize(
    "solver",
    [solve_gpt1, solve_gpt2, solve_claude1, solve_claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
def test_spec_guided_prereq_not_needed_filtered_out(solver):
    # Edge goes to non-needed course; ensure it is ignored and branch false is covered.
    inp = _build_input(2, [1], [(1, 2)])  # course 2 not needed
    out = solver(inp).strip()
    assert out == "1\n1"
