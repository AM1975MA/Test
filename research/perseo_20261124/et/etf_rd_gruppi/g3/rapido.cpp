// Seconda implementazione del conto E/J di F13. Tutti gli importi in valuta locale.
#include <map>
#include <set>
#include <algorithm>
#include <vector>
#include <cmath>
#include <cassert>
using namespace std;
using M=map<int,double>; using V=vector<int>;
struct Gate {int first,end; double level; int at;};
using Gates=map<int,Gate>;
inline double get(const M& a,int j){auto i=a.find(j);return i==a.end()?0:i->second;}
inline V keys(const M& a){V v;for(auto p:a)v.push_back(p.first);return v;}
extern "C" int run(int n,int N,int bm,int lag,double fraction,double rate,double slip,double band,
 const double* op,const double* lo,const double* pc,const unsigned char* obs,const double* conf,
 const double* med,const double* div,const double* vol,const double* gap,const double* ud,
 const double* un,const double* recovery,const double* rule,const int* ids,const double* w,
 const double* mode,const double* dist,const double* cap,const double* shock,const double* quote,
 double* nav,double* fillout,double* countlog){
 M pos,pending,last;Gates gates,watch;set<int> urgent,memo;V order;
 double cash=10000,acc=0,last_f=-1,last_cash=0;bool force=false;int cd=0,num=0;
 constexpr double eps=1.e-12;
 for(int k=0;k<n;k++){
   int h=k-lag, row=k*N;
   double val=0,dv=0;
   for(int j:order){val+=pos[j]*op[row+j];dv+=pos[j]*div[row+j];}
   acc+=dv;nav[k]=cash+val+acc;
   if(k==n-1||h<0)continue;
   M tar;
   for(int i=0;i<2;i++){int j=ids[2*h+i];double x=w[2*h+i];if(j<N&&x>0)tar[j]+=x;}
   double mass=0;for(auto p:tar)mass+=p.second;
   double plan=max(0.,1.-mass);bool systemic=false;
   if(shock[h]&&h>0&&(ud[h-1]>=.70||un[h-1]>=.75)){
      double pg=0;for(auto p:tar)pg+=p.second*gap[(h-1)*N+p.first];
      systemic=(pg<=-.032&&ud[h-1]>=.70)||(pg<=-.044&&un[h-1]>=.75);
   }
   if(rule[h]==1&&cd&&!systemic&&recovery[h])cd=0;
   double f=1;
   if(systemic){f=.25;cd=3;}else if(cd){f=rule[h]==2?(4-cd)*.25:.25;cd--;}
   f=min(f,cap[h]);bool excluded=false;
   auto mature=[&](Gate g,int j){
      for(int t=max({g.first,g.at+lag+2,lag+3});t<=k;t++)
         if(conf[(t-3-lag)*N+j]>=g.level)return true;
      return false;
   };
   double wh=quote[2*h],wi=quote[2*h+1];V check=keys(tar);
   if(wi>0&&gates.count(bm)&&!tar.count(bm))check.push_back(bm);
   for(int j:check)if(gates.count(j)){
      Gate g=gates[j];
      if(!urgent.count(j)&&(k>=g.end||mature(g,j)))gates.erase(j);
      else if(tar.count(j)){tar.erase(j);excluded=true;}
   }
   if(excluded){
     mass=0;for(auto p:tar)mass+=p.second;mass+=plan;
     if(mass>0){for(auto &p:tar)p.second/=mass;plan/=mass;}f*=mass;
   }
   int protect=-1;
   if(wh<1.||wi>0){
      for(int j:keys(tar)){tar[j]=tar[j]*wh*f;if(tar[j]<=0)tar.erase(j);}
      if(wi>0&&!gates.count(bm)&&!urgent.count(bm)){
         if(!tar.count(bm))protect=bm;tar[bm]+=wi;
      }
      f=1;mass=0;for(auto p:tar)mass+=p.second;plan=max(0.,1.-mass);
   }
   bool reb=force||abs(f-last_f)>eps||abs(plan-last_cash)>eps;
   for(auto p:last)if(abs(p.second-get(tar,p.first))>eps)reb=true;
   for(auto p:tar)if(abs(p.second-get(last,p.first))>eps)reb=true;
   for(auto it=watch.begin();it!=watch.end();){
      int j=it->first;Gate g=it->second;
      if(!pos.count(j)||k>=g.end||mature(g,j))it=watch.erase(it);else ++it;
   }
   M used;set<int> opened;
   auto fill=[&](int j,double q){
     int l=row+j;if(!obs[l])return 0.;
     double a=med[l]>0?max(0.,floor(fraction*med[l])-used[j]):0.;
     double b=vol[l]>0?max(0.,floor(fraction*vol[l])-used[j]):0.;
     return (q>0?1.:-1.)*min({abs(q),a,b});
   };
   M target=tar;for(auto p:pos)target.emplace(p.first,0);
   if(reb||!memo.empty())for(auto p:target){
     if(!(isfinite(pc[row+p.first])&&pc[row+p.first]>0)){force=true;reb=false;memo.clear();break;}
   }
   double prev=0;for(int j:order)prev+=pos[j]*pc[row+j];prev+=cash;
   if(reb){
      for(auto &p:target)p.second=floor(.95*prev*(get(tar,p.first)*f)/pc[row+p.first]);
      pending.clear();for(int j:urgent)target[j]=0;force=false;last=tar;last_f=f;last_cash=plan;
      for(auto &p:target){int j=p.first;double old=get(pos,j);
        if(old>0&&p.second>0&&p.second!=old&&abs(p.second-old)*pc[row+j]<prev*band)p.second=old;}
   }else{
      target=pending;
      for(int j:memo)if(!urgent.count(j)&&tar.count(j)&&pc[row+j]>0){
        double amt=floor(.95*prev*(tar[j]*f)/pc[row+j]),old=get(pos,j);
        if(amt>old&&!(old>0&&(amt-old)*pc[row+j]<prev*band))target[j]=amt;
      }
   }
   memo.clear();
   for(int j:keys(target))if(target[j]>get(pos,j)&&watch.count(j)){target.erase(j);memo.insert(j);}
   M requests,c,qty;
   for(auto p:target){
      int j=p.first;double want=p.second-get(pos,j);
      if(want<=0)continue;
      if(!(med[row+j]>0&&pc[row+j]>0)){memo.insert(j);continue;}
      double v=min(want,floor(fraction*med[row+j]));
      if(v<=0){memo.insert(j);continue;}
      requests[j]=v;c[j]=pc[row+j]*1.02*(1+rate);
   }
   double budget=cash;
   if(!requests.empty()){
      mass=0;for(auto p:requests)mass+=p.second*c[p.first];
      double ratio=min(1.,max(0.,(budget-requests.size())/mass));
      for(auto p:requests){int j=p.first;double v=floor(p.second*ratio);
         if(v){budget-=1+v*c[j];qty[j]=v;}}
      if(ratio<1.){
        auto v=keys(requests);
        stable_sort(v.begin(),v.end(),[&](int x,int y){return requests[x]*ratio-get(qty,x)>requests[y]*ratio-get(qty,y);});
        for(int j:v){double extra=c[j]+(!qty.count(j));if(get(qty,j)<requests[j]&&extra<=budget){qty[j]+=1;budget-=extra;}}
      }
      for(auto p:requests)if(get(qty,p.first)<p.second)force=true;
      assert(budget>=-1.e-6);
   }
   auto save=[&](int j,double q,double px,int stop){
      assert(num<n*16);double fee=1.+abs(q*px)*rate;
      double* r=fillout+6*num++;r[0]=k;r[1]=j;r[2]=q;r[3]=px;r[4]=fee;r[5]=stop;
      if(stop)cash+=-q*px-fee;else cash-=q*px+fee;
      assert(cash>=-1.e-6);
   };
   auto drop=[&](int j){pos.erase(j);order.erase(find(order.begin(),order.end(),j));};
   auto seq=keys(target);
   stable_sort(seq.begin(),seq.end(),[&](int x,int y){return (target[x]>get(pos,x))<(target[y]>get(pos,y));});
   for(int j:seq){
      double old=get(pos,j),want=target[j]-old,delta;
      if(want>0){
        if(!qty.count(j)||!obs[row+j]||op[row+j]>pc[row+j]*1.02){
          if(qty.count(j))memo.insert(j);pending.erase(j);continue;}
        delta=fill(j,qty[j]);
        if(delta<qty[j]||qty[j]<want)memo.insert(j);
      }else delta=fill(j,want);
      if(delta!=want){if(want<0)pending[j]=target[j];}else pending.erase(j);
      if(delta==0)continue;
      double px=op[row+j];
      if(delta>0&&old==0){opened.insert(j);order.push_back(j);watch.erase(j);}
      if(urgent.count(j))px*=1.-slip;
      used[j]+=abs(delta);save(j,delta,px,0);
      if(old+delta>0)pos[j]=old+delta;
      else{drop(j);if(urgent.erase(j))force=true;}
   }
   for(int j:keys(pos)){
      int l=row+j;
      if(j==protect||!obs[l]||urgent.count(j))continue;
      double ref=opened.count(j)?op[l]:pc[l],barrier=ref*(1.-dist[h*N+j]);
      auto touched=[&](double b){return op[l]<=b||(lo[l]>0&&lo[l]<=b);};
      if(!touched(barrier)){
        if(opened.count(j)){
           double before=pc[l],ob=before*(1.-dist[h*N+j]);
           if(touched(ob)){double raw=min(op[l],ob);bool deep=raw<=.92*before;
              watch[j]={k+(deep?4:2),k+(deep?7:4),.5*(before+raw),k};}
        }continue;
      }
      double raw=min(op[l],barrier),px=raw*(1.-slip),v=fill(j,pos[j]);
      if(v>0){save(j,-v,px,1);pos[j]-=v;}
      if(pos[j]>0){urgent.insert(j);pending[j]=0;}
      else {drop(j);pending.erase(j);}
      force=true;if(mode[h]==0)cd=3;
      bool deep=raw<=.92*ref;
      gates[j]={k+(deep?4:2),k+(deep?7:4),.5*(ref+raw),k};
   }
   countlog[k]=pos.size();
 }
 return num;
}
