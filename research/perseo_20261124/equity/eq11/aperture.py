"""EQ11. Diagnosi separata, aperture su tutto il catalogo con prezzi nominali."""
import numpy as np,pandas as pd,zipfile
from pathlib import Path
src=Path('eq11');tmp=Path('tmp11')
cal=pd.DatetimeIndex(np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')['dates'])
days=pd.DatetimeIndex(np.load('tmp/prices_TR.npz')['dates'])
cal=cal[cal<=days[-1]];i=cal.get_loc(days[0]);assert cal[i:].equals(days)
catalog=pd.read_csv(tmp/'copertura.csv')
a=np.zeros(len(cal),int);b=a.copy()
with zipfile.ZipFile(next(Path('archive').glob('OLC108*.zip'))) as arc:
 for s in catalog[catalog.nominale].symbol:
  df=pd.read_csv(arc.open('OLC108/data/prices/'+s+'.csv.gz'),compression='gzip',usecols=['date','open','close'],parse_dates=['date'],index_col='date').reindex(cal)
  last=df.close.where(df.close>0).ffill(limit=20).shift()
  a+=last.notna().values
  b+=(last.notna()&(df.open>0)&(df.open!=last)).values
ratio=b[i:]/a[i:]
flags=pd.DataFrame(dict(data=days,attivi=a[i:],diversi=b[i:],quota=ratio,fermo=ratio<.1))
flags.to_csv(src/'disponibilita.csv',index=False)
print(flags[flags.fermo].to_string(index=False),flush=True)
base=(src/'conti.py').read_text().split('  paths=np.zeros')[0]
base=base.replace('ok=opening','ok=opening.copy();ok[flags.fermo.to_numpy()]=False')
base+="""
  for j,b in np.ndindex(91,9):
   row,nav,f,ac=test(b,j,0,0,n-1,'check')
   results.append(row)
 export(results,'diagnosi')
run()
"""
exec(base)
main=pd.read_csv(src/'conti.csv').query("scenario=='base'")
diag=pd.read_csv(src/'diagnosi.csv')
out=[]
for (name,tag),g in diag.groupby(['conto','modello']):
 x=main[(main.conto==name)&(main.modello==tag)]
 ref=diag[(diag.conto==name)&(diag.modello=='UNICA')]
 assert np.array_equal(g.paniere,x.paniere) and np.array_equal(g.paniere,ref.paniere)
 h=g.iloc[-1];delta=g.cagr.values-x.cagr.values
 out.append([name,tag,h.cagr,h.dd,delta[-1],h.dd-x.iloc[-1].dd,g.cagr.iloc[:-1].median(),(g.cagr.values[:-1]>ref.cagr.values[:-1]+1e-10).sum(),h.volume_zero,h.oltre_volume,g.volume_zero.sum(),g.oltre_volume.sum()])
res=pd.DataFrame(out,columns='conto modello cagr dd delta_cagr delta_dd med_cagr vince volume_zero oltre_volume zero_totale oltre_totale'.split())
res.to_csv(src/'sensibilita.csv',index=False,float_format='%.12g')
print(res.round(5).to_string(index=False))
