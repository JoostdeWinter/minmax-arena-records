"""Verify equal L-tromino packings using just the Python standard library.
Every comparison is exact. Run python verify.py, or python verify.py file.json.
"""
from pathlib import Path
from itertools import combinations
from math import isqrt
import sys
import json

ROOT = Path(__file__).resolve().parent
REFERENCE = {28:(979450,0,100000), 29:(27,9,4), 35:(9,9,2), 43:(35,9,4)}
# The lower endpoint of the published decimal for 28 suffices.
SIZES = (28,29,35,43,51,57,58,59,66,67,68,69,76,77,78,79,
         86,87,88,89,97,98,99,100)


def pair(p):
    if type(p) not in (tuple,list) or len(p)!=2 or not all(type(v)==int for v in p):
        raise ValueError('Expected two integer coefficients')
    return tuple(p)


def add(x,y):
    return x[0]+y[0],x[1]+y[1]


def mul(t,x):
    return t*x[0],t*x[1]


def cmp(x,y):
    """Sign of the difference of two numerators in Z[sqrt(2)]."""
    a,b = x[0]-y[0],x[1]-y[1]
    if a==0 or b==0 or (a>0)==(b>0):
        return (a+b>0)-(a+b<0)
    larger = a*a > 2*b*b
    return 1 if (a>0)==larger else -1


def bounds(values):
    lo = hi = values[0]
    for v in values[1:]:
        if cmp(v,lo)<0: lo = v
        if cmp(v,hi)>0: hi = v
    return lo,hi


def cells(x,y,angle,d):
    """Project the four vertices of each square on all possible edge normals."""
    if type(angle)!=int or angle not in range(0,360,45):
        raise ValueError('Bad rotation')
    cosine = [(d,0),(0,d//2),(0,0),(0,-d//2),(-d,0),(0,-d//2),(0,0),(0,d//2)]
    c,s = cosine[angle//45], cosine[angle//45-2]
    for i,j in [(-1,-1),(-1,0),(0,-1)]:
        points = []
        for u,v in [(i,j),(i+1,j),(i,j+1),(i+1,j+1)]:
            X = add(x,add(mul(u,c),mul(-v,s)))
            Y = add(y,add(mul(u,s),mul(v,c)))
            points.append((X,Y,add(X,Y),add(X,mul(-1,Y))))
        yield tuple(bounds(projection) for projection in zip(*points))


def check(obj, expected=None, compare=True):
    n,d = obj['n'],obj['denominator']
    if type(d)!=int or d<=0 or d%2:
        raise ValueError('Denominator must be positive and even')
    side = pair(obj['side'])
    poses = obj['placements']
    if type(n)!=int or n<=0 or len(poses)!=n or (expected is not None and n!=expected):
        raise ValueError('Piece count')
    pieces = []
    for i,(x,y,t) in enumerate(poses,1):
        block = list(cells(pair(x),pair(y),t,d))
        for square in block:
            for lo,hi in square[:2]:
                if cmp(lo,(0,0))<0 or cmp(hi,side)>0:
                    raise ValueError(f'Outside at piece {i}')
        pieces.append(block)
    count = 0
    for (i,A),(j,B) in combinations(enumerate(pieces,1),2):
        for a in A:
            for b in B:
                count += 1
                for (p,q),(r,s) in zip(a,b):
                    if cmp(q,r)<=0 or cmp(s,p)<=0:
                        break
                else:
                    raise ValueError(f'Overlap between pieces {i} and {j}')
    if count!=9*n*(n-1)//2:
        raise ArithmeticError('Incomplete verification')
    if compare:
        if n in REFERENCE:
            r,s,t = REFERENCE[n]
            outcome = cmp(mul(t,side),(r*d,s*d))
            if outcome != -1:
                raise ValueError('Reference comparison')
        elif n>50:
            grid = isqrt(3*n-1)+1
            if cmp(side,(grid*d,0))>=0:
                raise ValueError('Grid comparison')
        else:
            raise ValueError('No benchmark for this size')
    return count


def controls():
    from copy import deepcopy
    obj = json.loads((ROOT/'data/L051.json').read_text())
    for test,reason in enumerate(['Overlap','Outside','Piece count','Bad rotation','Grid comparison']):
        z = deepcopy(obj)
        if test==0: z['placements'][0] = z['placements'][1]
        if test==1: z['side'][0] -= 1
        if test==2: z['placements'].pop()
        if test==3: z['placements'][0][2] = 15
        if test==4: z['side'] = [13*z['denominator'],0]
        try:
            check(z)
        except ValueError as exc:
            if not str(exc).startswith(reason): raise
        else:
            raise RuntimeError(f'Control {test} was accepted')


def main():
    if len(sys.argv)>1:
        for path in sys.argv[1:]:
            obj = json.loads(Path(path).read_text())
            print(path, check(obj,compare=False), 'cell pairs, geometry PASS')
        return
    total = 0
    for n in SIZES:
        obj = json.loads((ROOT/f'data/L{n:03}.json').read_text())
        result = check(obj,n)
        total += result
        print(f'{n:3}   {result:5} pairs   PASS')
    controls()
    print(f'{len(SIZES)} constructions, {total} cell pairs, 5 negative controls passed')


if __name__=='__main__':
    main()
