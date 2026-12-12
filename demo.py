"""Demo: runs SC and QSC on the lecture example and the regex example.

Usage:  python demo.py
Author: Ahmed Hamdy Mohammed (ID 24030277), CS311
"""
from cs311_qsc import (subset_construction, quick_subset_construction,
                       dfa_equivalent, dfa_table)
from cs311_qsc.examples import ends_in_01, regex_aba_star_or_ba_plus_b


def show(title, nfa, words):
    print("=" * 64)
    print(title)
    print("=" * 64)
    sc = subset_construction(nfa)
    trace = []
    qsc, stats = quick_subset_construction(nfa, trace)
    print("\n-- Classical Subset Construction --")
    print(dfa_table(sc))
    print("\n-- Quick Subset Construction: repairs --")
    print("\n".join(trace) or "(no repair needed)")
    print(f"\n-- QSC result ({stats.repairs} repairs, {stats.states_created} new states) --")
    print(dfa_table(qsc))
    print("\nSame language as SC:", dfa_equivalent(sc, qsc))
    print("\nword        NFA    SC     QSC")
    for w in words:
        print(f"{w or '(empty)':<10}  {nfa.accepts(w)!s:<6} {sc.accepts(w)!s:<6} {qsc.accepts(w)}")
    print()


if __name__ == "__main__":
    show("Lecture 03 example: strings over {0,1} that end in 01", ends_in_01(),
         ["", "01", "101", "0101", "10", "011"])
    show("Regular expression (aba*|ba+)b as an epsilon-NFA", regex_aba_star_or_ba_plus_b(),
         ["abb", "abaab", "bab", "baaab", "bb", "ab", "abab"])
