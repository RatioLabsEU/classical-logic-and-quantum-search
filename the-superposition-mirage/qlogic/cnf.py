"""Compile a CNF formula into a classical reversible circuit.

Clauses use the DIMACS convention: a clause is a sequence of non-zero
integers, where ``k`` stands for variable ``k`` (1-based) and ``-k`` for its
negation. Example: ``[[1, 2], [-1, 3]]`` is (x1 OR x2) AND (NOT x1 OR x3).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import product

from qiskit import QuantumCircuit

Clause = Sequence[int]


@dataclass(frozen=True)
class CnfLayout:
    """Qubit indices used by a compiled CNF circuit."""

    variables: tuple[int, ...]
    clauses: tuple[int, ...]
    output: int

    @property
    def num_qubits(self) -> int:
        return self.output + 1


def cnf_eval(clauses: Sequence[Clause], bits: Sequence[int]) -> bool:
    """Evaluate the formula classically on an assignment (bits[i] is variable i+1)."""
    return all(
        any(bits[abs(lit) - 1] == (1 if lit > 0 else 0) for lit in clause)
        for clause in clauses
    )


def count_solutions(clauses: Sequence[Clause], num_vars: int) -> int:
    """Number of satisfying assignments, by brute force."""
    return sum(cnf_eval(clauses, bits) for bits in product((0, 1), repeat=num_vars))


def _multi_controlled_x(qc: QuantumCircuit, controls: Sequence[int], target: int) -> None:
    if len(controls) == 1:
        qc.cx(controls[0], target)
    elif len(controls) == 2:
        qc.ccx(controls[0], controls[1], target)
    else:
        qc.mcx(list(controls), target)


def _clause_circuit(qc: QuantumCircuit, clause: Clause, target: int) -> None:
    """target <- OR of the literals in the clause. Self-inverse."""
    variables = [abs(lit) - 1 for lit in clause]
    # After these X gates each control is 1 exactly when its literal is false.
    positive = [abs(lit) - 1 for lit in clause if lit > 0]
    for q in positive:
        qc.x(q)
    _multi_controlled_x(qc, variables, target)
    for q in positive:
        qc.x(q)
    qc.x(target)


def compile_cnf(
    clauses: Sequence[Clause],
    num_vars: int,
    uncompute: bool = False,
) -> tuple[QuantumCircuit, CnfLayout]:
    """Build a reversible circuit that writes the value of the formula on one qubit.

    Layout: variables on qubits ``0 .. num_vars-1``, one ancilla per clause,
    then the output qubit. Ancillas and output must start in |0>. Variables are
    left unchanged. With ``uncompute=True`` the clause ancillas are returned to
    |0>, so that the output is the only qubit correlated with the variables.
    """
    if not clauses:
        raise ValueError("the formula needs at least one clause")
    for clause in clauses:
        if not clause:
            raise ValueError("empty clauses are not supported")
        variables = [abs(lit) for lit in clause]
        if 0 in variables or max(variables) > num_vars:
            raise ValueError(f"literal out of range in clause {list(clause)}")
        if len(set(variables)) != len(variables):
            raise ValueError(f"repeated variable in clause {list(clause)}")

    m = len(clauses)
    layout = CnfLayout(
        variables=tuple(range(num_vars)),
        clauses=tuple(range(num_vars, num_vars + m)),
        output=num_vars + m,
    )
    qc = QuantumCircuit(layout.num_qubits)

    for clause, ancilla in zip(clauses, layout.clauses):
        _clause_circuit(qc, clause, ancilla)
    _multi_controlled_x(qc, layout.clauses, layout.output)
    if uncompute:
        for clause, ancilla in reversed(list(zip(clauses, layout.clauses))):
            # The clause block is X-conjugated MCX followed by X on the target;
            # undo it in reverse order.
            qc.x(ancilla)
            positive = [abs(lit) - 1 for lit in clause if lit > 0]
            for q in positive:
                qc.x(q)
            _multi_controlled_x(qc, [abs(lit) - 1 for lit in clause], ancilla)
            for q in positive:
                qc.x(q)
    return qc, layout
