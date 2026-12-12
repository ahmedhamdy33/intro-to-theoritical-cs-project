"""Basic finite automata used in the project (CS311, Lectures 02 and 03).

NFA : (Q, Sigma, delta, q0, F) with delta : Q x (Sigma U {eps}) -> P(Q)
DFA : same 5-tuple, but delta gives at most ONE next state. We keep delta
      *partial*: a missing transition means "go to the trap state" (reject).
"""

EPS = ""  # the empty string is used as the label of epsilon-transitions


class NFA:
    def __init__(self, states, alphabet, delta, start, accepting):
        self.states = set(states)
        self.alphabet = set(alphabet)
        # delta maps (state, symbol) -> set of states; symbol may be EPS
        self.delta = {k: set(v) for k, v in delta.items() if v}
        self.start = start
        self.accepting = set(accepting)

    def step(self, state, symbol):
        return self.delta.get((state, symbol), set())

    def has_epsilon(self):
        return any(sym == EPS for (_, sym) in self.delta)

    def eps_closure(self, states):
        """All states reachable from `states` using only epsilon-moves."""
        closure = set(states)
        stack = list(states)
        while stack:
            s = stack.pop()
            for t in self.step(s, EPS):
                if t not in closure:
                    closure.add(t)
                    stack.append(t)
        return closure

    def accepts(self, word):
        """Active-state-set tracing (Lecture 03): accept iff some path accepts."""
        active = self.eps_closure({self.start})
        for ch in word:
            nxt = set()
            for s in active:
                nxt |= self.step(s, ch)
            active = self.eps_closure(nxt)
            if not active:
                return False
        return bool(active & self.accepting)

    def remove_epsilon(self):
        """Return an equivalent NFA without epsilon-moves (same states).

        delta'(q, a) = eps-closure( delta( eps-closure(q), a ) )
        F'           = states whose eps-closure contains an accepting state
        """
        new_delta = {}
        for q in self.states:
            cl = self.eps_closure({q})
            for a in self.alphabet:
                targets = set()
                for p in cl:
                    targets |= self.step(p, a)
                targets = self.eps_closure(targets) if targets else set()
                if targets:
                    new_delta[(q, a)] = targets
        new_acc = {q for q in self.states if self.eps_closure({q}) & self.accepting}
        return NFA(self.states, self.alphabet, new_delta, self.start, new_acc)


class DFA:
    def __init__(self, states, alphabet, delta, start, accepting):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.delta = dict(delta)  # (state, symbol) -> state (partial)
        self.start = start
        self.accepting = set(accepting)

    def accepts(self, word):
        s = self.start
        for ch in word:
            s = self.delta.get((s, ch))
            if s is None:  # fell into the (implicit) trap state
                return False
        return s in self.accepting

    def is_deterministic(self):
        # A dict can hold only one value per (state, symbol), so this checks that
        # every transition really leads to an existing state.
        return all(t in self.states for t in self.delta.values())

    def completed(self, trap="TRAP"):
        """Return a TOTAL DFA by adding an explicit trap state if needed."""
        delta = dict(self.delta)
        states = set(self.states)
        need_trap = False
        for s in self.states:
            for a in self.alphabet:
                if (s, a) not in delta:
                    delta[(s, a)] = trap
                    need_trap = True
        if need_trap:
            states.add(trap)
            for a in self.alphabet:
                delta[(trap, a)] = trap
        return DFA(states, self.alphabet, delta, self.start, self.accepting)


def fmt_state(state):
    """Pretty-print a DFA state (a frozenset of NFA states) like {q0,q1}."""
    if isinstance(state, frozenset):
        return "{" + ",".join(sorted(map(str, state))) + "}"
    return str(state)


def dfa_table(dfa):
    """Return the transition table of a DFA as text (like the lecture tables)."""
    syms = sorted(dfa.alphabet)
    order = sorted(dfa.states, key=lambda s: (s != dfa.start, fmt_state(s)))
    rows = [["state"] + syms]
    for s in order:
        mark = ("->" if s == dfa.start else "  ") + ("*" if s in dfa.accepting else " ")
        rows.append([mark + fmt_state(s)] + [fmt_state(dfa.delta.get((s, a), "-")) for a in syms])
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    return "\n".join("  ".join(c.ljust(w) for c, w in zip(r, widths)) for r in rows)
