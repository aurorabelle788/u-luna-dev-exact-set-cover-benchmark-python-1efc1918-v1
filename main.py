import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets0):
    full = (1 << U) - 1
    sets = [s for s in set(sets0) if s]
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    # dominance: drop any set that is a subset of another
    sets.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in sets:
        for t in kept:
            if s | t == t:
                break
        else:
            kept.append(s)
    sets = kept
    deg = [0] * U
    for s in sets:
        m = s
        while m:
            b = m & -m
            deg[b.bit_length() - 1] += 1
            m ^= b
    # remap elements: rarest element gets the lowest bit, so the lowest
    # uncovered bit is (usually) the most constrained branching element
    order = sorted(range(U), key=lambda e: deg[e])
    mp = [0] * U
    for ni, e in enumerate(order):
        mp[e] = ni
    remapped = []
    for s in sets:
        t = 0
        m = s
        while m:
            b = m & -m
            t |= 1 << mp[b.bit_length() - 1]
            m ^= b
        remapped.append(t)
    sets = remapped
    elem = [[] for _ in range(U)]   # elem[e] = sets containing e, largest first
    co = [0] * U                    # co[e] = union of sets containing e
    for s in sets:
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            elem[e].append(s)
            co[e] |= s
            m ^= b
    for e in range(U):
        elem[e].sort(key=lambda s: -s.bit_count())
    # greedy upper bound, plus a few noise-perturbed greedy restarts
    # (cheap LCG noise; a tighter ub can save a whole decision search)
    ub = U + 1
    seed = 123456789
    for trial in range(7):
        unc = full
        cnt = 0
        while unc:
            best = 0
            bv = -1
            for s in sets:
                v = (s & unc).bit_count() << 7
                if trial:
                    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                    v += (seed >> 16) & 0xFF
                if v > bv:
                    bv = v
                    best = s
            unc &= ~best
            cnt += 1
            if cnt >= ub:
                break
        if cnt < ub:
            ub = cnt
    maxsz = max(s.bit_count() for s in sets)
    # packing lower bound: greedily pick uncovered elements no two of
    # which can be covered by a single set
    avail = full
    lb = 0
    while avail:
        lb += 1
        avail &= ~co[(avail & -avail).bit_length() - 1]
    ceil_lb = (U + maxsz - 1) // maxsz
    if ceil_lb > lb:
        lb = ceil_lb
    seen = {}

    def dfs(unc, rem):
        # can unc be covered with at most rem sets?
        if not unc:
            return True
        if rem == 1:
            for s in elem[(unc & -unc).bit_length() - 1]:
                if s & unc == unc:
                    return True
            return False
        if unc.bit_count() > rem * maxsz:
            return False
        # packing bound: greedily pack elements no two of which share a
        # set; among the first few available elements pick the one whose
        # co-occurrence mask removes the least (stronger packing)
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
            while m and k < 6:
                b = m & -m
                e = b.bit_length() - 1
                m ^= b
                k += 1
                v = (co[e] & avail).bit_count()
                if v < bv:
                    bv = v
                    be = e
            avail &= ~co[be]
        if rem == 2:
            for s in elem[(unc & -unc).bit_length() - 1]:
                rest = unc & ~s
                if not rest:
                    return True
                for t in elem[(rest & -rest).bit_length() - 1]:
                    if t & rest == rest:
                        return True
            return False
        if rem == 3:
            for s in elem[(unc & -unc).bit_length() - 1]:
                rest = unc & ~s
                if not rest:
                    return True
                for t in elem[(rest & -rest).bit_length() - 1]:
                    r2 = rest & ~t
                    if not r2:
                        return True
                    for u in elem[(r2 & -r2).bit_length() - 1]:
                        if u & r2 == r2:
                            return True
            return False
        if rem >= 3:
            prev = seen.get(unc)
            if prev is not None and prev >= rem:
                return False
            seen[unc] = rem
        # branch on the rarest uncovered element; skip candidate sets
        # whose newly-covered part is contained in another candidate's
        filt = []
        for s in elem[(unc & -unc).bit_length() - 1]:
            c = s & unc
            for f in filt:
                if c | f == f:
                    break
            else:
                filt.append(c)
        for c in filt:
            if dfs(unc ^ c, rem - 1):
                return True
        return False

    while ub > lb:
        seen.clear()
        if dfs(full, ub - 1):
            ub -= 1
        else:
            break
    return ub

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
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
    sys.stdout.write("\n".join(out) + "\n")

main()
