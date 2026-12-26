"""Verifiche esplorative predefinite in DIAGNOSI.md dopo l'osservazione della singola data."""
from start import *
from broker import _Fill
import subprocess,ctypes as ct,tempfile
src=Path('et186/lettura.cpp').read_text()
# h può cambiare alla prima seduta del 2024. plan è sostituito da codici per la verifica,
# con alert costantemente nullo e nessuna azione ET186 aggiuntiva.
def patch(old,new):
 global src
 assert src.count(old)==1
 src=src.replace(old,new)
patch('lag=scenario>>1;', 'unused=scenario>>1;')
patch('const int row=k*N, h=k-lag;', 'const int lag=(plan[k]&1), row=k*N, h=k-lag;')
patch('int64_t offset=h*row_stride','int64_t offset=((plan[k]&2)? k : ((plan[k]&4)?std::max(k-1,0):h))*row_stride')
patch('double ref=q.pc, low=q.low;','double ref=q.pc, low=q.low; if ((plan[k]&8) && j==alert[k]) low*=.999;')
patch('const int cand=(h>=cooldown) ? alert[h] : 0;', 'const int cand=0;')
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'diagnosi.cpp';p.write_text(src)
 so=str(p.with_suffix('.so'))
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(p),'-o',so],check=True)
 fn=ct.CDLL(so).run_et186
 fn.argtypes=load6().argtypes;fn.restype=ct.c_int
compute.__globals__['load6']=lambda:fn
ref=np.load(out/'nav.npz')
targets=[];audit=[];annual=[];samples=[];paths={};trades={}
for m in ['TR','USA','EU']:
 z=market(m);n=z.n;days=z.days;ix=np.arange(n);q=z.q
 first=np.where(~days.to_period('M').duplicated())[0];j=first[-35]
 k=days.get_loc('2026-02-02')
 mask=np.zeros(n,'u1')
 plans=dict(base=mask,tutto_1=mask+1,stop_corrente=mask+3,solo_stop=mask+4,da_2024=(ix>=j).astype('u1'))
 alert=np.zeros(n,np.int32)
 if m=='TR':
  b=list(q['tickers']).index('IE00BQQP9G91')
  plans['stop_2feb']=mask+1;plans['stop_2feb'][k]=3
  plans['minimo_2feb']=mask.copy();plans['minimo_2feb'][k]=8;alert[k]=b
  pc=q['PC'][k,b];op=q['O'][k,b];lo=q['L'][k,b]
  for lag in (0,1):
   dist=q['dist'][k-lag,b];level=pc*(1-dist)
   samples.append([lag,pc,op,lo,dist,level,lo-level,1e4*(lo-level)/lo,q['O'][k+1,b]])
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 for key in ['E0414','S11']:
  rec=recipes[key];t=model.path(m,0,rec.typ)
  ids,w=apply(t,pred,rec,output=True)
  code=m+'_'+key+'_'
  for name,plan in plans.items():
   # Nessun avviso di trading. L'indice della perturbazione è letto solo nel test sul minimo.
   _,nav,_,f=compute(z,t,key,0,ids,w,0,alert,plan,buf,arr)
   if name in ['base','tutto_1']:np.testing.assert_array_equal(nav,ref[code+name])
   if name=='da_2024':np.testing.assert_array_equal(nav[:j+1],ref[code+'base'][:j+1])
   if name in ['minimo_2feb','stop_2feb']:np.testing.assert_array_equal(nav[:k+1],ref[code+('base' if name=='minimo_2feb' else 'tutto_1')][:k+1])
   orig=q['dist'];source=np.where(plan&2,ix,np.where(plan&5,np.maximum(ix-1,0),ix))
   try:
    q['dist']=orig[source]
    errors=check(z,key,0,0,f,nav,None)
   finally:q['dist']=orig
   paths[code+name]=nav;trades[code+name]=f
   v=nav[j:];y=(days[-1]-days[j]).days/365.2425
   targets.append([m,key,name,100*((v[-1]/v[0])**(1/y)-1),100*(1-v/np.maximum.accumulate(v)).max(),v[0],v[-1],100*(nav[k+1]/nav[k]-1),int(f['stop'][f['day']==k].sum()),errors[1]])
   for year in range(2020,2027):
    a=first[12*(year-2020)];e=first[min(82,12*(year-2019))]
    annual.append([m,key,name,year,days[a].date(),days[e].date(),100*(nav[e]/nav[a]-1)])
for nm,rows,cols in [('diagnosi',targets,'area modello prova CAGR DD partenza arrivo rendimento_2feb stop_2feb err_NAV'),('anno',annual,'area modello prova anno inizio fine rendimento'),('barriera',samples,'lag PC open low dist barriera margine margine_pb apertura_dopo')]:
 pd.DataFrame(rows,columns=cols.split()).to_csv(out/(nm+'.csv'),index=False,float_format='%.12g')
np.savez_compressed(out/'nav_extra.npz',**paths)
np.savez_compressed(out/'ordini_extra.npz',**trades)
