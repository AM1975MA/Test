import numpy as np,pandas as pd
from pathlib import Path
src=Path('tmp190');dst=Path('et192/revisione')
names=['UNICA','F7','E14','E0013','A','UO','B','C','D']
scen=['base','cost','lag','joint']
markets=['USA','EU','TR']
pairs=[(h,0) for h in (4,6,7,8)]+[(6,4),(7,4),(8,3),(8,2),(5,0)]
e=1.e-12
def read(m):
 z=np.load(src/f'conti_{m}.npz');rs=z['r']
 b=np.load(f'tmp188/conti_{m}.npz');assert np.array_equal(b['r'],rs)
 a=np.load(dst/f'CD_{m}.npz');nav=a['nav'];ix=z['mesi']
 mem=a['audit'];f=np.load(f'tmp192/piani_{m}.npz');valid=f['ix']>=ix[24]
 for j,t in enumerate(['valid','lam','delta']):
  np.testing.assert_array_equal(f[t][:,valid],mem[:,:,j])
 y=np.concatenate((z['y'][:,:6],b['y'][:,14:15,15]),axis=1)
 np.testing.assert_array_equal(y[:,4,:,17:41],y[:,6,:,17:41])
 logs=np.concatenate([y[...,17:75],np.diff(np.log(nav[...,ix]),axis=-1)],axis=1)
 dd=[];cagr=[]
 for idx,mths in [(9,24),(0,0)]:
  sub=nav[...,ix[mths]:]
  dd.append(np.concatenate([y[...,idx+1],(1-sub/np.maximum.accumulate(sub,-1)).max(-1)],axis=1))
  yy=(np.datetime64('2026-11-02')-np.datetime64('2024-01-02' if mths else '2022-01-03')).astype(int)/365.2425
  g=np.expm1(logs[...,mths:].sum(-1)/yy)
  np.testing.assert_allclose(g[:,:7],y[...,idx],rtol=0,atol=2.e-13)
  cagr.append(g)
 return logs,np.stack(cagr),np.stack(dd),rs
def main():
 rows=[];separate=[];scores=[]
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
   f7=g[:,:,0]>=g[:,1:2,0]-e
   mask=(dg[:,:,0]>=.01-e)&(dr<=.01+e).all(-1)&(dg[:,:,1:]>=-e).all(-1)&(net>e)&f7
   passx=mask.copy();passx[:,5]&=g[:,5,0]>g[:,0,0]+e;passx[:,6]&=g[:,6,0]>g[:,4,0]+e
   record.append(passx)
   for label,sl in [('catalogo',slice(90,None)),('panieri',slice(90)),('40',slice(30)),('60',slice(30,60)),('80',slice(60,90))]:
    med=np.median(v[sl],axis=0)
    for i,k in enumerate(names):
     rows.append([m,label,months,k,*med[i,0],*med[i,1:,0],mask[sl,i].sum(),passx[sl,i].sum(),(dg[sl,i,0]>e).sum(),np.median(dr[sl,i].max(1)),np.median(net[sl,i]),np.median(dg[sl,i,1:].min(1))])
    for h,c in pairs:
     delta=v[sl,h,0]-v[sl,c,0];wins=delta[:,[0,2,3]]>e
     separate.append([m,label,months,names[h],names[c],*(med[h,0]-med[c,0]),*np.median(delta,axis=0),*wins.sum(0),wins[:,1:].all(1).sum(),wins.all(1).sum(),(delta[:,1]<-e).sum(),((delta[:,0]<-e)&(delta[:,1]<-e)).sum()])
  scores.append(record)
 a=pd.DataFrame(rows,columns="area gruppo mesi nome cagr DD Sh So cost lag joint filtri passa vinceU peggioDD netto stress".split());a.to_csv(dst/'esiti.csv',index=False,float_format='%.14g')
 b=pd.DataFrame(separate,columns="area gruppo mesi nome riferimento deltaG deltaDD deltaSh deltaSo appG appDD appSh appSo vinceG vinceSh vinceSo vinceDue vinceTre DDmigliore DDmiglioreGpeggio".split());b.to_csv(dst/'differenze.csv',index=False,float_format='%.14g')
 print(a.query("gruppo in ['panieri','catalogo'] and mesi==34 and nome in ['A','B','C','D']")[['area','gruppo','nome','cagr','DD','Sh','So','passa','vinceU','peggioDD','netto','stress']].round(5).to_string(index=False))
 print(b.query("gruppo in ['panieri','catalogo'] and mesi==34 and riferimento in ['A','E0013']")[['area','gruppo','nome','deltaG','deltaDD','deltaSh','deltaSo','vinceG','vinceDue','vinceTre','DDmiglioreGpeggio']].round(5).to_string(index=False))
 print('passing triples',names,np.all(np.array(scores)[:,:,:90,:],axis=0).sum(axis=1))
if __name__=="__main__":main()

