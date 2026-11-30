"""Reproduce every result of the project and write the logs to ``results/``.

Usage (from the project root, with the environment of ``requirements.txt``):

    python reproduce.py

It runs the test suite, re-executes the notebooks in place, regenerates
the figures in ``figures/`` (including the circuit diagrams) and saves the printed output of every notebook as
a text log. All random seeds are fixed in the notebooks.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
NOTEBOOKS = sorted((ROOT / "notebooks").glob("0*.ipynb"))


def run_tests() -> bool:
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    (RESULTS / "tests.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
    print(completed.stdout.strip().splitlines()[-1])
    return completed.returncode == 0


def run_notebook(path: Path) -> bool:
    start = time.time()
    notebook = nbformat.read(path, 4)
    NotebookClient(
        notebook,
        timeout=3600,
        kernel_name="python3",
        resources={"metadata": {"path": str(path.parent)}},
    ).execute()
    nbformat.write(notebook, path)

    lines, clean = [], True
    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue
        for output in cell.outputs:
            if output.output_type == "stream":
                lines.append(output.text)
                clean = clean and output.name != "stderr"
            elif output.output_type == "error":
                lines.append(f"ERROR {output.ename}: {output.evalue}\n")
                clean = False
    (RESULTS / f"{path.stem}.log").write_text("".join(lines), encoding="utf-8")
    print(f"{path.name}: {'ok' if clean else 'PROBLEMS'} ({time.time() - start:.0f} s)")
    return clean


def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    ok = run_tests()
    for path in NOTEBOOKS:
        ok = run_notebook(path) and ok
    import make_circuit_figures

    make_circuit_figures.main()
    print("all results reproduced" if ok else "something failed; see results/")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
