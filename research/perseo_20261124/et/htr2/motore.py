"""Trasformazioni sul motore G3 originale. Nessun parametro di selezione."""
import ctypes as ct,subprocess
from pathlib import Path
src=Path('../ht/rapido.cpp').read_text()
def mod(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
mod('double band,','double band,int delay,double spread,const double *max_pos,')
mod(' M pos,pending,last;', ''' M pos,pending,last;
 int nt=0;
 auto log=[&](int k,int j,int type,double held,double want,double req,double act,double used,double px,int urgent){
  assert(nt<n*64);double *a=countlog+1+10*nt++;
  a[0]=k;a[1]=j;a[2]=type;a[3]=held;a[4]=want;a[5]=req;a[6]=act;a[7]=used;a[8]=px;a[9]=urgent;
 };''')
mod('double v=min(want,floor(fraction*med[row+j]));','''double v=min(want,floor(fraction*med[row+j]));
      if(max_pos)v=min(v,max(0.,max_pos[row+j]-get(pos,j)));''')
mod('op[row+j]>pc[row+j]*1.02','op[row+j]*(1+spread)>pc[row+j]*1.02')
mod('if(qty.count(j))memo.insert(j);pending.erase(j);continue;', '''log(k,j,1,old,want,get(qty,j),0,get(used,j),op[row+j],0);
          if(qty.count(j))memo.insert(j);pending.erase(j);continue;''')
mod('if(delta==0)continue;', '''if(want!=0)log(k,j,want>0?1:2,old,abs(want),want>0?qty[j]:abs(want),abs(delta),get(used,j),op[row+j],urgent.count(j));
      if(delta==0)continue;''')
mod('double px=op[row+j];','double px=op[row+j]*(1.+(delta>0?spread:-spread));')
mod('px=raw*(1.-slip),v=fill(j,pos[j]);','''px=raw*(1.-slip)*(1.-spread),v=delay?0.:fill(j,pos[j]);
      log(k,j,3,pos[j],pos[j],pos[j],v,get(used,j),raw,0);''')
mod('countlog[k]=pos.size();','countlog[0]=nt;')
dest=Path('privati');(dest/'stress.cpp').write_text(src)
subprocess.run('g++ -O3 -ffp-contract=off -std=c++17 -fPIC -shared privati/stress.cpp -o privati/stress.so'.split(),check=True)
engine=ct.CDLL('./privati/stress.so').run
engine.argtypes=[ct.c_int]*4+[ct.c_double]*4+[ct.c_int,ct.c_double,ct.c_void_p]+[ct.c_void_p]*23
engine.restype=ct.c_int
