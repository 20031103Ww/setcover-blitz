"""Exact set cover solver: minimum subsets covering the universe."""

import sys

sys.setrecursionlimit(10000)


def solve_one(universe_size, sets):
    """Minimum number of sets covering all elements, or -1 if impossible.

    Exact branch and bound: dominated sets are dropped, a greedy cover
    gives the upper bound, and a maximal packing of elements that no
    single set covers two of gives the lower bound. Branching picks the
    uncovered element with the fewest covering sets.
    """
    full = (1 << universe_size) - 1
    uniq = sorted({s for s in sets if s}, key=lambda s: -s.bit_count())
    keep = []
    for s in uniq:
        if any(s | k == k for k in keep):
            continue
        keep.append(s)
    sets = keep

    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1

    uncovered, upper = full, 0
    while uncovered:
        best = max(sets, key=lambda s: (s & uncovered).bit_count())
        uncovered &= ~best
        upper += 1
    best_ans = [upper]

    by_elem = [[] for _ in range(universe_size)]
    for s in sets:
        m = s
        while m:
            lsb = m & -m
            by_elem[lsb.bit_length() - 1].append(s)
            m ^= lsb

    def lower_bound(uncovered):
        cnt, blocked, m = 0, 0, uncovered
        while m:
            lsb = m & -m
            e = lsb.bit_length() - 1
            m ^= lsb
            if blocked >> e & 1:
                continue
            cnt += 1
            for s in by_elem[e]:
                blocked |= s
        return cnt

    def dfs(uncovered, chosen):
        if not uncovered:
            best_ans[0] = min(best_ans[0], chosen)
            return
        if chosen + lower_bound(uncovered) >= best_ans[0]:
            return
        pick_sets, m = None, uncovered
        while m:
            lsb = m & -m
            e = lsb.bit_length() - 1
            m ^= lsb
            cands = by_elem[e]
            if pick_sets is None or len(cands) < len(pick_sets):
                pick_sets = cands
                if len(cands) <= 2:
                    break
        for s in sorted(pick_sets, key=lambda s: -(s & uncovered).bit_count()):
            dfs(uncovered & ~s, chosen + 1)

    dfs(full, 0)
    return best_ans[0]


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    cases = next(it)
    out = []
    for _ in range(cases):
        try:
            universe_size = next(it)
            set_count = next(it)
        except StopIteration:
            break
        sets = []
        for _ in range(set_count):
            size = next(it)
            mask = 0
            for _ in range(size):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(universe_size, sets)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
