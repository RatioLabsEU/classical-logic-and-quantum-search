"""Two-qubit input states with fixed truth degrees and a chosen correlation.

A joint distribution of two bits with marginals P(A=1) = p1 and P(B=1) = p2 has
one free parameter, P(A=1, B=1). The Frechet-Hoeffding bounds confine it to

    max(0, p1 + p2 - 1)  <=  P(A=1, B=1)  <=  min(p1, p2).

The lower bound is the Lukasiewicz t-norm, the upper bound the minimum (Godel)
t-norm, and independence gives the product t-norm.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix

COUPLINGS = ("countermonotone", "independent", "comonotone")


def frechet_bounds(p1: float, p2: float) -> tuple[float, float]:
    """Smallest and largest P(A=1, B=1) compatible with the marginals."""
    return max(0.0, p1 + p2 - 1.0), min(p1, p2)


def conjunction_probability(p1: float, p2: float, coupling: str | float) -> float:
    """P(A=1, B=1) for a named coupling or for a position in the Frechet interval.

    A float ``t`` in [0, 1] interpolates linearly from the lower bound (t = 0)
    to the upper bound (t = 1).
    """
    lower, upper = frechet_bounds(p1, p2)
    if isinstance(coupling, str):
        if coupling == "countermonotone":
            return lower
        if coupling == "comonotone":
            return upper
        if coupling == "independent":
            return p1 * p2
        raise ValueError(f"unknown coupling {coupling!r}")
    if not 0.0 <= coupling <= 1.0:
        raise ValueError("the interpolation parameter must lie in [0, 1]")
    return (1 - coupling) * lower + coupling * upper


def joint_distribution(p1: float, p2: float, coupling: str | float) -> np.ndarray:
    """Joint distribution as a 2 x 2 array ``joint[a, b] = P(A=a, B=b)``."""
    p11 = conjunction_probability(p1, p2, coupling)
    joint = np.array([[1 - p1 - p2 + p11, p2 - p11], [p1 - p11, p11]])
    return np.clip(joint, 0.0, 1.0)  # remove -1e-17 from rounding


def _amplitudes(joint: np.ndarray, phases: np.ndarray | None) -> np.ndarray:
    """Statevector on (qubit 0 = A, qubit 1 = B), in Qiskit's little-endian order."""
    amplitudes = np.zeros(4, dtype=complex)
    for a in (0, 1):
        for b in (0, 1):
            amplitudes[a + 2 * b] = np.sqrt(joint[a, b])
    if phases is not None:
        amplitudes = amplitudes * np.exp(1j * np.asarray(phases))
    return amplitudes / np.linalg.norm(amplitudes)


def prepare_pair(
    p1: float,
    p2: float,
    coupling: str | float,
    num_qubits: int = 2,
    phases: Sequence[float] | None = None,
) -> QuantumCircuit:
    """Pure state of qubits 0 and 1 whose Z-basis statistics follow the coupling.

    The amplitudes are the square roots of the joint distribution, optionally
    multiplied by the four ``phases``. Unless the coupling is "independent"
    (or a marginal is 0 or 1) the state is entangled.
    """
    joint = joint_distribution(p1, p2, coupling)
    qc = QuantumCircuit(num_qubits)
    qc.prepare_state(_amplitudes(joint, None if phases is None else np.asarray(phases)), [0, 1])
    return qc


def classical_mixture(p1: float, p2: float, coupling: str | float, num_qubits: int = 2) -> DensityMatrix:
    """The same joint distribution as a classical mixture of basis states.

    This is a diagonal density matrix: correlated classical bits, with no
    coherence and no entanglement. Extra qubits are in |0>.
    """
    joint = joint_distribution(p1, p2, coupling)
    diagonal = np.zeros(2**num_qubits)
    for a in (0, 1):
        for b in (0, 1):
            diagonal[a + 2 * b] = joint[a, b]
    return DensityMatrix(np.diag(diagonal / diagonal.sum()))
