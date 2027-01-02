"""Exact local certificates for the shapes with rational data (all cases except P82, which is in certify.py).
For every listed layout proves
 A. an exact layout X*, v* exists within 1e-45 of the decimals in which EVERY contact between locked points holds exactly.
    If there are more contacts than unknowns, the listed linear relations between the coordinates are imposed. On that subspace all contact
    equations are exact rational combinations of a square system, which has an exact zero by Newton-Kantorovich in rational arithmetic;
 B. all other constraints hold there with room to spare (loose points are moved away from their contacts);
 C. at X* the multipliers give h <= e h + K h^2 for +x,-x,+y,-y of every locked point, with no constant term, so h=0 for h<(1-e)/K;
 D. if a case has several layouts, their values v* are exactly equal."""
import sys,json,itertools,os,glob
assert __debug__,'do not run with -O'
from fractions import Fraction as F
import numpy as np
from gen import *
NEAR=F(1,10**45); BAD=[]
def poly(S,z,P,ix,N,pts):   # contact as polynomial: {(): c, (i,): c, (i,j): c}; unknown N-1 is v
    ty,i,k=z[:3]; r={}; V_=N-1
    def lin(*q): return {a:F(b) for a,b in q if b}
    def add(p,s=1):
        for a,b in p.items(): r[a]=r.get(a,F(0))+s*b
    def sq(p,s=1):
        for (a,b),(c,d) in itertools.product(p.items(),repeat=2): m=tuple(sorted(a+c)); r[m]=r.get(m,F(0))+s*b*d
    x,y=2*ix[i],2*ix[i]+1; t=[] if pts else [((V_,),1)]; neg=[(a,-b) for a,b in t]
    if ty=='pair': a,b=2*ix[k],2*ix[k]+1; sq(lin(((x,),1),((a,),-1))); sq(lin(((y,),1),((b,),-1))); sq(lin(((V_,),1 if pts else 2)),-1)
    elif ty=='wall':
        a,b,c=S['H'][k]
        if S['H'][k][0]==-V.S2/2: assert pts and a==b and c==V.S2/2; a,b,c=-1,-1,1      # hypotenuse: 1-x-y, up to the factor sqrt(1/2)
        assert all(F(q).denominator<100 for q in (a,b,c)); add(lin(((x,),a),((y,),b),((),c),*neg))
    elif ty=='arc': a,b,R=S['C'][k]; sq(lin(((),R),*neg)); sq(lin(((x,),1),((),-a)),-1); sq(lin(((y,),1),((),-b)),-1)
    elif ty=='hole': a,b,R=S['O'][k]; sq(lin(((x,),1),((),-a))); sq(lin(((y,),1),((),-b))); sq(lin(((),R),*t),-1)
    elif ty=='nx': a,b,sx,sy=S['N'][k]; add(lin(((x,),-sx),((),sx*a),*neg))
    elif ty=='ny': a,b,sx,sy=S['N'][k]; add(lin(((y,),-sy),((),sy*b),*neg))
    elif ty=='corner': a,b,sx,sy=S['N'][k]; sq(lin(((x,),1),((),-a))); sq(lin(((y,),1),((),-b))); sq(lin(*t),-1)
    elif ty=='gauge': add(lin(((y,),1),((),-1)))
    return {a:b for a,b in r.items() if b}
def echelon(R):   # rational row reduction; pivots chosen from the back so that v (last) is expressed first
    R=[list(map(F,r)) for r in R]; piv=[]; m=0
    for c in range(len(R[0])-1,0,-1) if R else ():
        k=next((i for i in range(m,len(R)) if R[i][c]),None)
        if k is None: continue
        R[m],R[k]=R[k],R[m]; q=R[m][c]; R[m]=[a/q for a in R[m]]
        for i in range(len(R)):
            if i!=m and R[i][c]: q=R[i][c]; R[i]=[a-q*b for a,b in zip(R[i],R[m])]
        piv.append(c); m+=1
    assert all(not any(r) for r in R[m:]); return R[:m],piv
