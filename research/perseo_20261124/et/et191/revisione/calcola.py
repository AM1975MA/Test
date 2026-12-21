import numpy as np, pandas as pd
from pathlib import Path
dst=Path(__file__).resolve().parent
src=dst.parent.parent/"tmp190"
markets=['TR','USA','EU']
models=['UNICA','F7','E14','E0013','DIN','UNICA+O_7','E0414','S11']
scenarios=['base','cost','lag','joint']
groups=[('panieri',slice(90)),('catalogo',slice(90,None)),('40',slice(30)),('60',slice(30,60)),('80',slice(60,90))]
pairs=[(i,0) for i in range(1,8)]+[(3,2)]
def streams(m):
 z=np.load(src/f'conti_{m}.npz')
 assert z['labels'].tolist()==models and z['SC'].tolist()==scenarios
 assert z['r'].tolist()==[r for r in range(1,301) if (r-1)%100>=70]+[0]
 val=z['nav']; days=z['giorni'].astype('datetime64[D]');months=z['mesi']
 first=np.unique(days.astype('datetime64[M]'),return_index=True)[1]
 np.testing.assert_array_equal(months,first[days[first]>=np.datetime64('2022-01-03')])
 assert np.all(val>0.) and np.isfinite(val).all()
 np.testing.assert_allclose(np.log(val[...,months[1:]]/val[...,months[:-1]]),z['y'][...,17:75],rtol=0,atol=2.e-13)
 return val,months,z['y']
def ratios(r,periods):
 mu=r.mean(-1);sd=np.std(r,ddof=1,axis=-1);dn=np.sqrt((np.minimum(0.,r)**2).mean(-1))
 with np.errstate(divide='ignore',invalid='ignore'):
  return np.stack((np.where(sd>0,mu*np.sqrt(periods)/sd,np.nan),np.where(dn>0,mu*np.sqrt(periods)/dn,np.nan)),axis=-1)
def sn(x):return np.array([np.nanmedian(x),np.nanpercentile(x,10),np.nanpercentile(x,90)])
def report():
 rows=[];edges=[]
 for m in markets:
  val,months,summary=streams(m)
  for nmonths,fromidx in [(34,24),(58,0)]:
   daily=val[...,months[fromidx]:]
   dd=(1.-daily/np.maximum.accumulate(daily,axis=-1)).max(-1)
   np.testing.assert_allclose(dd,summary[...,10 if nmonths==34 else 1],atol=1.e-13,rtol=0)
   for freq,ret,targets in [('M',val[...,months[fromidx:]],[0.,.02,.04]),('D',daily,[0.])]:
    rr=np.diff(ret,axis=-1)/ret[...,:-1]
    ann=252 if freq=='D' else 12
    for target in targets:
     thr=(1.+target)**(1/ann)-1;ex=rr-thr
     neg=(ex<0).sum(-1);ratio=ratios(ex,ann)
     assert np.isfinite(ratio).all()
     for group,sl in groups:
      for sc,label in enumerate(scenarios):
       pre=[m,group,nmonths,freq,target,label,len(ex[sl]),rr.shape[-1]]
       ii=ratio[sl,:,sc,:];nn=neg[sl,:,sc];drop=dd[sl,:,sc]
       med=np.median(ii,axis=0);p10=np.percentile(ii,10,axis=0);p90=np.percentile(ii,90,axis=0)
       ranking=1+np.argsort(np.argsort(-med,axis=0),axis=0)
       for b,name in enumerate(models):
        rows.append([*pre,name,*med[b],*ranking[b],*p10[b],*p90[b],np.median(nn[:,b]),nn[:,b].min(),nn[:,b].max(),np.median(drop[:,b]),np.percentile(drop[:,b],90)])
       for b,c in pairs:
        diff=ii[:,b]-ii[:,c]
        edges.append([*pre,models[b],models[c],*(med[b]-med[c]),*np.median(diff,axis=0),*(diff>1.e-12).sum(0),*(diff< -1.e-12).sum(0),*(np.abs(diff)<=1.e-12).sum(0)])
 out=pd.DataFrame(rows,columns="area gruppo mesi freq tasso scenario conti osservazioni strategia Sharpe Sortino rangoSh rangoSo p10Sh p10So p90Sh p90So sottoMed sottoMin sottoMax DD DD90".split())
 out.to_csv(dst/'rapporti.csv',index=False,float_format='%.14g')
 edges=pd.DataFrame(edges,columns="area gruppo mesi freq tasso scenario conti osservazioni strategia riferimento deltaSh deltaSo appSh appSo vinceSh vinceSo perdeSh perdeSo pariSh pariSo".split())
 edges.to_csv(dst/'scarti.csv',index=False,float_format='%.14g')
 wh="mesi==34 and tasso==0 and freq=='M' and scenario=='base' and gruppo in ['panieri','catalogo']"
 print(out.query(wh)[['area','gruppo','strategia','Sharpe','Sortino','sottoMed','DD']].round(5).to_string(index=False))
 print(edges.query(wh+" and ((strategia=='E0013' and riferimento=='E14') or strategia=='UNICA+O_7' or area=='TR')")[['area','gruppo','strategia','riferimento','deltaSh','deltaSo','vinceSh','vinceSo']].round(5).to_string(index=False))
if __name__=="__main__":report()

