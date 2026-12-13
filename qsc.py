"""CS311 project: Subset Construction vs Quick Subset Construction (QSC).

Paper: M. Dusi, G. Lamperti, "Quick Subset Construction",
       Software: Practice and Experience 53(11), 2023. DOI 10.1002/spe.3246
Author: Ahmed Hamdy Mohammed (ID 24030277)

An NFA is the 4 values (delta, start, accepting, alphabet):
  delta     : dict {(state, symbol): set of states};  symbol "" means epsilon
  start     : the start state
  accepting : set of accepting states
  alphabet  : set of symbols
A DFA is the 3 values (delta, start, accepting) with delta {(state, symbol): state}.
A missing DFA transition means the trap state (reject).
"""
EPS = ""


def closure(delta, states):
    """All states reachable from `states` using only epsilon moves (Lecture 03)."""
    result, todo = set(states), list(states)
    while todo:
        for t in delta.get((todo.pop(), EPS), ()):
            if t not in result:
                result.add(t)
                todo.append(t)
    return frozenset(result)


def move(delta, states, a):
    """Union of the a-transitions of every state in `states`."""
    return set().union(*(delta.get((q, a), set()) for q in states))


# ---------------------------------------------------------------- baseline: SC
def subset_construction(delta, start, accepting, alphabet):
    """Classical algorithm: builds a NEW DFA whose states are sets of NFA states."""
    s0 = closure(delta, {start})
    dfa, seen, todo = {}, {s0}, [s0]
    while todo:
        S = todo.pop()
        for a in sorted(alphabet):
            T = move(delta, S, a)
            if T:                                  # empty set = trap state, skipped
                T = closure(delta, T)
                dfa[(S, a)] = T
                if T not in seen:
                    seen.add(T)
                    todo.append(T)
    return dfa, s0, {S for S in seen if S & accepting}


# ------------------------------------------------------------------------ QSC
def remove_epsilon(delta, accepting, alphabet):
    """Equivalent NFA without epsilon moves (QSC then only handles this simple case)."""
    states = {q for (q, _) in delta} | {t for T in delta.values() for t in T}
    new = {}
    for q in states:
        for a in alphabet:
            T = closure(delta, move(delta, closure(delta, {q}), a))
            if T:
                new[(q, a)] = set(T)
    return new, {q for q in states if closure(delta, {q}) & accepting}


def quick_subset_construction(delta, start, accepting, alphabet, trace=None):
    """Repair the NFA in place instead of building a new DFA.

    Every state is named by its EXTENSION (the set of NFA states it stands for).
    A singularity is a pair (state, a) with more than one outgoing a-transition.
    Repair: merge the targets into ONE state whose extension is their union
    (reuse it if it exists, otherwise create it), until no singularity is left.
    """
    if any(a == EPS for (_, a) in delta):
        delta, accepting = remove_epsilon(delta, accepting, alphabet)
    states = {start} | {q for (q, _) in delta} | {t for T in delta.values() for t in T}
    out = {frozenset([q]): {} for q in states}     # extension -> {symbol: set of extensions}
    for (q, a), T in delta.items():
        out[frozenset([q])][a] = {frozenset([t]) for t in T}
    s0 = frozenset([start])

    def levels():                                  # BFS distance from the start state
        lvl, todo = {s0: 0}, [s0]
        for s in todo:
            for T in out[s].values():
                for t in T:
                    if t not in lvl:
                        lvl[t] = lvl[s] + 1
                        todo.append(t)
        return lvl

    while True:
        lvl = levels()
        found = [(lvl[s], sorted(map(str, s)), a, s)
                 for s in lvl for a, T in out[s].items() if len(T) > 1]
        if not found:
            break                                  # no singularity left: it is a DFA
        _, _, a, s = min(found, key=lambda x: x[:3])   # closest to the start first
        T = out[s][a]
        new = frozenset().union(*T)                # extension of the merged state
        if trace is not None:
            trace.append(f"({sorted(s)}, {a!r}) -> merge {[sorted(t) for t in T]}"
                         f" into {sorted(new)} ({'reuse' if new in out else 'create'})")
        if new not in out:                         # create it with the union of the moves
            out[new] = {}
            for t in T:
                for b, U in out[t].items():
                    out[new].setdefault(b, set()).update(U)
        out[s][a] = {new}                          # s now has ONE a-transition
    lvl = levels()
    dfa = {(s, a): next(iter(T)) for s in lvl for a, T in out[s].items()}
    return dfa, s0, {s for s in lvl if s & accepting}


