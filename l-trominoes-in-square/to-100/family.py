"""Generate exact L-tromino packings for integer k. See README.md for proofs.
Run python family.py 21 > example.json, then python verify.py example.json.
"""
from functools import lru_cache
from math import isqrt
import argparse
import json

# At angle 90*q, this is the missing cell relative to the reflex corner.
MISSING = [(0,0),(-1,0),(-1,-1),(0,-1)]


def grid_cells(x,y,q):
    return {(x+i,y+j) for i in (-1,0) for j in (-1,0) if (i,j)!=MISSING[q]}


@lru_cache(None)
def fit(region, omit):
    if not region:
        return ()
    x,y = max(region,key=lambda z:(sum(z),z[0]))
    for a in (x,x+1):
        for b in (y,y+1):
            for q in range(4):
                cells = grid_cells(a,b,q)
                if (x,y) in cells and cells<=region:
                    tail = fit(region-cells,omit)
                    if tail is not None:
                        return ((a,b,q),)+tail
    if omit:
        return fit(region-{(x,y)},omit-1)
    return None


def block(w,h):
    """Tile a grid rectangle. One side is divisible by 6, or it is 2×3 repeated."""
    if not w or not h:
        return []
    if w%3==0 and h%2==0:
        return [(i+a,j+1,q) for i in range(0,w,3) for j in range(0,h,2)
                for a,q in [(1,0),(2,2)]]
    if w%2==0 and h%3==0:
        return [(i+1,j+b,q) for i in range(0,w,2) for j in range(0,h,3)
                for b,q in [(1,0),(2,2)]]
    if w==6 and h>=3:
        return block(6,3) + [(x,y+3,q) for x,y,q in block(6,h-3)]
    if h%6==0 and w>=3:
        return block(3,h) + [(x+3,y,q) for x,y,q in block(w-3,h)]
    raise ValueError(f'Unsupported rectangle {w} by {h}')


def small(t):
    region = frozenset((i,j) for i in range(t) for j in range(t-i))
    result = fit(region,len(region)%3)
    if result is None:
        raise ArithmeticError('Base tiling failed')
    return list(result)


def triangle(t):
    if t<6:
        raise ValueError('Need a staircase of order at least 6')
    base = 6+t%6
    pieces = small(base)
    # For every step use the old triangle, an m by 6 rectangle and T_6.
    for m in range(base,t,6):
        pieces = ([(x,y+6,q) for x,y,q in pieces]+block(m,6)
                  +[(x+m,y,q) for x,y,q in small(6)])
    return pieces


def params(k,mode='auto'):
    if k<9:
        raise ValueError('k must be at least 9')
    if mode=='auto':
        mode = 'three' if k>=19 or k in (13,14,16,17) else 'two'
    if mode=='two':
        h = isqrt(2*(k-2)**2)
        return k, k-3, 2, h
    if mode=='three':
        if k<19 and k not in (13,14,16,17):
            raise ValueError('Use k >= 19, or one of 13, 14, 16, 17')
        j = int(k%3==1)
        return k-j, k-5+j, 3, 2*(isqrt(2*(k-4+j)**2)//2)
    if mode=='pell':
        if k<1000:
            raise ValueError('The stated Pell bound assumes k >= 1000')
        b,w = 7,5
        while 8*(2*b+3*w)**3<=k:
            b,w = 3*b+4*w,2*b+3*w
        t = k-(b+1)//2
        return t,t,w,6*(isqrt(2*(t+1)**2)//6)
    raise ValueError('Unknown mode')


def count(k,mode='auto'):
    a,b,w,h = params(k,mode)
    L = (2*h+2)//3 if w==2 else h+2 if w==3 else w*h//3
    return a*(a+1)//6+b*(b+1)//6+L


def band(w,h):
    """The short row runs from t=0 to t=h. End caps extend beyond it."""
    if w==2:
        r = h%3
        start = int(r>0)
        result = [(x,y+start,q) for x,y,q in block(2,h-r)]
        if r>=1: result.append((1,0,3))
        if r==2: result.append((1,h,0))
        return result
    if w==3:
        return block(3,h)+[(1,-1,3),(1,h+1,0)]
    return block(w,h)


def build(k,mode='auto'):
    a,b,w,h = params(k,mode)
    # The limits on x+y are a+1 and 2S-b-1. The denominator is 4.
    A = a+1
    s = [2*(a+b+2),2*w]
    z = [[[4*x,0],[4*y,0],90*q] for x,y,q in triangle(a)]
    z.extend([[s[0]-4*x,s[1]],[s[0]-4*y,s[1]],(90*q+180)%360]
             for x,y,q in triangle(b))
    for r,t,q in band(w,h):
        # Rotate (r,t-h/2) through 45 degrees and translate by (A/2,A/2).
        z.append([[2*A,2*r-2*t+h],[2*A,2*r+2*t-h],45+90*q])
    if len(z)!=count(k,mode) or 3*len(z)<=k*k:
        raise ArithmeticError('Wrong number of pieces')
    return dict(n=len(z),denominator=4,side=s,placements=z)


def tests():
    from verify import check
    for m in range(6,27):
        cells = [p for placement in triangle(m) for p in grid_cells(*placement)]
        if (len(cells)!=3*(m*(m+1)//6) or len(set(cells))!=len(cells)
            or any(min(i,j)<0 or i+j>=m for i,j in cells)):
            raise ArithmeticError('Staircase')
    for k in range(9,10001):
        for mode in ('two','auto'):
            if 3*count(k,mode)<=k*k:
                raise ArithmeticError((k,mode))
    for w in (5,29,169):
        for h in (6,12,30):
            cells = [p for placement in band(w,h) for p in grid_cells(*placement)]
            if len(cells)!=w*h or set(cells)!={(i,j) for i in range(w) for j in range(h)}:
                raise ArithmeticError('Pell rectangle')
    for k in (1000,195111,195112,1000000,1000000000):
        if 3*count(k,'pell')<=k*k:
            raise ArithmeticError('Pell count')
    for k in range(9,24):
        obj = build(k)
        check(obj,compare=False)
        print(f'k={k}, n={obj["n"]}, geometry PASS')
    print('Staircase tests, count tests and sample geometries passed')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('k',type=int,nargs='?',default=12)
    parser.add_argument('--mode',choices=('auto','two','three','pell'),default='auto')
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--count',action='store_true',help='Only compute the size, without materializing the packing')
    args = parser.parse_args()
    if args.test:
        tests()
    elif args.count:
        a,b,w,h = params(args.k,args.mode)
        print(f'n = {count(args.k,args.mode)}, side = ({a+b+2} + {w} sqrt(2)) / 2')
    else:
        print(json.dumps(build(args.k,args.mode),separators=(',',':')))
