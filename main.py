#!/usr/bin/env python3
"""Exact set cover: minimum number of subsets covering {0..U-1}.

Input (stdin):  T, then per case "U M" and M lines "k e1 ... ek".
Output: one integer per case, the exact optimum, or -1 if impossible.

Method: bitmask branch and bound.
  * dominated subsets (subset of another) are dropped up front;
  * a greedy cover gives the first upper bound;
  * branching picks the uncovered element covered by the fewest subsets;
  * a packing lower bound (uncovered elements no two of which share a
    subset) prunes the search;
  * memoisation on the uncovered mask keeps repeats out.
Standard library only, no network.
"""
import sys

sys.setrecursionlimit(100000)
popcount = int.bit_count  # Python 3.10+, much faster than bin(x).count("1")


def prune_dominated(masks):
    """Drop duplicates and any mask that is a subset of another mask."""
    uniq = list({m for m in masks if m})
    uniq.sort(key=lambda m: -popcount(m))
    kept = []
    for m in uniq:
        if any(m | k == k for k in kept):
            continue
        kept.append(m)
    return kept


def greedy_upper_bound(masks, full):
    """Classic greedy cover; returns its size, or None if it gets stuck."""
    uncovered = full
    count = 0
    while uncovered:
        best = max(masks, key=lambda m: popcount(m & uncovered))
        gain = best & uncovered
        if not gain:
            return None
        uncovered &= ~gain
        count += 1
    return count


def solve_one(universe_size, masks):
    full = (1 << universe_size) - 1
    if full == 0:
        return 0
    masks = prune_dominated(masks)
    covered_by_any = 0
    for m in masks:
        covered_by_any |= m
    if covered_by_any != full:
        return -1

    # element -> indices of subsets covering it
    covering = [[] for _ in range(universe_size)]
    for idx, m in enumerate(masks):
        bits = m
        while bits:
            low = bits & -bits
            covering[low.bit_length() - 1].append(idx)
            bits ^= low
    # co-coverable[e]: elements sharing some subset with e (packing bound)
    co_coverable = [0] * universe_size
    for m in masks:
        bits = m
        while bits:
            low = bits & -bits
            co_coverable[low.bit_length() - 1] |= m
            bits ^= low

    upper = greedy_upper_bound(masks, full)
    best = [upper if upper is not None else len(masks) + 1]
    seen = {}

    def packing_bound(uncovered):
        """Greedy maximal packing of pairwise non-co-coverable elements."""
        bound = 0
        rest = uncovered
        while rest:
            low = rest & -rest
            bound += 1
            rest &= ~co_coverable[low.bit_length() - 1]
        return bound

    def search(uncovered, depth):
        if not uncovered:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + packing_bound(uncovered) >= best[0]:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        # branch on the uncovered element with the fewest covering subsets
        choice, choice_sets = None, None
        bits = uncovered
        while bits:
            low = bits & -bits
            elem = low.bit_length() - 1
            options = covering[elem]
            if choice_sets is None or len(options) < len(choice_sets):
                choice, choice_sets = elem, options
                if len(options) <= 2:
                    break
            bits ^= low
        # try the subsets covering the most still-uncovered elements first
        ordered = sorted(
            choice_sets,
            key=lambda i: -popcount(masks[i] & uncovered),
        )
        for idx in ordered:
            search(uncovered & ~masks[idx], depth + 1)

    search(full, 0)
    return best[0] if best[0] <= len(masks) else -1


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    cases = data[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        if pos + 1 >= len(data):
            break
        universe_size, subset_count = data[pos], data[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            if pos >= len(data):
                break
            k = data[pos]
            pos += 1
            mask = 0
            for elem in data[pos:pos + k]:
                if 0 <= elem < universe_size:
                    mask |= 1 << elem
            pos += k
            masks.append(mask)
        answers.append(str(solve_one(universe_size, masks)))
    sys.stdout.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
