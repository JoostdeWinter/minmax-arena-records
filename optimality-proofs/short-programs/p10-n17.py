from fractions import Fraction as F
from math import isqrt
from itertools import combinations, product
import sys, time
n = 17
t = F("0.263932022500210303590826331268723764559381"); d = 2 * t   # radius; centres at distance >= t from the walls and >= 2t from each other
# region: a*x + b*y + c >= t for (a, b, c) in H; distance to (a, b) at most R - t for (a, b, R) in C
H = [(1, 0, 0), (-1, 0, 3), (0, 1, 0), (0, -1, 3)]; C = []
NT = [(1, 1, -1, -1), (2, 1, 1, -1), (1, 2, -1, 1), (2, 2, 1, 1)]   # the four missing corners
BOX = (3, 3)
SYM = [lambda p, a=a, b=b, c=c: (lambda x, y: (y, x) if c else (x, y))(3-p[0] if a else p[0], 3-p[1] if b else p[1]) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
# locked points of the optimal layout, and weights of the contact forces
L = [[("1.736067977499789696409173668731276235440618", "0.263932022500210303590826331268723764559381"),
      ("1.500000000000000000000000000000000000000000", "1.500000000000000000000000000000000000000000"),
      ("1.736067977499789696409173668731276235440618", "0.791796067500630910772478993806171293678144"),
      ("1.736067977499789696409173668731276235440618", "2.500000000000000000000000000000000000000000"),
      ("0.791796067500630910772478993806171293678144", "1.263932022500210303590826331268723764559381"),
      ("2.500000000000000000000000000000000000000000", "1.263932022500210303590826331268723764559381"),
      ("1.263932022500210303590826331268723764559381", "2.208203932499369089227521006193828706321855"),
      ("0.500000000000000000000000000000000000000000", "1.736067977499789696409173668731276235440618"),
      ("1.263932022500210303590826331268723764559381", "1.027864045000420607181652662537447529118763"),
      ("1.263932022500210303590826331268723764559381", "0.500000000000000000000000000000000000000000"),
      ("2.208203932499369089227521006193828706321855", "1.736067977499789696409173668731276235440618"),
      ("1.972135954999579392818347337462552470881236", "1.263932022500210303590826331268723764559381"),
      ("1.263932022500210303590826331268723764559381", "2.736067977499789696409173668731276235440618"),
      ("2.736067977499789696409173668731276235440618", "1.736067977499789696409173668731276235440618"),
      ("1.027864045000420607181652662537447529118763", "1.736067977499789696409173668731276235440618"),
      ("0.263932022500210303590826331268723764559381", "1.263932022500210303590826331268723764559381"),
      ("1.736067977499789696409173668731276235440618", "1.972135954999579392818347337462552470881236")]]
WT = [[[73865, 46636, 18654, 18654, 18654, 18654, 48838, 58165, 46636, 20856, 58165, 48838, 73865, 20856, 46636, 73865, 58165, 48838, 20856, 46636, 20856, 48838, 73865, 58165, 100000, 100000, 100000, 100000, 44037, 18654, 44037, 18654, 44037, 18654, 44037, 44037, 18654, 44037, 44037, 44037]]]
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
def rigid(P, w, br):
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
    for i, (x, y), way in zip(range(k), P, br):
        for a, b, sx, sy, kind in way:     # kind 0: beside the notch, 1: below or above it, 2: at the round corner
            u, v = sx * (x-a), sy * (y-b)
            g = -u - t if kind == 0 else -v - t if kind == 1 else u*u + v*v - t*t; assert g > -E
            if g < E: G.append(([{2*i: F(-sx)}, {2*i+1: F(-sy)}, {2*i: 2*(x-a), 2*i+1: 2*(y-b)}][kind], 2 * (kind == 2)))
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
    assert e < F(1, 1000); return min(F(9, 10) * (1 - e) / K, Z0)
Z0 = F(1, 2000)                        # within this distance the lists of ways below stay complete
def ways(p):                           # all ways in which a point near p can respect the notches
    out = []
    for a, b, sx, sy in NT:
        u, v = sx * (p[0]-a), sy * (p[1]-b)
        if t == 0:
            o = [] if u < -Z0 or v < -Z0 else [k for k in (0, 1) if (v, u)[k] > Z0] or [0, 1]
        else:
            if min(u, 0)**2 + min(v, 0)**2 > (t + Z0)**2: continue
            assert not any(-Z0 <= z <= Z0 for z in (u, v)); o = [0] if v > 0 else [1] if u > 0 else [2]
        if o: out.append([(a, b, sx, sy, k) for k in o])
    return list(product(*out))
near = []
for P, w in zip(L, WT):
    P = [(F(x), F(y)) for x, y in P]; rho = min(rigid(P, x, br) for x, br in zip(w, product(*map(ways, P)))); r = int(rho * S) - 4; seen = []
    for f in SYM:
        Q = [tuple(int(z * S // 1) for z in f(p)) for p in P]; k = sorted((x >> 12, y >> 12) for x, y in Q)
        if k not in seen: seen.append(k); near.append((r, Q))
    print("layout with %d locked points: alone within %.6f, %d images" % (len(P), rho, len(seen)))

# ---------- step 2: everything else is excluded, in integers ----------
D2 = int((d - E)**2 * S * S)
HI = [(round(F(a) * S), round(F(b) * S), int((F(c) - t + E) * S * S) + 8 * S) for a, b, c in H]
CI = [(a * S, b * S, int((R - t + E)**2 * S * S) + 1) for a, b, R in C]
TI = max(0, int((t - E) * S))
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
    for a, c, sx, sy in NT:
        u = b[0] - a*S if sx > 0 else a*S - b[2]; v = b[1] - c*S if sy > 0 else c*S - b[3]      # smallest values in the box
        if min(u, 0)**2 + min(v, 0)**2 < TI**2 or (t == 0 and u > 0 and v > 0): return False
        for k, s, o, z in ((0, sx, a*S, v), (1, sy, c*S, u)):
            q = TI**2 - min(z, 0)**2
            if (t == 0 and z <= 0) or q < 0: continue
            q = isqrt(q)
            if s > 0: b[k+2] = min(b[k+2], o - q)
            else: b[k] = max(b[k], o + q)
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
