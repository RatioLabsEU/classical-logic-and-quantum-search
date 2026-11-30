"""Classical connectives as reversible gates.

Each function appends gates to ``qc`` that write the result of the connective
onto ``out``, which must be a fresh ancilla in |0>. The input qubits are left
unchanged, so they can be reused by later gates. No measurement is added.
"""

from __future__ import annotations

from qiskit import QuantumCircuit


def not_(qc: QuantumCircuit, a: int, out: int) -> None:
    """out <- NOT a."""
    qc.cx(a, out)
    qc.x(out)


def and_(qc: QuantumCircuit, a: int, b: int, out: int) -> None:
    """out <- a AND b (Toffoli gate)."""
    qc.ccx(a, b, out)


def or_(qc: QuantumCircuit, a: int, b: int, out: int) -> None:
    """out <- a OR b, as NOT((NOT a) AND (NOT b))."""
    qc.x(a)
    qc.x(b)
    qc.ccx(a, b, out)
    qc.x(out)
    qc.x(a)
    qc.x(b)


def implies_(qc: QuantumCircuit, a: int, b: int, out: int) -> None:
    """out <- a IMPLIES b, as NOT(a AND (NOT b))."""
    qc.x(b)
    qc.ccx(a, b, out)
    qc.x(out)
    qc.x(b)
