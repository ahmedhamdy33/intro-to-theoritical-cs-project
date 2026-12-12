# CS311: Quick Subset Construction in Python

Individual final project (Phase 2) for **CS311 Introduction to Theoretical Computer Science**.
Author: **Ahmed Hamdy Mohammed**, student ID 24030277.

## Paper

M. Dusi and G. Lamperti, **"Quick Subset Construction"**, *Software: Practice and Experience* (Wiley),
vol. 53, no. 11, pp. 2092-2132, 2023.
DOI: [10.1002/spe.3246](https://doi.org/10.1002/spe.3246)

The paper's original implementation (C++, by the authors) is at
<https://github.com/MicheleDusi/QuickSubsetConstruction>. I did **not** copy or translate it:
the code in this repository was written by me from the paper's description and the CS311 lectures
(Lecture 02 DFA, Lecture 03 NFA and equivalence).

## What the paper does

The classical *Subset Construction* (SC, Lecture 03) turns an NFA into a DFA by building a brand new
automaton whose states are sets of NFA states. *Quick Subset Construction* (QSC) instead **edits the NFA in
place** and repairs only the places where it is nondeterministic (called *singularities*), so the
deterministic part is not rebuilt. The paper proves that QSC produces the same DFA as SC (Theorem 1)
and shows by experiments that it is much faster when few repairs are needed.

## What is implemented

| File | Content |
|------|---------|
| `cs311_qsc/automata.py` | `NFA` (with epsilon-closure, simulation, epsilon removal) and `DFA` classes, table printing |
| `cs311_qsc/subset_construction.py` | classical Subset Construction (baseline) |
| `cs311_qsc/quick_subset_construction.py` | simplified Quick Subset Construction |
| `cs311_qsc/equivalence.py` | DFA language equivalence and exact equality checks |
| `cs311_qsc/examples.py` | test NFAs: "ends in 01", "contains 01", regex `(aba*\|ba+)b`, "bad" family, random NFAs |
| `tests/test_algorithms.py` | 12 unit tests |
| `demo.py`, `benchmark.py` | sample runs; their outputs are saved in `sample_outputs/` |

### How the simplified QSC works

1. Remove epsilon-moves (if any), keeping the same states.
2. Every state keeps an **extension**: the set of NFA states it stands for (initially `{q}`).
3. A **singularity** is a pair `(q, l)` where `q` has more than one outgoing `l`-transition.
4. Repair the singularities one at a time, ordered by level (BFS distance from the start), then state, then label:
   the targets are merged into one state whose extension is the union of theirs. If a state with that
   extension already exists it is **reused**, otherwise a new state is **created** with the union of the
   targets' transitions. `q` then has a single `l`-transition.
5. When no singularity is left the graph is a DFA. States unreachable from the start are dropped.
   A state is accepting if its extension contains an accepting NFA state.

## Simplifications (compared with the paper)

* **Epsilon-moves are removed first.** The paper handles epsilon natively with three repair scenarios
  (S0, S1, S2) and three initial-singularity rules. It states that without epsilon the algorithm
  simplifies, so I implement only that case: just the "several `l`-transitions" rule (scenario 2).
* **No incremental bookkeeping.** The paper's helpers (`Unsafe`, `Enlarge`, `Level`, `Unify`) maintain levels
  and disconnected ("unsafe") states incrementally. I recompute levels with a BFS before each repair and
  drop unreachable states at the end. The **result is the same**, but each repair costs O(n).
* **Because of this, my QSC is not faster than SC** (see `sample_outputs/benchmark_output.txt`, gains are
  negative even on a mostly deterministic NFA). The speed-up reported in the paper comes from the
  authors' optimised C++ incremental implementation on very large NFAs; I did not try to reproduce the
  timing claims, only the **correctness claim** (QSC gives the same DFA as SC).
* The DFA is **partial**: a missing transition means the trap state. `DFA.completed()` adds it explicitly.
* The paper's correctness proof assumes every state is reachable and a final state is reachable from every
  state. My code does not require this (unreachable states are simply dropped).
* `regex_aba_star_or_ba_plus_b()` is my own NFA for the same language as the paper's Example 9; it is not
  the paper's figure.

## Run

```bash
python demo.py                                  # SC vs QSC on two examples, with the repair trace
python benchmark.py                             # timing and "impact" (repairs / DFA transitions)
python -m unittest discover -s tests -v         # run all tests
```

## Tests

* Lecture 03 example ("ends in 01"): SC gives exactly the 3 states A={q0}, B={q0,q1}, C={q0,q2}; QSC gives the identical DFA.
* Regex NFA for `(aba*|ba+)b` checked against Python's `re` on all words up to length 9.
* "Bad" family (n-th symbol from the end is 1): `n+1` NFA states give exactly `2^n` DFA states (n = 1..8).
* 200 random epsilon-free NFAs: SC and QSC output are *identical* (same states, transitions, accepting set).
* 200 random NFAs with epsilon: SC and QSC are *language-equivalent* (they may differ in the start state's name).
* Random NFAs: DFA and NFA agree on all words up to length 7; the result is always deterministic.
* Edge cases: an already deterministic NFA needs 0 repairs.

## Sample output

See `sample_outputs/demo_output.txt` and `sample_outputs/benchmark_output.txt`.

## References and acknowledgements

* M. Dusi, G. Lamperti, *Quick Subset Construction*, Softw. Pract. Exper. 53(11), 2023, DOI 10.1002/spe.3246.
* CS311 lecture notes: Lecture 02 (DFA) and Lecture 03 (NFA and equivalence).
* Python standard library only. An AI assistant (Claude) helped me write and review this code; I am
  responsible for understanding and explaining it.
