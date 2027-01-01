#include <cmath>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
// EM deterministico per campioni pesati. Componenti diagonali in coordinate PCA,
// varianza condivisa per le soglie. Restituisce media, varianza e peso.
extern "C" double fit(int n,int d,int k,int shared,double *x,double *wt,double *out){
  double best=-INFINITY,total=accumulate(wt,wt+n,0.);
  vector<int> idx(n); iota(idx.begin(),idx.end(),0);
  for(int seed=0;seed<(k==1?1:2);seed++){
    vector<double> m(k*d),v(k*d,1),p(k,1./k),mass(k),s(k*d),s2(k*d),q(k),b(k),iv(k*d);
    int ax=seed%d;
    sort(idx.begin(),idx.end(),[&](int a,int b){return x[a*d+ax]<x[b*d+ax];});
    double cur=0.;int a=0;
    for(int h=0;h<k;h++){
      double z=(h+.5)/k;
      if(d==1&&seed) z=1-(1-z)*(1-z);
      while(a<n-1 && cur+wt[idx[a]]<z*total)cur+=wt[idx[a++]];
      for(int j=0;j<d;j++)m[h*d+j]=x[idx[a]*d+j];
    }
    double prev=-INFINITY;
    for(int it=0;it<=120;it++){
      double ll=0.;
      fill(mass.begin(),mass.end(),0.);fill(s.begin(),s.end(),0.);fill(s2.begin(),s2.end(),0.);
      for(int h=0;h<k;h++){
        b[h]=log(max(1.e-30,p[h]));
        for(int j=h*d;j<(h+1)*d;j++){iv[j]=.5/v[j];b[h]-=.5*log(6.283185307179586*v[j]);}
      }
      for(int i=0;i<n;i++){
        double mx=-INFINITY;
        for(int h=0;h<k;h++){
          double sc=b[h];
          for(int j=0;j<d;j++){double a=x[i*d+j]-m[h*d+j];sc-=iv[h*d+j]*a*a;}
          q[h]=sc;mx=max(sc,mx);
        }
        double sm=0.;for(int h=0;h<k;h++){q[h]=exp(q[h]-mx);sm+=q[h];}
        ll+=wt[i]*(mx+log(sm));
        for(int h=0;h<k;h++){
          double r=q[h]*wt[i]/sm;mass[h]+=r;
          for(int j=0;j<d;j++){double a=x[i*d+j];s[h*d+j]+=r*a;s2[h*d+j]+=r*a*a;}
        }
      }
      if(*min_element(mass.begin(),mass.end())<d+1.)break;
      if(it==120 || fabs(ll-prev)<1.e-7*(1.+fabs(ll))){
        if(ll>best){best=ll;copy(m.begin(),m.end(),out);copy(v.begin(),v.end(),out+k*d);copy(p.begin(),p.end(),out+2*k*d);}
        break;
      }
      prev=ll;double vs=0.;
      for(int h=0;h<k;h++){
        p[h]=mass[h]/total;
        for(int j=h*d;j<(h+1)*d;j++){
          m[j]=s[j]/mass[h];v[j]=max(1e-4,s2[j]/mass[h]-m[j]*m[j]);vs+=p[h]*v[j]/d;
        }
      }
      if(shared)fill(v.begin(),v.end(),vs);
    }
  }
  return best;
}
