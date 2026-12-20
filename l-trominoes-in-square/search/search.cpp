// Heuristic search for equal L-trominoes in a square. GNU C++17.
// This code generates candidates and does not prove optimality.
// See README.md in the parent folder for examples and the exact checks.
#include <bits/stdc++.h>
using namespace std;
using ll=long long;
constexpr double g=M_SQRT2,c=g/2,eps=1e-8;
int k,target;
double S;
const int N=16,D=N*2+1;
// Number of cells still available to the lower-left and upper-right
// staircases, indexed by the integer diagonal d = i - j.
struct Allowed{
 unsigned char l[D]{},r[D]{};
 void full(){for(int d=-k+1;d<k;d++)l[d+N]=r[d+N]=k-abs(d);}
 int loss(int a,int b)const{
  int n=0;for(int d=a;d<b;d++)n+=max(0,k-abs(d)-l[d+N]-r[d+N]);return n;
 }
 Allowed operator&(const Allowed&o)const{
  Allowed t;
  for(int j=0;j<D;j++)t.l[j]=min(l[j],o.l[j]),t.r[j]=min(r[j],o.r[j]);
  return t;
 }
};
ll nodes,leaves,solns;
string fname;
ofstream out;
int high=-100;
using Bits=unsigned __int128;
struct hash128 {size_t operator()(Bits b)const{return size_t(b)*0x9e3779b97f4a7c15ull ^ size_t(b>>64);}};
vector<pair<Bits,int>>pieces[150];unordered_map<Bits,int,hash128> cachemiss;
int bit(int x,int y){int h=x+y;return h*(h+1)/2+x;}
// Store every whole L on the axis-aligned grid. Highest occupied bit
// selects the branching cell in the recursive corner tiling.
void mkpieces(){
 for(int i=0;i<k-1;i++)for(int j=0;j<k-1;j++)for(int q=0;q<4;q++){
  Bits b=0;
  for(int a=0;a<2;a++)for(int f=0;f<2;f++)if(a!=(q==0||q==3)||f!=(q==0||q==1)){
   int p=bit(i+a,j+f);if(p<128)b|=Bits(1)<<p;
  }
  if(__builtin_popcountll(b)+__builtin_popcountll(b>>64)!=3)continue;
  int p=b>>64?64+63-__builtin_clzll(b>>64):63-__builtin_clzll(b);
  pieces[p].push_back({b,((i+1)*100+(j+1))*10+q});
 }
}
int tile(Bits b,int skips,vector<int>&t){
 if(!b)return true;
 auto it=cachemiss.find(b);
 if(it!=cachemiss.end()&&it->second>=skips)return false;
 int p=b>>64?127-__builtin_clzll(b>>64):63-__builtin_clzll(b);
 for(auto [piece,q]:pieces[p])if((b&piece)==piece && tile(b^piece,skips,t)){t.push_back(q);return 1;}
 if(skips&&tile(b^(Bits(1)<<p),skips-1,t))return 1;
 cachemiss[b]=skips;return 0;
}
// Try a single L or a small rectangle already tiled by Ls. Use u=x+y
// and v=x-y to separate successive parts of the diagonal band.
struct Placement{double x,y,q;};
struct Point{double u,v;};
struct Module{vector<Point> p; vector<Placement> pieces;double vmin=1e9,vmax=-1e9,umin=1e9,umax=-1e9,xmin=1e9,xmax=-1e9,ymin=1e9,ymax=-1e9;};
struct Opt{int start,end,score,m;double u,v;Allowed ok;};
vector<Module> mods;
double step;
int idxhi;
int edg[5000],ub[5000];
vector<Opt> opts[5000];
long long np=0,nq=0;
void build(double angle,int type){
 Module m;
 double cs=cos(angle*M_PI/180),sn=sin(angle*M_PI/180);
 auto push=[&](double x,double y){
  double X=x*cs-y*sn,Y=x*sn+y*cs;
  m.p.push_back({X+Y,X-Y});
  m.xmin=min(m.xmin,X);m.xmax=max(m.xmax,X);m.ymin=min(m.ymin,Y);m.ymax=max(m.ymax,Y);
  m.umin=min(m.umin,X+Y);m.umax=max(m.umax,X+Y);m.vmin=min(m.vmin,X-Y);m.vmax=max(m.vmax,X-Y);
 };
 if(type==0){
  push(-1,-1);push(1,-1);push(1,0);push(0,0);push(0,1);push(-1,1);
  m.pieces.push_back({0,0,angle});
 }else{
  int X=(type==1?3:type==2?2:4),Y=(type==1?2:3);
  push(-X*.5,-Y*.5);push(X*.5,-Y*.5);push(X*.5,Y*.5);push(-X*.5,Y*.5);
  auto insert=[&](double a,double b,int q){m.pieces.push_back({cs*a-sn*b,sn*a+cs*b,angle+q*90});};
  if(X==3){insert(-.5,0,0);insert(.5,0,2);}
  else for(int i=1;i<X;i+=2){insert(i-X*.5,-.5,1);insert(i-X*.5,.5,3);}
 }
 mods.push_back(m);
}
struct Hash{size_t operator()(const string&s)const noexcept{return hash<string>{}(s);}};
int inv, tiltstep;
// Sample v, then move in u up to a corner contact. For an edge of a
// polygon, the minimum of u + |v-d| occurs at a vertex or where v=d.
// This gives the two staircase profiles without a polygon library.
void possibilities(){
 for(int a=0;a<idxhi;a++){
  unordered_map<string,int,Hash> seen;
  for(int m=0;m<int(mods.size());m++){
   const Module &r=mods[m];double v=-S+step*a-r.vmin;
   int end=a+int(ceil((r.vmax-r.vmin-1e-8)/step));
   if(end>idxhi)continue;
   double lo=max({-2*r.xmin-v,-2*r.ymin+v,S-2.8-(r.umax+r.umin)*.5});
   double hi=min({2*(S-r.xmax)-v,2*(S-r.ymax)+v,S+2.8-(r.umax+r.umin)*.5});
   if(lo>hi+eps)continue;
   double left[D],right[D];
   vector<double> list={lo};
   for(int d=1-k;d<k;d++){
    double l=1e8,h=1e8;
    for(int z=0,j=r.p.size()-1;z<(int)r.p.size();j=z++){
     auto p=r.p[z];auto q=r.p[j];
     double vv=v+p.v-d,v2=v+q.v-d;
     l=min(l,p.u+abs(vv));h=min(h,-p.u+abs(vv));
     if(vv*v2<0){
      double t=(p.u*v2-q.u*vv)/(v2-vv);
      l=min(l,t);h=min(h,-t);
     }
    }
    left[d+N]=l-abs(d);right[d+N]=2*S+h-abs(d);
    for(int p=max(1,int(ceil((lo+left[d+N]-eps)*.5)));p<=k-abs(d);p++){
     double u=2*p-left[d+N];if(u>hi+eps)break;list.push_back(u);
    }
   }
   sort(list.begin(),list.end());
   double prev=-1e8;
   for(double u:list){
    if(u<prev+1e-8)continue;
    prev=u;Allowed ac;
    for(int d=1-k;d<k;d++){
     ac.l[d+N]=clamp(int(floor((left[d+N]+u+eps)*.5)),0,k-abs(d));
     ac.r[d+N]=clamp(int(floor((right[d+N]-u+eps)*.5)),0,k-abs(d));
    }
    int w=3*r.pieces.size();
    if(ac.loss(1-k,k)>w+1)continue;
    string key((const char*)&ac,sizeof ac);key.push_back(char(w));
    int score=w-ac.loss(edg[a],edg[end]);
    auto [f,yes]=seen.emplace(key,opts[a].size());
    if(yes){opts[a].push_back({a,end,score,m,u,v,ac});}
    else if(opts[a][f->second].end>end){opts[a][f->second]={a,end,score,m,u,v,ac};}
    np++;
   }
  }
  nq+=opts[a].size();
 }
}
vector<const Opt*> legs;
vector<vector<const Opt*>> jump;
int threshold;
long long limit;
void printpiece(double x,double y,double t){out<<" "<<x<<" "<<y<<" "<<fmod(t+720.,360.);}
// If there are enough cells, try actual corner tilings. Each output
// line is a floating-point seed only. Verify separately before use.
void testend(const Allowed&ac,int w){
 leaves++;
 int na=0,nb=0;
 Bits X=0,Y=0;
 for(int d=-k+1;d<k;d++){
  int a=ac.l[d+N],b=ac.r[d+N];
  if(a+b>k-abs(d)){int e=a+b-(k-abs(d));a-=e/2;b-=(e+1)/2;}
  na+=a;nb+=b;
  for(int i=0;i<a;i++){int p=bit(i+max(d,0),i+max(-d,0));if(p>=128)return;X|=Bits(1)<<p;}
  for(int i=0;i<b;i++){int p=bit(i+max(-d,0),i+max(d,0));if(p>=128)return;Y|=Bits(1)<<p;}
 }
 if(w+na+nb>high){high=w+na+nb;cerr<<" max "<<high<<" ("<<na<<"+"<<nb<<"+"<<w<<") "<<nodes<<endl;}
 if(w/3+na/3+nb/3<target)return;
 vector<int> t1,t2;
 for(int extra=0;extra<=w/3+na/3+nb/3-target;extra++){
  t1.clear();t2.clear();
  if(!tile(X,na%3+3*extra,t1)||!tile(Y,nb%3+3*(w/3+na/3+nb/3-target-extra),t2))continue;
  solns++;
  out<<setprecision(14)<<S<<" "<<target;
  for(int q:t1)printpiece(q/1000,(q/10)%100,90*(q%10));
  for(int q:t2)printpiece(S-q/1000,S-(q/10)%100,180+90*(q%10));
  for(auto p:legs)for(auto [x,y,t]:mods[p->m].pieces)printpiece((p->u+p->v)/2+x,(p->u-p->v)/2+y,t);
  out<<endl;
  if(solns==1)cerr<<"FOUND "<<fname<<" at n="<<target<<" "<<nodes<<endl;
  return;
 }
}
bool done;

