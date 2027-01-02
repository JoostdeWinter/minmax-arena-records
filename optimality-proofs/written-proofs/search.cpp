// Which sets of n points in the region have all distances >= d ?  Branch and bound on convex polygons, one per occupied tile.
// Every polygon contains all possible positions of its point. Rounding: every elementary step moves an edge by at most about 1e-15;
// all exclusions use the distance d-1e-9 and a margin of 1e-11, far above the sum of all rounding errors along a path.
#include "geom.h"
#include <thread>
#include <mutex>
#include <atomic>
#include <condition_variable>
const int MV=14,MN=40; D EPD=2e-11,EPC=1e-12,D2A;
struct Poly{int m;D x[MV],y[MV];D cx,cy,r;};
// corners that do not stick out (rounding) are dropped: they lie inside the polygon
static inline void fin(Poly&p){for(bool ch=true;ch&&p.m>3;){ch=false;for(int i=0;i<p.m&&p.m>3;i++){int a=(i+p.m-1)%p.m,b=(i+1)%p.m;D ux=p.x[i]-p.x[a],uy=p.y[i]-p.y[a],vx=p.x[b]-p.x[i],vy=p.y[b]-p.y[i];if(ux*vy-uy*vx<=0){for(int k=i;k<p.m-1;k++){p.x[k]=p.x[k+1];p.y[k]=p.y[k+1];}p.m--;ch=true;i--;}}}
 D a=0,b=0;for(int i=0;i<p.m;i++){a+=p.x[i];b+=p.y[i];}p.cx=a/p.m;p.cy=b/p.m;D r=0;for(int i=0;i<p.m;i++){D u=p.x[i]-p.cx,v=p.y[i]-p.cy;r=max(r,u*u+v*v);}p.r=sqrt(r)*(1+1e-15)+1e-15;}
