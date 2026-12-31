// Gruppi disgiunti e regressioni sui soli ritorni passati. Nessun input futuro.
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
#include <cassert>
#include <numeric>
using namespace std;
constexpr int K=12,D=65,W=36;
using V=array<double,D>;
double sum(const V& x,int a,int b){return accumulate(x.begin()+a,x.begin()+b,0.);}
double dot(const V& x,const V& y,int n=60){
 double s=0; for(int t=0;t<n;t++)s+=x[t]*y[t];return s;
}
double unit(V& x){double sd=sqrt(dot(x,x));if(sd>1e-10)for(int t=0;t<60;t++)x[t]/=sd;return sd;}
double corr(const V&a,const V&b,int l=0,int u=60,int lag=0){
 // a(t-lag) verso b(t)
 int n=u-l-lag; double m=0,k=0,p=0,q=0,c=0;
 for(int t=l+lag;t<u;t++){double x=a[t-lag],y=b[t];m+=x;k+=y;p+=x*x;q+=y*y;c+=x*y;}
 double d=(p-m*m/n)*(q-k*k/n);
 return d>1e-24?clamp((c-m*k/n)/sqrt(d),-1.,1.):0.;
}
struct Line {int id,f;double adv,act,volat; V r,x;};
struct Group {int n=0,id=-1;V r{},res{};double adv=0,act=0,positive=0,confirm=0,coh=0,volat=0,beta=0,lead=0;};
void spectral(double A[K][K],int k,double& rank,double& first){
 // Jacobi simmetrico
 for(int s=0;s<12;s++){
 double mx=0;
 for(int p=0;p<k;p++)for(int q=p+1;q<k;q++){
   double a=A[p][q];mx=max(mx,abs(a));if(abs(a)<1e-11)continue;
   double th=.5*atan2(2*a,A[q][q]-A[p][p]),c=cos(th),d=sin(th);
   double b=A[p][p],e=A[q][q];A[p][p]=c*c*b-2*c*d*a+d*d*e;A[q][q]=d*d*b+2*c*d*a+c*c*e;
   A[p][q]=A[q][p]=0;
   for(int j=0;j<k;j++)if(j!=p && j!=q){
     double x=A[p][j],y=A[q][j];A[p][j]=A[j][p]=c*x-d*y;A[q][j]=A[j][q]=d*x+c*y;}
 } if(mx<1e-9)break;
 }
 double entropy=0;first=0;for(int i=0;i<k;i++){double p=max(1e-15,A[i][i]/k);entropy-=p*log(p);first=max(p,first);}
 rank=exp(entropy)/k;
}
extern "C" int build(int N,int bm,int nf,const int* family,const unsigned char* inc,const double* R,
                     const double* turn,const double* price,double* out,int* label,int* picked){
 V idx{}; for(int t=0;t<D;t++){idx[t]=R[t*N+bm];if(!isfinite(idx[t]))return 0;}
 vector<int> id(nf,-1);vector<double> adv(nf,0.);
 for(int j=0;j<N;j++)if(inc[j] && family[j]!=family[bm] && price[j]>0){
   int f=family[j];double a=0;
   for(int t=0;t<20;t++)a+=turn[t*N+j];
   if(!(a>adv[f]))continue;
   double mean=0,p=0;
   for(int t=0;t<D;t++){double x=R[t*N+j];mean+=x;p+=x*x;}
   if(!isfinite(mean)||p-mean*mean/D<1e-12)continue;
   id[f]=j;adv[f]=a;
 }
 vector<Line> v; v.reserve(nf);
 for(int f=0;f<nf;f++)if(id[f]>=0){
   Line l{};l.f=f;l.id=id[f];l.adv=adv[f]/20;
   for(int t=0;t<D;t++)l.r[t]=R[t*N+l.id];
   double mean=sum(l.r,0,60)/60;
   for(int t=0;t<60;t++)l.x[t]=l.r[t]-mean;
   l.volat=unit(l.x)/sqrt(60.);
   if(l.volat<1e-9)continue;
   double rec=0;for(int t=20;t<25;t++)rec+=turn[t*N+l.id];
   l.act=clamp(log((rec/5+1)/(l.adv+1)),-4.,4.);v.push_back(l);
 }
 int n=v.size();if(n<9)return 0;
 int k=min(K,max(3,int(sqrt(n/2.0))));
 // Inizializzazione lontana dal centro più vicino. Primo, il più liquido.
 int p=0;for(int i=1;i<n;i++)if(v[i].adv>v[p].adv)p=i;
 vector<double> s(n,-2);vector<int> g(n,-1);V cent[K]{};
 for(int a=0;a<k;a++){
   cent[a]=v[p].x;
   for(int i=0;i<n;i++)s[i]=max(s[i],dot(cent[a],v[i].x));
   p=min_element(s.begin(),s.end())-s.begin();
 }
 int count[K]{};
 for(int it=0;it<10;it++){
   bool change=false;fill_n(count,k,0);
   for(int i=0;i<n;i++){
     double best=-2;int m=0;for(int a=0;a<k;a++){double t=dot(cent[a],v[i].x);if(t>best){best=t;m=a;}}
     change|=m!=g[i];g[i]=m;count[m]++;
   }
   for(int a=0;a<k;a++)cent[a].fill(0);
   for(int i=0;i<n;i++)for(int t=0;t<60;t++)cent[g[i]][t]+=v[i].x[t];
   for(int a=0;a<k;a++)unit(cent[a]);
   if(!change)break;
 }
 // I piccoli gruppi confluiscono nel gruppo più simile. Almeno 3 famiglie per gruppo.
 while(k>1){
   int a=min_element(count,count+k)-count;if(count[a]>=3)break;
   int b=-1;double best=-2;
   for(int j=0;j<k;j++)if(j!=a && count[j]){
     double z=dot(cent[a],cent[j]);if(z>best){best=z;b=j;}}
   assert(b>=0);count[b]+=count[a];cent[b].fill(0);
   for(int i=0;i<n;i++){if(g[i]==a)g[i]=b;if(g[i]==b)for(int t=0;t<60;t++)cent[b][t]+=v[i].x[t];}
   unit(cent[b]);k--;for(int& j:g)if(j==k)j=a;
   cent[a]=cent[k];count[a]=count[k];
 }
 if(k<3)return 0;
 Group z[K]{};
 double allA=0,allB=0;
 for(int i=0;i<n;i++){
   auto &b=z[g[i]];auto &l=v[i];b.n++;
   if(b.id<0||l.adv>b.adv){b.adv=l.adv;b.id=l.id;}
   for(int t=0;t<D;t++)b.r[t]+=l.r[t];
   b.act+=l.act;b.volat+=l.volat;
   int up=sum(l.r,60,65)>sum(idx,60,65);
   b.positive+=up;b.confirm+=(2*up-1)*(l.act>0);
   b.coh+=l.adv;b.lead+=(l.adv+1)*exp(l.act)-1;
   label[l.f]=g[i];picked[l.f]=l.id;
 }
 double M=sum(idx,0,60)/60.,vm=dot(idx,idx)-60*M*M;
 if(vm<1e-12)return 0;
 for(int j=0;j<k;j++){
  auto &b=z[j];for(double& y:b.r)y/=b.n;
  double m=sum(b.r,0,60)/60;b.beta=(dot(b.r,idx)-60*m*M)/vm;
  for(int t=0;t<D;t++)b.res[t]=b.r[t]-m-b.beta*(idx[t]-M);
  b.act/=b.n;b.volat/=b.n;b.positive/=b.n;b.confirm/=b.n;allA+=b.coh;allB+=b.lead;
 }
 double A[K][K]{},er=0,pc=0;
 for(int i=0;i<k;i++)for(int j=0;j<k;j++)A[i][j]=(i==j?1:corr(z[i].r,z[j].r));
 spectral(A,k,er,pc);
 for(int i=0;i<k;i++){
   auto& b=z[i];double* x=out+i*W;
   int d[4]={1,5,21,60};
   for(int j=0;j<4;j++)x[j]=sum(b.r,D-d[j],D)-sum(idx,D-d[j],D);
   x[4]=sqrt(max(0.,dot(b.r,b.r)/60-pow(sum(b.r,0,60)/60,2)));
   x[5]=b.beta;x[6]=log(1+b.adv);x[7]=b.act;x[8]=min(1.,price[b.id]/10000.)+10000./(1+b.adv);
   double own=sum(b.res,60,65),before=sum(b.res,55,60);
   x[13]=b.act*x[1];x[14]=b.lead/max(1.,allB)-b.coh/allA;
   x[17]=b.positive;x[18]=x[4]/(1e-10+b.volat);
   x[19]=er*x[1];x[20]=pc*x[3];
   x[23]=own;x[24]=own-before;
   x[27]=b.confirm;x[28]=own*(b.act-log((1+allB)/(1+allA)));
   for(int j=0;j<k;j++)if(i!=j){
     auto& a=z[j].res;auto& y=b.res;
     double c=corr(a,y),c1=corr(a,y,0,30),c2=corr(a,y,30,60);
     double r=sum(a,60,65),s=a[64];
     double lag=corr(a,y,0,60,1),lag5=corr(a,y,0,60,5);
     double rev=corr(y,a,0,60,1),rev5=corr(y,a,0,60,5);
     x[9]+=c*r;x[10]+=(c2-c1)*r;x[11]+=lag*s;x[12]+=lag5*r;
     x[15]+=min(0.,max(c1,c2))*r;x[16]+=(c1<0&&c2<0);
     x[21]+=(lag-rev)*s;x[22]+=(lag5-rev5)*r;
     double u=corr(a,y,0,30,1),v2=corr(a,y,30,60,1);
     x[25]+=abs(c2-c1);x[26]+=(u*v2>0?lag*s:0);
     x[29]+=rev*s;x[30]+=rev5*r;
   }
   x[31]=b.id;x[32]=b.n;x[33]=er;x[34]=pc;x[35]=b.adv;
 }
 return k;
}
