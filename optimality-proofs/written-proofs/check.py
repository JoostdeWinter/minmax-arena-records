"""check.py case [proof file]: checks a written proof step by step in whole numbers.

Claim: every layout of n points in the region with all distances >= d lies in a neighbourhood of a listed layout.
For every point the checker keeps a convex polygon (whole numbers, unit 2^-100) that contains all its possible positions up to E = 2^-60.
Every step cuts a polygon by a line. The checker computes the part that is cut away and accepts the step only if that part is impossible:
  C  the part is closer than d to every position in the polygon of another point, or inside the hole of the ring
  T  the part lies outside the disc that bounds the region
  Y  a weighted sum of distance conditions (each one checked at R) excludes the part;  Z: the sum excludes the whole box
  S  nothing is cut away: both halves are treated in turn;  K: the box lies inside the neighbourhood of a listed layout
Rounding moves a corner by at most one unit per step. E allows 2^39 steps and all tests keep a distance of at least 4 E.
The weights and lines come from the search program. They need not be trusted."""
import sys,os,json,subprocess,time
from fractions import Fraction as F
from math import isqrt,ldexp
import prep as PR
V=PR.V; SH=100; U=1<<SH; E=1<<40; T46=1<<(SH-46); sys.setrecursionlimit(10000)
I=lambda q:round(F(q)*U)
f60=lambda s:int(ldexp(float(s),60))
LOW=[0]+[int(10.**k*2**60)*U for k in range(-14,-6)]
def hull(p):
    p=sorted(set(p)); n=len(p)
    if n<3: return p
    h=[]
    for q in p:
        while len(h)>1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])<=(h[-1][1]-h[-2][1])*(q[0]-h[-2][0]): h.pop()
        h.append(q)
    k=len(h)+1
    for q in p[-2::-1]:
        while len(h)>=k and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])<=(h[-1][1]-h[-2][1])*(q[0]-h[-2][0]): h.pop()
        h.append(q)
    h.pop(); return h