// copy the new vertices, leaving out repeated ones (moves an edge by at most 1e-14)
static inline bool put(Poly&P,D*nx,D*ny,int k){int m=0;for(int i=0;i<k;i++){if(m&&fabs(nx[i]-nx[m-1])<1e-15&&fabs(ny[i]-ny[m-1])<1e-15)continue;nx[m]=nx[i];ny[m]=ny[i];m++;}while(m>1&&fabs(nx[0]-nx[m-1])<1e-15&&fabs(ny[0]-ny[m-1])<1e-15)m--;if(m>MV)return false;P.m=m;for(int i=0;i<m;i++){P.x[i]=nx[i];P.y[i]=ny[i];}return true;}
struct St{int k;int dep;Poly p[MN];};
Prob PB;D DD,D2M;
D TPS=getenv("TPS")?atof(getenv("TPS")):2;
FILE*LG=nullptr;
struct Work{ int li=0,lj=0;char lk='C';bool rl[400]; // scratch space and counters of one thread
  long nodes=0,exP=0,exL=0,kn=0,lp=0,it=0,lps=0;
  // outer simplification: drop an edge where that adds the least area
  void simplify(Poly&p,int lim){while(p.m>lim){int m=p.m,bi=-1;D ba=1e18,bx=0,by=0;for(int i=0;i<m;i++){int a=(i+m-1)%m,b=i,c=(i+1)%m,d=(i+2)%m;D ux=p.x[b]-p.x[a],uy=p.y[b]-p.y[a],vx=p.x[c]-p.x[d],vy=p.y[c]-p.y[d];D cc=ux*vy-uy*vx;D L=sqrt((ux*ux+uy*uy)*(vx*vx+vy*vy));if(!(cc<-1e-3*L)&&!(cc>1e-3*L))continue; // nearly parallel
        D wx=p.x[c]-p.x[b],wy=p.y[c]-p.y[b];D t=(wx*vy-wy*vx)/cc,s=(wx*uy-wy*ux)/cc;if(!(t>=0)||!(s>=0))continue;D qx=p.x[b]+t*ux,qy=p.y[b]+t*uy;D ar=fabs(wx*(qy-p.y[b])-wy*(qx-p.x[b]));if(ar<ba){ // q must lie outside of both prolonged edges up to rounding
          ba=ar;bi=i;bx=qx;by=qy;}}
      if(bi<0)break;int b=bi,c=(bi+1)%m;p.x[b]=bx;p.y[b]=by;for(int i=c;i<m-1;i++){p.x[i]=p.x[i+1];p.y[i]=p.y[i+1];}p.m--;if(c==0){/* vertex 0 removed: arrays shifted, order kept */}}}
  // remove from P what is closer than sqrt(d2m) to all given points; -1 empty, 0 nothing (or too little), 1 changed; dep = relative depth
  D depth;
  int cut(Poly&P,const D*__restrict qx,const D*__restrict qy,int qm,D d2m,D minrel){int m=P.m;bool in[MV];int cnt=0;for(int a=0;a<m;a++){D mx=0,X=P.x[a],Y=P.y[a];for(int v=0;v<qm;v++){D u=X-qx[v],w=Y-qy[v],t=u*u+w*w;mx=t>mx?t:mx;}in[a]=mx<d2m;cnt+=in[a];}
    if(!cnt)return 0;if(cnt==m){if(LG)fprintf(LG,"E %d %d %c\n",li,lj,lk);return -1;}D nx[2*MV],ny[2*MV];int k=0;D dp=0;int first=-1;D lg[8][3];int nl=0;for(int a=0;a<m;a++)if(!in[a]){first=a;break;}
    D c1x=0,c1y=0;for(int z=0;z<m;z++){int a=(first+z)%m,b=(a+1)%m;if(!in[a]){nx[k]=P.x[a];ny[k]=P.y[a];k++;}
      if(in[a]!=in[b]){int A=in[a]?a:b,B=in[a]?b:a;D X=P.x[A],Y=P.y[A],ex=P.x[B]-X,ey=P.y[B]-Y,a2=ex*ex+ey*ey,t=1;for(int v=0;v<qm;v++){D fx=X-qx[v],fy=Y-qy[v],bb=ex*fx+ey*fy,cc=fx*fx+fy*fy-d2m,q=sqrt(bb*bb-a2*cc),s=bb>0?-cc/(bb+q):(q-bb)/a2;t=s<t?s:t;}if(!(t>0))t=0;D px=X+t*ex,py=Y+t*ey;D mx=0;for(int v=0;v<qm;v++){D u=px-qx[v],w=py-qy[v];mx=max(mx,u*u+w*w);}if(!(mx<d2m+D2A)){px=X;py=Y;}nx[k]=px;ny[k]=py;k++;
        if(in[b]){c1x=px;c1y=py;}else{ // chain closed: depth of the removed vertices below the chord
          D ux=px-c1x,uy=py-c1y,L=sqrt(ux*ux+uy*uy)+1e-300;for(int q=a;in[q];q=(q+m-1)%m)dp=max(dp,fabs((P.x[q]-c1x)*uy-(P.y[q]-c1y)*ux)/L);if(nl<8){D gx=-uy/L,gy=ux/L;if(L<1e-12){gx=px-P.x[a];gy=py-P.y[a];D M=hypot(gx,gy)+1e-300;gx/=M;gy/=M;if(M<1e-9){/* only a repeated corner */continue;}}lg[nl][0]=gx;lg[nl][1]=gy;lg[nl][2]=min(gx*c1x+gy*c1y,gx*px+gy*py);nl++;}}}}
    depth=dp/P.r;if(depth<minrel)return 0;
    if(!put(P,nx,ny,k))return 0;if(LG)for(int q=0;q<nl;q++)fprintf(LG,"C %d %d %c %.17g %.17g %.17g\n",li,lj,lk,lg[q][0],lg[q][1],lg[q][2]);if(P.m>10)simplify(P,9);fin(P);return 1;}
  // keep gx*x+gy*y>=c
  int half(Poly&P,D gx,D gy,D c,D minrel){int m=P.m;D s[MV];int cnt=0;D mn=1e300;for(int a=0;a<m;a++){s[a]=gx*P.x[a]+gy*P.y[a]-c;if(s[a]<0)cnt++;mn=min(mn,s[a]);}if(!cnt)return 0;if(cnt==m)return -1;D gn=sqrt(gx*gx+gy*gy);depth=-mn/(gn*P.r);if(depth<minrel)return 0;D nx[2*MV],ny[2*MV];int k=0;for(int a=0;a<m;a++){int b=(a+1)%m;if(s[a]>=0){nx[k]=P.x[a];ny[k]=P.y[a];k++;}if((s[a]<0)!=(s[b]<0)){int A=s[a]<0?a:b,B=s[a]<0?b:a;D t=-s[A]/(s[B]-s[A]);t=max(0.,min(1.,t*(1-1e-13)));nx[k]=P.x[A]+t*(P.x[B]-P.x[A]);ny[k]=P.y[A]+t*(P.y[B]-P.y[A]);k++;}}
    if(!put(P,nx,ny,k))return 0;if(P.m>10)simplify(P,9);fin(P);return 1;}
  // region constraints of one point: arcs by tangents, removed convex sets by chords
  int own(Poly&P,D minrel){int ch=0;for(auto&c:PB.C)for(int rep=0;rep<4;rep++){D far=0;int b=-1;for(int i=0;i<P.m;i++){D u=P.x[i]-c.x,v=P.y[i]-c.y,q=u*u+v*v;if(q>far){far=q;b=i;}}D e=sqrt(far)-c.r;if(e<=max(minrel*P.r,2*EPD))break;D u=(P.x[b]-c.x)/sqrt(far),v=(P.y[b]-c.y)/sqrt(far);int r=half(P,-u,-v,-(u*c.x+v*c.y)-c.r-EPD,0);if(LG&&r)fprintf(LG,"T %d %d %.17g %.17g\n",li,(int)(&c-&PB.C[0]),u,v);if(r<0)return -1;if(r)ch=1;else break;}
    for(auto&c:PB.O){lk='O';lj=&c-&PB.O[0];D q[2]={c.x,c.y};int r=cut(P,&q[0],&q[1],1,(c.r-EPD)*(c.r-EPD),minrel);if(r<0)return -1;if(r)ch=1;}
    for(auto&c:PB.N){int r=notch(P,c,minrel);if(r<0)return -1;if(r)ch=1;}return ch;}
  // forbidden: distance to the quarter plane {sx(x-X)>0, sy(y-Y)>0} smaller than t (t=0: inside the open quarter plane)
  int notch(Poly&P,const NO&c,D minrel){D T=c.t>0?c.t-EPD:0;auto g=[&](D x,D y){D u=c.sx*(x-c.x),v=c.sy*(y-c.y);if(c.t==0)return min(u,v)-EPD;D a=min(u,0.),b=min(v,0.);return T-sqrt(a*a+b*b);}; // >0: forbidden
    int m=P.m;bool in[MV];int cnt=0;for(int a=0;a<m;a++){in[a]=g(P.x[a],P.y[a])>1e-15;cnt+=in[a];}if(!cnt)return 0;if(cnt==m)return -1;D nx[2*MV],ny[2*MV];int k=0;D dp=0,c1x=0,c1y=0;int first=0;while(in[first])first++;
    for(int z=0;z<m;z++){int a=(first+z)%m,b=(a+1)%m;if(!in[a]){nx[k]=P.x[a];ny[k]=P.y[a];k++;}if(in[a]!=in[b]){int A=in[a]?a:b,B=in[a]?b:a;D lo=0,hi=1;for(int q=0;q<45;q++){D t=.5*(lo+hi);(g(P.x[A]+t*(P.x[B]-P.x[A]),P.y[A]+t*(P.y[B]-P.y[A]))>1e-15?lo:hi)=t;}D px=P.x[A]+lo*(P.x[B]-P.x[A]),py=P.y[A]+lo*(P.y[B]-P.y[A]);nx[k]=px;ny[k]=py;k++;if(in[b]){c1x=px;c1y=py;}else{D ux=px-c1x,uy=py-c1y,L=sqrt(ux*ux+uy*uy)+1e-300;for(int q=a;in[q];q=(q+m-1)%m)dp=max(dp,fabs((P.x[q]-c1x)*uy-(P.y[q]-c1y)*ux)/L);}}}
    depth=dp/P.r;if(depth<minrel)return 0;if(!put(P,nx,ny,k))return 0;if(P.m>10)simplify(P,9);fin(P);return 1;}
  bool settle(St&s,uint64_t dirty,int rounds=12,D rel=.02){int n=s.k;for(int r=0;r<rounds&&dirty;r++){uint64_t nx=0;for(int i=0;i<n;i++)if(dirty>>i&1){li=i;int q=own(s.p[i],rel*.3);if(q<0)return false;}
      for(int i=0;i<n;i++)if(dirty>>i&1)for(int j=0;j<n;j++)if(j!=i){Poly&a=s.p[i],&b=s.p[j];D u=a.cx-b.cx,v=a.cy-b.cy,q=u*u+v*v;D R=DD+b.r;if(q>=R*R)continue; // a cuts b
          lk='C';li=j;lj=i;int z=cut(b,a.x,a.y,a.m,D2M,rel*.25);if(z<0)return false;if(z&&depth>rel)nx|=1ull<<j;}
      dirty=nx;}return true;}
  // ---------- linear bound ----------
  struct Row{int i,j;D ax,ay,c,e;}; Row R[400];int K;D y[400],ys[400];D Gx[MN],Gy[MN],h[MN];
  bool rows(const St&s){K=0;memset(rl,0,sizeof rl);int n=s.k;for(int i=0;i<n;i++)for(int j=0;j<i;j++){const Poly&a=s.p[i],&b=s.p[j];D u=a.cx-b.cx,v=a.cy-b.cy,q=u*u+v*v,Rr=DD+a.r+b.r;if(q>=Rr*Rr)continue;
      // W = a - b (convex, counterclockwise)
      D wx[2*MV+2],wy[2*MV+2];int ma=a.m,mb=b.m,ia=0,ib=0;for(int k=1;k<ma;k++)if(a.y[k]<a.y[ia]||(a.y[k]==a.y[ia]&&a.x[k]<a.x[ia]))ia=k;for(int k=1;k<mb;k++)if(b.y[k]>b.y[ib]||(b.y[k]==b.y[ib]&&b.x[k]>b.x[ib]))ib=k;int m=0,ca=0,cb=0;while(ca<ma||cb<mb){int a0=(ia+ca)%ma,b0=(ib+cb)%mb;wx[m]=a.x[a0]-b.x[b0];wy[m]=a.y[a0]-b.y[b0];m++;int a1=(a0+1)%ma,b1=(b0+1)%mb;D ex=a.x[a1]-a.x[a0],ey=a.y[a1]-a.y[a0],fx=b.x[b0]-b.x[b1],fy=b.y[b0]-b.y[b1];D c=ex*fy-ey*fx;if(cb>=mb||(ca<ma&&c>0))ca++;else if(ca>=ma||c<0)cb++;else{ca++;cb++;}}
      bool in[2*MV+2];int cnt=0;for(int k=0;k<m;k++){in[k]=wx[k]*wx[k]+wy[k]*wy[k]<D2M;cnt+=in[k];}if(!cnt)continue;if(cnt==m){if(LG)fprintf(LG,"E %d %d C\n",i,j);return false;}int first=0;while(in[first])first++;D c1x=0,c1y=0;D tx[8],ty[8];int nt=0;struct Ch{D ax,ay;}ch[4];int nc=0;
      for(int z=0;z<m;z++){int p=(first+z)%m,q=(p+1)%m;if(in[p]!=in[q]){int A=in[p]?p:q,B=in[p]?q:p;D ex=wx[B]-wx[A],ey=wy[B]-wy[A],a2=ex*ex+ey*ey,bb=ex*wx[A]+ey*wy[A],cc=wx[A]*wx[A]+wy[A]*wy[A]-D2M;D qq=sqrt(bb*bb-a2*cc),t=bb>0?-cc/(bb+qq):(qq-bb)/a2;if(!(t>0))t=0;if(t>1)t=1;D px=wx[A]+t*ex,py=wy[A]+t*ey;if(!(px*px+py*py<D2M+D2A)){px=wx[A];py=wy[A];}if(nt<8){tx[nt]=px;ty[nt]=py;nt++;}else nc=99;if(in[q]){c1x=px;c1y=py;}else{D ux=px-c1x,uy=py-c1y,L=sqrt(ux*ux+uy*uy);if(L<1e-12){ux=c1x;uy=c1y;L=sqrt(ux*ux+uy*uy);if(nc<4){ch[nc].ax=ux/L;ch[nc].ay=uy/L;nc++;}}else if(nc<4){ch[nc].ax=-uy/L;ch[nc].ay=ux/L;nc++;}}}}
      if(nc>4)continue;for(int e=0;e<nc&&K<400;e++){D ax=ch[e].ax,ay=ch[e].ay; // orientation: keep the side of the outer vertices
        D c=1e300;for(int k=0;k<m;k++)if(!in[k])c=min(c,ax*wx[k]+ay*wy[k]);for(int k=0;k<nt;k++)c=min(c,ax*tx[k]+ay*ty[k]);R[K++]={i,j,ax,ay,c-1e-15,max(DD-c,1e-3*(a.r+b.r))};}}
    return true;}
  void wr(char t,const D*yy,const vector<int>&to){if(!LG)return;D m=0;for(int k=0;k<K;k++)m=max(m,yy[k]);int c=0;for(int k=0;k<K;k++)if(yy[k]>1e-15*m){c++;if(!rl[k]){rl[k]=true;fprintf(LG,"R %d %d %d %.17g %.17g %.17g\n",k,R[k].i,R[k].j,R[k].ax,R[k].ay,R[k].c);}}
    fprintf(LG,"%c %d",t,c);for(int k=0;k<K;k++)if(yy[k]>1e-15*m)fprintf(LG," %d %.17g",k,yy[k]/m);for(int i:to)fprintf(LG," %d",i);fputc('\n',LG);}
  // value of the multipliers y: total<0 proves that the state is empty
  D eval(const St&s,const D*yy){int n=s.k;for(int i=0;i<n;i++)Gx[i]=Gy[i]=0;D tot=0;for(int k=0;k<K;k++){D q=yy[k];if(q<=0)continue;const Row&r=R[k];Gx[r.i]+=q*r.ax;Gy[r.i]+=q*r.ay;Gx[r.j]-=q*r.ax;Gy[r.j]-=q*r.ay;tot-=q*r.c;}for(int i=0;i<n;i++){const Poly&p=s.p[i];D b=-1e300;for(int v=0;v<p.m;v++){D t=Gx[i]*p.x[v]+Gy[i]*p.y[v];b=t>b?t:b;}h[i]=b;tot+=b;}return tot;}
  // cuts from multipliers; false: empty
  bool apply(St&s,const D*yy,D rel,uint64_t&dirty){D tot=eval(s,yy);D sc=0;for(int k=0;k<K;k++)sc+=yy[k];D mg=EPC*(1+sc);if(tot<-mg){wr('Z',yy,{});return false;}vector<int> to;for(int i=0;i<s.k;i++){D g=fabs(Gx[i])+fabs(Gy[i]);if(g<1e-7*sc)continue;int z=half(s.p[i],Gx[i],Gy[i],h[i]-tot-mg,rel);if(z)to.push_back(i);if(z<0){wr('Y',yy,to);return false;}if(z)dirty|=1ull<<i;}if(to.size())wr('Y',yy,to);return true;}
  // primal-dual method for: max t, a.(p_i-p_j) >= c+t, p_i in polygon. Only suggests multipliers.
  int N;D H[(2*MN+1)*(2*MN+1)];D ex_[MN*MV],ey_[MN*MV],eb_[MN*MV];int ei_[MN*MV];int E;D xx[2*MN+1],s_[1200],l_[1200],ds[1200],dl[1200],rc[1200],rh[2*MN+1],dxx[2*MN+1];D tP;
  void chol(){for(int i=0;i<N;i++){D*hi=H+i*N;for(int j=0;j<=i;j++){D*hj=H+j*N;D g=hi[j];for(int k=0;k<j;k++)g-=hi[k]*hj[k];if(i==j)hi[i]=g>1e-250?1/sqrt(g):1e30;else hi[j]=g*hj[j];}}}
  void solv(D*v){for(int i=0;i<N;i++){D g=v[i];D*hi=H+i*N;for(int k=0;k<i;k++)g-=hi[k]*v[k];v[i]=g*hi[i];}for(int i=N-1;i>=0;i--){D*hi=H+i*N;v[i]*=hi[i];D g=v[i];for(int k=0;k<i;k++)v[k]-=g*hi[k];}}
  // 1: proved empty (multipliers in y), 0: not empty by this bound, -1: numerical trouble
  int phase1(const St&s,int maxit=30){lp++;int n=s.k;N=2*n+1;E=0;for(int i=0;i<n;i++){const Poly&p=s.p[i];for(int a=0;a<p.m;a++){int b=(a+1)%p.m;D ux=p.x[b]-p.x[a],uy=p.y[b]-p.y[a],L=sqrt(ux*ux+uy*uy);if(L<1e-13)continue;ex_[E]=uy/L;ey_[E]=-ux/L;eb_[E]=(uy*p.x[a]-ux*p.y[a])/L;ei_[E]=i;E++;}xx[2*i]=p.cx;xx[2*i+1]=p.cy;}
    int M=K+E;D wb=0;for(int i=0;i<n;i++)wb+=s.p[i].r;wb/=n;D t=1e300;for(int k=0;k<K;k++){const Row&r=R[k];D g=r.ax*(xx[2*r.i]-xx[2*r.j])+r.ay*(xx[2*r.i+1]-xx[2*r.j+1])-r.c;s_[k]=g;t=min(t,g/r.e);}t-=.3;for(int k=0;k<K;k++)s_[k]-=t*R[k].e;for(int e=0;e<E;e++){s_[K+e]=eb_[e]-ex_[e]*xx[2*ei_[e]]-ey_[e]*xx[2*ei_[e]+1];if(!(s_[K+e]>1e-14))s_[K+e]=1e-14;}xx[2*n]=t;
    for(int k=0;k<K;k++)l_[k]=1./K/R[k].e;D mu0=0;for(int k=0;k<K;k++)mu0+=s_[k]*l_[k];mu0/=K;for(int e=0;e<E;e++)l_[K+e]=mu0/s_[K+e];
    auto At=[&](const D*v,D*o){for(int i=0;i<N;i++)o[i]=0;for(int k=0;k<K;k++){const Row&r=R[k];D q=v[k];o[2*r.i]-=q*r.ax;o[2*r.i+1]-=q*r.ay;o[2*r.j]+=q*r.ax;o[2*r.j+1]+=q*r.ay;o[2*n]+=q*r.e;}for(int e=0;e<E;e++){D q=v[K+e];o[2*ei_[e]]+=q*ex_[e];o[2*ei_[e]+1]+=q*ey_[e];}};
    for(int its=0;its<maxit;its++){it++;D mu=0;for(int i=0;i<M;i++)mu+=s_[i]*l_[i];D gap=mu;mu/=M;if(!(mu==mu))return -1;
      if(its>=2){D f=eval(s,l_);D sc=0,se=0;for(int k=0;k<K;k++){sc+=l_[k];se+=l_[k]*R[k].e;}if(f<-EPC*(1+sc)*2){memcpy(y,l_,K*sizeof(D));tP=xx[2*n];wr('Z',y,{});return 1;}if(xx[2*n]>0&&f<1.25*xx[2*n]*se+1e-12){memcpy(y,l_,K*sizeof(D));tP=xx[2*n];return 0;}if(gap<1e-13){memcpy(y,l_,K*sizeof(D));tP=xx[2*n];return 0;}}
      D rd[2*MN+1];At(l_,rd);for(int i=0;i<N;i++)rd[i]=(i==2*n?1.:0.)-rd[i];
      memset(H,0,N*N*sizeof(D));for(int k=0;k<K;k++){const Row&r=R[k];D q=l_[k]/s_[k];int a=2*r.i,b=2*r.j;D xx_=q*r.ax*r.ax,xy=q*r.ax*r.ay,yy_=q*r.ay*r.ay;H[a*N+a]+=xx_;H[(a+1)*N+a]+=xy;H[(a+1)*N+a+1]+=yy_;H[b*N+b]+=xx_;H[(b+1)*N+b]+=xy;H[(b+1)*N+b+1]+=yy_;/* i>j */H[a*N+b]-=xx_;H[a*N+b+1]-=xy;H[(a+1)*N+b]-=xy;H[(a+1)*N+b+1]-=yy_;D*z=H+2*n*N;D qe=q*r.e;z[a]-=qe*r.ax;z[a+1]-=qe*r.ay;z[b]+=qe*r.ax;z[b+1]+=qe*r.ay;z[2*n]+=qe*r.e;}
      for(int e=0;e<E;e++){D q=l_[K+e]/s_[K+e];int a=2*ei_[e];H[a*N+a]+=q*ex_[e]*ex_[e];H[(a+1)*N+a]+=q*ex_[e]*ey_[e];H[(a+1)*N+a+1]+=q*ey_[e]*ey_[e];}
      chol();D sg=0;for(int ps=0;ps<2;ps++){for(int i=0;i<M;i++)rc[i]=(sg*mu-(ps?ds[i]*dl[i]:0.))/s_[i]-l_[i];At(rc,rh);for(int i=0;i<N;i++)rh[i]=rd[i]-rh[i];for(int i=0;i<N;i++)dxx[i]=rh[i];solv(dxx);
        for(int k=0;k<K;k++){const Row&r=R[k];ds[k]=r.ax*(dxx[2*r.i]-dxx[2*r.j])+r.ay*(dxx[2*r.i+1]-dxx[2*r.j+1])-r.e*dxx[2*n];}for(int e=0;e<E;e++)ds[K+e]=-ex_[e]*dxx[2*ei_[e]]-ey_[e]*dxx[2*ei_[e]+1];
        D a=1,b=1;for(int i=0;i<M;i++){D z=rc[i]-l_[i]*ds[i]/s_[i];dl[i]=z;if(ds[i]<0)a=min(a,-s_[i]/ds[i]);if(z<0)b=min(b,-l_[i]/z);}
        if(!ps){D m2=0;for(int i=0;i<M;i++)m2+=(s_[i]+a*ds[i])*(l_[i]+b*dl[i]);sg=pow(m2/M/mu,3);}else{a=min(1.,.98*a);b=min(1.,.98*b);for(int i=0;i<N;i++)xx[i]+=a*dxx[i];for(int i=0;i<M;i++){s_[i]+=a*ds[i];l_[i]+=b*dl[i];if(s_[i]<1e-300)s_[i]=1e-300;}}}
    }
    memcpy(y,l_,K*sizeof(D));tP=xx[2*n];return 0;}
  // bound single coordinates with corrections of the multipliers, using the last factorisation
  D act[MN];D wmax(const St&s){D m=0,w=0;for(int i=0;i<s.k;i++)act[i]=0;for(int k=0;k<K;k++){act[R[k].i]+=y[k];act[R[k].j]+=y[k];}for(int i=0;i<s.k;i++)m=max(m,act[i]);for(int i=0;i<s.k;i++){act[i]=act[i]>1e-4*m;if(act[i]>0)w=max(w,s.p[i].r);}return w;}
  bool single(St&s,uint64_t&dirty,D rel){int n=s.k;D wm=wmax(s);D W[400];for(int k=0;k<K;k++)W[k]=l_[k]/s_[k];memcpy(ys,y,K*sizeof(D));D z[400],v[2*MN+1];D bst[400];
    for(int i=0;i<n;i++){if(act[i]==0||s.p[i].r<.1*wm)continue;for(int q=0;q<4;q++){D gx=q==0?1:q==1?-1:0,gy=q==2?1:q==3?-1:0;for(int a=0;a<N;a++)v[a]=0;v[2*i]=gx;v[2*i+1]=gy;solv(v);
        D M=0;for(int k=0;k<K;k++){const Row&r=R[k];z[k]=W[k]*(r.ax*(v[2*r.i]-v[2*r.j])+r.ay*(v[2*r.i+1]-v[2*r.j+1])-r.e*v[2*n]);if(z[k]<0&&ys[k]>0)M=max(M,-z[k]/ys[k]);}
        D best=0,bM=-1;D m0=M;for(int e=0;e<9;e++,m0*=.4){for(int k=0;k<K;k++){D t=m0*ys[k]+z[k];y[k]=t>0?t:0;}D tot=eval(s,y);D sc=0;for(int k=0;k<K;k++)sc+=y[k];if(tot<-EPC*(1+sc)*2){wr('Z',y,{});return false;}D mn=1e300;const Poly&p=s.p[i];for(int a=0;a<p.m;a++)mn=min(mn,Gx[i]*p.x[a]+Gy[i]*p.y[a]);D g=sqrt(Gx[i]*Gx[i]+Gy[i]*Gy[i]);D gain=(h[i]-tot-mn)/(g+1e-300);if(gain>best){best=gain;bM=m0;}else if(best>0&&gain<.5*best)break;}
        if(best>rel*s.p[i].r){for(int k=0;k<K;k++){D t=bM*ys[k]+z[k];y[k]=t>0?t:0;}if(!apply(s,y,rel,dirty))return false;}}}
    memcpy(y,ys,K*sizeof(D));return true;}
  bool known(const St&s){for(auto&z:PB.K){bool all=true;for(auto&p:z.p){bool one=false;for(int i=0;i<s.k&&!one;i++){const Poly&q=s.p[i];if(fabs(q.cx-p.x)>z.r||fabs(q.cy-p.y)>z.r)continue;one=true;for(int a=0;a<q.m;a++)if(fabs(q.x[a]-p.x)>z.r-1e-9||fabs(q.y[a]-p.y)>z.r-1e-9){one=false;break;}}if(!one){all=false;break;}}if(all){if(LG)fprintf(LG,"K %d\n",(int)(&z-&PB.K[0]));return true;}}return false;}
  // true: closed. false: still open, with a branching suggestion
  int bi;D bx,by,bc;
  D size(const St&s){D a=0;for(int i=0;i<s.k;i++)a+=s.p[i].r;return a;}
  int lastlp;
  bool close(St&s,uint64_t dirty,int lprounds){if(!settle(s,dirty)){exP++;return true;}if(known(s)){kn++;return true;}lastlp=-1;
    for(int r=0;r<lprounds;r++){D r0[MN];for(int i=0;i<s.k;i++)r0[i]=s.p[i].r;if(!rows(s)){exP++;return true;}if(!K)break;int z=phase1(s);lastlp=z;if(z==1){exL++;return true;}if(z<0)break;uint64_t di=0;if(!apply(s,y,.01,di)){exL++;return true;}D wm=wmax(s);D ac[MN];memcpy(ac,act,sizeof ac);if(tP<TPS){lps++;if(!single(s,di,.02)){exL++;return true;}}if(di&&!settle(s,di)){exL++;return true;}if(known(s)){kn++;return true;}D lg=0,na=0;for(int i=0;i<s.k;i++)if(ac[i]>0){lg+=log(r0[i]/s.p[i].r);na++;}if(lg<.12*na)break;}
    return false;}
  void choose(const St&s){int n=s.k;D bs=-1;D My[MN][3];memset(My,0,sizeof My);D avg=0;if(lastlp==0){for(int k=0;k<K;k++){const Row&r=R[k];D tx=-r.ay,ty=r.ax;for(int i:{r.i,r.j}){My[i][0]+=y[k]*tx*tx;My[i][1]+=y[k]*tx*ty;My[i][2]+=y[k]*ty*ty;}avg+=2*y[k]/n;}}static const D EPB=getenv("EPB")?atof(getenv("EPB")):1e-6;D eps=lastlp==0?EPB*avg:1;
    static const D cs[8]={1,.9238795325112867,.7071067811865476,.3826834323650898,0,-.3826834323650898,-.7071067811865476,-.9238795325112867},sn[8]={0,.3826834323650898,.7071067811865476,.9238795325112867,1,.9238795325112867,.7071067811865476,.3826834323650898};
    for(int i=0;i<n;i++)for(int q=0;q<8;q++){D a=1e300,b=-1e300;const Poly&p=s.p[i];for(int v=0;v<p.m;v++){D t=cs[q]*p.x[v]+sn[q]*p.y[v];a=min(a,t);b=max(b,t);}D w=b-a,sc=w*w*(My[i][0]*cs[q]*cs[q]+2*My[i][1]*cs[q]*sn[q]+My[i][2]*sn[q]*sn[q]+eps);if(sc>bs){bs=sc;bi=i;bx=cs[q];by=sn[q];bc=.5*(a+b);}}}
};
struct Tile{Poly p;};
vector<Tile> TL;int TM;vector<vector<int>> perm; // perm[h][k]: image of tile k
int HOLES;vector<int> Mx;D TLIM=1e18;chrono::steady_clock::time_point T0;D el(){return chrono::duration<D>(chrono::steady_clock::now()-T0).count();}
int LPR=getenv("LPR")?atoi(getenv("LPR")):8;
bool lexok(const vector<signed char>&s){for(auto&p:perm){ // s[k] in {-1 unknown,0,1}; image set has tile p[k] occupied iff k is
    bool stop=false;for(int q=0;q<TM&&!stop;q++){int k=-1;/* inverse */k=p[q];/* perm holds inverses */int a=s[q],b=s[k];if(a<0||b<0)break;if(a>b)stop=true;else if(a<b)return false;}}return true;}
