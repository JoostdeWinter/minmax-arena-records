"""Fix each piece angle and choose a separating axis for each pair of cells.
Run a linear program in the piece centres and the square side. This optional
discovery tool uses NumPy and SciPy. Its estimates are not certificates.
"""
from pathlib import Path
import math
import sys
import numpy as np
from scipy.optimize import linprog

def read(path):
    for line in Path(path).read_text().splitlines():
        side,n,*z=map(float,line.split())
        pieces=list(zip(z[::3],z[1::3],z[2::3]))
        if n!=len(pieces) or len(z)!=3*n:
            raise ValueError('Malformed seed')
        yield side,pieces

def cells(pieces):
    for i,(_,_,angle) in enumerate(pieces):
        t=math.radians(angle)
        axes=np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]])
        for offset in [[-.5,-.5],[-.5,.5],[.5,-.5]]:
            yield i,np.array(offset)@axes,axes

def compact(pieces):
    n=len(pieces)
    A=[]; b=[]
    units=list(cells(pieces))
    for k,(i,f,U) in enumerate(units):
        r=.5*sum(abs(U[:,0]))
        for z in range(2):
            row=np.zeros(2*n+1)
            row[2*i+z]=1
            A.append(-row); b.append(f[z]-r)
            row[-1]=-1
            A.append(row); b.append(-f[z]-r)
        for j,h,V in units[:k]:
            if i==j:
                continue
            delta=np.subtract(pieces[i][:2],pieces[j][:2])+f-h
            axes=np.vstack([U,V])
            projections=axes@delta
            m=np.argmax(abs(projections)-np.arange(4)*1.e-13)
            e=axes[m]*np.sign(projections[m])
            radius=.5*sum(abs(axes@e))
            row=np.zeros(2*n+1)
            row[2*i:2*i+2]=-e
            row[2*j:2*j+2]=e
            A.append(row); b.append((f-h)@e-radius)
    obj=np.zeros(2*n+1)
    obj[-1]=1
    answer=linprog(obj,A_ub=A,b_ub=b,method='highs',
                   options={'primal_feasibility_tolerance':1e-10,
                            'dual_feasibility_tolerance':1e-10})
    if not answer.success:
        return None
    return answer.fun,[(x,y,p[2]) for x,y,p in zip(answer.x[:-1:2],answer.x[1:-1:2],pieces)]

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('Run python compact.py seeds.txt')
    best=math.inf
    for side,seed in read(sys.argv[1]):
        result=compact(seed)
        if result is not None and result[0]<best:
            best,placements=result
    if not math.isfinite(best):
        sys.exit('No feasible seed found')
    print(f'{best:.14f} {len(placements)}')
    for x,y,angle in placements:
        print(f'{x:.14f} {y:.14f} {angle:.8f}')
