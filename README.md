# CS311: Quick Subset Construction in Python

Individual final project (Phase 2) for **CS311 Introduction to Theoretical Computer Science**.
Author: **Ahmed Hamdy Mohammed**, student ID 24030277.

## Paper

M. Dusi and G. Lamperti, **"Quick Subset Construction"**, *Software: Practice and Experience* (Wiley),
53(11), 2092-2132, 2023. DOI: [10.1002/spe.3246](https://doi.org/10.1002/spe.3246)

The authors' C++ code (<https://github.com/MicheleDusi/QuickSubsetConstruction>) was **not** copied or
translated. The code here was written from the paper's description and the CS311 lectures
(Lecture 02 DFA, Lecture 03 NFA and equivalence).

## Idea

Subset Construction (SC, Lecture 03) builds a brand new DFA from the NFA. Quick Subset Construction (QSC)
**edits the NFA in place** and repairs only the nondeterministic points (*singularities*). The paper proves
both give the same DFA and shows QSC is much faster when few repairs are needed.

## Files

| File | Content |
|------|---------|
| `qsc.py` | everything: `closure`, `subset_construction` (baseline), `quick_subset_construction`, `equivalent`, example NFAs. Run `python qsc.py` for a demo |
| `tests/test_qsc.py` | 6 unit tests (`python -m unittest discover -s tests -v`) |
| `sample_outputs/output.txt` | output of `python qsc.py` |
| `visualization.html` | open in a browser: step-by-step animation of QSC on small NFAs |

## How the simplified QSC works

1. Remove epsilon-moves first (if any).
2. Every state is named by its **extension**: the set of NFA states it stands for (at first `{q}`).
3. A **singularity** is `(state, a)` with more than one outgoing `a`-transition.
4. Repair singularities closest to the start first (BFS level): merge the targets into one state whose
   extension is the union of theirs. **Reuse** it if it already exists, otherwise **create** it with the
   union of the targets' moves. The state now has a single `a`-transition.
5. No singularity left means the graph is a DFA. A state is accepting if its extension contains an
   accepting NFA state. Unreachable states are dropped.

## Simplifications compared with the paper

* Epsilon-moves are removed first; the paper handles them natively (scenarios S0, S1, S2). Without epsilon
  only the "several `l`-transitions" case remains, as the paper itself notes.
* No incremental bookkeeping (`Unsafe`, `Enlarge`, `Level`, `Unify`): levels are recomputed by BFS before
  each repair, so each repair costs O(n). The **result is the same** but this version is **not faster than
  SC**; I only verify the paper's correctness claim (Theorem 1), not its speed claims.
* The DFA is partial: a missing transition means the trap state.
* `regex_nfa()` is my own NFA for `(aba*|ba+)b`, not the paper's Example 9 figure.

## Tests

* Lecture 03 "ends in 01": the 3 states `{q0}`, `{q0,q1}`, `{q0,q2}`; SC and QSC identical.
* Regex NFA checked against Python's `re` on all words up to length 8.
* "Bad" family: `n+1` NFA states give exactly `2^n` DFA states (n = 1..7).
* 200 random NFAs without epsilon: SC and QSC output identical; with epsilon: same language.
* An already deterministic NFA needs 0 repairs.

## References

* Dusi, Lamperti, *Quick Subset Construction*, Softw. Pract. Exper. 2023, DOI 10.1002/spe.3246.
* CS311 lecture notes: Lecture 02 (DFA), Lecture 03 (NFA and equivalence).
* An AI assistant (Claude) helped write and review the code; I am responsible for understanding it.
