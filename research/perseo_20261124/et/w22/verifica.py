"""Seconda implementazione del criterio, senza importare il simulatore."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W22');p=w/'privato'
def read(f):return pd.read_csv(p/(f+'.csv'),float_precision='round_trip')
x=read('scelte');r=read('rami');dt=read('conti');stops=read('stop')
keys=['area','gruppo','mese','stato','layer']
assert not x.duplicated(keys).any() and not r.duplicated(keys+['opzione']).any()
sel=r[r.scelta==r.opzione].set_index(keys);base=r[r.opzione==0].set_index(keys)
df=x.set_index(keys)
q=sel.select_dtypes('number')-base.select_dtypes('number')
for col,new in [('rendimento_pb','delta_pb'),('costo_pb','costo_pb'),('stop','stop'),('ordini','ordini'),('maxDD','deltaDD')]:
 np.testing.assert_allclose(q.loc[df.index,col],df[new],atol=1.e-8,rtol=0)
assert len(df)==len(sel)==len(base)
a=stops.assign(sign=np.where(stops.tipo=='extra',1,-1)).groupby(keys).sign.sum()
l13=df.xs("L13",level="layer",drop_level=False)
assert np.array_equal(a.reindex(l13.index).fillna(0),l13.stop)
print('Rami riconciliati',len(q),'eventi extra o evitati',len(stops))
layers=['L%02d'%j for j in range(8,15)]
states=[('D','L12','L12','D'),('D','L13','L13','D'),('T','L12','T','M12'),('T','L13','T','M13')]
n=0;counts=0;rows=[];min_days=1000
for (m,g),b in x.groupby(['area','gruppo']):
 with np.load(Path('W21/privato')/(g+'_'+m+'.npz')) as file, np.load(p/(g+'_'+m+'.npz')) as out:
  dates=pd.DatetimeIndex(file['dates']);mo=np.flatnonzero(~dates.to_period('M').duplicated())
  days=mo[48:82];cuts=mo[47:81];fit=out['fit'];idx=mo[48:83]-days[0]
  assert np.array_equal(cuts,file['cuts']) and np.array_equal(out['month'],idx)
  min_days=min(min_days,min(days-cuts))
  for j,lab in enumerate(layers):
   vv=np.stack([file['past_D']]+[file['past_'+lab+'_'+str(i)] for i in range(1,4 if lab in ['L12','L13'] else 3)])
   z=b[(b.layer==lab)&(b.stato=='D')].sort_values('mese')
   assert np.array_equal(pd.to_datetime(z.mese),dates[days])
   assert np.array_equal(fit[:,j],z[['scelta','G','A']].values)
   for i,c in enumerate(cuts):
    left=mo[i+35]-mo[27];right=c-mo[27]+1
    v=vv.copy();v[:,right:]=np.nan
    def util(a):
     nav=a[:,right-1]/a[:,0] if a.shape[1]==v.shape[1] else a[:,right-left-1]/a[:,0]
     high=np.maximum.accumulate(a,axis=1)
     return nav*np.nanmin(a/high,axis=1)
    def pick(u):return u.argmax() if u.max()>np.exp(.02)*u[0] else 0
    Y=util(v);cands=[pick(Y),pick(v[:,right-1]/v[:,0]),pick(util(v[:,left:]))]
    assert np.array_equal(cands,fit[i,j])
    assert abs(np.log(Y[cands[0]]/Y[0])-z.vantaggio.iloc[i])<1e-10
    n+=1
  for method,channel in [('T',0),('G',1),('A',2),('F',0)]:
   choices=fit[:,:,channel].copy()
   if method=='F':choices[:]=choices[:1]
   for j,code in [(5,'stopcode'),(6,'gate')]:
    check=(file if method=='T' else out)[method+'_'+code]
    assert np.array_equal(check,np.repeat(choices[:,j],np.diff(idx)))
  for state,lab,test,ctrl in states:
   z=b[(b.layer==lab)&(b.stato==state)].sort_values('mese')
   prev=out[state][idx]
   v=out[test][idx];v0=out[ctrl][idx]
   part=1.e4*(v[1:]/v[:-1]-v0[1:]/v0[:-1])
   z2=sel.loc[(m,g,slice(None),state,lab),'rendimento_pb'] if state=='T' else base.loc[(m,g,slice(None),state,lab),'rendimento_pb']
   np.testing.assert_allclose(z2.sort_index().values,1.e4*(prev[1:]/prev[:-1]-1),atol=1.e-8,rtol=0)
   for date,cc,ll in zip(z.mese,part,z.delta_pb):
    rows.append([m,'catalogo' if g=='FULL' else 'panieri',state,lab,date,cc,ll,cc-ll])
  for t in dt[(dt.area==m)&(dt.gruppo==g)].itertuples():
   name=t.metodo+('_'+t.scenario if t.scenario!='base' else '')
   nav=out[name];f=out[name+'_ord']
   assert t.stop==f['stop'].sum() and t.ordini==len(f)
   assert abs(t.saldo-nav[-1])<1e-7
   years=(dates[-1]-dates[days[0]]).days/365.2425
   assert abs(100*np.expm1(np.log(nav[-1]/nav[0])/years)-t.CAGR)<1.e-9
   assert abs(100*(np.min(nav/np.maximum.accumulate(nav))-1)-t.maxDD)<1.e-9
   counts+=1
assert n==22134 and min_days>=18 and counts==4185
print('Scelte T, G, A con formulazione alternativa',n*3,'attesa minima',min_days,'conti',counts)
s=pd.DataFrame(rows,columns='area campo stato layer mese continuo_pb locale_pb differenza_pb'.split())
s.groupby(['area','campo','stato','layer','mese']).mean().reset_index().to_csv(w/'percorso.csv',index=False,float_format='%.10g')
print('Effetti mensili distinti fra stato locale e percorso',len(s))
print(s.query("area=='TR' and campo=='panieri'").groupby(['stato','layer'])[['continuo_pb','locale_pb','differenza_pb']].mean().round(4).to_string())
