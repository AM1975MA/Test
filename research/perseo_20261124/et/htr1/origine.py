from pathlib import Path
import numpy as np,pandas as pd,zipfile,io,hashlib
a=Path('origin');u=a/'inputs/Perseo_F29/frozen/project';zdir=Path('../verify/ETF');out=Path('risultati')
def load(p):return pd.read_csv(p)
o=load(u/'u90/risultati/ORDINI_TR.csv.gz')
marg=[]
for method in ['U75','MOMENTUM_2020']:
 x=load(a/f'W09/TR_{method}.csv').query("date<'2026-11-02'")
 y=o[(o.method==method)&(o.bps==15)&(o.lag==0)&(o.date<'2026-11-02')]
 key=['date','ticker','kind']
 x,y=(v.set_index(key).sort_index() for v in [x,y])
 assert x.index.equals(y.index)
 v=(x[['price','fee','signed_notional']]-y[['price','fee','signed_notional']]).abs()
 assert v.notna().all().all() and v.max().max()<1.e-7
 marg.append(dict(metodo=method,righe=len(x),dal=x.index[0][0],al=x.index[-1][0],oltre_tolleranza=(v.max(axis=1)>1.e-7).sum(),scarto_max=v.max().max()))
pd.DataFrame(marg).to_csv(out/'u90.csv',index=False)
q=load('f04/tempi/cronologia.csv')
e=load(a/'et12/dati/piani.csv');f=load('privato/piani_ricalibrati.csv')
rows=[]
for m in ('TR','USA','EU'):
 t=q[q.area==m].copy();p=e[(e.market==m)&(e.date<'2026-11-02')].reset_index(drop=True);v=f[(f.market==m)&(f.date<'2026-11-02')].reset_index(drop=True)
 assert np.array_equal(p.date,t.data) and np.array_equal(p.a.notna(),t.attiva)
 assert (p.known<p.date).all() and (t.ultimo_input<t.data).all() and (t.ultima_seduta_U76<t.data).all()
 fs=(p[['a','b']].fillna('')!=v[['a','b']].fillna('')).any(axis=1)
 rows.append(dict(area=m,formazioni=len(p),attive=t.attiva.sum(),input_anteriore=(t.ultimo_input<t.data).sum(),ricevuta=t.ricevuta_completa.sum(),cambi_F7=p.changed.sum(),primo_F7=p.date[p.changed].min(),cambi_calendario=fs.sum(),primo_calendario=p.date[fs].min()))
pd.DataFrame(rows).to_csv(out/'date.csv',index=False)
for n in ['u109_f7','filiera','s11','locali']:
 assert (a/f'nuovi/{n}.csv').read_bytes()==Path(f'f03/dati/{n}.csv').read_bytes(),n
r=load(a/'nuovi/u76.csv')
pd.testing.assert_frame_equal(r,load('f03/dati/u76.csv').query("area!='USA'").reset_index(drop=True))
print(marg,rows)
