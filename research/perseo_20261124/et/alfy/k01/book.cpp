#include <bits/stdc++.h>
#include <zlib.h>
using namespace std;
struct Obs {string t,row;};
int main(int argc,char** argv){
 if(argc!=2) return 1;
 auto f=gzopen(argv[1],"rb");if(!f)return 2;
 gzbuffer(f,262144);
 array<string,6> cuts={"09:30:00.000000000","09:30:10.000000000","09:30:30.000000000","09:31:00.000000000","09:32:00.000000000","09:35:00.000000000"};
 map<string,array<Obs,6>> last;char row[4096];long n=0;
 while(gzgets(f,row,sizeof(row))){
  if(strncmp(row,"140,",4))continue;
  auto p=strchr(row+4,','); if(!p||strlen(p)<23||p[19]!=',')return 3;
  string_view st(p+1,18);++n;
  if(st>cuts[5])continue;
  int i=0;while(st>cuts[i])++i;
  char *a=p+20,*b=strchr(a,',');if(!b)return 4;
  auto &o=last[string(a,b)][i];
  if(o.t<=st){o.t=st;o.row=row;}
 }
 if(!gzeof(f)||gzclose(f)!=Z_OK)return 5;
 for(auto &kv:last){
  Obs o;
  for(int i=0;i<6;i++){auto &a=kv.second[i]; if(a.t!="")o=a;
   if(o.t!="")cout<<cuts[i].substr(0,8)<<","<<o.row;}
 }
 cerr<<argv[1]<<" "<<n<<" "<<last.size()<<endl;
}
