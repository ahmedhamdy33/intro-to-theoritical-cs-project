"""Compare SC and QSC (time, repairs) as in the paper's experiments (small scale).

Usage:  python benchmark.py
The 'impact' is repairs / transitions of the final DFA; 'gain' follows the paper:
  gain = 1 - t_QSC/t_SC            if QSC is faster
  gain = t_SC/t_QSC - 1 (negative)  otherwise
"""
import time

from cs311_qsc import subset_construction, quick_subset_construction, dfa_equivalent
from cs311_qsc import NFA
from cs311_qsc.examples import nth_from_end, random_nfa


def mostly_deterministic(n):
    """A long deterministic chain with ONE point of nondeterminism near its end
    (like the paper's 'weak' NFAs: very few repairs are needed)."""
    delta = {}
    for i in range(n):
        for a in "ab":
            delta[(f"w{i}", a)] = {f"w{i + 1}"}
    delta[(f"w{n - 3}", "a")] = {f"w{n - 2}", f"w{n - 1}"}  # the single singularity
    return NFA({f"w{i}" for i in range(n + 1)}, {"a", "b"}, delta, "w0", {f"w{n}"})


def timeit(fn, nfa, repeat):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn(nfa)
        best = min(best, time.perf_counter() - t0)
    return best, result


def row(label, nfa, repeat=3):
    t_sc, sc = timeit(subset_construction, nfa, repeat)
    t_q, (qsc, stats) = timeit(quick_subset_construction, nfa, repeat)
    assert dfa_equivalent(sc, qsc)  # never trust a benchmark without a correctness check
    impact = stats.repairs / max(1, stats.transitions_final)
    ratio = t_q / t_sc
    gain = 1 - ratio if ratio <= 1 else 1 / ratio - 1
    print(f"{label:<22} NFA={len(nfa.states):>3} DFA={len(sc.states):>5} "
          f"SC={t_sc * 1000:8.2f}ms QSC={t_q * 1000:8.2f}ms "
          f"repairs={stats.repairs:>5} impact={impact:5.2f} gain={gain:6.2f}")


if __name__ == "__main__":
    print("--- 'bad' NFAs: n+1 states, 2^n DFA states (both exponential) ---")
    for n in (4, 6, 8, 10):
        row(f"nth_from_end({n})", nfa=nth_from_end(n), repeat=1)
    print("\n--- random NFAs (seed fixed, 30 states, no epsilon) ---")
    for b in (1.05, 1.2, 1.5, 2.0):
        row(f"branching={b}", random_nfa(30, branching=b, seed=7), repeat=3)
    print("\n--- mostly deterministic NFA: one singularity (QSC's favourable case) ---")
    for n in (200, 2000):
        row(f"chain n={n}", mostly_deterministic(n), repeat=3)
    print("\n--- random NFAs with epsilon-moves (30 states) ---")
    for e in (0.1, 0.3):
        row(f"eps_density={e}", random_nfa(30, branching=1.2, eps_density=e, seed=7), repeat=3)
