"""Verify the 28- and 43-piece constructions, using only integers.
Run with Python 3. No third-party packages are needed.

A pair (a,b) represents (a + b*sqrt(2))/4 throughout. The data give the
centre of the 2-by-2 box before rotation, followed by its counterclockwise
angle in degrees. At zero degrees, the northeast cell is absent.
"""
import json
from pathlib import Path
from itertools import combinations

SIDES = {28: (32,5), 43: (42,4)}
DIRECTIONS = [(2,0), (0,1), (0,0), (0,-1), (-2,0), (0,-1), (0,0), (0,1)]
# Entries are half cosines at multiples of 45 degrees.

def add(x, y):
    return x[0]+y[0], x[1]+y[1]

def mul(k, x):
    return k*x[0], k*x[1]

def sub(x, y):
    return add(x, mul(-1,y))

def sign(p):
    a, b = p
    if not b or a*b >= 0:
        return int(a+b > 0) - int(a+b < 0)
    # Opposite signs. Compare |a| and |b|*sqrt(2) by squaring.
    d = a*a - 2*b*b
    return (1 if a > 0 else -1) * (int(d > 0) - int(d < 0))

def cells(x,y,angle):
    if angle not in range(0,360,45):
        raise ValueError('Angle must be a multiple of 45 degrees')
    c, s = DIRECTIONS[angle//45], DIRECTIONS[(angle//45-2)%8]
    for i, j in [(-1,-1), (-1,1), (1,-1)]:
        X = add(x,sub(mul(i,c),mul(j,s)))
        Y = add(y,add(mul(i,s),mul(j,c)))
        radii = [(0,2)]*4 if angle%90 else [(2,0),(2,0),(4,0),(4,0)]
        yield [(sub(a,b),add(a,b)) for a,b in zip([X,Y,add(X,Y),sub(X,Y)],radii)]

def verify(path,n):
    SIDE = SIDES[n]
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    pieces = data['placements']
    if data['side'] != list(SIDE) or len(pieces)!=n or data["number_of_pieces"] != n or data["cell_side"] != 1:
        raise ValueError('Unexpected side or piece count')
    boxes = []
    for i, (x,y,t) in enumerate(pieces,1):
        if len(x)!=2 or len(y)!=2 or not all(type(a)==int for a in x+y+[t]):
            raise ValueError('Expected integer coefficients and angles')
        for k, projections in enumerate(cells(x,y,t),1):
            for lo,hi in projections[:2]:
                if sign(lo)<0 or sign(sub(SIDE,hi))<0:
                    raise ValueError(f'Outside container at piece {i}, cell {k}')
            boxes.append(((i,k),projections))
    pairs = contacts = 0
    for (a,A),(b,B) in combinations(boxes,2):
        if a[0]==b[0]:
            continue
        # These projections include all edge normals for these squares.
        gap_sign = max(max(sign(sub(q[0],p[1])),sign(sub(p[0],q[1])))
                       for p,q in zip(A,B))
        if gap_sign < 0:
            raise ValueError(f'Interior overlap between {a} and {b}')
        pairs += 1
        contacts += int(gap_sign==0)
    if pairs != 9*n*(n-1)//2:
        raise ValueError('Wrong number of comparisons')
    if n==43 and sign(sub((35,9),SIDE))<=0:
        raise ValueError('No strict gain over the original upper bound')
    print(f'PASS  {n} L-trominoes, {3*n} unit cells, all contained')
    print(f'PASS  {pairs} cell pairs from different pieces, {contacts} touching, 0 overlapping')
    if n==43:
        print('PASS  (35 + 9 sqrt(2))/4 - (21/2 + sqrt(2)) = (5 sqrt(2) - 7)/4 > 0')

if __name__ == '__main__':
    for n in SIDES:
        verify(Path(__file__).with_name(f'L{n}-exact.json'),n)
