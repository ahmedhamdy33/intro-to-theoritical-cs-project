"""Simplified Quick Subset Construction (QSC).

Paper: M. Dusi, G. Lamperti, "Quick Subset Construction",
Software: Practice and Experience 53(11):2092-2132, 2023. DOI 10.1002/spe.3246

IDEA OF THE PAPER
  Subset Construction (SC) builds a brand new DFA. QSC instead edits the NFA
  IN PLACE and repairs only the points of nondeterminism, called singularities.
  Every state keeps an "extension": the set of NFA states it stands for.

SIMPLIFICATIONS MADE IN THIS PROJECT (explained also in the README)
  1. Epsilon-moves are removed first (remove_epsilon). The paper itself says
     that without epsilon the algorithm simplifies: scenario 0 and two of the
     three initial-singularity rules disappear. We keep ONLY the rule
     "a state has several outgoing transitions with the same label".
  2. The paper has three repair scenarios (S0, S1, S2) and helper routines
     (Unsafe, Enlarge, New, Level, Unify). Without epsilon only the "several
     transitions with label l" case (scenario 2) is needed.
  3. Instead of the paper's incremental "unsafe states" bookkeeping, we simply
     ignore/drop states that are no longer reachable from the start state.
  4. We re-compute levels with a BFS before every repair (simple but O(n) per
     repair); the paper maintains them incrementally. The OUTPUT is the same.
"""
from collections import deque

from .automata import DFA


class QSCStats:
    """Counters used by the benchmark (the paper's 'impact' measure)."""

    def __init__(self):
        self.repairs = 0          # number of singularities repaired
        self.states_created = 0   # new states created during the repairs
        self.transitions_final = 0


def _levels(out, start):
    """BFS level of every reachable state (min number of transitions from start)."""
    level = {start: 0}
    queue = deque([start])
    while queue:
        s = queue.popleft()
        for targets in out[s].values():
            for t in targets:
                if t not in level:
                    level[t] = level[s] + 1
                    queue.append(t)
    return level


def quick_subset_construction(nfa, trace=None):
    """Convert `nfa` to a DFA by repairing it in place. Returns (DFA, QSCStats).

    `trace`, if given, is a list that receives one text line per repair.
    """
    n = nfa.remove_epsilon() if nfa.has_epsilon() else nfa
    stats = QSCStats()

    # --- the working graph: a copy of the NFA, state ids are integers ---------
    names = sorted(n.states, key=str)
    ident = {q: i for i, q in enumerate(names)}
    ext = {i: frozenset([q]) for q, i in ident.items()}  # extension of each state
    by_ext = {e: i for i, e in ext.items()}              # one state per extension
    out = {i: {} for i in ext}                           # id -> label -> set of ids
    for (q, a), targets in n.delta.items():
        out[ident[q]][a] = {ident[t] for t in targets}
    start = ident[n.start]

    # --- main loop: repair one singularity at a time --------------------------
    while True:
        level = _levels(out, start)
        # singularity = (state, label) with more than one outgoing l-transition
        found = [(level[s], s, a) for s in level for a, ts in out[s].items() if len(ts) > 1]
        if not found:
            break  # no singularity left -> the graph is a DFA
        # Process by level, then by state id, then by label (as in the paper):
        # this repairs states close to the start first.
        _, q, a = min(found, key=lambda x: (x[0], x[1], x[2]))
        targets = out[q][a]
        new_ext = frozenset().union(*(ext[t] for t in targets))

        if new_ext in by_ext:               # a state with this extension exists: reuse
            nid = by_ext[new_ext]
            action = "reuse"
        else:                               # otherwise create it (helper "New")
            nid = max(ext) + 1
            ext[nid] = new_ext
            by_ext[new_ext] = nid
            out[nid] = {}
            for t in targets:               # new state gets the union of the targets' moves
                for b, ts in out[t].items():
                    out[nid].setdefault(b, set()).update(ts)
            stats.states_created += 1
            action = "create"

        out[q][a] = {nid}                   # q now has ONE a-transition
        stats.repairs += 1
        if trace is not None:
            trace.append(
                f"repair ({sorted(ext[q], key=str)}, {a!r}): targets "
                f"{sorted(map(lambda t: sorted(ext[t], key=str), targets))} -> "
                f"{action} state {sorted(new_ext, key=str)}"
            )

    # --- build the result: only states reachable from the start ---------------
    level = _levels(out, start)
    reach = set(level)
    delta = {}
    for s in reach:
        for a, ts in out[s].items():
            (t,) = ts  # exactly one target now
            delta[(ext[s], a)] = ext[t]
    accepting = {ext[s] for s in reach if ext[s] & n.accepting}
    stats.transitions_final = len(delta)
    dfa = DFA({ext[s] for s in reach}, n.alphabet, delta, ext[start], accepting)
    return dfa, stats
