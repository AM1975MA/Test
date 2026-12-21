// 3 conti, pesi statici, ribilanciamento mensile. Le fotografie di novembre precedono il trasferimento successivo.
#include <algorithm>
#include <cmath>
#include <vector>
extern "C" void grid(int R,int T,int K,int N,const double* levels,const double* weights,const int* ix,const int* cuts,double fee,double* out) {
#pragma omp parallel for schedule(static) num_threads(7)
 for(int r=0;r<R;r++) {
  std::vector<double> rel(3*T);
  for(int m=0;m<N;m++) for(int b=0;b<3;b++){
   auto p=levels+(3*r+b)*T;
   for(int t=ix[m]+1;t<=ix[m+1];t++) rel[3*t+b]=p[t]/p[ix[m]];
  }
  for(int k=0;k<K;k++) {
   double a=weights[3*k],b=weights[3*k+1],c=weights[3*k+2];
   double v=1.,hi=1.,ratio=1.;
   int s=0;
   for(int m=0;m<N;m++) {
    double val=0.,gross=1.;
    for(int t=ix[m]+1;t<=ix[m+1];t++){
     const double* z=&rel[3*t];
     gross=a*z[0]+b*z[1]+c*z[2];
     val=v*gross; hi=std::max(hi,val);ratio=std::min(ratio,val/hi);
    }
    if(m+1==cuts[s]){
     double* h=out+((r*K+k)*4+s)*2;
     h[0]=val;h[1]=1.-ratio;++s;
    }
    if(m+1<N){
     const double* z=&rel[3*ix[m+1]];
     double cost=fee*(a*std::abs(z[0]-gross)+b*std::abs(z[1]-gross)+c*std::abs(z[2]-gross));
     v=val-v*cost;ratio=std::min(ratio,v/hi);
    }
   }
  }
 }
}
