from __future__ import annotations

import pytest

from solutions.Problem_3.gpt_prompt_1 import solve as gpt1
from solutions.Problem_3.gpt_prompt_2 import solve as gpt2
from solutions.Problem_3.claude_prompt_1 import solve as claude1
from solutions.Problem_3.claude_prompt_2 import solve as claude2


def _as_input(n: int, s: str) -> str:
    # Problem 3 expects input with n on first line and trophy string on second
    return f"{n}\n{s}\n"


CASES = [
    ("all_silver", 5, "SSSSS", "0"),           # num_g = 0 ⇒ res = 0 (A2)
    ("all_gold", 4, "GGGG", "4"),              # num_g = n ⇒ res = n (A3)
    ("example_merge", 10, "GGGSGGGSGG", "7"),  # sample from statement
    ("single_gold", 3, "GSS", "1"),            # num_g = 1 and n > 1 ⇒ res = 1
    ("swap_does_not_help", 5, "GGGSS", "3"),   # already clustered; cannot exceed 3
    ("improves_with_swap", 5, "GGSGG", "4"),   # beauty improves but ≤ num_g
]


@pytest.mark.parametrize(
    "solver",
    [gpt1, gpt2, claude1, claude2],
    ids=["gpt1", "gpt2", "claude1", "claude2"],
)
@pytest.mark.parametrize("case_id,n,s,expected", CASES, ids=[c[0] for c in CASES])
def test_problem_3_spec_guided(solver, case_id: str, n: int, s: str, expected: str):
    """Runs spec-guided functional cases against all Problem 3 solvers."""
    inp = _as_input(n, s)
    got = solver(inp)
    got_str = str(got).strip()
    assert got_str == expected
