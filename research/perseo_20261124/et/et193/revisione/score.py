import numpy as np,pandas as pd
from pathlib import Path
src=Path('tmp192');dst=Path('secondo193')
names=['UNICA','F7','E14','E0013','A','UO','B','C','D','X']
scen=['base','cost','lag','joint']
markets=['USA','EU','TR']
refs=[0,4,6,7,5,3,8,2]
eps=1.e-12
def read(m):
 z=np.load(src/f'conti_{m}.npz');rs=z['r']
 x=np.load(dst/f'X_{m}.npz');assert np.array_equal(x['r'],rs)
 val=np.concatenate([z['nav'],x['nav'][:,None]],axis=1)
 ix=z['mesi'];logs=np.log(val[...,ix[1:]]/val[...,ix[:-1]])
 dd=[];cagr=[]
 for idx,mths in [(9,24),(0,0)]:
  sub=val[...,ix[mths]:]
  dd.append((1-sub/np.maximum.accumulate(sub,-1)).max(-1))
  yy=(np.datetime64('2026-11-02')-np.datetime64('2024-01-02' if mths else '2022-01-03')).astype(int)/365.2425
  g=np.expm1(logs[...,mths:].sum(-1)/yy)
  np.testing.assert_allclose(g[:,:9],z['y'][...,idx],rtol=0,atol=2.e-13)
  cagr.append(g)
 return logs,np.stack(cagr),np.stack(dd),rs
def main():
 rows=[];separate=[];scores=[];ixn=[];oc=[]
 cuts=pd.read_csv(dst/'omissioni.csv')
 for m in markets:
  logs,CA,DD,rs=read(m);record=[]
  for t,months in enumerate([34,58]):
   g,dd=CA[t],DD[t]
   ret=np.expm1(logs[...,-months:])
   sh=ret.mean(-1)*np.sqrt(12)/ret.std(-1,ddof=1)
   so=ret.mean(-1)*np.sqrt(12)/np.sqrt((np.minimum(0.,ret)**2).mean(-1))
   v=np.stack([g,dd,sh,so],axis=-1)
   dg=g-g[:,:1];dr=dd-dd[:,:1];dl=logs[:,:,0,-months:]-logs[:,:1,0,-months:]
   r=np.sort(dl,axis=-1);net=r[...,:-3].sum(-1)+np.minimum(0.,r[...,-3:]).sum(-1)
   f7=g[:,:,0]>=g[:,1:2,0]-eps
   mask=(dg[:,:,0]>=.01-eps)&(dr<=.01+eps).all(-1)&(dg[:,:,1:]>=-eps).all(-1)&(net>eps)&f7
   passx=mask.copy()
   for h,c in [(5,0),(6,4),(9,7)]:passx[:,h]&=g[:,h,0]>g[:,c,0]+eps
   record.append(passx)
   for label,sl in [('catalogo',slice(90,None)),('panieri',slice(90)),('40',slice(30)),('60',slice(30,60)),('80',slice(60,90))]:
    med=np.median(v[sl],axis=0)
    for i,k in enumerate(names):
     rows.append([m,label,months,k,*med[i,0],*med[i,1:,0],mask[sl,i].sum(),passx[sl,i].sum(),(dg[sl,i,0]>eps).sum(),np.median(dr[sl,i].max(1)),np.median(net[sl,i]),np.median(dg[sl,i,1:].min(1))])
    for c in refs:
     delta=v[sl,9,0]-v[sl,c,0];wins=delta[:,[0,2,3]]>eps
     separate.append([m,label,months,'X',names[c],*(med[9,0]-med[c,0]),*np.median(delta,axis=0),*wins.sum(0),wins[:,1:].all(1).sum(),wins.all(1).sum(),(delta[:,1]<-eps).sum(),((delta[:,0]<-eps)&(delta[:,1]<-eps)).sum()])
    for j,key in enumerate(scen):
     x=logs[sl,:,j,-months:].sum(-1)
     ilog=x[:,9]-x[:,7]-x[:,6]+x[:,4]
     istat=med[9,j]-med[7,j]-med[6,j]+med[4,j]
     ixn.append([m,label,months,key,*istat,np.median(ilog),np.mean(ilog),np.sum(ilog>eps),np.sum(abs(ilog)<=eps),np.min(ilog),np.max(ilog),np.median(abs(ilog))])
    if months==34 and label in ['catalogo','panieri']:
     for kind in ['avviso','difesa']:
      tab=cuts[(cuts.area==m)&(cuts.tipo==kind)&(cuts.r.isin(rs[sl]))]
      low=tab.groupby('r').G.min().reindex(rs[sl]);start=g[sl,9,0]
      minimum=np.where(low.notna(),low,start)
      days=tab.inizio.unique()
      same=[]
      for d in days:
       q=tab[tab.inizio==d].set_index('r').G.reindex(rs[sl]);same.append(np.median(np.where(q.notna(),q,start)))
      for c in [7,6,4]:
       f=g[sl,c,0];d=minimum-f
       oc.append([m,label,kind,names[c],len(tab),len(days),np.median(minimum)-np.median(f),np.median(d),np.sum(d>eps),np.sum(passx[sl,9]&(d>eps)),np.min(d),min(same)-np.median(f) if same else np.nan,days[np.argmin(same)] if same else ''])
  scores.append(record)
 a=pd.DataFrame(rows,columns="area gruppo mesi nome cagr DD Sh So cost lag joint filtri passa vinceU peggioDD netto stress".split());a.to_csv(dst/'esiti.csv',index=False,float_format='%.14g')
 b=pd.DataFrame(separate,columns="area gruppo mesi nome riferimento deltaG deltaDD deltaSh deltaSo appG appDD appSh appSo vinceG vinceSh vinceSo vinceDue vinceTre DDmigliore DDmiglioreGpeggio".split());b.to_csv(dst/'differenze.csv',index=False,float_format='%.14g')
 c=pd.DataFrame(ixn,columns="area gruppo mesi scenario G DD Sh So medLog avgLog nPos nPari minLog maxLog medAbs".split());c.to_csv(dst/'interazione.csv',index=False,float_format='%.14g')
 o=pd.DataFrame(oc,columns="area gruppo tipo ref casi date medMin appMin pos residuo minDelta minData data".split());o.to_csv(dst/'casi.csv',index=False,float_format='%.14g')
 print(a.query("gruppo in ['panieri','catalogo'] and mesi==34 and nome=='X'").round(6).to_string(index=False))
 print(a.query("area=='TR' and gruppo in ['panieri','catalogo'] and mesi==34 and nome!='X'")[['gruppo','nome','filtri','passa']].to_string(index=False))
 print(b.query("gruppo in ['panieri','catalogo'] and mesi==34 and riferimento in ['A','B','C'] and area=='TR'").round(6).to_string(index=False))
 print(c.query("gruppo in ['panieri','catalogo'] and mesi==34 and scenario=='base'").round(8).to_string(index=False))
 print(o.query("area=='TR'").round(5).to_string(index=False))
 print('passing triples',names,np.all(np.array(scores)[:,:,:90,:],axis=0).sum(axis=1))
if __name__=="__main__":main()
