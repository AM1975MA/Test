from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path[:0]=['eq08','.']
from prova.rettifiche import carica
from etf import snapshot
from regole import peak
T=Path('tmp11');O=Path('eq11')
eq=np.testing.assert_array_equal
q=np.load('tmp/prices_TR.npz');z=np.load('tmp201/piani_TR.npz');a=carica('TR')
days=pd.DatetimeIndex(q['dates']);hist=pd.DatetimeIndex(a['dates'])
ix=hist.get_loc(days[0]);end=ix+len(days);hist=hist[:end];eq(hist[ix:],days)
names=q['tickers'][:-2];bm=list(names).index(q['bm'].item())
C=a['close'][:end];obs=np.isfinite(C);cl=pd.DataFrame(C).ffill().values
E=np.ones(len(days));bench=cl[:,bm]
for k in range(len(days)):
 h=k+ix
 r=np.diff(np.log(bench[h-127:h]));u=r[-21:].std(ddof=1);v=r.std(ddof=1)
 E[k]=min(1.,.5*(u/v)**2) if np.isfinite(u+v) and v>0 else .5
m=np.flatnonzero(~days.to_period('M').duplicated())
assert len(m)==83 and m[-1]==len(days)-1 and m[48]==1021
orig=pd.read_csv('et12/dati/piani.csv').query("market=='TR' and date<'2026-11-02'").reset_index(drop=True)
eq(days[z['ix']].strftime('%Y-%m-%d'),orig.date)
assert (orig.known<orig.date).all() and (orig.prior.dropna()<orig.date[orig.prior.notna()]).all()
rank=pd.concat([pd.read_csv(x) for x in sorted(Path('inputs/Perseo_F29/frozen/project/u76/results/TR').glob('CANDIDATI_*.csv.gz'))])
assert (rank.known<rank.date).all() and (rank.score_date<rank.date).all()
t=z['ix'].searchsorted(m[:-1]);assert pd.isna(orig.a[0]);t[0]=1
plans=np.maximum(m[:-1]+1,z['ix'][t]);assert (days[plans].to_period('M')==days[m[:-1]].to_period('M')).all()
D=np.load('tmp201/coppie_TR_0.npz')['D'][:91];pairs=D[:,t,:2].astype(np.int64)
masks=np.vstack([np.ones(len(names),bool),np.load('tmp/mask_TR.npy')])[z['r'][:91]]
assert (masks[np.arange(91)[:,None,None],pairs]).all() and (pairs[:,:,0]!=pairs[:,:,1]).all()
old=np.load('tmp10/segnali.npz')
eq(masks,old['masks']);eq(plans[48:],old['plans']);eq(pairs[:,48:],old['picks']);eq(E[m[48]-1:],old['E'][m[48]-1:])
W=np.empty((4,91,82,2));prev=hist.searchsorted('2019-12-01')
rows=[]
for j,k in enumerate(plans):
 h=ix+k
 fri=pd.date_range(hist[prev]+pd.Timedelta(days=1),hist[h-1]-pd.Timedelta(days=1),freq='W-FRI')
 wk=hist[:h].searchsorted(fri,side='right')-1
 stamps=np.r_[np.unique(wk[(wk>prev)&(wk<h-1)]),h-1]
 assert len(stamps)>=3 and max(stamps)<h and stamps[0]>=126
 tape=np.stack([snapshot(cl[u-126:u+1],obs[u-126:u+1],bm)[0] for u in stamps])
 xx=tape[:,pairs[:,j],:]
 H=peak(xx[:,:,:,1:].mean((2,3)));A=(1-.75*peak(tape[:,0,2]))*(1-.375*peak(xx[:,:,:,1].mean(2)))
 target=np.stack([1-.75*H,A,1-.375*H,1-.75*E[k]*H])
 W[:,:,j]=target[:,:,None]/2
 rows.append([days[k],days[k-1],orig.known[t[j]],len(stamps)-1,hist[stamps[0]],E[k],*target[:,90]])
 prev=h-1
 if j%12==11:print('mesi',j+1,flush=True)
np.testing.assert_allclose(W[:,:,48:],old['weights'],rtol=0,atol=1e-14)
W[:,:,48:]=old['weights']
pd.DataFrame(rows,columns=['piano','ultimo_dato','coppia_nota','settimane','prima_lettura','lambda','D3','EQ08_A','EQ09_B','EQ09_E']).to_csv(O/'piani.csv',index=False,float_format='%.12g')
np.savez_compressed(T/'segnali.npz',picks=pairs,weights=W,plans=plans,E=E,masks=masks,m=m)
print('OK',sum(i[3] for i in rows),'letture settimanali',len(plans),'piani')
