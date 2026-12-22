// Contabilità indipendente. Nessun collegamento al broker.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cmath>
#include <map>
#pragma pack(push,1)
struct Trade { uint16_t k,id; double q,x,c; uint8_t stop; };
#pragma pack(pop)
static_assert(sizeof(Trade)==29);
extern "C" int audit(int D,int N,int s,int fixed,int L,int a,int b,
 const uint8_t* valid,const double* open,const double* low,const double* pc,const double* dist,
 const uint8_t* observed,const Trade* book,const double* nav,const int16_t* actions,double* out) {
 std::map<int,double> qty;
 std::vector<bool> pending(N,false);
 double balance=10000;
 int p=0,lag=s/2;
 for (int k=0;k<D;k++){
   double value=balance;
   for (auto [j,n] : qty) value+=n*open[k*N+j];
   out[0]=std::max(out[0],std::abs(value-nav[k]));
   if(!(value>0 && std::isfinite(value) && std::abs(value-nav[k])<1e-6))return 1;
   bool any=false;
   while(p<L && book[p].k==k){
     any=true;
     auto f=book[p++];
     if(k<lag||k>=D-1 || f.id>=N-2 || !valid[f.id] || f.stop>1 || !observed[k*N+f.id])return 2;
     int j=f.id,idx=k*N+j;
     double px=open[idx],vol=std::abs(f.q*f.x);
     if(f.stop){
       double threshold=pc[idx]*(1-(fixed?.055:dist[idx-lag*N]));
       if(!(f.q<0 && (px<=threshold||(low[idx]>0 && low[idx]<=threshold))))return 3;
       px=std::min(px,threshold)*(s==3?.999:1.);
     }
     double cost=1+vol*((s%2)?.003:.0015);
     if(!(px>0 && std::abs(px-f.x)<1.e-10*px && std::abs(cost-f.c)<1.e-8))return 4;
     out[1]=std::max(out[1],std::abs(px-f.x)/px);
     out[2]=std::max(out[2],std::abs(cost-f.c));
     balance-=f.q*f.x+f.c;
     qty[j]+=f.q;
     if(qty[j]<-1.e-7 || (f.stop&&std::abs(qty[j])>1.e-7))return 5;
     if(std::abs(qty[j])<1.e-10)qty.erase(j);
     if(k>=a){
       out[3]++;out[4]+=f.stop;out[5]+=f.c;out[6]+=vol/nav[k];
       if(f.q>0 && pending[j])out[7]++;
     }
     pending[j]=f.stop;
     if(k>=b){
       out[8]++;out[9]+=f.stop;out[10]+=f.c;out[11]+=vol/nav[k];
     }
   }
   if(balance < -1e-6)return 6;
   if(actions[k] && any)out[12]++;
   if(k>=lag && k<D-1){
     for(auto [j,n]:qty){
       int idx=k*N+j;
       if(n>1e-7 && observed[idx]){
         double th=pc[idx]*(1.-(fixed?.055:dist[idx-lag*N]));
         if(open[idx]<=th||(low[idx]>0 && low[idx]<=th))return 7;
       }
     }
   }
 }
 return p==L ? 0 : 8;
}
