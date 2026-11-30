"""Draw the circuits used in each step, as figures in ``figures/``.

Usage (from the project root):  python make_circuit_figures.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.circuit import Parameter

from qlogic import style
from qlogic.ghz import ghz_resource, measurement_layer

FIGURES = Path(__file__).resolve().parent / "figures"


def _registers(*names: str, clbit: bool = True) -> QuantumCircuit:
    qubits = [QuantumRegister(1, name) for name in names]
    return QuantumCircuit(*qubits, *([ClassicalRegister(1, "c")] if clbit else []))


def step1() -> QuantumCircuit:
    qc = _registers("x1", "x2", "out")
    qc.ry(Parameter("θ₁"), 0)
    qc.p(Parameter("φ₁"), 0)
    qc.ry(Parameter("θ₂"), 1)
    qc.p(Parameter("φ₂"), 1)
    qc.barrier()
    qc.ccx(0, 1, 2)
    qc.measure(2, 0)
    return qc


def step2(shared: bool) -> QuantumCircuit:
    qc = _registers("x", "x'" if not shared else "copy", "out")
    theta = Parameter("θ")
    qc.ry(theta, 0)
    if not shared:
        qc.ry(theta, 1)
    qc.barrier()
    if shared:
        qc.cx(0, 1)
    qc.x(1)
    qc.ccx(0, 1, 2)
    qc.measure(2, 0)
    return qc


def step3(anticorrelated: bool) -> QuantumCircuit:
    qc = _registers("A", "B", "out")
    qc.h(0)
    qc.cx(0, 1)
    if anticorrelated:
        qc.x(1)
    qc.barrier()
    qc.ccx(0, 1, 2)
    qc.measure(2, 0)
    return qc


def step4() -> QuantumCircuit:
    registers = [QuantumRegister(1, name) for name in ("x1", "x2", "x3")]
    output = QuantumRegister(1, "out")
    result = ClassicalRegister(3, "c")
    qc = QuantumCircuit(*registers, output, result)
    variables = [register[0] for register in registers]
    helper = [output[0]]

    def box(label: str, width: int):
        return QuantumCircuit(width, name=label).to_gate(label=label)

    qc.append(box("A", 3), variables)
    qc.x(helper)
    qc.h(helper)
    qc.barrier()
    qc.append(box("S_f : formula", 4), [*variables, *helper])
    qc.append(box("A†", 3), variables)
    qc.append(box("S_0 : all zero?", 4), [*variables, *helper])
    qc.append(box("A", 3), variables)
    qc.barrier()
    qc.measure(variables, result)
    return qc


def epilogue() -> QuantumCircuit:
    qc = QuantumCircuit(3, 3)
    qc.compose(ghz_resource(), inplace=True)
    qc.barrier()
    qc.compose(measurement_layer((1, 1, 0)), inplace=True)
    qc.measure(range(3), range(3))
    return qc


def _save(
    circuits: list[tuple[str, QuantumCircuit]], filename: str, width: float, height: float, margin: float = 0.0
) -> None:
    """Draw the circuits side by side. ``margin`` leaves that fraction of the width empty on each side,
    so that a single small circuit is drawn at the same scale as the two-circuit figures."""
    fig = plt.figure(figsize=(width, height), constrained_layout=True)
    if margin:
        grid = fig.add_gridspec(1, len(circuits) + 2, width_ratios=[margin, *[(1 - 2 * margin) / len(circuits)] * len(circuits), margin])
        axes = [fig.add_subplot(grid[0, i + 1]) for i in range(len(circuits))]
    else:
        grid = fig.add_gridspec(1, len(circuits))
        axes = [fig.add_subplot(grid[0, i]) for i in range(len(circuits))]
    for ax, (title, circuit) in zip(axes, circuits):
        circuit.draw("mpl", ax=ax, fold=-1, style="bw", plot_barriers=True)
        ax.set_title(title, fontsize=10, loc="left", color=style.INK)
    # With a margin, keep the full canvas: the default tight bounding box would crop the empty sides.
    fig.savefig(FIGURES / filename, **({"bbox_inches": Bbox.from_bounds(0, 0, width, height)} if margin else {}))
    plt.close(fig)
    print(filename)


def main() -> None:
    style.apply()
    FIGURES.mkdir(exist_ok=True)
    _save([("Step 1: superposed inputs, one Toffoli gate, Z measurement", step1())], "circuit_step1.png", 9.5, 2.6, margin=0.25)
    _save(
        [("x AND NOT x with independent copies", step2(False)), ("x AND NOT x with a shared variable", step2(True))],
        "circuit_step2.png", 9.5, 2.6,
    )
    _save(
        [("Maximally correlated inputs, (|00⟩+|11⟩)/√2", step3(False)), ("Maximally anticorrelated inputs, (|01⟩+|10⟩)/√2", step3(True))],
        "circuit_step3.png", 9.5, 2.6,
    )
    _save([("Step 4: prior A, then one Grover iteration (repeated k times), then measure", step4())], "circuit_step4.png", 9.0, 3.0)
    _save([("Epilogue: GHZ state, then X or Y measurements chosen by the parity computer (here a = b = 1)", epilogue())], "circuit_epilogue.png", 8.5, 2.6)


if __name__ == "__main__":
    main()
