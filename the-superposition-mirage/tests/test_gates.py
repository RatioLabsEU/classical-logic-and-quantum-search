"""Bivalent truth tables: on basis states the gates are the classical connectives."""

from itertools import product

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qlogic import and_, implies_, not_, or_, prepare, truth_degree, truth_from_theta, theta_from_truth

BINARY = {
    and_: lambda a, b: a and b,
    or_: lambda a, b: a or b,
    implies_: lambda a, b: (not a) or b,
}


def _final_bits(qc: QuantumCircuit) -> tuple[int, ...]:
    """Return the single basis state of a classical circuit as (q0, q1, ...)."""
    probabilities = Statevector(qc).probabilities()
    index = int(np.argmax(probabilities))
    assert probabilities[index] == pytest.approx(1.0)
    return tuple((index >> q) & 1 for q in range(qc.num_qubits))


@pytest.mark.parametrize("gate", list(BINARY))
@pytest.mark.parametrize("a, b", list(product((0, 1), repeat=2)))
def test_binary_truth_table_and_inputs_preserved(gate, a, b):
    qc = QuantumCircuit(3)
    if a:
        qc.x(0)
    if b:
        qc.x(1)
    gate(qc, 0, 1, 2)
    assert _final_bits(qc) == (a, b, int(BINARY[gate](a, b)))


@pytest.mark.parametrize("a", (0, 1))
def test_not_truth_table_and_input_preserved(a):
    qc = QuantumCircuit(2)
    if a:
        qc.x(0)
    not_(qc, 0, 1)
    assert _final_bits(qc) == (a, 1 - a)


def test_or_gates_can_be_chained_on_shared_inputs():
    """Regression for the original draft, whose OR left its inputs negated."""
    for a, b, c in product((0, 1), repeat=3):
        qc = QuantumCircuit(5)
        for qubit, bit in enumerate((a, b, c)):
            if bit:
                qc.x(qubit)
        or_(qc, 0, 1, 3)
        or_(qc, 0, 2, 4)
        assert _final_bits(qc) == (a, b, c, int(a or b), int(a or c))


def test_prepare_gives_requested_truth_degrees():
    p = np.array([0.0, 0.1, 0.25, 0.5, 0.9, 1.0])
    thetas = theta_from_truth(p)
    assert np.allclose(truth_from_theta(thetas), p)
    qc = prepare(thetas, phis=[0.3] * len(p))
    for qubit, expected in enumerate(p):
        assert truth_degree(qc, qubit) == pytest.approx(expected)
