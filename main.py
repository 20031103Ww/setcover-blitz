import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    # dedupe, drop empty, drop dominated (subset of another)
    uniq = list({s for s in sets if s})
    uniq.sort(key=lambda s: -bin(s).count("1"))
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
    # greedy upper bound
    uncovered, ub = full, 0
    while uncovered:
        best = max(sets, key=lambda s: bin(s & uncovered).count("1"))
        uncovered &= ~best
        ub += 1
    best_ans = [ub]
    # element -> sets covering it
    by_elem = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            lsb = m & -m
            by_elem[lsb.bit_length() - 1].append(s)
            m ^= lsb

    def lower_bound(uncovered):
        # maximal packing of elements no single set covers two of
        cnt, blocked = 0, 0
        m = uncovered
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
            if chosen < best_ans[0]:
                best_ans[0] = chosen
            return
        if chosen + lower_bound(uncovered) >= best_ans[0]:
            return
        # branch on uncovered element with fewest covering sets
        m, pick, pick_sets = uncovered, -1, None
        while m:
            lsb = m & -m
            e = lsb.bit_length() - 1
            m ^= lsb
            cands = by_elem[e]
            if pick_sets is None or len(cands) < len(pick_sets):
                pick, pick_sets = e, cands
                if len(cands) <= 2:
                    break
        # try sets covering most first
        for s in sorted(pick_sets, key=lambda s: -bin(s & uncovered).count("1")):
            dfs(uncovered & ~s, chosen + 1)

    dfs(full, 0)
    return best_ans[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        sets = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