def exact_root(polys,x0,rel):
    """returns radius around the decimals that contains an exact common zero of all polys"""
    N=len(x0); R,piv=echelon(rel); free=[j for j in range(N) if j+1 not in piv]; pos={j:a for a,j in enumerate(free)}; M=len(free)
    aff=[None]*N
    for j in free: aff[j]={(pos[j],):F(1)}
    for r,c in zip(R,piv): aff[c-1]={k:v for k,v in {**{():-r[0]},**{(pos[j],):-r[j+1] for j in free}}.items() if v}
    sub=[]
    for p in polys:
        r={}
        for m,c in p.items():
            q={():c}
            for j in m:
                n={}
                for (a,b),(d,e) in itertools.product(q.items(),aff[j].items()): k=tuple(sorted(a+d)); n[k]=n.get(k,F(0))+b*e
                q=n
            for k,b in q.items(): r[k]=r.get(k,F(0))+b
        sub.append({k:b for k,b in r.items() if b})
    # exact linear span of the restricted equations
    base=[];red=[]
    for i,p in enumerate(sub):
        q=dict(p)
        for lead,b in red:
            c=q.get(lead)
            if c:
                for k,z in b.items(): q[k]=q.get(k,F(0))-c*z
                q={k:z for k,z in q.items() if z}
        if q: lead=max(q,key=lambda k:(len(k),k)); c=q[lead]; red.append((lead,{k:z/c for k,z in q.items()})); base.append(i)
    if len(base)!=M and M: raise ValueError(f'not square: {len(base)} independent equations, {M} unknowns')
    if M==0: assert not any(sub); assert all(abs(a.get((),F(0))-b)<NEAR for a,b in zip(aff,x0)); return F(0),0
    y=[x0[j] for j in free]
    def val(p): return sum(c*np.prod([y[j] for j in k]) if k else c for k,c in p.items())
    g=[];J=[];L=F(0)
    for i in base:
        p=sub[i]; g.append(val(p)); r=[F(0)]*M; l=F(0)
        for k,c in p.items():
            if len(k)==1: r[k[0]]+=c
            if len(k)==2: r[k[0]]+=c*y[k[1]]; r[k[1]]+=c*y[k[0]]; l+=2*abs(c)
        J.append(r); L=max(L,l)
    B=np.linalg.inv(np.array([[float(z) for z in r] for r in J])); B=[[F(round(z*2**45),2**45) for z in r] for r in B]
    J2=[[F(round(z*2**200),2**200) for z in r] for r in J]; nz=[[(k,r[k]) for k in range(M) if r[k]] for r in B]
    e=max(sum(abs(sum(b*J2[k][j] for k,b in nz[i])-(i==j)) for j in range(M)) for i in range(M)); nb=max(sum(map(abs,r)) for r in B)
    e+=nb*F(1,10**50); eta=nb*max(map(abs,g)); r=2*eta/(1-e)+F(1,10**70); q=e+nb*L*r; assert e<F(1,2) and q<1 and eta+q*r<=r
    far=F(0)
    for j in range(N):
        s=sum(c*(y[k[0]] if k else 1) for k,c in aff[j].items()); far=max(far,abs(s-x0[j])+r*sum(abs(c) for k,c in aff[j].items() if k))
    assert far<NEAR; return far,M
def make_room(S,X,v,pts,P,gz):
    from scipy.optimize import linprog
    X=list(X); L=[i for i in range(len(X)) if i not in P]; ix={i:a for a,i in enumerate(L)}
    for it in range(60):
        con,gap=contacts(S,X,v,pts,gz); z=[q for q in con+gap if q[4] is not None and any(i in ix for i,_ in q[4])]
        if it and not any(any(i in ix for i,_ in q[4]) for q in con) and min(q[3] for q in z)>F(1,10**6)*(1 if it<50 else 0): break
        A=[];b=[]; tr=.02*.85**it
        for q in z:
            r=[0.]*(2*len(L)+1); r[-1]=1.
            for (i,k),a in q[4].items():
                if i in ix: r[2*ix[i]+k]-=float(a)
            A.append(r); b.append(float(q[3]))
        s=linprog([0.]*(2*len(L))+[-1.],A_ub=A,b_ub=b,bounds=[(-tr,tr)]*(2*len(L))+[(None,.01)],method='highs').x
        for i in L: X[i]=(F(round((float(X[i][0])+s[2*ix[i]])*10**14),10**14),F(round((float(X[i][1])+s[2*ix[i]+1])*10**14),10**14))
    return X