// depth first search on one state; budget<0: no limit. returns 1 closed, 0 budget used up, 2 feasible point found (only if wanted)
int dig(Work&w,St s0,uint64_t dirty,long budget,bool wantFeas,vector<St>*left=nullptr){vector<St> st;vector<uint64_t> dq;st.push_back(s0);dq.push_back(dirty);long c=0;while(!st.empty()){St s=st.back();uint64_t d=dq.back();st.pop_back();dq.pop_back();w.nodes++;c++;if(budget>=0&&c>budget){return 0;}if(!(w.nodes&255)&&el()>TLIM)return 0;if(w.close(s,d,LPR))continue;
    if(wantFeas&&w.lastlp==0){ // is the midpoint of the linear bound a real solution?
      bool ok=true;int n=s.k;for(int i=0;i<n&&ok;i++){for(int j=0;j<i&&ok;j++){D u=w.xx[2*i]-w.xx[2*j],v=w.xx[2*i+1]-w.xx[2*j+1];ok=u*u+v*v>=DD*DD;}for(auto&q:PB.C)if(hypot(w.xx[2*i]-q.x,w.xx[2*i+1]-q.y)>q.r)ok=false;for(auto&q:PB.O)if(hypot(w.xx[2*i]-q.x,w.xx[2*i+1]-q.y)<q.r)ok=false;for(auto&q:PB.N){D a=min(q.sx*(w.xx[2*i]-q.x),0.),b=min(q.sy*(w.xx[2*i+1]-q.y),0.);if(q.t==0?(a==0&&b==0):a*a+b*b<q.t*q.t)ok=false;}}if(ok)return 2;}
    D wm=0;for(int i=0;i<s.k;i++)wm=max(wm,s.p[i].r);if(wm<1e-7){printf("STUCK");for(int i=0;i<s.k;i++)printf(" %.12f %.12f",s.p[i].cx,s.p[i].cy);puts("");fflush(stdout);return 0;}
    w.choose(s);int i=w.bi;St a=s;a.dep++;s.dep++;if(w.half(a.p[i],w.bx,w.by,w.bc,0)>=0){st.push_back(a);dq.push_back(1ull<<i);}if(w.half(s.p[i],-w.bx,-w.by,-w.bc,0)>=0){st.push_back(s);dq.push_back(1ull<<i);}}
  return 1;}
