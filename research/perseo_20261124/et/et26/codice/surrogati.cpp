// Pearson su origini consecutive comuni. Lavorare sugli incrementi evita instabilità dei livelli.
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
using vec=vector<double>;
extern "C" void run(int ns,int n,int first,const double* dx,const int8_t* signs,double* out) {
 #pragma omp parallel for schedule(static)
 for(int b=0;b<ns;b++){
    vec y(n),v(n),e(n),x(n),r(n),a(n),f(n);
    for(int t=1;t<n;t++) y[t]=dx[t]*signs[b*n+t];
    for(int t=20;t<n;t++){
        double q=0;
        for(int j=0;j<20;j++)q+=y[t-j]*(j+1)*(20-j);
        v[t]=q/1540.;
        e[t]=y[t]-v[t-1];
    }
    double mu=0,ss=0;
    for(int t=1;t<n;t++){
        mu+=y[t];ss+=y[t]*y[t];
        if(t>63){mu-=y[t-63];ss-=y[t-63]*y[t-63];}
        if(t>=63){
            double k=sqrt(21./max(1.e-12,(ss-mu*mu/63)/62));
            x[t]=k*v[t];a[t]=k*(v[t]-v[t-5]);
        }
        if(t>=30){
            double z=0,d=0;
            for(int j=t-9;j<=t;j++){z+=e[j]*abs(e[j]);d+=e[j]*e[j];}
            r[t]=z/max(d,1.e-13);
        }
    }
    vec *ax[]={&x,&r,&a};
    int stop=n-21,N=stop-first;
    for(auto w:ax){
        double u=0;
        // da destra a sinistra per lasciare integri i dati della finestra
        for(int t=n-2;t>=n-127;t--)u+=(*w)[t]*(*w)[t];
        for(int t=n-1;t>=first;t--){
            (*w)[t]/=sqrt(max(u/126,1.e-10));
            u+=(*w)[t-127]*(*w)[t-127]-(*w)[t-1]*(*w)[t-1];
        }
    }
    double sx[3]={},den[3]={};
    for(int k=0;k<3;k++){
        double s=0,q=0; auto &u=*ax[k];
        #pragma omp simd reduction(+:s,q)
        for(int t=first;t<stop;t++){s+=u[t];q+=u[t]*u[t];}
        sx[k]=s;den[k]=sqrt(max(0.,q-s*s/N));
    }
    for(int h=1;h<=21;h++){
        double d[9]={},q[4]={},sy[4]={};
        for(int k=0;k<4;k++){
            double s=0,z=0;
            const double *u=k==3?f.data():ax[k]->data()+h;
            if(k==3)for(int t=first;t<stop;t++)f[t]+=y[t+h];
            #pragma omp simd reduction(+:s,z)
            for(int t=first;t<stop;t++){s+=u[t];z+=u[t]*u[t];}
            q[k]=sqrt(max(0.,z-s*s/N));sy[k]=s;
        }
        #pragma omp simd reduction(+:d[:9])
        for(int t=first;t<stop;t++){
            d[0]+=x[t]*r[t+h];d[1]+=x[t]*a[t+h];d[2]+=r[t]*x[t+h];
            d[3]+=r[t]*a[t+h];d[4]+=a[t]*x[t+h];d[5]+=a[t]*r[t+h];
            d[6]+=x[t]*f[t];d[7]+=r[t]*f[t];d[8]+=a[t]*f[t];
        }
        int src[]={0,0,1,1,2,2,0,1,2},dst[]={1,2,0,2,0,1,3,3,3};
        for(int z=0;z<9;z++){
            int i=src[z],j=dst[z];
            out[(b*9+z)*21+h-1]=(d[z]-sx[i]*sy[j]/N)/(den[i]*q[j]);
        }
    }
 }
}
