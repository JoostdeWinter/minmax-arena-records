"""generic contact list. A contact = (type,i,k,data); g>=0 is the condition, v = radius (circles) or smallest distance (points)"""
import sys,json,itertools,os,glob
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','verify')); sys.path.insert(0,HERE)
import verify as V
from fractions import Fraction as F
C=os.path.join(HERE,'..','certificates','')
TOL=F(1,10**13)
def contacts(S,X,v,pts,gauge=None):
    t=F(0) if pts else v; d=v if pts else 2*v; dt=0 if pts else 1; dd=1 if pts else 2; out=[];gap=[]
    def add(ty,i,k,g,row,dv): (out if g<TOL else gap).append((ty,i,k,g,row,dv))
    for i,j in itertools.combinations(range(len(X)),2):
        u,w=X[i][0]-X[j][0],X[i][1]-X[j][1]; add('pair',i,j,u*u+w*w-d*d,{(i,0):2*u,(i,1):2*w,(j,0):-2*u,(j,1):-2*w},-2*d*dd)
    for i,(x,y) in enumerate(X):
        for k,(a,b,c) in enumerate(S['H']): add('wall',i,k,a*x+b*y+c-t,{(i,0):F(a),(i,1):F(b)},F(-dt))
        for k,(a,b,R) in enumerate(S['C']): add('arc',i,k,(R-t)**2-(x-a)**2-(y-b)**2,{(i,0):-2*(x-a),(i,1):-2*(y-b)},-2*(R-t)*dt)
        for k,(a,b,R) in enumerate(S['O']): add('hole',i,k,(x-a)**2+(y-b)**2-(R+t)**2,{(i,0):2*(x-a),(i,1):2*(y-b)},-2*(R+t)*dt)
        for k,(a,b,sx,sy) in enumerate(S['N']):
            u,w=sx*(x-a),sy*(y-b); m=F(1,1000)
            if pts:   # allowed: u<=0 or w<=0
                side={(i,0):F(-sx)} if -u>=-w else {(i,1):F(-sy)}
                if u<-m or w<-m: gap.append(('notch',i,k,max(-u,-w),side,F(0))); continue
                if abs(u)<TOL: add('nx',i,k,-u,{(i,0):F(-sx)},F(0))
                if abs(w)<TOL: add('ny',i,k,-w,{(i,1):F(-sy)},F(0))
                if not(abs(u)<TOL or abs(w)<TOL): gap.append(('notch',i,k,max(-u,-w),side,F(0)))
            elif w>=m: add('nx',i,k,-u-t,{(i,0):F(-sx)},F(-1))
            elif u>=m: add('ny',i,k,-w-t,{(i,1):F(-sy)},F(-1))
            elif u<=-m and w<=-m: add('corner',i,k,u*u+w*w-t*t,{(i,0):2*sx*u,(i,1):2*sy*w},-2*t)
            else: gap.append(('notch',i,k,min(u,F(0))**2+min(w,F(0))**2-t*t,None,None))
    if gauge is not None: out.append(('gauge',gauge,0,X[gauge][1]-1,{(gauge,1):F(1)},F(0)))
    return out,gap
def turned(S,X,j):
    a0,b0=S['rot']; x,y=X[j]; h=V.isq((x-a0)**2+(y-b0)**2); co,si=(x-a0)/h,(y-b0)/h
    Z=[(a0+co*(p-a0)+si*(r-b0),b0-si*(p-a0)+co*(r-b0)) for p,r in X]; return [(F(round(p*10**70),10**70),F(round(r*10**70),10**70)) for p,r in Z]
def layouts(iid):
    c=json.load(open(C+iid+'.json')); S=V.shape(c['shape']); v=F(c['value']); pts=c['kind']=='points'
    for ci,q in enumerate(c['configs']):
        X=[(F(a),F(b)) for a,b in q]; yield ci,S,X,v,pts
def lock(S,X,v,pts,fixed=None): return V.nearby(S,X,v if pts else 2*v,F(0) if pts else v,fixed)
