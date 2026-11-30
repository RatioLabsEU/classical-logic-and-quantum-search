"""Amplitude amplification against its closed form, and the likelihood estimator."""

import numpy as np
import pytest

from qlogic import compile_cnf, prepare, theta_from_truth, truth_degree
from qlogic.amplify import (
    grover_circuit,
    optimal_iterations,
    predicted_success,
    rotation_layers,
    success_probability,
)
from qlogic.estimate import estimate_amplitude, oracle_calls, schedule, simulate_hits

CLAUSES = [[1, 2], [-1, 3], [2, -3, 4]]
NUM_VARS = 4


def _truth_degree(thetas):
    logic, layout = compile_cnf(CLAUSES, NUM_VARS)
    qc = prepare(thetas, num_qubits=layout.num_qubits)
    qc.compose(logic, inplace=True)
    return truth_degree(qc, layout.output)


@pytest.mark.parametrize("p", ([0.5] * 4, [0.2, 0.3, 0.1, 0.15], [0.9, 0.2, 0.6, 0.4]))
@pytest.mark.parametrize("k", (0, 1, 2, 3))
def test_success_follows_the_sine_law_for_any_product_prior(p, k):
    thetas = theta_from_truth(np.array(p))
    a = _truth_degree(thetas)
    circuit, _ = grover_circuit(CLAUSES, NUM_VARS, thetas, k, phis=[0.4, 1.1, 2.0, 3.3])
    assert success_probability(circuit, CLAUSES, NUM_VARS) == pytest.approx(predicted_success(a, k), abs=1e-9)


def test_optimal_iterations_and_layers():
    assert optimal_iterations(1 / 64) == 6
    assert predicted_success(1 / 64, 6) > 0.99
    assert rotation_layers(6) == 13


def test_schedule_and_cost():
    assert schedule(5) == [0, 1, 2, 4, 8]
    assert oracle_calls([0, 1, 2], 10) == 10 * (1 + 3 + 5)


@pytest.mark.parametrize("a", (0.03, 0.2, 0.4375, 0.8))
def test_likelihood_estimator_recovers_the_amplitude(a):
    ks = schedule(7)
    rng = np.random.default_rng(3)
    estimates = [estimate_amplitude(ks, simulate_hits(a, ks, 200, rng), 200) for _ in range(40)]
    assert np.median(np.abs(np.array(estimates) - a)) < 2e-3


@pytest.mark.parametrize("a", (0.0, -0.1, 1.5))
def test_optimal_iterations_rejects_impossible_probabilities(a):
    with pytest.raises(ValueError):
        optimal_iterations(a)


def test_optimal_iterations_is_zero_when_nothing_is_left_to_amplify():
    assert optimal_iterations(0.6) == 0
    assert optimal_iterations(1.0) == 0
