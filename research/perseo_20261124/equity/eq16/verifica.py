from pathlib import Path
import pandas as pd,numpy as np,sys
R=Path('eq16');T=Path('tmp16');F=Path('orig/Perseo_F29/frozen')
h=pd.read_csv(F/'m6/results/pair_forecasts.csv.gz',parse_dates=['date','known','end'])
c=pd.read_pickle('tmp12/rep14/fit')
K=['market','date','a','b'];M=['market','date']; D=['2025-09-03','2026-07-02']
h=h.sort_values(K).reset_index(drop=True);c=c.sort_values(K).reset_index(drop=True)
assert h[K].equals(c[K]) and len(c)==33304 and (h.known<h.date).all() and (h.end>h.date).all()
for k in ['pr','pd','y','dd','anchor','UNION','L','R']:np.testing.assert_allclose(h[k],c[k],atol=2e-13,rtol=0)
err=np.nanmax(abs(h[['pr','pd']]-c[['pr','pd']]))
print('pred',err)
# Rifacimento della matrice active con i coefficienti e le previsioni M4.
r,t=[pd.read_pickle(T/f'results/predictions_{k}_full.pkl') for k in ['return','top']]
keys=M+['ticker'];assert r[keys].equals(t[keys])
cols=[k for k in r if k[:2] in ('D_','M_','W_') and '_H' in k];assert len(cols)==96
ok=r[cols].notna() & t[cols].notna()
ok.index=pd.MultiIndex.from_frame(r[M])
valid=ok.all(axis=1);assert valid.sum()==49548
np.testing.assert_array_equal(valid.groupby(level=[0,1]).all().reindex(pd.MultiIndex.from_frame(h[M])),h.active)
assert c.active.all()
mask=h.groupby(M).agg(active=('active','all'),righe=('a','size'),previsioni=('pr','count')).reset_index()
mask.to_csv(R/'copertura.csv',index=False)
for d in D:
 f=ok.loc[('TR',pd.Timestamp(d))];print(d,f.shape,f.all().sum(),f.columns[~f.all()].tolist()[:2])
print(mask.groupby('market').agg({'active':['count','sum']}))
# Ricalcolo meccanico dei candidati e della calibrazione con gli input di C.
sys.path.insert(0,'eq12')
import scelta as sc
sc.plans,sc.ranks=sc.parentsC()
ss={m:sc.selezione(m) for m in sc.M}
a=pd.concat([sc.proposals(s,c) for s in ss.values()],ignore_index=True)
a=a[a.replica.isin(np.load('tmp12/panieri_id.npy'))].merge(mask[M+['active']],on=M,validate='many_to_one')
a['month']=a.date.dt.to_period('M')
out=[];supp=[]
for b in 'HC':
 x=sc.calibrate(a[a.active] if b=='H' else a)
 x.to_csv(T/f'proposte_{b}.csv',index=False)
 ref=pd.read_csv('orig/Perseo_F29/check/regen/calibration.csv' if b=='H' else 'tmp12/rep14/proposte.csv',parse_dates=['date'])
 ref=ref[ref.kind=='DD0'] if b=='H' else ref[ref.replica==0]
 sub=x[x.replica==0].sort_values(M).reset_index(drop=True);ref=ref.sort_values(M).reset_index(drop=True)
 assert sub[K].equals(ref[K])
 for k in ['mean','prob','pred','cost','net']:np.testing.assert_allclose(sub[k],ref[k],atol=1.e-12,rtol=0)
 for d in D:
  dt=pd.Timestamp(d);v=a[(a.date==dt)&(a.market=='TR')&(a.replica==0)].iloc[0]
  prior=sub[(sub.end<dt.to_period('M').start_time)&sub.net.notna()]
  loc=prior[prior.market=='TR'];p=lambda f:(1+(f.net>0).sum())/(2+len(f))
  bias=(prior.bias.mean()+loc.bias.mean())/2;prob=(p(prior)+p(loc))/2
  eff=b=='C' or v.active
  q=c[(c.market=='TR')&(c.date==dt)&(c.a==v.a)&(c.b==v.b)].iloc[0]
  assert q.known<dt and prior.end.max()<dt.to_period('M').start_time
  out.append([b,d,q.known,q.end,eff,v.a,v.b,q.pr,q.pd,v.cost,v.pred,len(prior),prior.win.sum(),len(loc),loc.win.sum(),prior.end.max(),bias,v.pred+bias,prob,eff and v.pred+bias>0 and prob>.5,v.net])
  if b=='C':
   ext=prior[~prior.active].copy();ext['decisione']=d;supp.append(ext)
   print(d,ext.groupby('market').win.agg(['sum','size']))
   if d==D[-1]:
    def pr(g):return (p(g)+p(g[g.market=='TR']))/2
    print('prob senza settembre TR',pr(prior[~((prior.market=='TR')&(prior.date==D[0]))]))
    print('prob senza extra TR',pr(prior[(prior.market!='TR')|prior.active]),'senza extra estero',pr(prior[(prior.market=='TR')|prior.active]))
x=pd.DataFrame(out,columns='ramo data noto fine attivo isin1 isin2 pr pd costo pred n successi n_TR successi_TR ultimo_esito correzione vantaggio frequenza passa delta_log_netto'.split())
x.to_csv(R/'decisioni.csv',index=False);print(x.to_string(index=False))
pd.concat(supp).to_csv(T/'memoria.csv',index=False)
# Calibrazione per area con filtro storico ripristinato, veti rifatti
sc.ss=ss
for b in ['H','C']:
 sc.proposte=pd.read_csv(T/f'proposte_{b}.csv',parse_dates=['date','end']);sc.proposte.month=pd.PeriodIndex(sc.proposte.month,freq='M')
 sc.B=T/b;sc.B.mkdir(exist_ok=True)
 sc.ss={'TR':sc.selezione('TR')}
 print('guard',b,sc.completa('TR'))
 r=np.load('tmp12/panieri_id.npy')
 for k,n in [('D','D'),('NO_CLUSTER','N')]:
  u=np.load(sc.B/('plans_TR_'+k+'.npz'))['plan'][r]
  ref=np.load('tmp201/coppie_TR_0.npz')[n][:91] if b=='H' else np.load('esecuzione/C/plans_TR_'+k+'.npz')['plan'][r]
  print(b,k,'scambi',ref[:,:,6].sum(),u[:,:,6].sum(),'diversi',np.sum(u[:,:,6]!=ref[:,:,6]),'coppie diverse dove cambia',np.sum(((u[:,:,6]+ref[:,:,6])>0)&(u[:,:,:2]!=ref[:,:,:2]).any(2)))
  assert np.array_equal(u[:,:,6],ref[:,:,6])
  ch=u[:,:,6]>0
  assert np.array_equal(u[ch,:2],ref[ch,:2])
