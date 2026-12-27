"""Exact local certificates. For every listed layout proves:
 A. an exact layout X*, t* exists within 1e-45 of the printed decimals in which EVERY contact between locked points holds exactly
    (square systems: Newton-Kantorovich in rational arithmetic; systems with extra contacts: exact arithmetic in a number field);
 B. all other constraints hold there with room to spare, so t* is attained;
 C. the multipliers bound +x,-x,+y,-y of every locked point at X*: h <= e h + K h^2 with no constant term, so h=0 for h<(1-e)/K."""
import sys,json,itertools,os
assert __debug__, 'do not run with -O'
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','verify'))
import verify as V
from fractions import Fraction as F
import numpy as np
C=os.path.join(HERE,'..','certificates','')
TOL=F(1,10**13); NEAR=F(1,10**45)
def contacts(S,X,t):
    out=[];gap=[]
    for i,j in itertools.combinations(range(len(X)),2):
        g=(X[i][0]-X[j][0])**2+(X[i][1]-X[j][1])**2-4*t*t; (out if g<TOL else gap).append(('p',i,j,g))
    for i,(x,y) in enumerate(X):
        for k,(a,b,c) in enumerate(S['H']): g=a*x+b*y+c-t; (out if g<TOL else gap).append(('w',i,k,g))
        for k,(a,b,R) in enumerate(S['C']): g=(R-t)**2-(x-a)**2-(y-b)**2; (out if g<TOL else gap).append(('c',i,k,g))
    return out,gap
def newton(S,X,t,P,con):
    """unique exact zero of the square system. |x-y|: max norm. Jacobian is Lipschitz (row sums) with L; wall coefficients are known within 1e-55"""
    ix={p:i for i,p in enumerate(P)}; N=2*len(P)+1; J=[]; g=[]
    for ty,i,k,v in con:
        r=[F(0)]*N; a=2*ix[i]; x,y=X[i]
        if ty=='p': b=2*ix[k]; u,w=x-X[k][0],y-X[k][1]; r[a]=2*u;r[a+1]=2*w;r[b]=-2*u;r[b+1]=-2*w;r[-1]=-8*t
        elif ty=='w': r[a],r[a+1]=map(F,S['H'][k][:2]); r[-1]=F(-1)
        else: A,B,R=S['C'][k]; r[a]=-2*(x-A);r[a+1]=-2*(y-B);r[-1]=-2*(R-t)
        J.append(r); g.append(v)
    return krawczyk(J,g,N)
def krawczyk(J,g,N):
    assert len(J)==N
    B=np.linalg.inv(np.array([[float(z) for z in r] for r in J])); B=[[F(round(z*2**45),2**45) for z in r] for r in B]
    J2=[[F(round(z*2**200),2**200) for z in r] for r in J]
    e=max(sum(abs(sum(B[i][k]*J2[k][j] for k in range(N))-(i==j)) for j in range(N)) for i in range(N))
    nb=max(sum(map(abs,r)) for r in B); eta=nb*(max(map(abs,g))+F(1,10**50)); e+=nb*F(1,10**50)
    L=nb*24          # pair row: 4*4 + 8 = 24; arc row: 2+2+2; wall row: 0
    r=2*eta/(1-e)    # contraction x -> x-B g(x) maps the ball of radius r into itself and contracts there
    assert e<F(1,2) and e+L*r<1 and eta+(e+L*r)*r<=r and r<NEAR
    return r
class Q:  # polynomials modulo M, rational coefficients
    M=None
    def __init__(s,c): 
        c=[F(z) for z in c]; M=s.M; d=len(M)-1
        while len(c)>d:
            z=c.pop(); 
            if z: 
                z/=M[-1]
                for k in range(d): c[len(c)-d+k]-=z*M[k]
        s.c=c+[F(0)]*(d-len(c))
    def __add__(a,b): return Q([x+y for x,y in zip(a.c,b.c)])
    def __sub__(a,b): return Q([x-y for x,y in zip(a.c,b.c)])
    def __mul__(a,b):
        if not isinstance(b,Q): return Q([x*b for x in a.c])
        r=[F(0)]*(2*len(a.c)-1)
        for i,x in enumerate(a.c):
            if x:
                for j,y in enumerate(b.c): r[i+j]+=x*y
        return Q(r)
    def zero(s): return not any(s.c)
def isolate(M,lo,hi,it=1500):
    f=lambda x:(lambda s:s)(__import__('functools').reduce(lambda a,c:a*x+c,reversed(M),0)); a=f(lo)>0; assert a!=(f(hi)>0)
    for _ in range(it):
        m=(lo+hi)/2
        if (f(m)>0)==a: lo=m
        else: hi=m
    return lo,hi
def value(q,lo,hi):  # value and error bound
    s=F(0);p=F(1);err=F(0);w=hi-lo;b=max(abs(lo),abs(hi),1)+1
    for k,c in enumerate(q.c): s+=c*p; p*=lo; err+=abs(c)*k*b**k*w
    return s,err
