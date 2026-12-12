"""Classical Subset Construction (Lecture 03, Algorithm 1 of the paper).

Builds a NEW DFA from scratch. Only REACHABLE subsets are created.
  start      = eps-closure({q0})
  delta(S,a) = eps-closure( union of delta(q,a) for q in S )
  S accepting  <=>  S intersect F is not empty
The empty set is not stored: a missing transition means the trap state.
"""
from .automata import DFA


def subset_construction(nfa):
    start = frozenset(nfa.eps_closure({nfa.start}))
    states = {start}
    delta = {}
    todo = [start]  # worklist: subsets whose transitions are not computed yet
    while todo:
        S = todo.pop()
        for a in sorted(nfa.alphabet):
            targets = set()
            for q in S:
                targets |= nfa.step(q, a)
            if not targets:
                continue  # the empty set = trap state, left implicit
            T = frozenset(nfa.eps_closure(targets))
            if T not in states:
                states.add(T)
                todo.append(T)
            delta[(S, a)] = T
    accepting = {S for S in states if S & nfa.accepting}
    return DFA(states, nfa.alphabet, delta, start, accepting)
