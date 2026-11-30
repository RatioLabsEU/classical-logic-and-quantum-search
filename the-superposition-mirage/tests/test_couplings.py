"""Correlated input states: marginals, Frechet bounds, and the classical control."""

from itertools import product

import numpy as np
import pytest
from qiskit.quantum_info import Statevector

from qlogic import and_, truth_degree
from qlogic.couplings import (
    COUPLINGS,
    classical_mixture,
    conjunction_probability,
    frechet_bounds,
    joint_distribution,
    prepare_pair,
)

GRID = [0.0, 0.2, 0.5, 0.7, 1.0]


@pytest.mark.parametrize("coupling", [*COUPLINGS, 0.0, 0.3, 1.0])
@pytest.mark.parametrize("p1, p2", list(product(GRID, repeat=2)))
def test_joint_distribution_has_requested_marginals(coupling, p1, p2):
    joint = joint_distribution(p1, p2, coupling)
    assert joint.min() >= 0
    assert joint.sum() == pytest.approx(1.0)
    assert joint[1].sum() == pytest.approx(p1)
    assert joint[:, 1].sum() == pytest.approx(p2)
    lower, upper = frechet_bounds(p1, p2)
    assert lower - 1e-12 <= joint[1, 1] <= upper + 1e-12


@pytest.mark.parametrize("coupling", COUPLINGS)
@pytest.mark.parametrize("p1, p2", list(product(GRID, repeat=2)))
def test_prepared_state_reproduces_the_coupling(coupling, p1, p2):
    qc = prepare_pair(p1, p2, coupling, num_qubits=3)
    assert truth_degree(qc, 0) == pytest.approx(p1)
    assert truth_degree(qc, 1) == pytest.approx(p2)
    and_(qc, 0, 1, 2)
    assert truth_degree(qc, 2) == pytest.approx(conjunction_probability(p1, p2, coupling))


def test_named_couplings_are_the_three_tnorms():
    for p1, p2 in product(GRID, repeat=2):
        assert conjunction_probability(p1, p2, "countermonotone") == pytest.approx(max(0, p1 + p2 - 1))
        assert conjunction_probability(p1, p2, "independent") == pytest.approx(p1 * p2)
        assert conjunction_probability(p1, p2, "comonotone") == pytest.approx(min(p1, p2))


def test_half_half_extremes_are_bell_states():
    plus = Statevector(prepare_pair(0.5, 0.5, "comonotone"))
    minus = Statevector(prepare_pair(0.5, 0.5, "countermonotone"))
    phi_plus = (Statevector.from_label("00") + Statevector.from_label("11")) / np.sqrt(2)
    psi_plus = (Statevector.from_label("01") + Statevector.from_label("10")) / np.sqrt(2)
    assert plus.equiv(phi_plus)
    assert minus.equiv(psi_plus)


@pytest.mark.parametrize("coupling", COUPLINGS)
def test_classical_mixture_gives_the_same_output_probability(coupling):
    p1, p2 = 0.3, 0.6
    pure = prepare_pair(p1, p2, coupling, num_qubits=3, phases=[0.1, 1.3, 2.2, 4.0])
    and_(pure, 0, 1, 2)
    gate_only = pure.copy_empty_like()
    and_(gate_only, 0, 1, 2)
    mixed = classical_mixture(p1, p2, coupling, num_qubits=3).evolve(gate_only)
    assert mixed.probabilities([2])[1] == pytest.approx(truth_degree(pure, 2))
