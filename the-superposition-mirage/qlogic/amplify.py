"""Amplitude amplification of a CNF formula under a product prior.

The circuit alternates blocks of classical reversible logic with layers of
single-qubit rotations (the only basis-changing gates):

    A = product of Ry(theta_i)       prior over assignments
    S_f                              the compiled CNF circuit acting on an ancilla in |->
    S_0                              X-conjugated multi-controlled X on the same ancilla

One Grover iteration is A S_0 A^dagger S_f (up to a global phase). Both
reflections are classical reversible circuits; the phases come from the |->
ancilla. This is the weighted Grover operator of Riguzzi (2020, 2024), a case
of the amplitude amplification of Brassard, Hoyer, Mosca and Tapp (2002).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from .cnf import Clause, CnfLayout, _multi_controlled_x, cnf_eval, compile_cnf
from .states import prepare


def grover_circuit(
    clauses: Sequence[Clause],
    num_vars: int,
    thetas: Sequence[float],
    iterations: int,
    phis: Sequence[float] | None = None,
) -> tuple[QuantumCircuit, CnfLayout]:
    """Prior preparation followed by ``iterations`` Grover iterations."""
    logic, layout = compile_cnf(clauses, num_vars, uncompute=True)
    variables = list(layout.variables)
    prior = prepare(thetas, phis)

    qc = QuantumCircuit(layout.num_qubits)
    qc.compose(prior, variables, inplace=True)
    qc.x(layout.output)
    qc.h(layout.output)  # ancilla in |->: flipping it multiplies the branch by -1
    for _ in range(iterations):
        qc.compose(logic, inplace=True)  # S_f
        qc.compose(prior.inverse(), variables, inplace=True)
        qc.x(variables)
        _multi_controlled_x(qc, variables, layout.output)  # S_0
        qc.x(variables)
        qc.compose(prior, variables, inplace=True)
    return qc, layout


def success_probability(circuit: QuantumCircuit, clauses: Sequence[Clause], num_vars: int) -> float:
    """Exact probability that measuring the variables yields a satisfying assignment."""
    probabilities = Statevector(circuit).probabilities(list(range(num_vars)))
    return float(
        sum(
            p
            for index, p in enumerate(probabilities)
            if cnf_eval(clauses, [(index >> q) & 1 for q in range(num_vars)])
        )
    )


def predicted_success(a, iterations):
    """sin^2((2k + 1) arcsin sqrt(a)): success after k iterations from initial probability a."""
    return np.sin((2 * np.asarray(iterations) + 1) * np.arcsin(np.sqrt(a))) ** 2


def optimal_iterations(a: float) -> int:
    """Number of iterations that brings the success probability closest to 1."""
    if not 0 < a <= 1:
        raise ValueError("the initial success probability must lie in (0, 1]")
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(a)))))


def rotation_layers(iterations: int) -> int:
    """Layers of basis-changing gates in ``grover_circuit``: one to prepare, two per iteration."""
    return 2 * iterations + 1
