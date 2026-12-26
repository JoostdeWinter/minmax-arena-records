from fractions import Fraction as F
from math import isqrt
from itertools import combinations
import sys, time
n = 17
t = F("0.169304761101795540758031941836199671137915"); d = 2 * t   # radius; centres at distance >= t from the walls and >= 2t from each other
# region: a*x + b*y + c >= t for (a, b, c) in H; distance to (a, b) at most R - t for (a, b, R) in C
H = [(1, 0, 0), (-1, 0, 2), (0, 1, 0), (0, -1, 1)]; C = []
BOX = (2, 1)
SYM = [lambda p: p, lambda p: (2-p[0], p[1]), lambda p: (p[0], 1-p[1]), lambda p: (2-p[0], 1-p[1])]
# locked points of the optimal layouts, and weights of the contact forces
L = [[("0.169304761101795540758031941836199671137915", "0.169304761101795540758031941836199671137915"),
      ("0.169304761101795540758031941836199671137915", "0.830695238898204459241968058163800328862084"),
      ("1.830695238898204459241968058163800328862084", "0.169304761101795540758031941836199671137915"),
      ("1.492085716694613377725904174491400986586254", "0.169304761101795540758031941836199671137915"),
      ("1.153476194491022296209840290819001644310424", "0.169304761101795540758031941836199671137915"),
      ("0.814866672287431214693776407146602302034594", "0.169304761101795540758031941836199671137915"),
      ("0.492085716694613377725904174491400986586254", "0.271622224095810404897925469048867434011531"),
      ("0.242085716694613377725904174491400986586254", "0.500000000000000000000000000000000000000000"),
      ("0.492085716694613377725904174491400986586254", "0.728377775904189595102074530951132565988468"),
      ("0.814866672287431214693776407146602302034594", "0.830695238898204459241968058163800328862084"),
      ("0.742085716694613377725904174491400986586254", "0.500000000000000000000000000000000000000000"),
      ("1.080695238898204459241968058163800328862084", "0.500000000000000000000000000000000000000000"),
      ("1.419304761101795540758031941836199671137915", "0.500000000000000000000000000000000000000000"),
      ("1.757914283305386622274095825508599013413745", "0.500000000000000000000000000000000000000000"),
      ("1.153476194491022296209840290819001644310424", "0.830695238898204459241968058163800328862084"),
      ("1.492085716694613377725904174491400986586254", "0.830695238898204459241968058163800328862084"),
      ("1.830695238898204459241968058163800328862084", "0.830695238898204459241968058163800328862084")],
     [("0.169304761101795540758031941836199671137915", "0.169304761101795540758031941836199671137915"),
      ("0.507914283305386622274095825508599013413745", "0.169304761101795540758031941836199671137915"),
      ("0.242085716694613377725904174491400986586254", "0.500000000000000000000000000000000000000000"),
      ("0.846523805508977703790159709180998355689575", "0.169304761101795540758031941836199671137915"),
      ("0.580695238898204459241968058163800328862084", "0.500000000000000000000000000000000000000000"),
      ("0.169304761101795540758031941836199671137915", "0.830695238898204459241968058163800328862084"),
      ("0.507914283305386622274095825508599013413745", "0.830695238898204459241968058163800328862084"),
      ("1.169304761101795540758031941836199671137915", "0.271622224095810404897925469048867434011531"),
      ("0.919304761101795540758031941836199671137915", "0.500000000000000000000000000000000000000000"),
      ("0.846523805508977703790159709180998355689575", "0.830695238898204459241968058163800328862084"),
      ("1.492085716694613377725904174491400986586254", "0.169304761101795540758031941836199671137915"),
      ("1.830695238898204459241968058163800328862084", "0.169304761101795540758031941836199671137915"),
      ("1.419304761101795540758031941836199671137915", "0.500000000000000000000000000000000000000000"),
      ("1.169304761101795540758031941836199671137915", "0.728377775904189595102074530951132565988468"),
      ("1.757914283305386622274095825508599013413745", "0.500000000000000000000000000000000000000000"),
      ("1.492085716694613377725904174491400986586254", "0.830695238898204459241968058163800328862084"),
      ("1.830695238898204459241968058163800328862084", "0.830695238898204459241968058163800328862084")]]