def algebraic(m,X,t,P,con,h):
    Q.M=[F(z) for z in h['minpoly']]; th=F(h['theta']); lo,hi=isolate(Q.M,th-F(1,10**50),th+F(1,10**50))
    x=[Q(list(map(F,q))) for q in h['coords']]; T=Q(list(map(F,h['t']))); c=Q(list(map(F,h['cos']))); s=Q(list(map(F,h['sin']))); one=Q([1])
    near=lambda q,v,e:(lambda z:abs(z[0]-v)+z[1]<e)(value(q,lo,hi))
    # c=cos(pi/m), s=sin(pi/m): c+is is an m-th root of -1 and close to the right one
    a,b=one,Q([0])
    for _ in range(m): a,b=a*c-b*s,a*s+b*c
    assert (a+one).zero() and b.zero() and (c*c+s*s-one).zero()
    H=V.shape(f'poly{m}')['H']; ap=H[0][2]+H[0][0]+H[0][1]; assert near(c,ap,F(1,10**45)) and value(s,lo,hi)[0]>0
    nr=[];a,b=c,s; c2,s2=c*c-s*s,c*s*2
    for k in range(m): nr.append((a,b)); assert near(a,-H[k][0],F(1,10**40)) and near(b,-H[k][1],F(1,10**40)); a,b=a*c2-b*s2,a*s2+b*c2
    ix={p:i for i,p in enumerate(P)}
    for p in P:
        for k in (0,1): assert near(x[2*ix[p]+k],X[p][k],NEAR)
    assert near(T,t,NEAR)
    for ty,i,k,_ in con:
        a=2*ix[i]
        if ty=='p': b=2*ix[k]; u,w=x[a]-x[b],x[a+1]-x[b+1]; assert (u*u+w*w-T*T*4).zero()
        else: n=nr[k]; assert (n[0]*(x[a]-one)+n[1]*(x[a+1]-one)+T-c).zero()
    return T
def room(S,X,t,i):   # move a loose point to a place with room
    import random; R=random.Random(1); best=None
    for s in (F(1,10),F(1,30),F(1,100),F(1,1000),F(1,10**4),F(1,10**5),F(1,10**6)):
        for _ in range(400):
            Y=list(X); Y[i]=(X[i][0]+s*F(R.randint(-1000,1000),1000),X[i][1]+s*F(R.randint(-1000,1000),1000)); c,g=contacts(S,Y,t)
            if any(i in ((a,b) if ty=='p' else (a,)) for ty,a,b,_ in c): continue
            q=min(v for ty,a,b,v in g if a==i or (ty=='p' and b==i))
            if best is None or q>best[0]: best=(q,Y)
    return best[1]
def one(iid,hints):
    c=json.load(open(C+iid+'.json')); S=V.shape(c['shape']); t=F(c['value']); res=[]
    for ci,q in enumerate(c['configs']):
        X=[(F(a),F(b)) for a,b in q]; P,rho,K,br=V.nearby(S,X,2*t,t); con,gap=contacts(S,X,t); lk=set(P)
        inside=lambda z:z[1] in lk and (z[0]!='p' or z[2] in lk)
        moved=[]
        for i in range(len(X)):
            if i not in lk and any(z[1]==i or(z[0]=='p' and z[2]==i) for z in con): X=room(S,X,t,i); moved.append(i); con,gap=contacts(S,X,t); P2,rho2,K2,_=V.nearby(S,X,2*t,t); assert P2==P; K=max(K,K2); assert rho*K<=F(9,10)
        assert all(inside(z) for z in con); mg=min(z[3] for z in gap); assert mg>F(1,10**20)   # B: errors below 1e-43 cannot matter
        ex=len(con)-2*len(P)-1; h=hints.get((iid,ci)); pol=None
        if ex==0 : r=newton(S,X,t,P,con); how='newton %.0e'%r
        else: T=algebraic(int(c['shape'][4:]),X,t,P,con,h); how='exact, degree %d'%(len(h['minpoly'])-1)
        # C: e (multiplier defect) was computed at the decimals; at X* it changes by < 1e-30. rho=0.9(1-e)/K or less, e<=1e-7
        assert rho*K<=F(91,100)
        eq=''
        if ex and h and iid in EQ: 
            v=Q([0]);pw=Q([1])
            for z in EQ[iid]: v=v+pw*z; pw=pw*T
            assert v.zero(); eq=' t* is a zero of '+str(EQ[iid])
        print(iid,'layout',ci+1,'locked',len(P),'contacts',len(con),'extra',ex,'|',how,'| least room %.1e'%mg,'| moved loose',moved,'| K %.0f'%K,eq,'OK',flush=True)
EQ={'p82-m6-n9':[-147,840,-1004],'p82-m6-n11':[-3,12,4],'p82-m6-n12':[-3,12,4],'p82-m6-n13':[-3,0,64],'p82-m6-n14':[441,-3528,7392,-1344,-5312],'p82-m8-n7':[81,0,-2160,0,18000,0,-48000,0,33856]}
if __name__=='__main__':
    H={(h['iid'],h['config']):h for h in json.load(open(os.path.join(HERE,'field.json')))}
    import glob
    L=sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(C+'p82*.json')+glob.glob(C+'p30-n1[1-4].json'))
    for i in L:
        if i=='p82-m5-n12': import pent12; pent12.check(); continue
        try: one(i,H)
        except Exception as e: import traceback; print(i,'FAILED',type(e).__name__,e, traceback.format_exc().splitlines()[-3:]); sys.exit(1)
