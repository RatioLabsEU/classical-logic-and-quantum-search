"""State preparation: one qubit per logical variable."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from qiskit import QuantumCircuit


def truth_from_theta(theta):
    """Truth degree p = sin^2(theta / 2) of a qubit prepared with angle theta."""
    return np.sin(np.asarray(theta) / 2) ** 2


def theta_from_truth(p):
    """Polar angle theta in [0, pi] that gives truth degree p."""
    return 2 * np.arcsin(np.sqrt(np.asarray(p)))


def prepare(
    thetas: Sequence[float],
    phis: Sequence[float] | None = None,
    num_qubits: int | None = None,
) -> QuantumCircuit:
    """Prepare qubit i in cos(theta_i/2)|0> + exp(i phi_i) sin(theta_i/2)|1>.

    The circuit has ``num_qubits`` qubits (default: one per angle). Qubits
    beyond ``len(thetas)`` are left in |0> and serve as ancillas.
    """
    n = len(thetas)
    if phis is None:
        phis = [0.0] * n
    if len(phis) != n:
        raise ValueError("thetas and phis must have the same length")
    total = n if num_qubits is None else num_qubits
    if total < n:
        raise ValueError("num_qubits is smaller than the number of variables")

    qc = QuantumCircuit(total)
    for i, (theta, phi) in enumerate(zip(thetas, phis)):
        qc.ry(theta, i)
        qc.p(phi, i)
    return qc
