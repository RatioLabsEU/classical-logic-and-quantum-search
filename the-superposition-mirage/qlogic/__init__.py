"""Classical logic gates acting on qubits prepared in superposition.

Every gate in this package is a classical reversible gate (X, CNOT, Toffoli),
i.e. a permutation of the computational basis. The only non-classical
ingredient is the state preparation.
"""

from .states import prepare, theta_from_truth, truth_from_theta
from .gates import and_, implies_, not_, or_
from .cnf import CnfLayout, cnf_eval, compile_cnf, count_solutions
from .evaluate import (
    classical_ones,
    sample_ones,
    truth_degree,
)

__all__ = [
    "prepare",
    "theta_from_truth",
    "truth_from_theta",
    "and_",
    "or_",
    "not_",
    "implies_",
    "CnfLayout",
    "compile_cnf",
    "cnf_eval",
    "count_solutions",
    "truth_degree",
    "sample_ones",
    "classical_ones",
]
