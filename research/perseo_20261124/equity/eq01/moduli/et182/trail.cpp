// TRAIL_PROFIT come ET12 e ricomposizione ET180. Solo due colonne attive.
#include <cstdint>
#include <cmath>
#include <algorithm>
struct State { int id=-1; double in=0., peak=0.; bool hold=false,visible=false; };
extern "C" void targets(int D,int N,int start,int first,int E,const int64_t* ix,
 const int64_t* names, const double* z,const double* close,const uint8_t* obs,
 const double* width,const uint8_t* recover, const int* digit,
 const uint8_t* flip,const double* scale,int trail,int brakeoff,int policy,int reserve,int64_t* out,double* w) {
 // z = peso F7 favorito, peso confermato, stato, riserva
 State prev[2];int j=0; int a=-1,b=-1; double left=0.,right=0.,factor=1.;
 for(int k=0;k<D;++k){
  if(j<E && ix[j]==k){
   a=names[2*j]; b=names[2*j+1]; bool active=k>=first;
   double base=z[4*j+(policy!=-1)], t=base;
   if(active && policy==1 && t>.500001) t+=(1.-t)*digit[int(z[4*j+2])]*.25;
   if(active && policy==2) t=.5;
   if(active && policy==3) t=z[4*j];
   if(active && policy==4) t=1.;
   if(active && flip[j]) std::swap(a,b);
   factor=policy!=-1 && (k<first||reserve) && z[4*j+3]>.5 ? .5 : 1.;
   if(active) factor*=scale[j];
   left=t;right=1.-t;
   if(right<1e-12) b=N-2;
   ++j;
  }
  bool rev=k%5==0||!((prev[0].id==a && prev[1].id==b)||(prev[0].id==b && prev[1].id==a));
  State now[2]; double val[2]={left,right};
  bool correct=k>=start && trail==2;
  for(int s=0;s<2;s++){
   int id=s?b:a;
   out[2*k+s]=id;State &v=now[s];v.id=id;
   if(id>=N-2||id<0){val[s]=0.;continue;}
   bool seen=k>0 && obs[(k-1)*N+id]; double p=seen?close[(k-1)*N+id]:0.;
   if(prev[0].id==id)v=prev[0];else if(prev[1].id==id)v=prev[1];else v.in=v.peak=p;
   if(seen){
    double span=width[k*N+id];v.peak=std::max(v.peak,p);
    bool broken=v.in>0 && v.peak>=v.in*(1.+span) && p<v.peak*(1.-span);
    if(v.hold){
     if(recover[k*N+id]){v.hold=false;v.in=v.peak=p;}
    }else if(broken)v.hold=true;
    if(correct && rev && v.hold && !v.visible && std::isfinite(span) && !broken)v.hold=false;
   }
   if(rev)v.visible=v.hold;
   if((trail!=0 || k<start) && v.visible && (!correct||v.hold))val[s]=0.;
  }
  if(a<N-2&&b<N-2&&((val[0]>0)!=(val[1]>0))){
   int id=val[0]>0?0:1;val[id]=correct?std::min(val[id],.5):.5;
  }
  for(int l=0;l<2;l++){prev[l]=now[l];w[2*k+l]=val[l]*factor;}
 }
}
