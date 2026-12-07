"""Finite-depth single-qubit braid compilation using Bradiant and an analytic oracle."""
import argparse
import json
import math

import numpy as np

from bradiant import BraidRepresentation, __version__, fibonacci


def error(target, matrix):
    return max(0.0, 1.0 - abs(np.trace(target.conj().T @ matrix)) / 2.0)


def compile_study(depth):
    rep = BraidRepresentation(fibonacci(), "tau", 3, "tau")
    channels = [state[frozenset((0, 1))] for state in rep.basis]
    order = [channels.index(charge) for charge in ("1", "tau")]
    actual = {i: rep.generator(i)[np.ix_(order, order)] for i in (1, 2)}
    phi = (1 + math.sqrt(5)) / 2
    F = np.array([[1 / phi, phi ** -0.5], [phi ** -0.5, -1 / phi]])
    R = np.diag(np.exp(1j * np.pi * np.array([-4 / 5, 3 / 5])))
    oracle = {1: R, 2: F.conj().T @ R @ F}
    for matrices in (actual, oracle):
        for i in (1, 2):
            matrices[-i] = matrices[i].conj().T
    targets = {
        "H": np.array([[1, 1], [1, -1]]) / math.sqrt(2),
        "X": np.array([[0, 1], [1, 0]]),
        "T": np.diag([1, np.exp(1j * np.pi / 4)]),
    }
    ident = np.eye(2, dtype=complex)
    best = {name: (error(target, ident), ()) for name, target in targets.items()}
    frontier = [((), ident, ident)]
    rows = []
    maximum = 0.0
    count = 0
    for level in range(depth + 1):
        for word, a, b in frontier:
            maximum = max(maximum, float(np.max(np.abs(a - b))))
            count += 1
            for name, target in targets.items():
                value = error(target, a)
                if value < best[name][0] - 1e-14:
                    best[name] = (value, word)
        rows.append({
            "max_length": level,
            "words_at_length": len(frontier),
            "cumulative_words": count,
            "targets": {name: {"error": float(value), "word": list(word)}
                        for name, (value, word) in best.items()},
        })
        if level < depth:
            frontier = [
                (word + (letter,), actual[letter] @ a, oracle[letter] @ b)
                for word, a, b in frontier for letter in (1, -1, 2, -2)
                if not word or letter != -word[-1]
            ]
    if maximum > 1e-10:
        raise RuntimeError(f"Analytic braid cross-check failed: {maximum}")
    return {
        "bradiant_version": __version__,
        "numpy_version": np.__version__,
        "basis": ["1", "tau"],
        "objective": "one_minus_absolute_normalized_trace_overlap",
        "max_analytic_matrix_discrepancy": maximum,
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=7, choices=range(0, 9))
    args = parser.parse_args()
    print(json.dumps(compile_study(args.depth), indent=2, sort_keys=True))
