# Finite-depth Fibonacci braid compilation

This computational case study asks how the achievable approximation of selected
single-qubit gates varies with the length of a braid word. It uses the
two-dimensional total-tau sector of three Fibonacci anyons, with logical basis
ordered by the first-pair charge (vacuum, tau). The generators follow the
standard Fibonacci F and R conventions discussed in Pachos (2012),
*Introduction to Topological Quantum Computation*, DOI:
[10.1017/CBO9780511792908](https://doi.org/10.1017/CBO9780511792908).

Run from the repository root after installing the package:

    python -m pip install -e '.[dev]'
    python research/compile_fibonacci.py > compilation.json

All freely reduced words over sigma1, sigma2 and their inverses are enumerated
through depth seven by default, including the identity. Words are applied
left-to-right. The objective is 1 - |Tr(U_target^dagger U_word)| / 2, a
global-phase-invariant trace-overlap error (not average gate infidelity).
Targets are Hadamard, X and T in the declared logical basis. The report gives
cumulative best error and a witness word at each depth, the number of words
examined, and an independent-formula cross-check for every enumerated word.
The analytic comparison is implemented separately using explicit 2x2 F and R
matrices, not Bradiant's fusion-tree rotation machinery. The enumeration
excludes immediate inverse pairs; it does not quotient all braid relations,
and the results do not prove unrestricted optimality.

The study illustrates a downstream computational task using the library.
It does not demonstrate third-party adoption, formal independent human review,
a physical gate implementation, or a new compilation algorithm.
CI publishes the executed JSON output for each tested Python version.
