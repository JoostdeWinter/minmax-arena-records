"""Second, independent program. Input: a published certificate (shape, value, optimal configurations as decimals).
1. checks that each configuration fits, 2. proves with exact fractions that it cannot be improved nearby,
3. hands the search to verify.cpp (exact integers). No code is shared with search/search.cpp.
usage: verify.py cert.json [seconds]"""
import sys,json,itertools,subprocess,os,time
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from math import isqrt
def rt(q,k=200):  # sqrt of a rational, lower bound with 2^-k error
    q=F(q); return F(isqrt((q.numerator<<(2*k))//q.denominator),1<<k)
S3=rt(3); S2=rt(2); S5=rt(5)
def base_shape(name):
    """half planes (a,b,c): a x+b y+c>=t with unit normals (rational to 1e-60), discs (cx,cy,R): |p-c|<=R-t, box, symmetries"""
    I=lambda p:p
    if name=='rect': return [(1,0,0),(-1,0,2),(0,1,0),(0,-1,1)],[],(0,0,2,1),[I,lambda p:(2-p[0],p[1]),lambda p:(p[0],1-p[1]),lambda p:(2-p[0],1-p[1])]
    if name=='righttri': return [(1,0,0),(0,1,0),(-S2/2,-S2/2,S2/2)],[],(0,0,1,1),[I,lambda p:(p[1],p[0])]
    if name=='tri345': return [(1,0,0),(0,1,0),(F(-3,5),F(-4,5),F(3,5))],[],(0,0,1,1),[I]
    if name=='quadrant': return [(1,0,0),(0,1,0)],[(0,0,1)],(0,0,1,1),[I,lambda p:(p[1],p[0])]
    if name=='halfdisc': return [(0,1,0)],[(1,0,1)],(0,0,2,1),[I,lambda p:(2-p[0],p[1])]
    if name=='square': return [(1,0,0),(-1,0,1),(0,1,0),(0,-1,1)],[],(0,0,1,1),[I]+[(lambda k:lambda p:[(1-p[0],p[1]),(p[0],1-p[1]),(1-p[0],1-p[1]),(p[1],p[0]),(1-p[1],p[0]),(p[1],1-p[0]),(1-p[1],1-p[0])][k])(k) for k in range(7)]
    m=int(name[4:])   # poly5, poly6, poly8: circumradius 1, centre (1,1), first vertex (2,1)
    if m==5: c1=(S5-1)/4; s1=rt(1-c1*c1)
    if m==6: c1=F(1,2); s1=S3/2
    if m==8: c1=S2/2; s1=S2/2
    C=[(F(1),F(0))]
    for k in range(m): x,y=C[-1]; C.append((x*c1-y*s1,x*s1+y*c1))
    ap=rt((1+c1)/2); H=[]
    for k in range(m):
        nx,ny=(C[k][0]+C[k+1][0])/(2*ap),(C[k][1]+C[k+1][1])/(2*ap); H.append((-nx,-ny,ap+nx+ny))
    sy=[]
    for k in range(m):
        c,s=C[k]
        for f in (1,-1): sy.append((lambda c,s,f:lambda p:(1+c*(p[0]-1)-s*f*(p[1]-1),1+s*(p[0]-1)+c*f*(p[1]-1)))(c,s,f))
    return H,[],(0,0,2,2),sy
EPS=F(1,10**50)
U=1<<40
def shape(name):
    I=lambda p:p
    sq=lambda L:[I,lambda p:(L-p[0],p[1]),lambda p:(p[0],L-p[1]),lambda p:(L-p[0],L-p[1]),lambda p:(p[1],p[0]),lambda p:(L-p[1],p[0]),lambda p:(p[1],L-p[0]),lambda p:(L-p[1],L-p[0])]
    if name=='ell': return dict(H=[(1,0,0),(-1,0,2),(0,1,0),(0,-1,2)],C=[],O=[],N=[(1,1,1,1)],bb=(0,0,2,2),sym=[I,lambda p:(p[1],p[0])],rot=None)
    if name=='plus': return dict(H=[(1,0,0),(-1,0,3),(0,1,0),(0,-1,3)],C=[],O=[],N=[(1,1,-1,-1),(2,1,1,-1),(1,2,-1,1),(2,2,1,1)],bb=(0,0,3,3),sym=sq(3),rot=None)
    if name=='disc': return dict(H=[],C=[(1,1,1)],O=[],N=[],bb=(0,0,2,2),sym=[I],rot=(1,1))
    if name=='annulus': return dict(H=[],C=[(1,1,1)],O=[(1,1,F(1,2))],N=[],bb=(0,0,2,2),sym=[I],rot=(1,1))
    H,C,bb,s=base_shape(name); return dict(H=H,C=C,O=[],N=[],bb=bb,sym=s,rot=None)
def isq(q,k=170):
    from math import isqrt
    q=F(q); return F(isqrt((q.numerator<<(2*k))//q.denominator),1<<k)
class Bad(Exception): pass
def fits(S,X,d,t):
    for (a,b),(x,y) in itertools.combinations(X,2):
        if (a-x)**2+(b-y)**2<d*d-EPS: raise Bad('two points too close')
    for x,y in X:
        if any(a*x+b*y+c-t<-EPS for a,b,c in S['H']): raise Bad('outside a wall')
        if any((x-a)**2+(y-b)**2>(R-t)**2+EPS for a,b,R in S['C']) or any((x-a)**2+(y-b)**2<(R+t)**2-EPS for a,b,R in S['O']): raise Bad('outside an arc')
        for a,b,sx,sy in S['N']:
            u,w=min(sx*(x-a),0),min(sy*(y-b),0)
            if (t==0 and sx*(x-a)>EPS and sy*(y-b)>EPS) or (t>0 and u*u+w*w<t*t-EPS): raise Bad('inside a notch')
def nearby(S,X,d,t,fixed=None):
    """locked points and radius: exact fractions; every branch at a notch corner is treated separately"""
    n=len(X); tol=F(1,10**13); base=[]
    def chk(g):
        if abs(g)>EPS: raise Bad('contact not exact enough')
    for i,j in itertools.combinations(range(n),2):
        u,w=X[i][0]-X[j][0],X[i][1]-X[j][1]; g=u*u+w*w-d*d
        if g<tol: chk(g); base.append(({2*i:2*u,2*i+1:2*w,2*j:-2*u,2*j+1:-2*w},8))
    if fixed is not None: base+=[({2*fixed+1:F(1)},0),({2*fixed+1:F(-1)},0)]
    branch=[]
    for i,(x,y) in enumerate(X):
        L=[]
        for a,b,c in S['H']:
            g=a*x+b*y+c-t
            if g<tol: chk(g); L.append(({2*i:F(a),2*i+1:F(b)},0))
        for a,b,R in S['C']:
            u,w=x-a,y-b; g=(R-t)**2-u*u-w*w
            if g<tol: chk(g); L.append(({2*i:-2*u,2*i+1:-2*w},0))
        for a,b,R in S['O']:
            u,w=x-a,y-b; g=u*u+w*w-(R+t)**2
            if g<tol: chk(g); L.append(({2*i:2*u,2*i+1:2*w},2))
        al=[L]
        for a,b,sx,sy in S['N']:
            u,w=sx*(x-a),sy*(y-b); m=F(1,1000)
            if t==0:
                if u<-m or w<-m: continue
                ch=[]
                if abs(u)<tol: chk(u); ch.append(({2*i:F(-sx)},0))
                if abs(w)<tol: chk(w); ch.append(({2*i+1:F(-sy)},0))
                if not ch: continue   # close to the notch without touching it: no contact is used
                if len(ch)==1 and (abs(u)<=m and abs(w)<=m): raise Bad('too near a notch corner')
                al=[q+[c] for q in al for c in ch]
            else:
                if w>=m:
                    g=-u-t
                    if g<tol: chk(g); al=[q+[({2*i:F(-sx)},0)] for q in al]
                elif u>=m:
                    g=-w-t
                    if g<tol: chk(g); al=[q+[({2*i+1:F(-sy)},0)] for q in al]
                elif u<=-m and w<=-m:
                    g=u*u+w*w-t*t
                    if g<tol: chk(g); al=[q+[({2*i:2*sx*u,2*i+1:2*sy*w},2)] for q in al]
                elif min(u,0)**2+min(w,0)**2-t*t<F(1,100): raise Bad('contact at the end of a notch arc')
        branch.append(al)
    good=None; store=[]
    for combo in itertools.product(*branch):
        G=base+[c for q in combo for c in q]; m=len(G); A=np.zeros((2*n,m))
        for k,(g,_) in enumerate(G):
            for v,x in g.items(): A[v,k]=float(x)
        q=np.array([c for _,c in G],float); T={}; ok=set()
        for p in range(n):
            full=True
            for v in (2*p,2*p+1):
                for sg in (1,-1):
                    b=np.zeros(2*n); b[v]=-sg; r=linprog(q+1e-3,A_eq=A,b_eq=b,bounds=[(0,None)]*m,method='highs')
                    if r.status: full=False; break
                    T[v,sg]=r.x
                if not full: break
            if full: ok.add(p)
        good=ok if good is None else good&ok; store.append((G,T))
    P=sorted(good)
    if not P: raise Bad('nothing is locked')
    K=e=F(0); loose={v for p in range(n) if p not in good for v in (2*p,2*p+1)}
    for G,T in store:
        for p in P:
            for v in (2*p,2*p+1):
                for sg in (1,-1):
                    r={v:F(sg)}; k=F(0)
                    for y,(g,c) in zip(T[v,sg],G):
                        if y>1e-14:
                            y=F(round(y*2**50),2**50); k+=y*c
                            for w,x in g.items(): r[w]=r.get(w,0)+y*x
                    if any(r.get(w,0) for w in loose): raise Bad('a loose point is needed')
                    K=max(K,k); e=max(e,sum(abs(x) for x in r.values()))
    if e>F(1,10**7): raise Bad('multipliers too rough')
    m=F(1,2000) if S['N'] else F(1,20)   # near a notch the list of contacts must stay valid
    return P,min(F(9,10)*(1-e)/K if K else F(1,20),F(1,20),m if S['N'] else F(1,20)),K,len(store)
def main(fn,sec):
    c=json.load(open(fn)); t0=time.time(); out=dict(iid=c['iid'])
    try:
        S=shape(c['shape']); v=F(c['value']); pts=c['kind']=='points'; t=F(0) if pts else v; d=v if pts else 2*v; near=[]; info=[]
        for q in c['configs']:
            X=[(F(a),F(b)) for a,b in q]; fits(S,X,d,t); ims=[]
            if S['rot'] is None: cand=[(nearby(S,X,d,t),X,S['sym'])]
            else:
                a0,b0=S['rot']; cand=[]
                for j,(x,y) in enumerate(X):
                    h=isq((x-a0)**2+(y-b0)**2)
                    if h<F(1,10**6): continue
                    co,si=(x-a0)/h,(y-b0)/h; Z=[(a0+co*(p-a0)+si*(r-b0),b0-si*(p-a0)+co*(r-b0)) for p,r in X]; Z=[(F(round(p*10**70),10**70),F(round(r*10**70),10**70)) for p,r in Z]
                    cand.append((nearby(S,Z,d,t,j),Z,[lambda p:p,lambda p:(p[0],2*b0-p[1])]))
            for (P,rho,K,br),Z,sy in cand:
                for f in sy:
                    W=[f(Z[p]) for p in P]; key=sorted((round(float(a),9),round(float(b),9)) for a,b in W)
                    if key not in ims: ims.append(key); near.append((int(rho*U)-4,[x for a,b in W for x in (int(a*U//1),int(b*U//1))]))
            w=min(cand,key=lambda z:z[0][1])[0]; info.append((len(w[0]),round(float(w[2]),2),float(w[1]),w[3],len(ims)))
        flo=lambda q:q.__floor__(); cei=lambda q:q.__ceil__(); L=[str(c['n']),str(flo((d-EPS)**2*U*U))]
        L.append(str(len(S['H']))); L+=[f"{round(F(a)*U)} {round(F(b)*U)} {cei((F(cc)-t+EPS)*U*U)+8*U}" for a,b,cc in S['H']]
        L.append(str(len(S['C']))); L+=[f"{a*U} {b*U} {cei((R-t+EPS)**2*U*U)}" for a,b,R in S['C']]
        L.append(str(len(S['O']))); L+=[f"{a*U} {b*U} {flo((R+t-EPS)**2*U*U)}" for a,b,R in S['O']]
        L.append(str(len(S['N']))); L+=[f"{a*U} {b*U} {sx} {sy} {max(0,flo((t-EPS)*U))}" for a,b,sx,sy in S['N']]
        bb=S['bb']; L.append(' '.join(str(x*U) for x in bb)); L.append(f"1 {S['rot'][0]*U} {S['rot'][1]*U}" if S['rot'] else '0 0 0'); L.append(str(len(near))); L+=[f"{r} {len(p)//2} "+' '.join(map(str,p)) for r,p in near]
        tmp=f"/tmp/chk_{c['iid']}.txt"; open(tmp,'w').write('\n'.join(L)+'\n')
        if os.environ.get('PREP'): out.update(check='PREPARED',local=info); return out
        r=subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'verify'),tmp,str(sec)],capture_output=True,text=True); z=r.stdout.strip().split('\n')
        out.update(check=z[-1].split()[0] if z[-1] else 'ERROR',local=info,search=z[-1]); 
        if z[0].startswith('UNDECIDED ') and 'boxes' not in z[0]: out['at']=z[0][10:]
    except Bad as e: out.update(check='LOCAL',why=str(e))
    out['sec']=round(time.time()-t0,1); return out
if __name__=='__main__': print(json.dumps(main(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 600)),flush=True)