def same_value(S,A,B,v,pts):
    """layouts A=(X,P) and B: a common, rigid group of points and contacts forces the same v*"""
    d2=lambda p,q:max(abs(p[0]-q[0]),abs(p[1]-q[1])); sy=S['sym']; best=None
    syms=[(None,f) for f in sy]
    for _,f in syms:
        XA,PA,_=A; XB=[f(p) for p in B[0]]; PB=B[1]; mt={i:j for i in PA for j in PB if d2(XA[i],XB[j])<F(1,10**40)}
        Q_=sorted(mt); conA=[z for z in contacts(S,XA,v,pts)[0]]
        while Q_:
            s=set(Q_); ix={p:a for a,p in enumerate(Q_)}; N=2*len(Q_)+1; J=[]
            for z in conA:
                if z[1] in s and (z[0]!='pair' or z[2] in s):
                    r=[F(0)]*N
                    for (i,k),a in z[4].items(): r[2*ix[i]+k]=F(a)
                    r[-1]=F(z[5]); J.append(r)
            if not J: break
            fJ=np.array([[float(q) for q in r] for r in J]); u,sv,vt=np.linalg.svd(fJ); rk=(sv>1e-7).sum(); null=vt[rk:]
            if len(null)==0:
                B_=np.linalg.pinv(fJ); B_=[[F(round(q*2**45),2**45) for q in r] for r in B_]; J2=[[F(round(z*2**200),2**200) for z in r] for r in J]
                e=max(sum(abs(sum(B_[i][k]*J2[k][j] for k in range(len(J)))-(i==j)) for j in range(N)) for i in range(N)); nb=max(sum(map(abs,r)) for r in B_)
                assert e<F(1,10) and nb<10**6   # difference D of the two exact layouts: |D|<=e|D|+12 nb|D|^2 and |D|<1e-40, so D=0
                return len(Q_)
            if np.abs(null[:,-1]).max()>1e-7: break
            keep=[p for p in Q_ if np.abs(null[:,[2*ix[p],2*ix[p]+1]]).max()<1e-7]
            if len(keep)==len(Q_): break
            Q_=keep
    return None
def chain(S,X,P,v,g):
    """ring: if the pair contacts form one closed chain of rim and hole points that runs round once in one direction, the angles add up to
    2 pi. The sum depends only on the number of contacts of each type and grows with the distance, so equal numbers give equal values."""
    import math
    X=turned(S,X,g); con,_=contacts(S,X,v,True,g); E=[(z[1],z[2]) for z in con if z[0]=='pair']; N={i:[a+b-i for a,b in E if i in (a,b)] for i in P}
    if len(P)!=len(X) or any(len(q)!=2 for q in N.values()): return None
    r=[(x-1)**2+(y-1)**2 for x,y in X]; t=['R' if abs(q-1)<F(1,10**40) else 'h' if abs(q-F(1,4))<F(1,10**40) else '?' for q in r]; o=[0,N[0][0]]
    while len(o)<len(X): o.append(N[o[-1]][0]+N[o[-1]][1]-o[-2])
    w=[math.atan2(float(y-1),float(x-1)) for x,y in X]; an=[(w[b]-w[a]+math.pi)%(2*math.pi)-math.pi for a,b in zip(o,o[1:]+o[:1])]
    if len(set(o))<len(X) or '?' in t or min(an)*max(an)<=0 or abs(abs(sum(an))-2*math.pi)>1e-9: return None
    return tuple(sorted(''.join(sorted(t[a]+t[b])) for a,b in zip(o,o[1:]+o[:1])))
def in_field(ps,x0,h):
    """all contacts exactly, in the number field Q(theta); returns the polynomial with integer coefficients that v* solves"""
    from certify import Q,isolate,value
    Q.M=[F(z) for z in h['minpoly']]; th=F(h['theta']); lo,hi=isolate(Q.M,th-F(1,10**50),th+F(1,10**50)); x=[Q(list(map(F,e))) for e in h['x']]; one=Q([1])
    for q,a in zip(x,x0): z=value(q,lo,hi); assert abs(z[0]-a)+z[1]<NEAR
    for p in ps:
        s=Q([0])
        for m,c in p.items():
            q=one*c
            for j in m: q=q*x[j]
            s=s+q
        assert s.zero()
    s=Q([0]);w=one;v=x0[-1];p=h['vpoly']
    for c in p: s=s+w*c; w=w*x[-1]
    assert s.zero(); d=abs(sum(k*c*v**(k-1) for k,c in enumerate(p) if k)); assert d>sum(k*k*abs(c) for k,c in enumerate(p))*F(1,10**40)*4   # only one zero within 1e-40
    return p
