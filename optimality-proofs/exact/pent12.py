# pentagon, n=12: x = element of K=Q(t), y = 1 + sin(72)*element of K, degree of K is 16
from certify import *
import json
def check():
    h=json.load(open(os.path.join(HERE,'pent12.json'))); iid='p82-m5-n12'; c=json.load(open(C+iid+'.json')); S=V.shape('poly5'); t=F(c['value']); X=[(F(a),F(b)) for a,b in c['configs'][0]]
    P,rho,K,_=V.nearby(S,X,2*t,t); X=[S['sym'][h['sym']](p) for p in X]; con,gap=contacts(S,X,t); assert len(P)==len(X)==12 and len(con)==27 and min(g[3] for g in gap)>F(1,100)
    # turning by an exact symmetry of the pentagon keeps K, the contacts and the neighbourhood argument
    Q.M=[F(z) for z in h['minpoly']]; lo,hi=isolate(Q.M,F(h['theta'])-F(1,10**50),F(h['theta'])+F(1,10**50)); el=lambda q:Q(list(map(F,q)))
    near=lambda q,v,s=F(1),o=F(0):(lambda z:abs(o+s*z[0]-v)+abs(s)*z[1]<F(1,10**45))(value(q,lo,hi))
    T=Q([0,1]); one=Q([1]); r5=el(h['r5']); assert (r5*r5-one*5).zero() and near(r5,V.S5)
    x=[el(q) for q in h['x']]; y=[el(q) for q in h['y']]; s72=V.rt((5+V.S5)/8); S2=(one*5+r5)*F(1,8)          # S2 = sin(72)^2
    assert near(T,t)
    for i in range(12): assert near(x[i],X[i][0]) and near(y[i],X[i][1],s72,F(1))
    c36=(one+r5)*F(1,4); c72=(r5-one)*F(1,4); inv=(r5-one)*F(1,2)                                      # sin36 = sin72/(2 cos36) = sin72*inv
    nr=[(c36,inv),(c72*(-1),one),(one*(-1),Q([0])),(c72*(-1),one*(-1)),(c36,inv*(-1))]              # outer normals at 36,108,180,252,324: (cos, sin/sin72)
    for k,(a,b) in enumerate(nr): assert near(a,-S['H'][k][0]) and near(b,-S['H'][k][1],s72)
    for ty,i,k,_ in con:
        if ty=='p': u,w=x[i]-x[k],y[i]-y[k]; e=u*u+w*w*S2-T*T*4
        else: e=nr[k][0]*(x[i]-one)+nr[k][1]*y[i]*S2+T-c36
        assert e.zero()
    print(iid,'layout 1 locked 12 contacts 27 extra 2 | exact, degree 16 | K %.0f OK'%K)
if __name__=='__main__': check()
