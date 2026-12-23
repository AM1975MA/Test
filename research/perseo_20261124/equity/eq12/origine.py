"""U19. Stima annuale su pannelli di caratteristiche e obiettivi, senza pesi, punteggi o cache."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os,multiprocessing as mp,json
sys.path.insert(0,'u19')
import training19 as u
import scores19 as s
T=Path('tmp12');O=Path('eq12')
# dati di addestramento dal febbraio 2019. I dati precedenti esteri servono solo per i lookback.
p=u.panels()
p={k:v[v.signal_date.ge('2019-02-01')].copy() for k,v in p.items()}
# A ogni gennaio escludere prima tutto il futuro. Fino alla prima stima locale,
# aggregare gli esperti esteri se già disponibili come da U19.
keys=u.KEYS
cutoffs={}
for f in p:
 for m in u.MKT:
  a=p[f];ix=a.market.eq(m)
  ds=pd.DatetimeIndex(np.load(u.DATA/'TR1846_OHLCV.npz')['dates']) if m=='TR' else pd.read_pickle(u.PANELS/f'{m}_OPEN.pkl').index
  h=21 if f=='RETURN' else 63
  for d in a.loc[ix,'signal_date'].unique():
   j=ds.searchsorted(d,side='right')+h
   cutoffs[m,f,d]=ds[j]+pd.Timedelta(days=5) if j<len(ds) else pd.Timestamp.max
 a['due']=[cutoffs[m,f,d] for m,d in zip(a.market,a.signal_date)]
def task(pair):
 m,y=pair;cut=pd.Timestamp(y,1,1);out=T/f'U19_{m}_{y}'
 pp={}
 for f,v in p.items():
  g=v[v.market.eq(m)&(v.signal_date<cut)&(v.due<cut)].copy()
  for h in ([21] if f=='RETURN' else [21,42,63]):
   g=g[g['exit_date_'+str(h)].lt(cut)&np.isfinite(g[f'fwd_ret_{h}'])&np.isfinite(g[f'target_rank_{h}'])]
  g=g[g.groupby(keys[:2]).ticker.transform('size')>=2];assert (g.due<cut).all()
  pp[f]=g
 if min(g.signal_date.nunique() for g in pp.values())<12:return
 # Solo stime locali. Non mantenere i modelli su disco.
 z={k:v[(v.signal_date.dt.year==y)&v.market.eq(m)] for k,v in p.items()}
 r,h=pp['RETURN'],pp['HYBRID'];rp,hp=z['RETURN'],z['HYBRID']
 if rp.empty or hp.empty:return
 env=vars(u).copy();env.update(locals());env.update(train_market=m,year=y,dest=out,tr=pp,ps=z)
 code=Path('u19/training19.py').read_text()
 from textwrap import dedent
 code=dedent(code[code.index('    r=tr['):code.index('    result.to_pickle')])
 code=code.replace('if saved.exists()', 'if False').replace("if kind=='ET' and saved.exists()", "if False").replace(';model.save_model(saved)','').replace("joblib.dump(im,dest/'IMPUTER.joblib');",'')
 code=code[:code.index("        if kind=='ET':joblib.dump")] + code[code.index("    hresult[f'{head}_{kind}_RAW']"):]
 exec(code,env)
 df=env['result'];df.to_csv(str(out)+'.csv.gz',index=False)
 print(m,y,len(r),len(h),len(df),flush=True)
 return [m,y,r.signal_date.min(),r.due.max(),h.due.max(),r.signal_date.nunique(),h.signal_date.nunique(),len(r),len(h),len(df)]
if __name__=='__main__':
 with mp.get_context('fork').Pool(5) as pool:
  rows=pool.map(task,[(m,y) for y in range(2026,2019,-1) for m in ['TR','EU','USA']],chunksize=1)
 pd.DataFrame([x for x in rows if x],columns='area anno inizio fine21 fine63 date21 date63 righe21 righe63 previsioni'.split()).to_csv(O/'origine.csv',index=False)
