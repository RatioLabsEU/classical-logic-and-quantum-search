"""GHZ-assisted parity computer: deterministic NAND, and the classical limits."""

from itertools import product

import pytest

from qlogic.ghz import best_classical_success, nand, parity_distribution


@pytest.mark.parametrize("a, b", list(product((0, 1), repeat=2)))
def test_ghz_gives_nand_deterministically(a, b):
    assert parity_distribution(a, b)[nand(a, b)] == pytest.approx(1.0)


@pytest.mark.parametrize("a, b", list(product((0, 1), repeat=2)))
def test_dephased_ghz_gives_a_fair_coin(a, b):
    assert parity_distribution(a, b, dephased=True) == pytest.approx([0.5, 0.5])


def test_classical_strategies_reach_at_most_three_quarters():
    assert best_classical_success() == pytest.approx(0.75)
