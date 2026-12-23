"""Diagnosi complementare. Regola di EQ11 per le sedute anomale e ripartenza su 66 mesi."""
from fattori import *
import zipfile
a=dict(np.load(T/'barre.npz'))
days=pd.DatetimeIndex(np.load(T/'prices_TR.npz')['dates'])
op,close=a['raw'][:,:,0],a['raw'][:,:,3]
last=pd.DataFrame(np.where(close>0,close,np.nan)).ffill(limit=20).shift().values
ratio=np.divide((np.isfinite(last)&(op>0)&(op!=last)).sum(1),np.isfinite(last).sum(1),out=np.ones(len(days)),where=np.isfinite(last).sum(1)>0)
stop=ratio<.10
print(days[stop],flush=True)
assert list(days[stop].strftime('%Y-%m-%d'))==['2023-12-04','2023-12-05','2023-12-06']
code=src('eq12/portafogli.py','def conti(',"if __name__")
code=code[:code.index(' exec(code,env)')]
code+="""
 env.update(stop=stop)
 pre=code[:code.index('  paths=np.zeros')]
 for label in ('anomale','ripartenza'):
  base=pre
  if label=='anomale':base=base.replace("ok=opening","ok=opening.copy();ok[stop]=False")
  base+="  for j,b in np.ndindex(91,9):\\n   row,nav,f,ac=test(b,j,0,"+("0,n-1" if label=='anomale' else "m[13],m[79]")+",'check')\\n   results.append(row)\\n export(results,'"+label+"')\\nrun()"
  exec(base,env)
"""
exec(code)
rows=[]
for tag in 'AC':
 B=T/tag;R=O/tag
 conti(B,R)
 for lab in ['anomale','ripartenza']:
  f=pd.read_csv(R/(lab+'.csv'))
  for k,g in f.groupby('conto'):
   ref=g[g.modello=='UNICA'].set_index('paniere').cagr
   for m,x in g.groupby('modello'):
    h=x.set_index('paniere');marg=(h.cagr-ref).drop(0)
    rows.append([tag,lab,k,m,h.cagr[0],h.dd[0],h.cagr.drop(0).median(),sum(marg>1e-10),h.volume_zero[0],h.oltre_volume[0]])
pd.DataFrame(rows,columns='ramo controllo conto modello cagr dd mediana vittorie zero oltre'.split()).to_csv(O/'sensibilita.csv',index=False)
