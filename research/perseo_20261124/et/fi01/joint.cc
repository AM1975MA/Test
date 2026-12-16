#include <cmath>
#include <cassert>
// Rows are assets. The output follows numpy.triu_indices(n,1).
extern "C" void joint(int n,const double* r,double* X){
  long p=0;
  for(int i=0;i<n;++i)for(int j=i+1;j<n;++j,++p){
    double a=0,b=0; int balance=0,k=0;
    for(int t=0;t<21;++t){
      double u=r[21*i+t]-r[21*j+t];
      if(!std::isfinite(u))continue;
      balance+=(u>0)-(u<0);a+=u;b+=u*u;++k;
    }
    assert(k>=17);
    double sd=std::sqrt(std::fmax(0.,(b-a*a/k)/(k-1)));
    X[6*p+4]=X[6*p]/std::fmax(.001,sd);
    X[6*p+5]=double(balance)/k;
  }
}