def case(iid,H,H2):
    lay=[];ok_=True
    for ci,S,X,v,pts in layouts(iid):
        gz=None
        if S['rot']:
            rim=[j for j,(x,y) in enumerate(X) if (x-1)**2+(y-1)**2>1-F(1,10**40)]
            for j in rim:
                Z=turned(S,X,j); P,rho,K,br=lock(S,Z,v,pts,j); assert rho*K<=F(9,10)      # every point on the rim can be the one at angle 0
            gz=rim[0]; X=turned(S,X,gz)
        P,rho,K,br=lock(S,X,v,pts,gz); lk=set(P); con,gap=contacts(S,X,v,pts,gz); lo=lambda z:z[1] not in lk or (z[0]=='pair' and z[2] not in lk); mv=0
        if any(map(lo,con)):
            X=make_room(S,X,v,pts,lk,gz); mv=1; P2,rho2,K2,br=lock(S,X,v,pts,gz); assert P2==P; K=max(K,K2); con,gap=contacts(S,X,v,pts,gz)
        assert not any(map(lo,con)); mg=min(z[3] for z in gap); assert mg>F(1,10**20) and rho*K<=F(91,100)
        ix={p:i for i,p in enumerate(P)}; N=2*len(P)+1; x0=[X[p][k] for p in P for k in (0,1)]+[v]
        h=H.get(f'{iid}/{ci}'); ex=len(con)-N; assert not h or h['locked']==P
        ps=[poly(S,z,P,ix,N,pts) for z in con]
        fp=None; h2=H2.get(f'{iid}/{ci}')
        if h2: assert h2['locked']==P; fp=in_field(ps,x0,h2)
        if fp: st='exact in a field of degree %d, value is a zero of %s OK'%(len(h2['minpoly'])-1,fp); M='-'; far=NEAR
        else:
         try: far,M=exact_root(ps,x0,h['rel'] if h and ex else []); st='OK'
         except ValueError as e: far,M,st=0,0,'OPEN '+str(e); ok_=False
        print(iid,'layout',ci+1,'| locked',len(P),'contacts',len(con),'extra',ex,'| unknowns after relations',M,'| exact layout within %.0e'%far,'| room %.0e'%mg,'| loose moved' if mv else '','| K %.0f'%K,st,flush=True); BAD.extend([iid]*('OPEN' in st)); lay.append((X,P,fp))
    for k in range(1,len(lay)):
        if lay[0][2] and lay[k][2]==lay[0][2]: print(iid,'value of layout',k+1,'equals layout 1: OK, zero of the same polynomial',flush=True); continue
        if S['rot']:
            q=[chain(S,l[0],l[1],v,next(j for j,(x,y) in enumerate(l[0]) if (x-1)**2+(y-1)**2>1-F(1,10**40))) for l in (lay[0],lay[k])]
            if q[0] and q[0]==q[1]: print(iid,'value of layout',k+1,'equals layout 1: OK, same closed chain condition',{z:q[0].count(z) for z in set(q[0])},flush=True); continue
        q=same_value(S,lay[0],lay[k],v,pts) if not S['rot'] else None; BAD.extend([] if q else [iid]); print(iid,'value of layout',k+1,'equals layout 1:',f'OK, common rigid group of {q} points' if q else 'OPEN',flush=True)
if __name__=='__main__':
    H=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'relations.json')))
    H2=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fields.json')))
    for i in sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(C+'p[0-3]*.json')):
        try: case(i,H,H2)
        except Exception as e: import traceback; print(i,'FAILED',repr(e),traceback.format_exc().splitlines()[-4:-1],flush=True); sys.exit(1)
    print('ALL OK' if not BAD else 'NOT PROVED: '+' '.join(BAD)); sys.exit(bool(BAD))