def clip(P,a,b,c,f=1):
    """part of P with a x + b y >= c, a little wider (f E); [] if there is none"""
    c-=(abs(a)+abs(b))*E*f; s=[a*x+b*y-c for x,y in P]
    if min(s)>=0: return P
    if max(s)<0: return []
    o=[]; n=len(P)
    for k in range(n):
        u=s[k]; w=s[k-1]
        if (u<0)!=(w<0): (x,y),(X,Y)=P[k],P[k-1]; o.append((x+(X-x)*u//(u-w),y+(Y-y)*u//(u-w)))
        if u>=0: o.append(P[k])
    return hull(o)
def within(Q,P,r2): return all((x-X)**2+(y-Y)**2<r2 for x,y in Q for X,Y in P)
def diff(P,Q): return hull([(x-X,y-Y) for x,y in P for X,Y in Q])
class Bad(Exception): pass
def need(x,w='step not justified'):
    if not x: raise Bad(w)
class Check:
    def __init__(s,case,out,cert='../certificates',tiles=None):
        cf=f'{cert}/{case}.json'; c=json.load(open(cf)); S=s.S=V.shape(c['shape']); v=F(c['value']); pts=c['kind']=='points'; t=0 if pts else v; d=v if pts else 2*v; s.n=c['n']; s.t=t
        PR.prep(cf,f'work/{case}.txt'); s.near=[(I(r)-8*E,[(I(a),I(b)) for a,b in W]) for r,W in PR.EXACT]
        need(not S['N'],'region type not supported'); s.d=I(d)-8*E; s.d2=s.d**2
        s.C=[(I(a),I(b),I(R-t)+E) for a,b,R in S['C']]; s.O=[(I(a),I(b),I(R+t)) for a,b,R in S['O']]
        L=open(tiles or f'tiles/{case}.txt').read().split('\n'); m,hs=map(int,L[0].split()); hh=list(map(int,L[1].split())); k=L.index('SITES'); site=[tuple(I(F(float(x))) for x in l.split()) for l in L[k+1:k+1+m]]
        s.it=iter(out); o=next(s.it).split(); need(o[0]=='ORDER'); o=list(map(int,o[1:])); need(sorted(o)==list(range(m))); s.site=site=[site[q] for q in o]; s.m=m; s.nodes=s.steps=0
        # a point belongs to the cell of its nearest site, so the cells cover the region
        s.cell=[s.mkcell(q) for q in range(m)]
        for P in s.cell: need(P and within(P,P,s.d2),'two points fit in one cell')
        # mirror images and turns: the tile sets are numbered so that an image of a layout uses the image of its tiles
        sy=S['sym'] if S['rot'] is None else [lambda p:p,lambda p:(p[0],2-p[1])]; s.perm=[]
        for h in hh:
            inv=[-1]*m
            for q in range(m):
                a,b=sy[h]((F(site[q][0],U),F(site[q][1],U))); a,b=I(a),I(b); z=[r for r in range(m) if abs(site[r][0]-a)+abs(site[r][1]-b)<1<<(SH-48)]; need(len(z)==1,'sites not symmetric'); inv[z[0]]=q
            need(-1 not in inv); s.perm.append(inv)
        s.P0=[]
        if S['rot']: a,b,R=s.C[0]; s.P0=[[(a+R-E,b)]]     # one point lies on the rim: turn the layout until it is at angle 0
        s.need=s.n-len(s.P0)
    def mkcell(s,q):
        bb=s.S['bb']; x0,y0,x1,y1=(I(z) for z in bb); g=U//8; P=hull([(x0-g,y0-g),(x1+g,y0-g),(x1+g,y1+g),(x0-g,y1+g)]); sx,sy=s.site[q]
        for a,b,c in s.S['H']: P=clip(P,I(a),I(b),-I(c-s.t)*U-4*T46*U)
        for k,(x,y) in enumerate(s.site):
            if k!=q and P: P=clip(P,2*(sx-x),2*(sy-y),sx*sx+sy*sy-x*x-y*y-T46*U)
        for a,b,R in s.C:
            for u,v in ((1,0),(0,1),(-1,0),(0,-1)): P=s.tangent(P,(a,b,R),u<<60,v<<60) if P else P
            for k in range(64):
                from math import cos,sin,pi
                u,v=(int(ldexp(f(2*pi*(k+.5)/64),60)) for f in (cos,sin)); P=s.tangent(P,(a,b,R),u,v) if P else P
        for _ in range(40):
            old=P
            for a,b,r in s.O: P=s.hole(P,a,b,r)
            if s.S['rot']: a,b,R=s.C[0]; P=s.hole(P,a+R,b,s.d)
            if P==old: break
        return P
    def tangent(s,P,c,u,v): return clip(P,-u,-v,-(u*c[0]+v*c[1])-c[2]*(isqrt(u*u+v*v)+1))
    def hole(s,P,a,b,r):
        """cut off the corners of P that lie in an open disc"""
        R=r/U-1e-11; A=[((x-a)/U,(y-b)/U) for x,y in P]; n=len(P); ins=[x*x+y*y<R*R for x,y in A]
        if not any(ins): return P
        if all(ins): return []
        for k in range(n):
            if ins[k] and not ins[k-1]:
                e=k
                while ins[(e+1)%n]: e=(e+1)%n
                z=[]
                for p,q in ((A[k-1],A[k]),(A[(e+1)%n],A[e])):
                    lo,hi=0.,1.
                    for _ in range(60):
                        m=(lo+hi)/2; X=p[0]+m*(q[0]-p[0]),p[1]+m*(q[1]-p[1]); lo,hi=(lo,m) if X[0]**2+X[1]**2<R*R else (m,hi)
                    z.append((p[0]+hi*(q[0]-p[0]),p[1]+hi*(q[1]-p[1])))
                g=(int(ldexp(z[0][1]-z[1][1],60)),int(ldexp(z[1][0]-z[0][0],60))); w=min(g[0]*I(F(p[0]))+g[1]*I(F(p[1])) for p in z)+g[0]*a+g[1]*b
                need(within(clip(P,-g[0],-g[1],-w,2),[(a,b)],(r-8*E)**2)); P=clip(P,*g,w)
        return P
    def lex(s,o):
        for p in s.perm:
            for q in range(s.m):
                a,b=o[q],o[p[q]]
                if a<0 or b<0 or a>b: break
                if a<b: return False
        return True
    def run(s): s.walk(0,s.P0,[-1]*s.m,0); need(next(s.it).strip()=='END','proof too long'); return True
    def walk(s,pos,P,o,cnt):
        if cnt==s.need: return s.box(P)
        if pos==s.m: return
        o[pos]=1
        if s.lex(o):
            Q=P+[s.cell[pos]]
            if not s.ops(Q)[0]: s.walk(pos+1,Q,o,cnt+1)
        o[pos]=-1
        if cnt+s.m-pos-1>=s.need:
            o[pos]=0
            if s.lex(o): s.walk(pos+1,P,o,cnt)
            o[pos]=-1
    def box(s,P):
        s.nodes+=1; P=list(P); dead,sp=s.ops(P)
        if dead: return
        need(sp,'open box'); i=int(sp[1]); a,b,c=(f60(x) for x in sp[2:5]); c*=U
        for g in ((a,b,c),(-a,-b,-c)):
            Q=list(P); Q[i]=clip(P[i],*g)
            need(Q[i]); s.box(Q)
    def ops(s,P):
        """read steps until the box is finished (True) or has to be split or extended (False)"""
        dead=False; R={}; n=len(P)
        for l in s.it:
            w=l.split(); k=w[0]; s.steps+=1
            if k=='X': need(dead,'box not empty'); return True,None
            if k=='.' : return False,None
            if k=='S': return False,w
            if dead: continue
            if k in 'CET': need(0<=int(w[1])<n)
            if k in 'CE': j=int(w[2]); need(0<=j and (j<n and j!=int(w[1]) if w[3]=='C' else j<len(s.O)))
            if k=='R': need(0<=int(w[2])<n and 0<=int(w[3])<n)
            if k=='Y': need(all(0<=int(q)<n for q in w[2+2*int(w[1]):]))
            if k=='C':
                i,j=int(w[1]),int(w[2]); a,b,c=f60(w[4]),f60(w[5]),f60(w[6])*U
                for q in LOW: # a line that cuts away slightly too much is moved back
                    Q=clip(P[i],-a,-b,q-c,2)
                    if within(Q,P[j],s.d2) if w[3]=='C' else within(Q,[s.O[j][:2]],(s.O[j][2]-8*E)**2): break
                else: raise Bad('distance step')
                P[i]=clip(P[i],a,b,c-q); dead=not P[i]
            elif k=='E': i,j=int(w[1]),int(w[2]); need(within(P[i],P[j],s.d2) if w[3]=='C' else within(P[i],[s.O[j][:2]],(s.O[j][2]-8*E)**2),'end step'); dead=True
            elif k=='T': i=int(w[1]); P[i]=s.tangent(P[i],s.C[int(w[2])],f60(w[3]),f60(w[4])); dead=not P[i]
            elif k=='R':
                i,j=int(w[2]),int(w[3]); a,b,c=f60(w[4]),f60(w[5]),f60(w[6])*U; W=diff(P[i],P[j])
                for q in LOW:
                    if i!=j and within(clip(W,-a,-b,q-c,4),[(0,0)],s.d2): break
                else: raise Bad('distance condition')
                R[int(w[1])]=(i,j,a,b,c-q)
            elif k in 'YZ':
                m=int(w[1]); G=[[0,0] for _ in P]; tot=0
                for q in range(m):
                    i,j,a,b,c=R[int(w[2+2*q])]; y=f60(w[3+2*q]); need(y>=0); a*=y; b*=y; g=G[i]; g[0]+=a; g[1]+=b; g=G[j]; g[0]-=a; g[1]-=b; tot-=y*c
                h=[max(a*x+b*y for x,y in p)+(abs(a)+abs(b))*E for (a,b),p in zip(G,P)]; tot+=sum(h)
                if k=='Z': need(tot<0,'weighted sum'); dead=True
                else:
                    for i in map(int,w[2+2*m:]): P[i]=clip(P[i],*G[i],h[i]-tot); dead=dead or not P[i]
            elif k=='K': r,W=s.near[int(w[1])]; need(all(any(all(abs(x-X)<=r and abs(y-Y)<=r for x,y in p) for p in P) for X,Y in W),'not in the neighbourhood'); dead=True
            else: raise Bad('unknown step '+l[:40])
        raise Bad('proof ends too early')
def check(case,fn=None,lim=3000):
    t=time.time(); os.makedirs('work',exist_ok=True); PR.prep(f'../certificates/{case}.json',f'work/{case}.txt')
    if not os.path.exists(f'tiles/{case}.txt'): subprocess.run(['./cover',f'work/{case}.txt',f'tiles/{case}.txt','8'],capture_output=True)
    p=None if fn else subprocess.Popen(['./search',f'work/{case}.txt',f'tiles/{case}.txt',str(lim)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env=dict(os.environ,PROOF='1'),bufsize=1<<20)
    c=None
    try: c=Check(case,open(fn) if fn else p.stdout); c.run(); r='CHECKED'
    except (Bad,StopIteration) as e: r='FAILED '+repr(e)
    if p: p.kill()
    return f"{case} {r} | tiles {c.m if c and hasattr(c,'m') else '?'} boxes {c.nodes if c and hasattr(c,'nodes') else '?'} steps {c.steps if c and hasattr(c,'steps') else '?'} | {time.time()-t:.1f} s"
if __name__=='__main__':
    if len(sys.argv)>2 and not sys.argv[2].startswith('p'): print(check(*sys.argv[1:3]),flush=True)
    else:
        from multiprocessing import Pool
        with Pool(2) as p:
            for r in p.imap(check,sys.argv[1:] or sorted(f[:-4] for f in os.listdir('tiles')),chunksize=1): print(r,flush=True)
