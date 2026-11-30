"""The CNF compiler against brute-force classical evaluation."""

from itertools import product

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qlogic import cnf_eval, compile_cnf, count_solutions, prepare, truth_degree


def _random_cnf(rng, num_vars, num_clauses):
    clauses = []
    for _ in range(num_clauses):
        width = int(rng.integers(1, min(3, num_vars) + 1))
        variables = rng.choice(num_vars, size=width, replace=False) + 1
        signs = rng.choice((-1, 1), size=width)
        clauses.append([int(v * s) for v, s in zip(variables, signs)])
    return clauses


def _run_on_assignment(circuit, bits):
    qc = QuantumCircuit(circuit.num_qubits)
    for qubit, bit in enumerate(bits):
        if bit:
            qc.x(qubit)
    qc.compose(circuit, inplace=True)
    # Multi-controlled X gates are decomposed into non-classical gates, so the
    # other basis states carry floating-point noise instead of exact zeros.
    probabilities = Statevector(qc).probabilities()
    index = int(np.argmax(probabilities))
    assert probabilities[index] == pytest.approx(1.0)
    return tuple((index >> q) & 1 for q in range(qc.num_qubits))


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("uncompute", (False, True))
def test_compiled_circuit_matches_classical_evaluation(seed, uncompute):
    rng = np.random.default_rng(seed)
    num_vars = int(rng.integers(2, 5))
    clauses = _random_cnf(rng, num_vars, int(rng.integers(1, 5)))
    circuit, layout = compile_cnf(clauses, num_vars, uncompute=uncompute)

    for bits in product((0, 1), repeat=num_vars):
        final = _run_on_assignment(circuit, bits)
        assert final[:num_vars] == bits, "variables must be left unchanged"
        assert final[layout.output] == int(cnf_eval(clauses, bits))
        if uncompute:
            assert all(final[q] == 0 for q in layout.clauses)


def test_uniform_superposition_counts_solutions():
    clauses = [[1, 2], [-1, 3], [2, -3, 4]]
    num_vars = 4
    circuit, layout = compile_cnf(clauses, num_vars)
    qc = prepare([np.pi / 2] * num_vars, num_qubits=layout.num_qubits)
    qc.compose(circuit, inplace=True)
    expected = count_solutions(clauses, num_vars) / 2**num_vars
    assert truth_degree(qc, layout.output) == pytest.approx(expected)


@pytest.mark.parametrize(
    "clauses", ([], [[]], [[0]], [[5]], [[1, -1]]),
)
def test_invalid_formulas_are_rejected(clauses):
    with pytest.raises(ValueError):
        compile_cnf(clauses, 2)
