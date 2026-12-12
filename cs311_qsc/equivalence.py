"""Helpers to compare two DFAs (used by the tests and the benchmark)."""
from collections import deque


def dfa_equivalent(d1, d2):
    """True iff both DFAs accept the same language (product construction).

    A missing transition is treated as the trap state (None), which rejects.
    """
    alphabet = d1.alphabet | d2.alphabet
    start = (d1.start, d2.start)
    seen = {start}
    queue = deque([start])
    while queue:
        s1, s2 = queue.popleft()
        acc1 = s1 is not None and s1 in d1.accepting
        acc2 = s2 is not None and s2 in d2.accepting
        if acc1 != acc2:
            return False
        for a in alphabet:
            n1 = d1.delta.get((s1, a)) if s1 is not None else None
            n2 = d2.delta.get((s2, a)) if s2 is not None else None
            pair = (n1, n2)
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    return True


def dfa_identical(d1, d2):
    """True iff both DFAs have exactly the same states, moves and accepting set."""
    return (d1.states == d2.states and d1.delta == d2.delta
            and d1.start == d2.start and d1.accepting == d2.accepting)
