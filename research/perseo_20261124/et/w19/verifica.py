"""Controlli separati sulle date, dati ammessi, regressioni trimestrali e scelte."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,glob
from concurrent.futures import ProcessPoolExecutor
P=Path('W19/privato');W=P.parent
groups=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
M=['USA','EU','TR']
keys=[k[:-4] for k in np.load('W10/TR_obiettivi.npz').files if k.endswith('_ids')]
with np.load(P/'universi.npz') as u:U={k:u[k] for k in u}
tags=[k.split('_')[-1] for k in U if k.startswith('FULL_TR_')]
quarter=range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3)
def s11(dat):
 # Ricostruzione alternativa con QR/SVD e sole etichette già mature.
 error=0;tested=0
 for k in quarter:
  src=dat[(dat[:,10]<k)&np.isfinite(dat[:,:12]).all(1),:12].copy()
  assert (src[:,9]<k).all()
  ids=(dat[:,9]>=k)&(dat[:,9]<k+3)&np.isfinite(dat[:,:6]).all(1)
  valid=dat[ids,:6]
  w=np.zeros(len(src))
  for j in range(3):
   use=src[:,11]==j;mon,ix,cnt=np.unique(src[use,9],return_counts=True,return_inverse=True)
   assert len(mon)>=12
   w[use]=1/(3*len(mon)*cnt[ix])
  xx=src[:,:6];yy=src[:,6:8];mu=w@xx
  sig=np.sqrt(w@((xx-mu)**2));sig[sig<1e-10]=1.
  x=np.clip((xx-mu)/sig,-3,3);q=np.clip((valid-mu)/sig,-3,3)
  a=w@x;y=w@yy
  beta=np.linalg.lstsq(np.vstack([(x-a)*np.sqrt(w[:,None]),np.eye(6)]),np.vstack([(yy-y)*np.sqrt(w[:,None]),np.zeros((6,2))]),rcond=None)[0]
  yhat=y+(q-a)@beta;yhat[:,0]=np.clip(yhat[:,0],0,1)
  err=abs(dat[ids,12:]-yhat).max(initial=0);assert err<1e-10
  error=max(error,err);tested+=ids.sum()
 return error,tested
def single(g):
 answer=[];attrib=[];t123=[];by=[]
 for tag in tags:
  d=P/'ris'/g;pr=np.load(d/('s11_'+tag+'.npy'));err,nt=s11(pr)
  ref=np.load(d/'s11_B.npy')
  for j,m in enumerate(M):
   if tag!='B':
    # Il fit ausiliario impiega gli stessi segmenti locali, altri mercati invariati.
    assert (ref[:,9:12]==pr[:,9:12]).all()
   keep=U[f'{g}_{m}_{tag}']
   with np.load(P/'piani'/g/(m+'_'+tag+'.npz')) as plans:
    rt=plans['timing'];h=rt[:,0];gap=h-rt[:,1]
    assert (gap>=5).all() and (rt[:,2]>=12).all() and np.all(np.diff(h)>0)
    assert keep[plans['pair']].all() and keep[plans['six']].all()
    assert (plans['I']==mo[m][:-1][-len(h):]+1).all()
    assert np.all(np.isin(rt[:,1]-21,hist[m]))
    assert np.all((rt[:,0]-plans['I'])==offset[m])
    for typ in ['D','NO_CLUSTER','M']:
     assert np.r_[keep,True,True][plans[typ][0,:,:2].astype(int)].all()
   f=m+'_'+tag+'.npz'
   with np.load(d/f) as main:
    assert np.r_[keep,True,True][main['target_ids'][:,mo[m][27]:-1]].all()
    basev={k:main[k] for k in keys}
    for path in (['ris','isolato'] if tag!='B' else ['ris']):
     with np.load(P/path/g/f) as z:
      cuts=z['cuts'];scores=z['scores'];ch=z['ch'];ix=z['mo']
      assert scores.shape==(34,4,13) and ch.shape==(4,34)
      assert (cuts==mo[m][47:81]).all() and (cuts<mo[m][48:82]-5).all()
      gv=scores[:,0]-np.maximum(0,np.log((1-scores[:,1,:1])/(1-scores[:,1])))
      assert np.allclose(gv,scores[:,2],rtol=0,atol=1.e-12)
      for l,v in enumerate([gv,scores[:,0],scores[:,3],gv[:,:9]]):
       assert (v[np.arange(34),ch[l]]>=v.max(1)-1.01e-12).all()
       if l==2:
        best=np.where(v>=v.max(1,keepdims=True)-1e-12,gv,-np.inf)
        assert np.all(best[np.arange(34),ch[l]]>=best.max(1)-1.01e-12)
      for name in z.files:
       if name.endswith('_ord'):assert keep[z[name]['id']].all()
      v=np.array([z[k] if k=='H_S11' else basev[k] for k in keys])
      fwd=np.diff(np.log(v[:,ix]),axis=1)
      orig=np.diff(np.log(z['G'][ix]))
      chosen=fwd[ch[0],np.arange(34)]
      days=(dates[m][-1]-dates[m][mo[m][48]]).days
      def annual(y):return 100*np.expm1(y*365.2425/days)
      w=ch[0];chg=np.r_[False,w[1:]!=w[:-1]]
      attr=[path,g,m,tag,int(chg.sum()),int((w>=9).sum()),annual(chosen.sum()),annual(orig.sum()),annual(orig.sum())-annual(chosen.sum()),100*(orig-chosen).sum(),100*(orig-chosen)[chg].sum(),annual(fwd.sum(1).min()),int(orig.sum()<fwd.sum(1).min()-1e-10),int((orig.sum()<0) and (fwd.sum(1).min()>0))]
      attrib.append(attr)
      if path=='isolato' and tag=='X123' and g=='FULL' and m=='TR':
       for j0,h0 in enumerate(w):
        t123.append([str(dates[m][mo[m][48+j0]].date()),str(dates[m][cuts[j0]].date()),keys[h0],int(chg[j0]),100*np.expm1(chosen[j0]),100*np.expm1(orig[j0]),100*(orig[j0]-chosen[j0]),z['G'][ix[j0+1]]])
      by.append([path,g,m,tag,z['prefix'].item(),(mo[m][48:82]-cuts).min(),len(z['G_ord'])])
   answer.append([g,m,tag,len(h),min(gap),rt[:,2].min(),err,nt if j==0 else 0])
 return answer,attrib,t123,by
if __name__=='__main__':
 mo={};hist={};dates={};offset={};indicators=[]
 p=pd.read_csv('D2/et12/dati/piani.csv')
 for m in M:
  with np.load(f'W16/{m}_ris.npz') as f:mo[m]=f['mo'];dates[m]=pd.DatetimeIndex(f['dates'])
  d=dates[m];raw=pd.DatetimeIndex(np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz')['dates'])
  offset[m]=raw.get_loc(d[0]);hist[m]=mo[m][:-1]+1+offset[m]
  pl=p[(p.market==m)&(p.date<'2026-11-02')];assert (pl.known<pl.date).all() and (pl.prior.fillna('')<pl.date).all()
  a=pd.concat([pd.read_csv(x) for x in sorted(glob.glob('D2/inputs/Perseo_F29/frozen/project/u76/results/'+m+'/CANDIDATI_*.csv.gz'))])
  if m=='EU':
   eu=pd.read_csv('D2/inputs/Perseo_F29/results/calendar_eu.csv.gz')
   a=pd.concat([eu,a[~a.date.isin(eu.date)]],ignore_index=True)
  nm=pd.read_csv(P/'settori.csv').query("market==@m").ticker
  use=a[a.eligible&a['rank'].notna()&a.ticker.isin(nm)&(a.date>='2022-01-01')&(a.date<'2026-11-01')].copy()
  dt=use.date.str[:7].map(pl.groupby(pl.date.str[:7]).date.min())
  for label in ('known','score_date','last_local_session'):
   if label in use:
    present=use[label].notna()
    assert (use.loc[present,label]<dt[present]).all(),(m,label)
  assert (use[['known','score_date','last_local_session'] if m=='EU' else ['known','score_date']].notna().any(axis=1)).all()
  indicators.append([m,len(pl),len(use)])
 print('Piani ed eleggibili U76',indicators,flush=True)
 with ProcessPoolExecutor(max_workers=5) as pool:out=list(pool.map(single,groups))
 for i,(name,cols) in enumerate([('tempi','gruppo area scenario fit gap gruppi maxErroreS11 predizioniS11'),('scomposizione','prova gruppo area scenario cambi mesiH CAGR_innesto CAGR_effettivo residuo_pp residuo_log residuo_cambi_log min13 sotto_minimo negativo13'),('T123_mesi','decisione taglio modello cambio singolo conto delta_log saldo'),('prefissi','prova gruppo area scenario prefissi distanza ordiniG')]):
  a=pd.DataFrame(sum([x[i] for x in out],[]),columns=cols.split())
  a.to_csv((W if i==2 else P)/(name+'.csv'),index=False,float_format='%.12g')
  if i==0:print('Ridge',a.fit.sum(),'distanza',a.gap.min(),'min gruppi',a.gruppi.min(),'S11',a.predizioniS11.sum(),'errore massimo',a.maxErroreS11.max())
  if i==1:print(a.query("gruppo=='FULL' and scenario=='X123' and area=='TR'").to_string(index=False))
  if i==3:print('Prefissi',a.prefissi.sum(),'intervallo',a.distanza.min(),'scelte',len(a)*34*4)