# -------------------------------------------------------------------- helpers
def nfa_accepts(delta, start, accepting, word):
    S = closure(delta, {start})
    for c in word:
        S = closure(delta, move(delta, S, c))
    return bool(S & accepting)


def dfa_accepts(dfa, word):
    delta, s, accepting = dfa
    for c in word:
        s = delta.get((s, c))
        if s is None:
            return False
    return s in accepting


def equivalent(d1, d2, alphabet):
    """True iff both DFAs accept the same language (explore pairs of states)."""
    (t1, s1, a1), (t2, s2, a2) = d1, d2
    seen, todo = {(s1, s2)}, [(s1, s2)]
    while todo:
        x, y = todo.pop()
        if (x in a1) != (y in a2):
            return False
        for c in alphabet:
            pair = (t1.get((x, c)), t2.get((y, c)))
            if pair not in seen:
                seen.add(pair)
                todo.append(pair)
    return True


# ------------------------------------------------------------- example NFAs
def ends_in_01():
    """Lecture 03: strings over {0,1} that end in 01."""
    return ({("q0", "0"): {"q0", "q1"}, ("q0", "1"): {"q0"}, ("q1", "1"): {"q2"}},
            "q0", {"q2"}, {"0", "1"})


def nth_from_end(n):
    """'Bad' family: n+1 NFA states but 2^n DFA states (the n-th symbol from the end is 1)."""
    delta = {("q0", "0"): {"q0"}, ("q0", "1"): {"q0", "q1"}}
    for i in range(1, n):
        delta[(f"q{i}", "0")] = delta[(f"q{i}", "1")] = {f"q{i + 1}"}
    return delta, "q0", {f"q{n}"}, {"0", "1"}


def regex_nfa():
    """Epsilon-NFA for (aba*|ba+)b (my own NFA, not the paper's Example 9 figure)."""
    delta = {("s", EPS): {"x0", "y0"}, ("x0", "a"): {"x1"}, ("x1", "b"): {"x2"},
             ("x2", "a"): {"x2"}, ("x2", EPS): {"f0"}, ("y0", "b"): {"y1"},
             ("y1", "a"): {"y2"}, ("y2", "a"): {"y2"}, ("y2", EPS): {"f0"},
             ("f0", "b"): {"f1"}}
    return delta, "s", {"f1"}, {"a", "b"}


if __name__ == "__main__":
    def show(name, nfa, long=False):
        trace = []
        sc, qsc = subset_construction(*nfa), quick_subset_construction(*nfa, trace=trace)
        print(f"== {name} ==")
        if long:
            print(f"QSC repairs: {len(trace)} (trace not printed)")
        else:
            print("QSC repairs:", *trace, sep="\n  ") if trace else print("QSC: no repair needed")
        print("DFA states: SC =", len({s for s, _ in sc[0]} | {sc[1]}),
              " QSC =", len({s for s, _ in qsc[0]} | {qsc[1]}),
              " same language:", equivalent(sc, qsc, nfa[3]), "\n")
    show("ends in 01 (Lecture 03)", ends_in_01())
    show("(aba*|ba+)b with epsilon", regex_nfa())
    show("bad family n=6 (7 NFA states -> 2^6 DFA states)", nth_from_end(6), long=True)
