import itertools
import re
import unittest

from cs311_qsc import (subset_construction, quick_subset_construction,
                       dfa_equivalent, dfa_identical)
from cs311_qsc.examples import (ends_in_01, contains_01, regex_aba_star_or_ba_plus_b,
                                nth_from_end, random_nfa)


def all_words(alphabet, max_len):
    for n in range(max_len + 1):
        for w in itertools.product(sorted(alphabet), repeat=n):
            yield "".join(w)


class LectureExamples(unittest.TestCase):
    def test_ends_in_01_sc_matches_lecture(self):
        d = subset_construction(ends_in_01())
        self.assertEqual(len(d.states), 3)  # A={q0}, B={q0,q1}, C={q0,q2}
        self.assertEqual(d.start, frozenset({"q0"}))
        self.assertEqual(d.accepting, {frozenset({"q0", "q2"})})
        self.assertEqual(d.delta[(frozenset({"q0", "q1"}), "1")], frozenset({"q0", "q2"}))

    def test_ends_in_01_qsc_gives_same_dfa(self):
        nfa = ends_in_01()
        sc = subset_construction(nfa)
        qsc, stats = quick_subset_construction(nfa)
        self.assertTrue(dfa_identical(sc, qsc))  # eps-free: exactly the same graph
        self.assertEqual(stats.states_created, 2)  # B and C

    def test_words_ends_in_01(self):
        for build in (subset_construction, lambda n: quick_subset_construction(n)[0]):
            d = build(ends_in_01())
            for w in all_words("01", 8):
                self.assertEqual(d.accepts(w), w.endswith("01"), w)

    def test_contains_01(self):
        nfa = contains_01()
        for build in (subset_construction, lambda n: quick_subset_construction(n)[0]):
            d = build(nfa)
            for w in all_words("01", 8):
                self.assertEqual(d.accepts(w), "01" in w, w)


class RegexExample(unittest.TestCase):
    def test_against_python_re(self):
        nfa = regex_aba_star_or_ba_plus_b()
        sc = subset_construction(nfa)
        qsc, _ = quick_subset_construction(nfa)
        pattern = re.compile(r"(aba*|ba+)b")
        for w in all_words("ab", 9):
            expected = pattern.fullmatch(w) is not None
            self.assertEqual(nfa.accepts(w), expected, w)
            self.assertEqual(sc.accepts(w), expected, w)
            self.assertEqual(qsc.accepts(w), expected, w)
        self.assertTrue(dfa_equivalent(sc, qsc))


class BadFamily(unittest.TestCase):
    def test_exponential_blowup(self):
        for n in range(1, 9):
            nfa = nth_from_end(n)
            self.assertEqual(len(nfa.states), n + 1)
            self.assertEqual(len(subset_construction(nfa).states), 2 ** n)
            self.assertEqual(len(quick_subset_construction(nfa)[0].states), 2 ** n)


class RandomNFAs(unittest.TestCase):
    def test_sc_and_qsc_agree_without_epsilon(self):
        for seed in range(200):
            nfa = random_nfa(7, branching=1.5, seed=seed)
            sc = subset_construction(nfa)
            qsc, _ = quick_subset_construction(nfa)
            self.assertTrue(dfa_identical(sc, qsc), f"seed {seed}")

    def test_sc_and_qsc_equivalent_with_epsilon(self):
        for seed in range(200):
            nfa = random_nfa(7, branching=1.2, eps_density=0.3, seed=1000 + seed)
            sc = subset_construction(nfa)
            qsc, _ = quick_subset_construction(nfa)
            self.assertTrue(dfa_equivalent(sc, qsc), f"seed {seed}")

    def test_dfa_matches_nfa_on_words(self):
        for seed in range(30):
            nfa = random_nfa(6, branching=1.3, eps_density=0.2, seed=5000 + seed)
            qsc, _ = quick_subset_construction(nfa)
            for w in all_words("ab", 7):
                self.assertEqual(qsc.accepts(w), nfa.accepts(w), (seed, w))

    def test_result_is_deterministic(self):
        for seed in range(50):
            qsc, _ = quick_subset_construction(random_nfa(8, seed=seed))
            self.assertTrue(qsc.is_deterministic())


class EdgeCases(unittest.TestCase):
    def test_already_deterministic_nfa_needs_no_repair(self):
        from cs311_qsc import NFA
        nfa = NFA({"a", "b"}, {"x"}, {("a", "x"): {"b"}, ("b", "x"): {"a"}}, "a", {"b"})
        dfa, stats = quick_subset_construction(nfa)
        self.assertEqual(stats.repairs, 0)  # nothing to repair: QSC's best case
        self.assertTrue(dfa.accepts("x") and not dfa.accepts("xx"))

    def test_completed_dfa_is_total(self):
        d = subset_construction(ends_in_01()).completed()
        self.assertTrue(all((s, a) in d.delta for s in d.states for a in d.alphabet))


if __name__ == "__main__":
    unittest.main()
