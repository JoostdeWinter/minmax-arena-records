from fractions import Fraction as F
from math import isqrt
from itertools import combinations
import sys, time
n = 11
d, t = F("0.517638090205041524697797675248096656698137"), 0          # smallest distance; the points may touch the boundary
# region: a*x + b*y + c >= t for (a, b, c) in H; distance to (a, b) at most R - t for (a, b, R) in C
H = [(0, 1, 0)]; C = [(1, 0, 1)]
BOX = (2, 1)
SYM = [lambda p: p, lambda p: (2-p[0], p[1])]
# locked points of the optimal layouts, and weights of the contact forces
L = [[("1", "0"),
      ("0.482361909794958475302202324751903343301862", "0"),
      ("0.741180954897479237651101162375951671650931", "0.448287736084026762051945524480800710935767"),
      ("1.258819045102520762348898837624048328349068", "0.448287736084026762051945524480800710935767"),
      ("1.517638090205041524697797675248096656698137", "0"),
      ("0.034074173710931713250256800271102632366095", "0.258819045102520762348898837624048328349068"),
      ("0.292893218813452475599155637895150960715164", "0.707106781186547524400844362104849039284835"),
      ("0.741180954897479237651101162375951671650931", "0.965925826289068286749743199728897367633904"),
      ("1.258819045102520762348898837624048328349068", "0.965925826289068286749743199728897367633904"),
      ("1.707106781186547524400844362104849039284835", "0.707106781186547524400844362104849039284835"),
      ("1.965925826289068286749743199728897367633904", "0.258819045102520762348898837624048328349068")],
     [("0", "0"),
      ("0.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("0.133974596215561353236276829247063816528597", "0.500000000000000000000000000000000000000000"),
      ("1", "0"),
      ("0.633974596215561353236276829247063816528597", "0.633974596215561353236276829247063816528597"),
      ("1.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("1.133974596215561353236276829247063816528597", "0.500000000000000000000000000000000000000000"),
      ("1", "1"),
      ("2", "0"),
      ("1.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("1.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402")],
     [("0", "0"),
      ("0.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("0.133974596215561353236276829247063816528597", "0.500000000000000000000000000000000000000000"),
      ("1", "0"),
      ("0.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("0.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402"),
      ("1.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("1", "1"),
      ("2", "0"),
      ("1.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("1.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402")],
     [("0", "0"),
      ("0.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("0.133974596215561353236276829247063816528597", "0.500000000000000000000000000000000000000000"),
      ("1", "0"),
      ("0.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("0.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402"),
      ("1", "1"),
      ("1.732050807568877293527446341505872366942805", "0"),
      ("1.366025403784438646763723170752936183471402", "0.366025403784438646763723170752936183471402"),
      ("1.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("1.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402")],
     [("0", "0"),
      ("0.500000000000000000000000000000000000000000", "0.133974596215561353236276829247063816528597"),
      ("0.133974596215561353236276829247063816528597", "0.500000000000000000000000000000000000000000"),
      ("1", "0"),
      ("0.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("0.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402"),
      ("1", "1"),
      ("2", "0"),
      ("1.366025403784438646763723170752936183471402", "0.366025403784438646763723170752936183471402"),
      ("1.866025403784438646763723170752936183471402", "0.500000000000000000000000000000000000000000"),
      ("1.500000000000000000000000000000000000000000", "0.866025403784438646763723170752936183471402")]]
WT = [[73205, 19615, 19615, 73205, 26795, 100000, 26795, 26795, 26795, 26795, 26795, 26795, 100000, 26795, 19615, 26795, 19615, 26795, 35173, 75787, 75787, 53590, 19615, 19615, 19615, 19615, 53590], [86603, 50000, 28868, 100000, 28868, 78868, 91068, 33333, 28868, 78868, 33333, 91068, 33333, 28868, 28868, 50000, 48803, 57735, 73205, 50000, 50000, 84530, 50000, 73205, 52073, 30940, 28868], [62201, 68301, 22767, 62201, 22767, 74402, 62201, 78868, 22767, 62201, 68301, 45534, 45534, 84968, 72767, 84968, 84968, 40251, 30502, 100000, 30502, 51635, 84968, 32516, 43900, 22767], [57735, 38120, 21132, 57735, 21132, 43782, 21132, 86603, 24402, 24402, 21132, 37244, 43782, 21132, 57735, 53269, 58932, 27992, 53590, 33975, 21539, 100000, 23056, 23056, 73205, 51517, 39082], [36603, 90192, 13397, 36603, 13397, 93782, 13397, 54904, 15470, 15470, 13397, 89637, 93782, 100000, 47169, 23964, 87361, 100000, 30385, 31347, 63397, 32309, 32309, 100000, 13397, 48686, 36250]]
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
