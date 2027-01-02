// problem file, region pieces, basic polygon tools (double). Shared by cover.cpp and engine.cpp
#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <random>
#include <chrono>
#include <map>
#include <set>
#include <unordered_map>
#include <cstdint>
using namespace std; typedef double D;
struct P2{D x,y;}; typedef vector<P2> VP;
struct HP{D a,b,c;}; struct DC{D x,y,r;}; struct NO{D x,y;int sx,sy;D t;}; struct AF{D a,b,c,d,e,f; P2 operator()(P2 p)const{return {a*p.x+b*p.y+c,d*p.x+e*p.y+f};}};
struct Prob{int n;D d;vector<HP> H;vector<DC> C,O;vector<NO> N;D bb[4];vector<AF> S;int gauge;struct Kn{D r;VP p;};vector<Kn> K;
 bool load(const char*fn){ifstream f(fn);string s;int k;f>>n>>d;f>>s>>k;while(k--){HP h;f>>h.a>>h.b>>h.c;H.push_back(h);}f>>s>>k;while(k--){DC h;f>>h.x>>h.y>>h.r;C.push_back(h);}f>>s>>k;while(k--){DC h;f>>h.x>>h.y>>h.r;O.push_back(h);}f>>s>>k;while(k--){NO h;f>>h.x>>h.y>>h.sx>>h.sy>>h.t;N.push_back(h);}f>>s;for(int i=0;i<4;i++)f>>bb[i];f>>s>>k;while(k--){AF h;f>>h.a>>h.b>>h.c>>h.d>>h.e>>h.f;S.push_back(h);}f>>s>>gauge;f>>s>>k;while(k--){Kn q;int m;f>>q.r>>m;q.p.resize(m);for(auto&p:q.p)f>>p.x>>p.y;K.push_back(q);}return (bool)f;}};
inline D cr(P2 a,P2 b,P2 c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
inline D dd(P2 a,P2 b){return (a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y);}
inline VP clip(const VP&p,D a,D b,D c){ // keep a x+b y+c>=0
  VP o;int m=p.size();for(int i=0;i<m;i++){P2 u=p[i],v=p[(i+1)%m];D s=a*u.x+b*u.y+c,t=a*v.x+b*v.y+c;if(s>=0)o.push_back(u);if((s>0&&t<0)||(s<0&&t>0)){D q=s/(s-t);o.push_back({u.x+q*(v.x-u.x),u.y+q*(v.y-u.y)});}}return o;}
inline VP hull(VP p){sort(p.begin(),p.end(),[](P2 a,P2 b){return a.x<b.x||(a.x==b.x&&a.y<b.y);});int m=p.size();if(m<3)return p;VP h(2*m);int k=0;for(int i=0;i<m;i++){while(k>1&&cr(h[k-2],h[k-1],p[i])<=0)k--;h[k++]=p[i];}for(int i=m-2,t=k+1;i>=0;i--){while(k>=t&&cr(h[k-2],h[k-1],p[i])<=0)k--;h[k++]=p[i];}h.resize(k-1);return h;}
inline D diam2(const VP&p){D m=0;for(size_t i=0;i<p.size();i++)for(size_t j=0;j<i;j++)m=max(m,dd(p[i],p[j]));return m;}
// convex pieces whose union contains the region
inline vector<VP> pieces(const Prob&P,int arcs=64){
  VP b={{P.bb[0],P.bb[1]},{P.bb[2],P.bb[1]},{P.bb[2],P.bb[3]},{P.bb[0],P.bb[3]}};for(auto&h:P.H)b=clip(b,h.a,h.b,h.c);
  for(auto&c:P.C)for(int k=0;k<arcs;k++){D t=2*M_PI*(k+.5)/arcs;b=clip(b,-cos(t),-sin(t),c.x*cos(t)+c.y*sin(t)+c.r);}
  vector<VP> o={b};
  for(auto&c:P.O){vector<VP> q;for(auto&p:o)for(int k=0;k<arcs/2;k++){D t0=2*M_PI*k/(arcs/2),t1=2*M_PI*(k+1)/(arcs/2),tm=.5*(t0+t1);VP z=clip(p,-sin(t0),cos(t0),c.x*sin(t0)-c.y*cos(t0));if(z.size())z=clip(z,sin(t1),-cos(t1),-c.x*sin(t1)+c.y*cos(t1));if(z.size()){D r=c.r*cos(.5*(t1-t0));z=clip(z,cos(tm),sin(tm),-c.x*cos(tm)-c.y*sin(tm)-r);}if(z.size()>2)q.push_back(z);}o=q;}
  for(auto&c:P.N){vector<VP> q;for(auto&p:o){VP z=clip(p,-c.sx,0,c.sx*c.x-c.t);if(z.size()>2)q.push_back(z);VP y=clip(p,c.sx,0,-c.sx*c.x+c.t);if(y.size()>2){VP w=clip(y,0,-c.sy,c.sy*c.y-c.t);if(w.size()>2)q.push_back(w);if(c.t>0){VP u=clip(y,0,c.sy,-c.sy*c.y+c.t);if(u.size()>2){u=clip(u,-c.sx,-c.sy,c.sx*c.x+c.sy*c.y-c.t);if(u.size()>2)q.push_back(u);}}}}o=q;}
  return o;}
