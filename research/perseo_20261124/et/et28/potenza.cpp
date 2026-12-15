// g++ -O3 -march=native -fopenmp -std=c++17 potenza.cpp -o potenza
#include <bits/stdc++.h>
using namespace std;
constexpr int H=58,B=12000,R=2000;
using row=array<double,9>;
using triple=array<double,3>;
struct stream64{
 uint64_t x;
 uint64_t get(){uint64_t t=(x+=0x9e3779b97f4a7c15ULL); t=(t^(t>>30))*0xbf58476d1ce4e5b9ULL;t=(t^(t>>27))*0x94d049bb133111ebULL;return t^(t>>31);}
 int next(int n){return (__uint128_t(get())*n)>>64;}
};
triple delta(const row &v,int n){
 triple d;
 for(int k=0;k<3;k++)d[k]=exp(v[k+3]*(12./n))-exp(v[k]*(12./n));
 return d;
}
int main(){
 vector<row> pop(H);string l;ifstream f("out/potenza_input.csv");getline(f,l);
 for(int j=0;j<3;j++){
  double u[H],e[H],b[H],m[H],mu=0,avg=0,p=0;
  for(int i=0;i<H;i++){
   getline(f,l);replace(l.begin(),l.end(),',',' ');stringstream s(l);string a,date;
   s>>a>>date>>u[i]>>e[i]>>b[i]>>m[i];assert(s && a==vector<string>({"USA","EU","TR"})[j]);
   mu+=u[i]/H;avg+=(e[i]-u[i])/H;p+=m[i]/H;
  }
  assert(p>0);
  double bump=(log(exp(12*mu)+.01)-12*mu-12*avg)/(12*p);
  double test=0;
  for(int i=0;i<H;i++){pop[i][j]=u[i];pop[i][j+3]=e[i]+m[i]*bump;pop[i][j+6]=b[i];test+=pop[i][j+3]/H;}
  assert(abs(exp(test*12)-exp(mu*12)-.01)<1.e-10);
 }
 cout<<"months,outer,inner,all,usa,eu,tr,MCse,degenerate,all_and_F7,one_sided"<<endl;
 for(int n=24;n<=120;n+=12){
  int passes[R][8]={};
  #pragma omp parallel for schedule(static)
  for(int r=0;r<R;r++){
   stream64 rng{20261212ULL+1000000ULL*n+2ULL*r},inner{20261212ULL+1000000ULL*n+2ULL*r+1};
   row z[120]={},blocks[120]={},tot={};
   for(int i=0;i<n;i+=6){
    int a=rng.next(H);
    for(int h=0;h<6;h++){
     z[i+h]=pop[(a+h)%H];for(int c=0;c<9;c++)tot[c]+=z[i+h][c];
    }
   }
   for(int i=0;i<n;i++)for(int h=0;h<6;h++)for(int c=0;c<6;c++)blocks[i][c]+=z[(i+h)%n][c];
   triple est=delta(tot,n),sum={},ss={};vector<triple> draws(B);
   for(int b=0;b<B;b++){
    row v={};
    for(int i=0;i<n;i+=6){auto &block=blocks[inner.next(n)];for(int c=0;c<6;c++)v[c]+=block[c];}
    draws[b]=delta(v,n);
    for(int j=0;j<3;j++){double d=draws[b][j]-est[j];sum[j]+=d;ss[j]+=d*d;}
   }
   triple sd;bool ok=true;
   for(int j=0;j<3;j++){
    sd[j]=sqrt(max(0.,(ss[j]-sum[j]*sum[j]/B)/(B-1)));
    if(sd[j]<1.e-13)ok=false;
   }
   if(!ok){passes[r][4]=1;continue;}
   vector<double> mx(B),ones(B);
   for(int b=0;b<B;b++){
    double m=0,g=-1.e99;
    for(int j=0;j<3;j++){double a=(draws[b][j]-est[j])/sd[j];m=max(m,abs(a));g=max(g,a);}
    mx[b]=m;ones[b]=g;
   }
   auto quant=[](vector<double> &x){
    int h=11400;nth_element(x.begin(),x.begin()+h,x.end());
    return .95*(*max_element(x.begin(),x.begin()+h))+.05*x[h];
   };
   double q=quant(mx),q1=quant(ones);
   bool pass=true,base=true,one=true;
   for(int j=0;j<3;j++){
    passes[r][j+1]=est[j]-q*sd[j]>.005;pass&=bool(passes[r][j+1]);
    base&=tot[j+3]>=tot[j+6];one&=est[j]-q1*sd[j]>.005;
   }
   passes[r][0]=pass;passes[r][5]=pass&&base;passes[r][6]=one;
  }
  double s[7]={};for(auto &a:passes)for(int j=0;j<7;j++)s[j]+=a[j]/double(R);
  cout<<n<<","<<R<<","<<B<<","<<s[0]<<","<<s[1]<<","<<s[2]<<","<<s[3]<<","<<sqrt(s[0]*(1-s[0])/R)<<","<<s[4]<<","<<s[5]<<","<<s[6]<<endl;
 }
}
