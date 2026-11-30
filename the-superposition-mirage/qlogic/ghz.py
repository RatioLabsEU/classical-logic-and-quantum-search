"""A GHZ state as a resource for a parity computer (Anders and Browne, 2009).

A parity computer can only apply XOR and NOT. It cannot compute NAND. With
three qubits in a GHZ state it can: it sends a, b and a XOR b to the three
qubits as measurement settings, and the XOR of the three outcomes is NAND(a, b).
"""

from __future__ import annotations

from itertools import product

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector


def ghz_resource() -> QuantumCircuit:
    """Prepare (|001> - |110>) / sqrt(2), written as |q0 q1 q2>."""
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.x(2)
    qc.cx(0, 2)
    qc.z(0)
    return qc


def measurement_layer(settings) -> QuantumCircuit:
    """Rotate each qubit so that a Z measurement reads X (setting 0) or Y (setting 1)."""
    qc = QuantumCircuit(3)
    for qubit, setting in enumerate(settings):
        if setting:
            qc.sdg(qubit)
        qc.h(qubit)
    return qc


def parity_distribution(a: int, b: int, dephased: bool = False) -> np.ndarray:
    """Distribution [P(0), P(1)] of m0 XOR m1 XOR m2 for inputs a, b.

    The parity computer chooses the settings (a, b, a XOR b). With
    ``dephased=True`` the GHZ state is replaced by the classical mixture of
    |001> and |110> with the same Z-basis statistics.
    """
    state = Statevector(ghz_resource())
    if dephased:
        state = DensityMatrix(np.diag(state.probabilities()))
    probabilities = state.evolve(measurement_layer((a, b, a ^ b))).probabilities()
    parity = np.zeros(2)
    for index, p in enumerate(probabilities):
        parity[bin(index).count("1") % 2] += p
    return parity


def nand(a: int, b: int) -> int:
    return 1 - (a & b)


def best_classical_success() -> float:
    """Best average success at NAND for local deterministic devices plus XOR/NOT post-processing.

    Each device maps its setting bit to an outcome bit (4 functions each), the
    parity computer may add a constant. Shared randomness is a mixture of these
    strategies and cannot beat the best one.
    """
    local = list(product((0, 1), repeat=2))  # outcome for setting 0, outcome for setting 1
    best = 0.0
    for f1, f2, f3, offset in product(local, local, local, (0, 1)):
        hits = sum((f1[a] ^ f2[b] ^ f3[a ^ b] ^ offset) == nand(a, b) for a, b in product((0, 1), repeat=2))
        best = max(best, hits / 4)
    return best
