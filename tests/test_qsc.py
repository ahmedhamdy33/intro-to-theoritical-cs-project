import itertools
import random
import re
import unittest

from qsc import *


def words(alphabet, n):
    for k in range(n + 1):
        for w in itertools.product(sorted(alphabet), repeat=k):
            yield "".join(w)


def random_nfa(seed, eps=0.0):
    rnd = random.Random(seed)
    qs = [f"r{i}" for i in range(7)]
    delta = {}
    for q in qs:
        for a in "ab":
            T = {t for t in qs if rnd.random() < 0.2}
            if T:
                delta[(q, a)] = T
        if rnd.random() < eps:
            delta[(q, EPS)] = {rnd.choice(qs)}
    return delta, "r0", {q for q in qs if rnd.random() < 0.3} or {"r6"}, {"a", "b"}


class Tests(unittest.TestCase):
    def test_lecture_example(self):              # A={q0}, B={q0,q1}, C={q0,q2}
        sc, qsc = subset_construction(*ends_in_01()), quick_subset_construction(*ends_in_01())
        self.assertEqual(sc, qsc)
        self.assertEqual(len({s for s, _ in sc[0]}), 3)
        for w in words("01", 8):
            self.assertEqual(dfa_accepts(qsc, w), w.endswith("01"))

    def test_regex_against_python_re(self):
        nfa = regex_nfa()
        sc, qsc = subset_construction(*nfa), quick_subset_construction(*nfa)
        for w in words("ab", 8):
            expected = re.fullmatch(r"(aba*|ba+)b", w) is not None
            self.assertEqual(nfa_accepts(*nfa[:3], w), expected)
            self.assertEqual(dfa_accepts(sc, w), expected)
            self.assertEqual(dfa_accepts(qsc, w), expected)

    def test_bad_family_is_exponential(self):
        for n in range(1, 8):
            qsc = quick_subset_construction(*nth_from_end(n))
            self.assertEqual(len({s for s, _ in qsc[0]} | {qsc[1]}), 2 ** n)

    def test_random_without_epsilon_identical(self):
        for seed in range(200):
            nfa = random_nfa(seed)
            self.assertEqual(subset_construction(*nfa), quick_subset_construction(*nfa))

    def test_random_with_epsilon_same_language(self):
        for seed in range(200):
            nfa = random_nfa(seed, eps=0.3)
            self.assertTrue(equivalent(subset_construction(*nfa), quick_subset_construction(*nfa), "ab"))

    def test_deterministic_nfa_needs_no_repair(self):
        trace = []
        quick_subset_construction({("a", "x"): {"b"}, ("b", "x"): {"a"}}, "a", {"b"}, {"x"}, trace)
        self.assertEqual(trace, [])


if __name__ == "__main__":
    unittest.main()