// Extend the band in increasing v and prune by suffix estimates.
void solve(int a,const Allowed&ac,int w){
 if(++nodes>=limit||solns>=3000){done=true;return;}
 if(w-ac.loss(1-k,k)>=threshold)testend(ac,w);
 if(a>=idxhi)return;
 int margin=w-threshold-ac.loss(1-k,edg[a]);
 if(margin+ub[a]<0)return;
 for(auto q:jump[a]){
  if(margin+q->score+ub[q->end]<0)break;
  int wt=w+3*mods[q->m].pieces.size();
  Allowed nc=ac&q->ok;
  if(wt-nc.loss(1-k,edg[q->end])+ub[q->end]<threshold)continue;
  legs.push_back(q);solve(q->end,nc,wt);legs.pop_back();
  if(done)return;
 }
}
int main(int argc,char**argv){
 if(argc!=7){
  cerr<<"Usage: search SIDE COUNT DIVISIONS ANGLE_STEP OUTPUT NODE_LIMIT"<<endl;
  return 2;
 }
 S=atof(argv[1]);target=atoi(argv[2]);inv=atoi(argv[3]);tiltstep=atoi(argv[4]);fname=argv[5];limit=atoll(argv[6]);
 if(!(S>=3 && S<13 && target>=3 && target<=50 && inv>=1 && inv<=200 && tiltstep>=1 && tiltstep<=45 && limit>0)){
  cerr<<"Use sides in [3,13), counts 3..50, divisions 1..200, angle steps 1..45 and a positive node limit."<<endl;
  return 2;
 }
 k=floor(S);
 out.open(fname);if(!out){cerr<<"Unable to open output"<<endl;return 2;}mkpieces();step=g/inv;idxhi=(int)floor((2*S+eps)/step);
 for(int i=0;i<=idxhi;i++)edg[i]=max(1-k,min(k,int(ceil(-S+step*i-eps))));
 for(int q=0;q<4;q++)for(int t=0;t<90;t+=tiltstep){
  if(abs(t-45)>30 && t!=0)continue;
  build(t+90*q,0);
  if(q==0&&abs(t-45)<=15){build(t,1);build(t,2);if(t==45)build(t,3);}
 }
 threshold=3*target-k*k;possibilities();
 cerr<<"#modules "<<mods.size()<<" raw "<<np<<" reduced "<<nq<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 // skip any empty interval. Retain the earliest end for an identical clearance profile.
 jump.resize(idxhi+1);
 for(int i=idxhi-1;i>=0;i--){
  unordered_map<string,pair<int,const Opt*>,Hash> best;
  ub[i]=ub[i+1];
  for(int j=i;j<idxhi&&j<=i+int(2.4*inv);j++)for(auto &p:opts[j]){
   string s((const char*)&p.ok,sizeof p.ok);s.push_back(char(mods[p.m].pieces.size()));
   int weight=3*mods[p.m].pieces.size();
   int local=weight-p.ok.loss(edg[i],edg[p.end])+ub[p.end];
   if(local<0)continue;
   auto f=best.find(s);
   if(f==best.end()||f->second.first<local|| (f->second.first==local&&p.end<f->second.second->end))best[s]={local,&p};
   ub[i]=max(ub[i],local);
  }
  for(auto &[s,p]:best)jump[i].push_back(p.second);
  sort(jump[i].begin(),jump[i].end(),[](const Opt*a,const Opt*b){return a->score+ub[a->end]>b->score+ub[b->end];});
 }
 cerr<<"ub="<<ub[0]<<" need="<<threshold<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 Allowed ac;ac.full();solve(0,ac,0);
 cerr<<"nodes "<<nodes<<" leaves "<<leaves<<" solns "<<solns<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
