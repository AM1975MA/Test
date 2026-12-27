"""Audit autonomo delle coordinate, dei pesi di rischio e dei sommari da esiti salvati."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W20');p=w/'privato'
groups=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
cnt=0;pref=0;err=0.;scerr=0.;traces=[];diff=[];months=[]
assert __debug__
names=['R','D','B','D101','STORICO','R001','R011','K']
for area in ['TR','USA','EU']:
 for group in groups+(['T123'] if area=='TR' else []):
  path=group+'_'+area+'.npz'
  with np.load(p/path) as a,np.load(p/('B_'+path)) as b,np.load(p/('X_'+path)) as x:
   init=int(a['init']);st=int(a['start']);t=a['cuts'];mo=a['month'];d=pd.DatetimeIndex(a['dates'])
   assert (mo[:-1]+st-t>=18).all() and len(t)==34 and len(mo)==35
   cal=np.r_[t[0],mo+st];assert np.array_equal(cal[:34],t)
   pref+=sum(int(file['n_prefix']) for file in [a,b,x])
   arch=[(a['train'],a['coeff'][-34:],.25),(b['train'],b['coeff'],.5)]
   for train,c,step in arch:
    assert train.shape==(10,t[-1]-init+1)
    for i,k in enumerate(t):
     # La formula usa soltanto il prefisso ammesso.
     partial=train[:,:k-init+1]
     trough=(partial/np.maximum.accumulate(partial,1)).min(1)
     u=(partial[1:,-1]*np.minimum(1,trough[1:]/trough[0]))**4
     mat=u.reshape(3,3)/u.sum()
     coeff=np.array([.5*np.arange(3)@mat.sum(1),step*np.arange(3)@mat.sum(0)])
     err=max(err,abs(coeff-c[i]).max());assert err<1e-12
   vol=x['train'];scales=x['scale']
   with np.load('rebuild/senza/grid_'+area+'d2.npz') as z:dates=pd.DatetimeIndex(z['dates'])
   for i,k in enumerate(t):
    start=dates.searchsorted((dates[k].to_period('M')-12).start_time)
    valid=vol[:,start-init:k-init+1]
    sigma=(np.diff(valid,axis=1)/valid[:,:-1]).std(1)
    scerr=max(scerr,np.max(abs(np.minimum(1,sigma[0]/sigma)-scales[i])))
    assert scerr<1.e-12
   for j,key in enumerate(names[1:],1):
    np.testing.assert_array_equal(x[key+'_ids'],x['X'+key+'_ids'])
    fac=np.repeat(scales[:,j],np.diff(mo))
    np.testing.assert_allclose(x[key+'_w']*fac[:,None],x['X'+key+'_w'],atol=1.e-12,rtol=0)
   assert np.array_equal(a['D'],b['D111']) and np.array_equal(a['R'],b['R110'])
   for lab in ['R','G','C','F','D','A','B','XD101','K','XSTORICO','STORICO','D101']:
    file=a if lab in a else x
    v=file[lab]
    assert len(v)==len(d) and v[0]==10000 and np.all(v>0)
    for dt,s in zip(d[mo],v[mo]):traces.append([group,area,lab,dt.date(),s])
   for key in ['D','XD101','K','XSTORICO','G']:
    file=a if key in a else x
    r=np.diff(np.log(file[key][mo]));y=np.diff(np.log(a['R'][mo]));years=(d[-1]-d[0]).days/365.2425
    for yr in [0,2024,2025,2026]:
     keep=d[mo[:-1]].year!=yr
     span=(np.diff(d[mo].values)[keep].sum()/np.timedelta64(1,'D'))/365.2425
     diff.append([group,area,key,yr,100*(np.exp(r[keep].sum()/span)-np.exp(y[keep].sum()/span))])
   cnt+=1
print('Pannelli inclusa T123',cnt,'decisioni per taratura',cnt*34,'prefissi',pref)
print('Errore massimo coordinate %.3g e moltiplicatori %.3g'%(err,scerr))
pd.DataFrame(traces,columns='gruppo area metodo data saldo'.split()).to_csv(p/'curve.csv',index=False,float_format='%.13g')
d=pd.DataFrame(diff,columns='gruppo area metodo omesso scarto'.split())
d=d[~d.gruppo.isin(['FULL','T123'])]
d.groupby(['area','metodo','omesso']).agg(mediana=('scarto','median'),vittorie=('scarto',lambda s:(s>1.e-8).sum())).reset_index().to_csv(w/'periodi.csv',index=False,float_format='%.9g')
for label in ['conti','supplemento','rischio']:
 z=pd.read_csv(p/(label+'.csv'));assert z.erroreNAV.max()<1.e-6 and z.cassaMin.min()>0
 print(label,len(z),'errore massimo %.3g'%z.erroreNAV.max(),'cassa minima %.2f'%z.cassaMin.min())
for label in ['intervalli','intervalli_rischio']:
 z=pd.read_csv(w/(label+'.csv'));q=z[(z.basso>0)|(z.alto<0)]
 print('Intervalli',label,len(z),'escludono lo zero',len(q))
 for v in q.itertuples():print(v.area,v.ambito,v.metodo,v.riferimento,round(v.basso,4),round(v.alto,4))
for group in ['FULL','T123']:
 a=pd.read_csv(p/'cambi.csv').query("area=='TR' and gruppo==@group")
 print(group,'saldo da rendimenti di G %.4f'%(10000*np.prod(1+a.conto/100)))
print('Controlli W20 conclusi. Input storici e prezzi effettivamente ottenibili restano da certificare.')