long combos=0,pre=0,cutsuf=0,cutlex=0,cutprop=0;long PBUD=getenv("PBUD")?atol(getenv("PBUD")):0;vector<pair<St,uint64_t>> LEAF;
long LN=0;void digrec(Work&w,St s,uint64_t d){LN++;if(el()>TLIM){fputs("OPEN\n",LG);fflush(LG);fputs("OPEN time\n",stderr);exit(2);}if(w.close(s,d,LPR)){fputs("X\n",LG);return;}D wm=0;for(int i=0;i<s.k;i++)wm=max(wm,s.p[i].r);if(wm<1e-7){fputs("OPEN\n",LG);fflush(LG);fputs("OPEN stuck\n",stderr);exit(2);}
  w.choose(s);int i=w.bi;D bx=w.bx,by=w.by,bc=w.bc;fprintf(LG,"S %d %.17g %.17g %.17g\n",i,bx,by,bc);St a=s;int z1=w.half(a.p[i],bx,by,bc,0),z2=w.half(s.p[i],-bx,-by,-bc,0);if(z1<0||z2<0){fputs("split failed\n",stderr);exit(3);}digrec(w,a,1ull<<i);digrec(w,s,1ull<<i);}
void walk(Work&w,int pos,const St&s,vector<signed char>&occ,int cnt,int need,int first,bool lex){ // choose the tiles first..TM-1
  if(cnt==need){combos++;if(LG)digrec(w,s,0);else LEAF.push_back({s,0});return;}if(pos==TM)return;if(cnt+Mx[pos]<need){cutsuf++;return;}
  // occupied
  {St t=s;t.p[t.k]=TL[pos].p;t.k++;occ[pos]=1;bool ok=true;if(lex&&!lexok(occ)){ok=false;cutlex++;}if(ok){pre++;// first let the older polygons cut the new one
      Poly&b=t.p[t.k-1];w.li=t.k-1;int z=w.own(b,.003);if(z<0)ok=false;for(int j=0;j<t.k-1&&ok;j++){Poly&a=t.p[j];w.lk='C';w.li=t.k-1;w.lj=j;D u=a.cx-b.cx,v=a.cy-b.cy;D RR=DD+b.r;if(u*u+v*v>=RR*RR)continue;if(w.cut(b,a.x,a.y,a.m,D2M,.003)<0)ok=false;}
      if(ok&&!w.settle(t,1ull<<(t.k-1)))ok=false;if(ok&&t.k>=5&&t.k<need){if(w.close(t,0,2))ok=false;if(ok&&PBUD>0&&dig(w,t,0,PBUD,true)==1)ok=false;}if(!ok)cutprop++;if(LG)fputs(ok?".\n":"X\n",LG);}
   if(ok)walk(w,pos+1,t,occ,cnt+1,need,first,lex);occ[pos]=-1;}
  if(cnt+(pos+1<TM?Mx[pos+1]:0)>=need){occ[pos]=0;if(!lex||lexok(occ))walk(w,pos+1,s,occ,cnt,need,first,lex);else cutlex++;occ[pos]=-1;}}