WT = [[97925, 95890, 95890, 97925, 100000, 64938, 90928, 42208, 81856, 42208, 79575, 27916, 27916, 51607, 27916, 79575, 51607, 27916, 81856, 64205, 46060, 42208, 27916, 42208, 64938, 90928, 100000, 77174, 83460, 77174, 83460, 77174, 42950, 27916, 27916, 34747, 34747, 27916, 27916, 77174, 42950], [100000, 78817, 88989, 51228, 33882, 78817, 85713, 33882, 51228, 55904, 100000, 88989, 47723, 96433, 33882, 33882, 47723, 85713, 99208, 33882, 82501, 33882, 35466, 33882, 96433, 82501, 99208, 79195, 52129, 33882, 39949, 79195, 52129, 33882, 39949, 42143, 79195, 54566, 42143, 79195, 54566]]
S, E = 1 << 40, F(1, 10**35)          # length unit 2^-40; E covers all rounding of the decimals

# ---------- step 1: near a listed layout nothing better exists ----------
def rat(x): return F(round(x * 2**60), 2**60)
def solve(M, R):                       # Gaussian elimination in floats; its error is measured exactly below
    m = len(M); A = [M[i] + R[i] for i in range(m)]
    for c in range(m):
        p = max(range(c, m), key=lambda i: abs(A[i][c])); A[c], A[p] = A[p], A[c]
        for i in range(m):
            if i != c and A[i][c]:
                f = A[i][c] / A[c][c]; A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return [[a / A[c][c] for a in A[c][m:]] for c in range(m)]
def rigid(P, w):
    k, G = len(P), []                  # contacts: gradient and loss term (8 for a pair, 0 for a wall)
    for i, j in combinations(range(k), 2):
        u, v = P[i][0] - P[j][0], P[i][1] - P[j][1]; g = u*u + v*v - d*d; assert g > -E
        if g < E: G.append(({2*i: 2*u, 2*i+1: 2*v, 2*j: -2*u, 2*j+1: -2*v}, 8))
    for i, (x, y) in enumerate(P):
        for a, b, c in H:
            g = a*x + b*y + c - t; assert g > -E
            if g < E: G.append(({2*i: F(a), 2*i+1: F(b)}, 0))
        for a, b, R in C:
            g = (R-t)**2 - (x-a)**2 - (y-b)**2; assert g > -E
            if g < E: G.append(({2*i: -2*(x-a), 2*i+1: -2*(y-b)}, 0))
    m = 2 * k; A = [[float(g.get(v, 0)) for v in range(m)] for g, _ in G]; assert len(G) == len(w)
    M = [[sum(r[i] * r[j] for r in A) for j in range(m)] for i in range(m)]
    Z = solve(M, [[float(i == j) for j in range(m)] + [sum(a * r[i] for a, r in zip(w, A))] for i in range(m)])
    w = [a - sum(r[i] * Z[i][m] for i in range(m)) for a, r in zip(w, A)]; assert min(w) > 0
    K = e = F(0)
    for v in range(m):
        b = [sum(r[i] * Z[i][v] for i in range(m)) for r in A]
        for s in (1, -1):              # y >= 0 with sum y_k * gradient_k = s * unit vector v, up to the error e
            q = max(-s * p / a for p, a in zip(b, w)); y = [max(F(0), rat(s * p + q * a)) for p, a in zip(b, w)]
            z = {v: F(-s)}
            for yk, (g, _) in zip(y, G):
                for i, c in g.items(): z[i] = z.get(i, 0) + yk * c
            K = max(K, sum(yk * c for yk, (_, c) in zip(y, G))); e = max(e, sum(map(abs, z.values())))
    assert e < F(1, 1000); return min(F(9, 10) * (1 - e) / K, F(1, 20))
