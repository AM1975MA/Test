#include <cmath>
#include <algorithm>
#include <array>
struct Term {double value,signsum;};
// costruzione per fusione dei due elenchi gia' ordinati dopo ogni nuovo segno
static void terms(const double* v,int n,Term* a,Term* tmp){
    a[0]={0.,0.};int len=1;
    for(int k=0;k<n;++k){
        int i=0,j=0;
        for(int p=0;p<2*len;++p){
            if(j==len || (i<len && a[i].value+v[k] <= a[j].value-v[k])){
                tmp[p]={a[i].value+v[k],a[i].signsum+1.}; ++i;
            }else{
                tmp[p]={a[j].value-v[k],a[j].signsum-1.}; ++j;
            }
        }
        len*=2; std::copy(tmp,tmp+len,a);
    }
}
static double solve(const double* v,int n){
    Term a[1024],b[2048],tmp[2048];
    int l=n/2,m=n-l;
    terms(v,l,a,tmp);terms(v+l,m,b,tmp);
    int j=(1<<m)-1;
    double s0=0,s1=0,s2=0,t0=0,t1=0,t2=0,all=0.;
    for(int i=0;i<(1<<l);i++){
        const double x=a[i].value;
        while(j>=0 && b[j].value+x>0){
            const double y=b[j].value,w=b[j].signsum;
            s0+=1.;s1+=y;s2+=y*y;t0+=w;t1+=w*y;t2+=w*y*y;--j;
        }
        all+=a[i].signsum*((s0*x+2*s1)*x+s2)+((t0*x+2*t1)*x+t2);
    }
    // Per simmetria la semisomma negativa da' lo stesso contributo
    return 2*all/(1<<n);
}
extern "C" void project(const double* x, int n,int rows,double* output){
    if(n<1||n>21)return;
    #pragma omp parallel for schedule(static) num_threads(6) if(rows>=512)
    for(int i=0;i<rows;i++)output[i]=solve(x+n*i,n);
}
