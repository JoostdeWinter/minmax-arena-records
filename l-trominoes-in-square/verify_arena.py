"""Check P91 rational answer data exactly. Uses the Python standard library."""
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_CEILING
from itertools import combinations
from pathlib import Path
import json
import re

def decimal(s):
    if not isinstance(s,str) or not re.fullmatch(r'-?[0-9]+(?:\.[0-9]{1,9})?',s):
        raise ValueError('Expected a string with at most nine decimal places')
    v=F(s)
    if abs(v)>4:
        raise ValueError('Decimal out of bounds')
    return v

def geometry(L,r):
    x,y,t=map(decimal,[L['x'],L['y'],L['turn']])
    q=L['quarter']
    if type(q)!=int or not 0<=q<4:
        raise ValueError('Invalid quarter turn')
    c,s=(1-t*t)/(1+t*t),2*t/(1+t*t)
    for _ in range(q):
        c,s=-s,c
    def vertex(u,v):
        return x+r*(u*c-v*s),y+r*(u*s+v*c)
    if c*c+s*s!=1:
        raise ArithmeticError('Non-orthogonal rotation')
    axes=((c,s),(-s,c))
    cells=[[vertex(i,j),vertex(i+1,j),vertex(i+1,j+1),vertex(i,j+1)]
           for i,j in [(-1,-1),(-1,0),(0,-1)]]
    return axes,cells

def interval(poly,axis):
    a,b=axis
    p=[a*x+b*y for x,y in poly]
    return min(p),max(p)

def conflicts(data,n):
    r=decimal(data['radius'])
    if r<=0 or len(data['placements'])!=n:
        raise ValueError('Wrong number of Ls or invalid radius')
    pieces=[geometry(z,r) for z in data['placements']]
    for i,(_,cells) in enumerate(pieces,1):
        for j,c in enumerate(cells,1):
            if any(not (0<=x<=1 and 0<=y<=1) for x,y in c):
                yield ('wall',i,j)
    for (i,(A,C)),(j,(B,D)) in combinations(enumerate(pieces,1),2):
        for k,c in enumerate(C,1):
            for l,d in enumerate(D,1):
                for v in A+B:
                    x,y=interval(c,v)
                    u,w=interval(d,v)
                    if y<=u or w<=x:
                        break
                else:
                    yield ('overlap',i,k,j,l)

def verify(path,n=28):
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    violations=list(conflicts(data,n))
    if violations:
        raise ValueError(violations)
    with localcontext() as ctx:
        ctx.prec=48
        score=Decimal(1)/Decimal(data['radius'])
        display=score.quantize(Decimal('0.000000001'),rounding=ROUND_CEILING)
    print(f'PASS  P91 n={n}, radius {data["radius"]}, side {score}, rounded up {display}')
    print(f'PASS  all {3*n} cells contained, {9*n*(n-1)//2} cross-piece cell pairs checked, 0 overlaps')

if __name__=='__main__':
    verify(Path(__file__).with_name('p91-n28-v1.json'))