near = []
for P, w in zip(L, WT):
    P = [(F(x), F(y)) for x, y in P]; rho = rigid(P, w); r = int(rho * S) - 4; seen = []
    for f in SYM:
        Q = [tuple(int(z * S // 1) for z in f(p)) for p in P]; k = sorted((x >> 12, y >> 12) for x, y in Q)
        if k not in seen: seen.append(k); near.append((r, Q))
    print("layout with %d locked points: alone within %.6f, %d images" % (len(P), rho, len(seen)))

# ---------- step 2: everything else is excluded, in integers ----------
D2 = int((d - E)**2 * S * S)
HI = [(round(F(a) * S), round(F(b) * S), int((F(c) - t + E) * S * S) + 8 * S) for a, b, c in H]
CI = [(a * S, b * S, int((R - t + E)**2 * S * S) + 1) for a, b, R in C]
def wall(b):                           # b = [x0, y0, x1, y1]
    for g in HI:
        s = g[2] + sum(max(g[k] * b[k], g[k] * b[k+2]) for k in (0, 1))
        if s < 0: return False
        for k in (0, 1):
            if g[k] > 0: b[k] = max(b[k], b[k+2] - s // g[k] - 1)
            if g[k] < 0: b[k+2] = min(b[k+2], b[k] + s // -g[k] + 1)
    for g in CI:
        m = [0 if b[k] <= g[k] <= b[k+2] else min(abs(b[k] - g[k]), abs(b[k+2] - g[k]))**2 for k in (0, 1)]
        if m[0] + m[1] > g[2]: return False
        for k in (0, 1):
            q = isqrt(g[2] - m[1-k]) + 1; b[k] = max(b[k], g[k] - q); b[k+2] = min(b[k+2], g[k] + q)
    return b[0] <= b[2] and b[1] <= b[3]
def pair(a, b):                        # False: the two points are always too close; otherwise trim both boxes
    f = [max(a[k+2] - b[k], b[k+2] - a[k])**2 for k in (0, 1)]
    if f[0] + f[1] < D2: return False
    for k in (0, 1):
        q = D2 - f[1-k]
        if q <= 0: continue
        q = isqrt(q); lt = b[k+2] - a[k] >= q; gt = a[k+2] - b[k] >= q
        if not lt and not gt: return False
        if not gt: a[k+2] = min(a[k+2], b[k+2] - q); b[k] = max(b[k], a[k] + q)
        elif not lt: a[k] = max(a[k], b[k] + q); b[k+2] = min(b[k+2], a[k+2] - q)
        if a[k] > a[k+2] or b[k] > b[k+2]: return False
    return True
def trim(B):
    for _ in range(8):
        old = [tuple(b) for b in B]
        if not all(map(wall, B)) or not all(pair(a, b) for a, b in combinations(B, 2)): return False
        if old == [tuple(b) for b in B]: break
    return True
def cut(B):                            # None: inside a known neighbourhood; otherwise where to split
    for r, Q in near:
        far, best, ok = max(r, min(64 * r, int(d * S) // 4)), (0,), True
        for q in Q:
            b = next((b for b in B if all(b[k] >= q[k] - far and b[k+2] <= q[k] + far for k in (0, 1))), None)
            if b is None or any(b[k] >= q[k] + r or b[k+2] <= q[k] - r for k in (0, 1)): ok = False; break
            for k in (0, 1): best = max(best, (b[k+2] - q[k] - r, B.index(b), k, q[k] + r), (q[k] - r - b[k], B.index(b), k, q[k] - r))
        if ok: return best[1:] if best[0] > 0 else None
    w, i, k = max((b[k+2] - b[k], i, k) for i, b in enumerate(B) for k in (0, 1))
    assert w > 64, B; return i, k, B[i][k] + w // 2
nodes = known = sets = 0; t0 = time.time()
def refute(B):
    global nodes, known
    st = [B]
    while st:
        B = st.pop(); nodes += 1
        if not trim(B): continue
        c = cut(B)
        if c is None: known += 1; continue
        i, k, m = c; A = [b[:] for b in B]; A[i][k+2] = m; B[i][k] = m; st += [B, A]
full = [0, 0, BOX[0] * S, BOX[1] * S]; wall(full); wall(full)
def grid(a, b):                        # a x b tiles over the region, each too small for two points
    w, h = full[2] - full[0], full[3] - full[1]
    if (w // a + 2)**2 + (h // b + 2)**2 >= D2: return None
    g = [[full[0] + w*i // a, full[1] + h*j // b, full[0] + w*(i+1) // a + 1, full[1] + h*(j+1) // b + 1] for i in range(a) for j in range(b)]
    return [q for q in g if wall(q)]
tiles = min((g for a in range(1, 30) for g in [next((g for b in range(1, 60) for g in [grid(a, b)] if g), None)] if g), key=len)
def choose(B, rest):                   # every tile holds at most one point: go through all sets of n tiles
    global sets
    if len(B) == n: sets += 1; refute(B); return
    ok = [b for b in rest if all(pair(a[:], b[:]) for a in B)]; groups = []
    for b in ok:                       # groups of tiles that exclude each other hold one point together
        for g in groups:
            if not any(pair(b[:], c[:]) for c in g): g.append(b); break
        else: groups.append([b])
    if len(groups) < n - len(B): return
    for i, b in enumerate(ok):
        N = [a[:] for a in B] + [b[:]]
        if len(ok) - i >= n - len(B) and trim(N): choose(N, ok[i+1:])
choose([], tiles)
print("sets of tiles %d, boxes %d, inside a neighbourhood %d, %.0f s" % (sets, nodes, known, time.time() - t0))
print("PROVED")