int main(int c,char**v){ // engine prob tiles seconds [threads] [order]
  if(!PB.load(v[1])){puts("bad problem");return 1;}TLIM=atof(v[3]);int NT=c>4?atoi(v[4]):1;int ord=c>5?atoi(v[5]):0;DD=PB.d;if(getenv("EPD"))EPD=atof(getenv("EPD"));D2M=(DD-EPD)*(DD-EPD);D2A=(DD-.5*EPD)*(DD-.5*EPD)-D2M;T0=chrono::steady_clock::now();
  ifstream f(v[2]);int hs;f>>TM>>hs;vector<int> hh(hs);for(auto&h:hh)f>>h;vector<VP> T(TM);for(auto&z:T){int m;f>>m;z.resize(m);for(auto&p:z)f>>p.x>>p.y;}for(auto&z:T)if(diam2(z)>=DD*DD*(1-1e-9)){puts("tile too large");return 1;}
  Work w;
  // order of the tiles
  vector<D> key(TM);for(int k=0;k<TM;k++){P2 g={0,0};for(auto&p:T[k]){g.x+=p.x/T[k].size();g.y+=p.y/T[k].size();}if(ord==0)key[k]=g.x+.3*g.y;else if(ord==1)key[k]=g.y+.3*g.x;else if(ord==2)key[k]=g.x+1.01*g.y;else if(ord==3)key[k]=-(g.x+1.01*g.y);else if(ord==4)key[k]=-g.x-.3*g.y;else if(ord==5)key[k]=-g.y-.3*g.x;else if(ord==6)key[k]=hypot(g.x-1,g.y-1);else key[k]=-hypot(g.x-1,g.y-1);}
  vector<int> id(TM);for(int i=0;i<TM;i++)id[i]=i;sort(id.begin(),id.end(),[&](int a,int b){return key[a]<key[b];});vector<VP> T2;for(int i:id)T2.push_back(T[i]);T=T2;
  auto cen=[&](const VP&z){P2 g={0,0};for(auto&p:z){g.x+=p.x/z.size();g.y+=p.y/z.size();}return g;};
  for(int h:hh){if(h==0)continue;vector<int> inv(TM,-1);for(int k=0;k<TM;k++){P2 g=PB.S[h](cen(T[k]));int b=-1;// the image must lie inside the other tile, up to rounding
      for(int j=0;j<TM;j++){bool all=true;for(auto&p:T[k]){P2 q=PB.S[h](p);int m=T[j].size();for(int e=0;e<m&&all;e++){P2 a=T[j][e],c=T[j][(e+1)%m];if(cr(a,c,q)<-1e-13)all=false;}if(!all)break;}if(all)b=j;}if(b<0){puts("tiles not symmetric");return 1;}
      inv[b]=k;}perm.push_back(inv);}
  for(auto&z:T){Poly p;VP q=z; // to at most 9 vertices, outwards
    struct Big{};if(q.size()>MV){while(q.size()>9){int m=q.size(),bi=-1;D ba=1e18;P2 bq;for(int i=0;i<m;i++){P2 a=q[(i+m-1)%m],b=q[i],c=q[(i+1)%m],d=q[(i+2)%m];D ux=b.x-a.x,uy=b.y-a.y,vx=c.x-d.x,vy=c.y-d.y,cc=ux*vy-uy*vx;if(fabs(cc)<1e-9)continue;D wx=c.x-b.x,wy=c.y-b.y,t=(wx*vy-wy*vx)/cc,s=(wx*uy-wy*ux)/cc;if(t<0||s<0)continue;P2 g={b.x+t*ux,b.y+t*uy};D ar=fabs(wx*(g.y-b.y)-wy*(g.x-b.x));if(ar<ba){ba=ar;bi=i;bq=g;}}if(bi<0)break;q[bi]=bq;q.erase(q.begin()+(bi+1)%m);}}
    if(q.size()>MV){puts("tile polygon too long");return 1;}p.m=q.size();for(int i=0;i<p.m;i++){p.x[i]=q[i].x;p.y[i]=q[i].y;}w.simplify(p,9);fin(p);TL.push_back({p});}
  St s0;s0.k=0;s0.dep=0;int nfix=0;if(PB.gauge){Poly g;D X=PB.C[0].x+PB.C[0].r,Y=PB.C[0].y;g.m=3;g.x[0]=X-2e-12;g.y[0]=Y-2e-12;g.x[1]=X+4e-12;g.y[1]=Y-2e-12;g.x[2]=X-2e-12;g.y[2]=Y+4e-12;fin(g);s0.p[0]=g;s0.k=1;nfix=1;}
  int need=PB.n-nfix;HOLES=TM-need;
  // upper bounds for the number of points in the last tiles
  Mx.assign(TM+1,0);long rb=getenv("RB")?atol(getenv("RB")):200;for(int k=TM-1;k>0;k--){Mx[k]=Mx[k+1]+1;if(rb<=0||getenv("PROOF"))continue;LEAF.clear();St t=s0;t.p[t.k++]=TL[k].p;vector<signed char> occ(TM,-1);if(!w.settle(t,~0ull>>(64-t.k)))  {Mx[k]=Mx[k+1];continue;}int nd=Mx[k+1]+1;walk(w,k+1,t,occ,1,nd,k,false);bool all=true;long bud=rb;for(auto&L:LEAF){long b0=w.nodes;int r=dig(w,L.first,0,bud,true);bud-=w.nodes-b0;if(r!=1||bud<=0){all=false;break;}}if(all)Mx[k]=Mx[k+1];}
  fprintf(stderr,"suffix bounds:");for(int k=0;k<=TM;k++)fprintf(stderr," %d",Mx[k]);fprintf(stderr," (tiles %d holes %d) %.1fs nodes %ld\n",TM,HOLES,el(),w.nodes);
  Mx[0]=TM;LEAF.clear();if(getenv("PROOF")){LG=stdout;fputs("ORDER",LG);for(int i:id)fprintf(LG," %d",i);fputc('\n',LG);}combos=pre=cutsuf=cutlex=cutprop=0;vector<signed char> occ(TM,-1);walk(w,0,s0,occ,0,need,0,true);fprintf(stderr,"combinations %ld prefixes %ld (suffix %ld, symmetry %ld, distance %ld) %.1fs\n",combos,pre,cutsuf,cutlex,cutprop,el());
  if(LG){fputs("END\n",LG);fflush(LG);fprintf(stderr,"written: %ld combinations, %ld prefixes, %ld boxes, %.1f s\n",combos,pre,LN,el());return 0;}
  // full search, several threads
  vector<pair<St,uint64_t>> Q=LEAF;reverse(Q.begin(),Q.end());mutex mu;atomic<int> busy(0);atomic<bool> bad(false);vector<Work> ws(NT);for(auto&x:ws)x=Work();vector<thread> th;atomic<long> done(0);
  auto run=[&](int id){Work&w=ws[id];vector<St> st;vector<uint64_t> dq;while(!bad){St s;uint64_t d;bool got=false;{lock_guard<mutex> g(mu);if(!Q.empty()){s=Q.back().first;d=Q.back().second;Q.pop_back();busy++;got=true;}}if(!got){if(busy==0)return;this_thread::sleep_for(chrono::microseconds(200));continue;}
      st.push_back(s);dq.push_back(d);while(!st.empty()&&!bad){s=st.back();d=dq.back();st.pop_back();dq.pop_back();w.nodes++;if(!(w.nodes&63)){if(el()>TLIM){bad=true;break;}if(NT>1&&st.size()>1&&Q.size()<(size_t)NT){lock_guard<mutex> g(mu);Q.push_back({st.front(),dq.front()});st.erase(st.begin());dq.erase(dq.begin());}}
        if(w.close(s,d,LPR))continue;D wm=0;for(int i=0;i<s.k;i++)wm=max(wm,s.p[i].r);static long dbg=getenv("DBG")?atol(getenv("DBG")):0;if(dbg&&w.nodes%dbg==0){printf("dep %d tP %.3e lp %d |",s.dep,w.tP,w.lastlp);for(int i=0;i<s.k;i++)printf(" (%.8f %.8f %.1e)",s.p[i].cx,s.p[i].cy,s.p[i].r);puts("");}if(wm<1e-7){lock_guard<mutex> g(mu);printf("STUCK");for(int i=0;i<s.k;i++)printf(" %.12f %.12f",s.p[i].cx,s.p[i].cy);puts("");bad=true;break;}
        w.choose(s);int i=w.bi;St a=s;a.dep++;s.dep++;if(w.half(a.p[i],w.bx,w.by,w.bc,0)>=0){st.push_back(a);dq.push_back(1ull<<i);}if(w.half(s.p[i],-w.bx,-w.by,-w.bc,0)>=0){st.push_back(s);dq.push_back(1ull<<i);}}
      st.clear();dq.clear();busy--;done++;}};
  for(int i=0;i<NT;i++)th.emplace_back(run,i);for(auto&t:th)t.join();Work t;for(auto&x:ws){t.nodes+=x.nodes;t.exP+=x.exP;t.exL+=x.exL;t.kn+=x.kn;t.lp+=x.lp;t.it+=x.it;t.lps+=x.lps;}
  printf("%s %s tiles %d combinations %ld boxes %ld | by distances %ld by linear bound %ld known %ld | LPs %ld (%.1f it) single %ld | %.1f s\n",bad?"OPEN":"PROVED",v[1],TM,combos,t.nodes,t.exP,t.exL,t.kn,t.lp,t.it/(D)max(1l,t.lp),t.lps,el());return bad;}
