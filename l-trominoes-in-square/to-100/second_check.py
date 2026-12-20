"""Second check of the L-tromino packings, written separately from verify.py.

    python3 second_check.py                exact check of every file in data/
    python3 second_check.py big.json ...   fast check of generated packings of any size (needs NumPy and SciPy)

The exact check uses fractions in Q(sqrt 2). It builds every unit cell as a polygon, tests the walls,
and separates each pair of cells from different pieces along the normal of one of their own edges.
Touching is allowed.
"""
from fractions import Fraction as F
from math import isqrt, sqrt
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
R2 = sqrt(2)


class Q2:
    """The number a + b*sqrt(2) with rational a and b."""
    __slots__ = ('a', 'b')

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, o):
        return Q2(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        return Q2(self.a - o.a, self.b - o.b)

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __mul__(self, o):
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    def sign(self):
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        larger = a * a > 2 * b * b      # equality cannot occur, because sqrt(2) is irrational
        if a > 0:
            return 1 if larger else -1
        return -1 if larger else 1

    def __float__(self):
        return float(self.a) + float(self.b) * R2


ZERO, ONE, HALF = Q2(0), Q2(1), Q2(0, F(1, 2))      # HALF is sqrt(2)/2
COS = {0: ONE, 45: HALF, 90: ZERO, 135: -HALF, 180: -ONE, 225: -HALF, 270: ZERO, 315: HALF}
SIN = {0: ZERO, 45: HALF, 90: ONE, 135: HALF, 180: ZERO, 225: -HALF, 270: -ONE, 315: -HALF}
# At angle 0 an L is the 2 x 2 block around its inside corner without the upper-right cell.
CELLS = [((-1, -1), (0, -1), (0, 0), (-1, 0)),
         ((0, -1), (1, -1), (1, 0), (0, 0)),
         ((-1, 0), (0, 0), (0, 1), (-1, 1))]
# Values on Erich Friedman's page for the four counts in his table, as (a, b) with side a + b*sqrt(2).
FRIEDMAN = {28: (F(979450, 100000), 0), 29: (F(27, 4), F(9, 4)), 35: (F(9, 2), F(9, 2)), 43: (F(35, 4), F(9, 4))}


def separated(A, B):
    for P in (A, B):
        for k in range(4):
            nx = P[k][1] - P[(k + 1) % 4][1]
            ny = P[(k + 1) % 4][0] - P[k][0]
            pa = [nx * x + ny * y for x, y in A]
            pb = [nx * x + ny * y for x, y in B]
            if all((p - q).sign() <= 0 for p in pa for q in pb) or all((q - p).sign() <= 0 for p in pa for q in pb):
                return True
    return False


def exact_check(obj):
    n, d = obj['n'], obj['denominator']
    if len(obj['placements']) != n:
        raise ValueError('piece count')
    side = Q2(F(obj['side'][0], d), F(obj['side'][1], d))
    cells = []
    for i, (x, y, angle) in enumerate(obj['placements'], 1):
        px, py = Q2(F(x[0], d), F(x[1], d)), Q2(F(y[0], d), F(y[1], d))
        c, s = COS[angle], SIN[angle]
        for cell in CELLS:
            V = [(px + c * Q2(u) - s * Q2(v), py + s * Q2(u) + c * Q2(v)) for u, v in cell]
            for vx, vy in V:
                if vx.sign() < 0 or vy.sign() < 0 or (side - vx).sign() < 0 or (side - vy).sign() < 0:
                    raise ValueError(f'piece {i} is outside the square')
            fx, fy = [float(p[0]) for p in V], [float(p[1]) for p in V]
            cells.append((i, V, min(fx), max(fx), min(fy), max(fy)))
    pairs = tested = 0
    for a in range(len(cells)):
        A = cells[a]
        for b in range(a + 1, len(cells)):
            B = cells[b]
            if A[0] == B[0]:
                continue
            pairs += 1
            # Boxes that are clearly apart need no exact test. The margin is far above rounding error.
            if A[3] < B[2] - 1e-9 or B[3] < A[2] - 1e-9 or A[5] < B[4] - 1e-9 or B[5] < A[4] - 1e-9:
                continue
            tested += 1
            if not separated(A[1], B[1]):
                raise ValueError(f'pieces {A[0]} and {B[0]} overlap')
    if n in FRIEDMAN:
        if (Q2(*FRIEDMAN[n]) - side).sign() <= 0:
            raise ValueError('side is not below the value on Friedman\'s page')
        note = 'below Friedman'
    else:
        k = isqrt(3 * n - 1)                    # k + 1 is the smallest side for upright pieces
        if (Q2(k + 1) - side).sign() <= 0:
            raise ValueError('side is not below the limit for upright pieces')
        note = f'{3 * n - k * k} cells above k^2'
    return float(side), pairs, tested, note


def fast_check(path):
    """Coordinates are (p + q*sqrt 2)/d with integers p, q. A nonzero number of this form with
    |p|, |q| <= K is at least 1/(2.42*K*d) in size, so a tolerance far below that decides exactly."""
    import numpy as np
    from scipy.spatial import cKDTree
    obj = json.loads(Path(path).read_text())
    d, n, P = obj['denominator'], obj['n'], obj['placements']
    if len(P) != n:
        raise ValueError('piece count')
    largest = max(max(abs(v) for p in P for c in p[:2] for v in c), max(abs(v) for v in obj['side']))
    tol = 1e-8
    if 1 / (2.42 * (4 * largest + 8 * d) * d) < 100 * tol:
        raise ValueError('packing too large for the fast check')
    side = (obj['side'][0] + obj['side'][1] * R2) / d
    X = np.array([(p[0][0] + p[0][1] * R2) / d for p in P])
    Y = np.array([(p[1][0] + p[1][1] * R2) / d for p in P])
    angle = np.array([p[2] for p in P])
    if not set(np.unique(angle).tolist()) <= set(range(0, 360, 45)):
        raise ValueError('bad rotation')
    c, s = np.cos(np.deg2rad(angle))[:, None, None], np.sin(np.deg2rad(angle))[:, None, None]
    U, V = np.array(CELLS, float)[..., 0], np.array(CELLS, float)[..., 1]
    vx = (X[:, None, None] + c * U - s * V).reshape(-1, 4)
    vy = (Y[:, None, None] + s * U + c * V).reshape(-1, 4)
    if min(vx.min(), vy.min()) < -tol or max(vx.max(), vy.max()) > side + tol:
        raise ValueError('a piece is outside the square')
    proj = np.stack([vx, vy, vx + vy, vx - vy], axis=1)     # the four edge directions of all cells
    lo, hi = proj.min(axis=2), proj.max(axis=2)
    centre = np.stack([vx.mean(axis=1), vy.mean(axis=1)], axis=1)
    pair = cKDTree(centre).query_pairs(r=R2 + 1e-6, output_type='ndarray')   # cells farther apart cannot meet
    a, b = pair[:, 0], pair[:, 1]
    keep = a // 3 != b // 3
    a, b = a[keep], b[keep]
    depth = (np.minimum(hi[a], hi[b]) - np.maximum(lo[a], lo[b])).min(axis=1)
    overlaps = int((depth > tol).sum())
    if overlaps:
        raise ValueError(f'{overlaps} overlapping pairs of cells')
    return n, side, len(a)


def main():
    if len(sys.argv) > 1:
        for path in sys.argv[1:]:
            n, side, pairs = fast_check(path)
            print(f'{path}: {n} pieces, side {side:.6f}, {pairs} neighbouring cell pairs, no overlap, PASS')
        return
    total = 0
    files = sorted((ROOT / 'data').glob('L*.json'))
    for path in files:
        side, pairs, tested, note = exact_check(json.loads(path.read_text()))
        total += pairs
        print(f'{path.name}  side {side:.8f}  {pairs:5} cell pairs, {tested:3} tested exactly  {note}  PASS')
    print(f'{len(files)} packings, {total} cell pairs, all pass')


if __name__ == '__main__':
    main()
