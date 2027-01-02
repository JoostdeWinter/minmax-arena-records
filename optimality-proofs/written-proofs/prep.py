"""certificate -> problem file for cover/engine. All numbers in double, engine works with a safety margin"""
import sys,json,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','verify'))
import verify as V
from fractions import Fraction as F
from math import *
EXACT=[]
def prep(fn,out,known=True):
    c=json.load(open(fn)); S=V.shape(c['shape']); v=F(c['value']); pts=c['kind']=='points'; t=F(0) if pts else v; d=v if pts else 2*v; n=c['n']
    L=[f"{n} {float(d)!r}"]
    H=[(float(a),float(b),float(cc-t)) for a,b,cc in S['H']]; L.append(f"H {len(H)}"); L+=[f"{a!r} {b!r} {x!r}" for a,b,x in H]
    L.append(f"C {len(S['C'])}"); L+=[f"{float(a)!r} {float(b)!r} {float(R-t)!r}" for a,b,R in S['C']]
    L.append(f"O {len(S['O'])}"); L+=[f"{float(a)!r} {float(b)!r} {float(R+t)!r}" for a,b,R in S['O']]
    L.append(f"N {len(S['N'])}"); L+=[f"{a} {b} {sx} {sy} {float(t)!r}" for a,b,sx,sy in S['N']]
    L.append("B "+' '.join(str(x) for x in S['bb']))
    # symmetries as affine maps p -> (a x+b y+c, d x+e y+f)
    if S['rot'] is None: sy=S['sym']
    else: sy=[lambda p:p,lambda p:(p[0],2-p[1])]
    L.append(f"S {len(sy)}")
    for f in sy:
        o=f((F(0),F(0))); e1=f((F(1),F(0))); e2=f((F(0),F(1))); L.append(' '.join(repr(float(x)) for x in (e1[0]-o[0],e2[0]-o[0],o[0],e1[1]-o[1],e2[1]-o[1],o[1])))
    L.append(f"G {1 if S['rot'] else 0}")
    near=[]; info=[]; global EXACT; EXACT=[]
    for q in c['configs']:
        X=[(F(a),F(b)) for a,b in q]; V.fits(S,X,d,t)
        if S['rot'] is None: cand=[(V.nearby(S,X,d,t),X,S['sym'])]
        else:
            a0,b0=S['rot']; cand=[]
            for j,(x,y) in enumerate(X):
                h=V.isq((x-a0)**2+(y-b0)**2)
                if abs(h-(1-t))>F(1,10**9): continue    # only points on the rim serve as the fixed point
                co,si=(x-a0)/h,(y-b0)/h; Z=[(a0+co*(p-a0)+si*(r-b0),b0-si*(p-a0)+co*(r-b0)) for p,r in X]; Z=[(F(round(p*10**70),10**70),F(round(r*10**70),10**70)) for p,r in Z]
                cand.append((V.nearby(S,Z,d,t,j),Z,sy))
        for (P,rho,K,br),Z,ss in cand:
            for f in ss:
                W=[f(Z[p]) for p in P]; key=sorted((round(float(a),9),round(float(b),9)) for a,b in W)
                if key not in [k for k,_,_ in near]: near.append((key,float(rho),[(float(a),float(b)) for a,b in W])); EXACT.append((rho,W))
        info.append((len(cand[0][0][0]),float(max(z[0][2] for z in cand)),float(min(z[0][1] for z in cand)),len(near)))
    if not known: near=[]
    L.append(f"K {len(near)}"); 
    for _,r,W in near: L.append(f"{r*.999!r} {len(W)} "+' '.join(f"{a!r} {b!r}" for a,b in W))
    open(out,'w').write('\n'.join(L)+'\n'); return info
if __name__=='__main__': print(sys.argv[1],prep(sys.argv[1],sys.argv[2],len(sys.argv)<4))
