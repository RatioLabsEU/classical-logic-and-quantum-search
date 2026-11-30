"""Read the truth degree of a qubit: exactly, by sampling, or classically."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def truth_degree(circuit: QuantumCircuit, qubit: int) -> float:
    """Exact probability of measuring ``qubit`` in |1> (Z basis)."""
    return float(Statevector(circuit).probabilities([qubit])[1])


def sample_ones(
    circuit: QuantumCircuit,
    qubit: int,
    shots: int = 1024,
    seed: int | None = None,
) -> int:
    """Measure ``qubit`` in the Z basis ``shots`` times; return how often it reads 1."""
    qc = circuit.copy()
    register = ClassicalRegister(1, "out")
    qc.add_register(register)
    qc.measure(qubit, register[0])
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return int(result[0].data.out.get_counts().get("1", 0))


def classical_ones(
    function: Callable[..., bool],
    probabilities: Sequence[float],
    shots: int = 1024,
    seed: int | None = None,
) -> int:
    """Classical Monte Carlo baseline with no quantum simulation involved.

    Draw independent Bernoulli bits with the given probabilities, apply the
    Boolean ``function`` to each draw, and return how often it is true.
    """
    rng = np.random.default_rng(seed)
    bits = rng.random((shots, len(probabilities))) < np.asarray(probabilities)
    return int(sum(bool(function(*row)) for row in bits))
