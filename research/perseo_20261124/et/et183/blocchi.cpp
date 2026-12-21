#include <algorithm>
extern "C" void resample(int B,int N,int R,const int* seq,const double* t,double* out) {
#pragma omp parallel for schedule(static) num_threads(6)
 for(int i=0;i<B;i++)for(int j=0;j<R;j++){
  double v=1.,hi=1.,ratio=1.;
  for(int m=0;m<N;m++){
   const double* z=t+4*(j*N+seq[i*N+m]);
   ratio=std::min(std::min(ratio,z[3]),v*z[2]/hi);
   hi=std::max(hi,v*z[1]);
   v*=z[0];
  }
  out[(i*R+j)*2]=v;out[(i*R+j)*2+1]=1.-ratio;
 }
}
