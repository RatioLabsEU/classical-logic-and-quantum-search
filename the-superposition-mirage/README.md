# The Superposition Mirage · code and notebooks

What logic comes out when ordinary classical gates (NOT, AND, OR, IMPLIES) are fed with qubits in superposition?

This folder answers that question with code. It accompanies the article [*The Superposition Mirage*](https://ratiolabs.eu/research/the-superposition-mirage/) (also [on Medium](https://medium.com/@ratiolabsEU/the-superposition-mirage-fb718ef510be)) and is part of the project [Classical Logic and Quantum Search](../README.md). The gates are classical reversible gates (X, CNOT, Toffoli), the inputs are qubits prepared in superposition or in correlated states, and the *truth degree* of a formula is the probability of reading 1 on its output qubit.

The short answer: as long as everything is prepared and measured in one basis, nothing quantum happens. The circuit is a classical probability calculator, and an entangled input can be replaced by a shared classical coin. The quantum resource appears when the basis is changed, either between blocks of classical logic or at the measurement.

The results here come with the code that produced them.

## Notebooks

| Notebook | Question | Result |
|---|---|---|
| [1. The mirage](notebooks/01_the_mirage.ipynb) | Do superposed inputs give a many-valued logic? | AND, OR and IMPLIES follow the product rule for independent events; phases have no effect; a classical sampler gives the same statistics. With a variable shared through a CNOT, `x AND x = p` and `x AND NOT x = 0`: Boolean probability, not fuzzy logic |
| [2. Correlation selects the fuzzy logic](notebooks/02_correlation_and_tnorms.ipynb) | What changes if the inputs are correlated? | The same Toffoli gate returns the Łukasiewicz, product or minimum t-norm depending on the correlation of its inputs. A classical mixture with the same joint distribution gives identical outputs, so entanglement is not needed |
| [3. Where quantum enters](notebooks/03_where_quantum_enters.ipynb) | When does the same logic give a quantum advantage? | Interleaving the classical logic with rotation layers finds a satisfying assignment in about 1/√a iterations, against about 1/a samples, and estimates the truth degree a with an error 9.2 times below sampling at the same cost; the product of queries and rotation layers grows linearly with the search space |
| [4. When the state does the work](notebooks/04_when_the_state_does_the_work.ipynb) | Can a quantum state do what classical correlation cannot? | A computer limited to XOR and NOT computes NAND with certainty using a GHZ state; classical strategies reach at most 3/4, and the dephased state gives 1/2 |
| [5. Independent check](notebooks/05_independent_check.ipynb) | Are the numbers right, or only reproducible? | The numbers quoted in the article, computed a second time in plain NumPy, without Qiskit and without the package `qlogic/`, and compared one by one with the article |

Notebook numbers and the steps of the article do not coincide: notebook 1 covers the setup and steps 1 and 2; notebook 2, the detour on fuzzy logic and step 3; notebook 3, step 4; notebook 4, the epilogue. Notebook 5 checks the numbers of all of them.

## Where each result comes from

Most of what the notebooks show is found in the published literature. This table says where each piece comes from. Among the papers we read, we did not find three observations made here; they are marked in the table. If we find any of the three elsewhere, we will add the reference.

| Result | Status |
|---|---|
| Product rule for a Toffoli gate on independent qubits; non-idempotent conjunction with one register per occurrence | Published: Cattaneo, Dalla Chiara, Giuntini, Leporini, *Int. J. Theor. Phys.* 43 (2004) 1803. Reproduced here |
| Output of the Toffoli gate on non-factorized inputs = product + correction term; Werner-state example | Published: Freytes, Sergioli, *Rep. Math. Phys.* 74 (2014) 159. Reproduced here |
| `p(AND) = tr((P1 ⊗ P1) ρ)`, upper bound by the marginals, Bell-state example | Published: Dalla Chiara, Giuntini, Leporini, Sergioli, *Math. Slovaca* 66 (2016) 313. Reproduced here |
| Correlated AND gate between the Fréchet–Hoeffding bounds, for classical bits | Published: Miralles-Dolz, Gray, Patelli, Ferson, IPMU 2022 |
| Amplitude amplification and estimation; a product prior with one rotation per variable | Published: Brassard, Høyer, Mosca, Tapp, *Contemp. Math.* 305 (2002) 53; Riguzzi, ECAI 2020 and *Quantum Mach. Intell.* 6 (2024) 73; Suzuki et al., *Quantum Inf. Process.* 19 (2020) 75. Reproduced here |
| Trade-off between queries and basis-changing layers | Published: Shi, *Theor. Comput. Sci.* 344 (2005) 335. Illustrated here |
| NAND from a GHZ state and a parity computer | Published: Anders, Browne, *Phys. Rev. Lett.* 102 (2009) 050502. Reproduced here |
| A variable shared through a CNOT restores idempotence and non-contradiction | Observation 1. Not found in the papers we read |
| The lower Fréchet–Hoeffding bound for the Toffoli gate, and the reading of both bounds as the Łukasiewicz and Gödel t-norms obtained exactly with one gate | Observation 2. A combination of the two literatures above. Not found in the papers we read |
| The "holistic" behaviour of the conjunction does not characterise entanglement | Published: Freytes, Giuntini, Leporini, Sergioli, *Int. J. Theor. Phys.* 54 (2015) 4518. The dephasing control shown here is a direct check of it, and follows from the published trace formula |
| The implication under each coupling, and the fact that no single state gives both the Łukasiewicz conjunction and the Łukasiewicz implication | The three implications are known QL-operations (Baczyński, Jayaram, *Fuzzy Sets Syst.* 161 (2010) 158, Table 6). Reproduced here. Observation 3: reading each as an input state, and the remark that no single state gives both. Not found in the papers we read |

"Not found" is a statement about what we read, not about the whole literature. The papers we read are listed under [References](#references) and cited in the notebooks, each next to the result it supports. Three sources of the same line of work we could not read in full, and we do not cite them for any specific claim:

- M. L. Dalla Chiara, R. Giuntini, R. Leporini, G. Sergioli, *Quantum Computation and Logic*, Springer (2018). We read the preface, the table of contents and the index, not the chapters.
- M. L. Dalla Chiara, R. Giuntini, R. Leporini, "Logics from quantum computation", *Int. J. Quantum Inf.* 3 (2005) 293. We read a preprint of January 2004, not the published version.
- M. Baczyński, B. Jayaram, *Fuzzy Implications*, Springer (2008). We read the chapter abstracts only.

## Reproduce

From this folder:

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt      # Python 3.12 or later
.venv/bin/python reproduce.py
# On Windows: .venv\Scripts\pip install -r requirements.txt and .venv\Scripts\python reproduce.py
```

`reproduce.py` is a convenience, not a requirement: it runs the test suite, re-executes the five notebooks one after another, regenerates the figures in `figures/` and writes the printed output of each notebook to `results/`. Every notebook can also be opened and run on its own. The logs of our own run (Python 3.14) are in [`results/`](results/). All random seeds are fixed.

### Two routes to the same numbers

Notebooks 1 to 4 build the circuits in Qiskit through the package [`qlogic/`](qlogic/). Running them again shows that the code gives the same numbers every time; it would not reveal an error inside `qlogic/`, which would be reproduced faithfully.

[Notebook 5](notebooks/05_independent_check.ipynb) is the second route. It imports NumPy and nothing else: states are arrays of amplitudes, a classical gate is a permutation of bit strings, a measurement is a sum of squared moduli. It recomputes the numbers quoted in the article, prints each one next to the value in the article, and stops with an error if any of them differs or if Qiskit or `qlogic/` has been imported. Its output is in [`results/05_independent_check.log`](results/05_independent_check.log).

Main limits (stated in full in the notebook): the sampled means of notebook 1 and the maximum-likelihood runs of notebook 3 depend on their random numbers, so notebook 5 checks them statistically instead of digit for digit; in step 4 it applies `S_f` directly rather than compiling the formula into X, CNOT and Toffoli gates with work qubits (which [`tests/test_cnf.py`](tests/test_cnf.py) checks); and it does not redraw the figures.

Everything was run on a classical, noiseless statevector simulator (Qiskit 2.6.2). Nothing in this folder was run on quantum hardware.

## Layout

| Path | What it is |
|---|---|
| [`qlogic/`](qlogic/) | State preparation, classical gates, CNF compiler, correlated input states, amplitude amplification, maximum-likelihood estimation, GHZ protocol |
| [`tests/`](tests/) | Tests of the functions of `qlogic/` against brute-force classical evaluation and closed forms |
| [`notebooks/`](notebooks/) | The five notebooks, stored with their outputs. The fifth uses neither Qiskit nor `qlogic/` |
| [`figures/`](figures/) | Figures generated by the notebooks, and circuit diagrams drawn by `make_circuit_figures.py` |
| [`results/`](results/) | Logs of our run of `reproduce.py` |

## How this work is done

This is a review and a reproducible lab built on published work, not a report of new results. AI assistance was used to write the numerical and circuit code (Python, Qiskit). RatioLabs takes responsibility for the content.

The code, notebooks and run logs that produce the numbers and figures of the article are in this folder.

The numbers quoted in the article are computed twice, by two routes that share no code: through Qiskit and `qlogic/` in notebooks 1 to 4, and in plain NumPy in notebook 5 (see "Two routes to the same numbers" above).

The literature was collected from public sources in November 2026. Statements about what a paper contains were checked against the paper itself; where we could only read an abstract or a bibliographic record, we do not cite the paper for a specific claim.

## References

The references of the article [*The Superposition Mirage*](https://ratiolabs.eu/research/the-superposition-mirage/). The notebooks cite each one next to the result it supports, together with a few more that the article does not use.

- J. Anders, D. E. Browne, "Computational power of correlations", *Phys. Rev. Lett.* 102, 050502 (2009). DOI `10.1103/PhysRevLett.102.050502`, arXiv `0805.1002`.
- M. Baczyński, B. Jayaram, "QL-implications: some properties and intersections", *Fuzzy Sets Syst.* 161, 158 (2010). DOI `10.1016/j.fss.2008.09.021`.
- G. Brassard, P. Høyer, M. Mosca, A. Tapp, "Quantum amplitude amplification and estimation", *Contemp. Math.* 305, 53 (2002). DOI `10.1090/conm/305/05215`, arXiv `quant-ph/0005055`.
- G. Cattaneo, M. L. Dalla Chiara, R. Giuntini, R. Leporini, "An unsharp logic from quantum computation", *Int. J. Theor. Phys.* 43, 1803 (2004). DOI `10.1023/B:IJTP.0000048821.56239.cb`, arXiv `quant-ph/0201013`.
- M. L. Dalla Chiara, R. Giuntini, A. Ledda, R. Leporini, G. Sergioli, "Entanglement as a semantic resource", *Found. Phys.* 40, 1494 (2010). DOI `10.1007/s10701-010-9407-5`.
- M. L. Dalla Chiara, R. Giuntini, R. Leporini, G. Sergioli, "Holistic logical arguments in quantum computation", *Math. Slovaca* 66, 313 (2016). DOI `10.1515/ms-2015-0138`, arXiv `1602.07516`.
- H. Freytes, R. Giuntini, R. Leporini, G. Sergioli, "Entanglement and quantum logical gates. Part I", *Int. J. Theor. Phys.* 54, 4518 (2015). DOI `10.1007/s10773-015-2668-1`.
- H. Freytes, G. Sergioli, "Fuzzy approach for Toffoli gate in quantum computation with mixed states", *Rep. Math. Phys.* 74, 159 (2014). DOI `10.1016/S0034-4877(15)60014-3`.
- H. Freytes, G. Sergioli, A. Aricò, "Representing continuous t-norms in quantum computation with mixed states", *J. Phys. A* 43, 465306 (2010). DOI `10.1088/1751-8113/43/46/465306`.
- A. Gilio, G. Sanfilippo, "Compound conditionals, Fréchet–Hoeffding bounds, and Frank t-norms", *Int. J. Approx. Reason.* 136, 168 (2021). DOI `10.1016/j.ijar.2021.06.006`, arXiv `2010.14382`.
- M. Mas, M. Monserrat, J. Torrens, "QL-implications versus D-implications", *Kybernetika* 42, 351 (2006). DML-CZ `135719`.
- E. Miralles-Dolz, A. Gray, E. Patelli, S. Ferson, "Correlated Boolean operators for uncertainty logic", IPMU 2022, *CCIS* 1601, 798. DOI `10.1007/978-3-031-08971-8_64`.
- R. Raussendorf, "Contextuality in measurement-based quantum computation", *Phys. Rev. A* 88, 022322 (2013). DOI `10.1103/PhysRevA.88.022322`, arXiv `0907.5449`.
- F. Riguzzi, "Quantum algorithms for weighted constrained sampling and weighted model counting", *Quantum Mach. Intell.* 6, 73 (2024). DOI `10.1007/s42484-024-00209-5`, arXiv `2407.12816`.
- Y. Shi, "Quantum and classical tradeoffs", *Theor. Comput. Sci.* 344, 335 (2005). DOI `10.1016/j.tcs.2005.03.053`, arXiv `quant-ph/0312213`.
- Y. Suzuki, S. Uno, R. Raymond, T. Tanaka, T. Onodera, N. Yamamoto, "Amplitude estimation without phase estimation", *Quantum Inf. Process.* 19, 75 (2020). DOI `10.1007/s11128-019-2565-2`, arXiv `1904.10246`.

## Contact

info@ratiolabs.eu

## License

Code in this repository is licensed under the Apache License, Version 2.0. See [LICENSE](../LICENSE).

Copyright 2026 [RatioLabs](https://www.ratiolabs.eu)
