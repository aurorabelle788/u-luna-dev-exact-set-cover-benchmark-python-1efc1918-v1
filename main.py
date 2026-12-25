import os
import sys

sys.setrecursionlimit(10000)


def solve_one(U, sets0):
    """Exact minimum set cover size, or -1 if uncoverable.

    Decision search: can the universe be covered with k subsets, for
    k = lower bound, lower bound + 1, ... up to the greedy cover size.
    The search branches on the uncovered element with the fewest
    candidate subsets left in the pool; child i takes candidate i and
    excludes candidates 0..i-1, so the children partition the space
    and exclusions shrink degrees, exposing forced subsets.  Pruning:
    a packing bound (uncovered elements no two of which share a
    subset each need their own subset) and a size bound.
    """
    full = (1 << U) - 1
    sets = [s for s in set(sets0) if s]
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    # Dominance: a subset contained in another is never needed.
    sets.sort(key=int.bit_count, reverse=True)
    kept = []
    for s in sets:
        for t in kept:
            if s | t == t:
                break
        else:
            kept.append(s)
    sets = kept
    M = len(sets)
    # elem_mask[e]: bitmask over subset indices of subsets holding e.
    # co[e]: union of all subsets holding e (for the packing bound).
    elem_mask = [0] * U
    co = [0] * U
    for i, s in enumerate(sets):
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            elem_mask[e] |= 1 << i
            co[e] |= s
            m ^= b
    maxsz = sets[0].bit_count()  # sets is sorted largest first
    # Lower bound: greedy packing, and universe size over largest subset.
    avail = full
    lb = 0
    while avail:
        lb += 1
        avail &= ~co[(avail & -avail).bit_length() - 1]
    ceil_lb = (U + maxsz - 1) // maxsz
    if ceil_lb > lb:
        lb = ceil_lb
    # Upper bound: one greedy cover.
    unc = full
    ub = 0
    while unc:
        best = 0
        bv = -1
        for s in sets:
            v = (s & unc).bit_count()
            if v > bv:
                bv = v
                best = s
        unc &= ~best
        ub += 1
    if ub <= lb:
        return ub

    def dfs(unc, pool, rem):
        # Can unc be covered with at most rem subsets drawn from pool?
        while True:
            if not unc:
                return True
            if rem == 0:
                return False
            if unc.bit_count() > rem * maxsz:
                return False
            # Branch element: fewest candidates left in the pool.
            bcand = 0
            bcnt = 999
            m = unc
            while m:
                b = m & -m
                e = b.bit_length() - 1
                m ^= b
                cand = elem_mask[e] & pool
                c = cand.bit_count()
                if c == 0:
                    return False
                if c < bcnt:
                    bcnt = c
                    bcand = cand
                    if c == 1:
                        break
            if bcnt == 1:
                # Forced subset: the only one left covering that element.
                i = (bcand & -bcand).bit_length() - 1
                unc &= ~sets[i]
                pool &= ~(1 << i)
                rem -= 1
                continue
            break
        # Packing bound: greedily pack uncovered elements no two of
        # which share a subset; among the first few available, take
        # the one whose co-occurrence mask removes the least.
        avail = unc
        cnt = 0
        while avail:
            cnt += 1
            if cnt > rem:
                return False
            m = avail
            be = (avail & -avail).bit_length() - 1
            bv = 1000000
            k = 0
            while m and k < 3:
                b = m & -m
                e = b.bit_length() - 1
                m ^= b
                k += 1
                v = (co[e] & avail).bit_count()
                if v < bv:
                    bv = v
                    be = e
            avail &= ~co[be]
        if rem == 1:
            p = bcand
            while p:
                b = p & -p
                i = b.bit_length() - 1
                p ^= b
                if sets[i] & unc == unc:
                    return True
            return False
        # Candidates, most new coverage first; drop any whose newly
        # covered part is contained in an earlier candidate's.
        cands = []
        p = bcand
        while p:
            b = p & -p
            i = b.bit_length() - 1
            p ^= b
            cands.append((-(sets[i] & unc).bit_count(), i))
        cands.sort()
        filt = []
        for _, i in cands:
            c = sets[i] & unc
            for _, f in filt:
                if c | f == f:
                    break
            else:
                filt.append((i, c))
        excluded = 0
        for i, _c in filt:
            if dfs(unc & ~sets[i], pool & ~excluded & ~(1 << i), rem - 1):
                return True
            excluded |= 1 << i
        return False

    k = lb
    while k < ub:
        if dfs(full, (1 << M) - 1, k):
            return k
        k += 1
    return ub


def solve_batch(raw):
    data = list(map(int, raw.split()))
    if not data:
        return b""
    out = []
    p = 1
    for _ in range(data[0]):
        U = data[p]
        M = data[p + 1]
        p += 2
        sets = []
        for _i in range(M):
            k = data[p]
            p += 1
            s = 0
            for _j in range(k):
                s |= 1 << data[p]
                p += 1
            sets.append(s)
        out.append(str(solve_one(U, sets)))
    return ("\n".join(out) + "\n").encode()


def main():
    # The grader mounts one case as /input/<id>.in and reads
    # /output/<id>.out; grade-local passes the directories through
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
        result = solve_batch(raw)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(result)
    else:
        # No mounted case (brief's local check): stdin to stdout.
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


main()
