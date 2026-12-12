"""Test NFAs: lecture examples, a regex NFA, the 'bad' family and random NFAs."""
import random

from .automata import NFA, EPS


def ends_in_01():
    """Lecture 03: strings over {0,1} that end in 01 (3 states, 3 DFA states)."""
    return NFA({"q0", "q1", "q2"}, {"0", "1"},
               {("q0", "0"): {"q0", "q1"}, ("q0", "1"): {"q0"}, ("q1", "1"): {"q2"}},
               "q0", {"q2"})


def contains_01():
    """Strings over {0,1} that contain 01 as a substring."""
    return NFA({"p0", "p1", "p2"}, {"0", "1"},
               {("p0", "0"): {"p0", "p1"}, ("p0", "1"): {"p0"}, ("p1", "1"): {"p2"},
                ("p2", "0"): {"p2"}, ("p2", "1"): {"p2"}},
               "p0", {"p2"})


def regex_aba_star_or_ba_plus_b():
    """An epsilon-NFA for the regular expression (aba*|ba+)b, built by hand.

    NOTE: the paper's Example 9 uses an NFA with states A..G for the same
    language. This is MY OWN NFA for that language (not a copy of the paper's
    figure). Two eps-branches start the two alternatives.
    """
    delta = {
        ("s", EPS): {"x0", "y0"},
        ("x0", "a"): {"x1"}, ("x1", "b"): {"x2"}, ("x2", "a"): {"x2"}, ("x2", EPS): {"f0"},
        ("y0", "b"): {"y1"}, ("y1", "a"): {"y2"}, ("y2", "a"): {"y2"}, ("y2", EPS): {"f0"},
        ("f0", "b"): {"f1"},
    }
    states = {"s", "x0", "x1", "x2", "y0", "y1", "y2", "f0", "f1"}
    return NFA(states, {"a", "b"}, delta, "s", {"f1"})


def nth_from_end(n):
    """'Bad' NFA family: the n-th symbol from the end is 1.

    n+1 states, but the minimal DFA needs 2^n states, so both SC and QSC are
    exponential (the paper's worst case).
    """
    states = {f"q{i}" for i in range(n + 1)}
    delta = {("q0", "0"): {"q0"}, ("q0", "1"): {"q0", "q1"}}
    for i in range(1, n):
        for a in "01":
            delta[(f"q{i}", a)] = {f"q{i + 1}"}
    return NFA(states, {"0", "1"}, delta, "q0", {f"q{n}"})


def random_nfa(num_states, alphabet="ab", branching=1.5, eps_density=0.0,
               final_density=0.3, seed=None):
    """Random NFA. `branching` = average number of l-transitions per (state, label)."""
    rng = random.Random(seed)
    states = [f"r{i}" for i in range(num_states)]
    delta = {}
    for q in states:
        for a in alphabet:
            k = 0
            while rng.random() < branching / (branching + 1) and k < num_states:
                k += 1  # geometric number of targets with mean `branching`
            if k:
                delta[(q, a)] = set(rng.sample(states, min(k, num_states)))
        if rng.random() < eps_density:
            delta[(q, EPS)] = {rng.choice(states)}
    accepting = {q for q in states if rng.random() < final_density} or {states[-1]}
    return NFA(states, set(alphabet), delta, states[0], accepting)
