"""Verifica separata dei risultati numerici, senza importare il simulatore o le regole di selezione."""
import numpy as np,pandas as pd
from pathlib import Path
B=Path('W13');checks=[];deep=[]
a=pd.read_csv('W09/storico_fit.csv')
assert (a.last_target<a.month).all() and (a.last_admission<a.month).all()
b=pd.read_csv('W09/ridge_full.csv.gz')
assert (pd.to_datetime(b.last_maturity)<pd.to_datetime(b.month)).all()
assert len(pd.read_csv(B/'calibrazione.csv'))==54*3
for m in ['TR','USA','EU']:
 q=np.load('rebuild/senza/grid_'+m+'d2.npz')
 d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
 start=mo[48];end=mo[-1];dist=q['dist']
 if m=='TR':
  z=np.load('conto_TR/barre.npz')
  o,low,hi,close,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
  valid=(obs==1)&(vol>0)&(low>0)&(hi>=low)&(close>0)&(o>0)&(o<=hi+1e-6)&(o>=low-1e-6)
  med=pd.DataFrame(np.where(valid,vol,0.)).rolling(20).median().shift().values
  pc=pd.DataFrame(np.where(valid,close,np.nan)).ffill().shift().values
  op=pd.DataFrame(np.where((o>0)&(z['pc']>0),o,np.nan)).ffill().fillna(1).values
  div=np.nan_to_num(div)
 else:
  z=np.load('D2/inputs/Perseo_F29/frozen/corrette/'+m+'.npz');pos=pd.DatetimeIndex(z['dates']).get_indexer(d)
  vol=z['volume'][pos];op=q['O'];div=np.zeros_like(op);low=q['L']
  pc=pd.DataFrame(z['close']).ffill().shift().values[pos]
  med=pd.DataFrame(z['volume']).fillna(0.).rolling(20).median().shift().values[pos]
 form=pd.read_csv(B/f'{m}_date.csv')
 assert (form.noto<form.storico).all() and (form.comune==form[['Ridge','storico']].max(axis=1)).all()
 assert not form.comune.str[:7].duplicated().any()
 for folder in [B,B/'supp']:
  rows=pd.read_csv(folder/f'{m}_conti.csv');fore=pd.read_csv(folder/f'{m}_scelte.csv');inner=pd.read_csv(folder/f'{m}_interni.csv')
  nav=np.load(folder/f'{m}_nav.npz');fills=np.load(folder/f'{m}_ordini.npz')
  assert len(fore)==(170 if folder==B else 204) and len(inner)==(136 if folder==B else 204) and len(nav.files)==len(rows)
  assert (fore.fino<fore.mese).all()
  for name,group in fore.groupby('modello'):
   for j,a in enumerate(group.itertuples()):
    assert a.fino==str(d[mo[47+j]].date()) and a.mese==str(d[mo[48+j]].date())
    v=inner[inner.mese==a.mese];assert (v.fino==a.fino).all()
    v=v[v.candidato.str.startswith('O')==(name=='WF_O')]
    if name not in ['WF','WF_O']:v=v[v.candidato.str.contains(name[-1])]
    s=v[['base','ritardo1','combinato']].min(axis=1)
    assert a.scelta==v.loc[s.idxmax(),'candidato'] and abs(a.score-s.max())<1.e-10
  err=0;cnt=0;minimum=10000.
  for a in rows.itertuples():
   key=a.modello;sc=a.scenario;lab=key+'_'+sc;v=nav[lab];f=fills[lab]
   cnt+=len(f);assert len(f)==a.ordini
   i=f['day'].astype(int);j=f['id'].astype(int);u=f['qty'];stop=f['stop']>0
   assert np.all((i>=start)&(i<end)) and np.all(u==np.rint(u))
   assert (np.diff(i*3+np.where(stop,2,(u>0).astype(int)))>=0).all()
   lag=2 if sc=='ritardo2' else int(sc in ['ritardo1','combinato','liquido_stress'])
   combined=sc in ['combinato','liquido_stress']
   rate=.003 if combined or sc=='costi30' else .0015
   slip=.005 if combined or sc=='stop50' else .001
   if folder!=B or sc.startswith('liquido'):
    buy=u>0
    assert (med[i[buy],j[buy]]*pc[i[buy],j[buy]]>=100000-1e-5).all()
    assert ((vol[i[buy,None]-np.arange(1,21),j[buy,None]]>0).sum(axis=1)>=18).all()
   if combined or sc=='volume1':assert (u<=.01*med[i,j]+1e-7).all()
   if key.startswith('WF'):
    clock=pd.DatetimeIndex((form.storico if key=='WF_O' else form.comune).iloc[-34:]);sel=fore[fore.modello==key].scelta.to_numpy()
    idx=clock.searchsorted(d[i-lag],side='right')-1
    e=np.array([k.endswith('E') for k in sel[idx.clip(min=0)]])
   else:e=np.full(len(i),key.endswith('E'))
   threshold=pc[i,j]*(1-np.where(e,dist[i-lag,j],.055))
   assert (np.minimum(op[i[stop],j[stop]],low[i[stop],j[stop]])<=threshold[stop]+1e-6).all()
   p=np.where(stop,np.minimum(op[i,j],threshold)*(1-slip),op[i,j])
   np.testing.assert_allclose(p,f['price'],rtol=1.e-8)
   fees=1+abs(u*p)*rate;np.testing.assert_allclose(fees,f['fee'],rtol=1e-8)
   cash=10000-np.cumsum(u*p+fees);minimum=min(minimum,cash.min());assert cash.min()>-1e-6
   names,loc=np.unique(j,return_inverse=True)
   units=np.zeros((len(v)-1,len(names)));np.add.at(units,(i-start,loc),u)
   units=units.cumsum(0);assert units.min()>=0
   closecash=10000-np.bincount(i-start,u*p+fees,minlength=len(v)-1).cumsum()
   asset=(units*op[start+1:,names]).sum(1)
   rec=closecash+asset+(units*div[start+1:,names]).sum(1).cumsum()
   err=max(err,abs(rec-v[1:]).max());assert err<1.e-6
   r=np.diff(v)/v[:-1]
   np.testing.assert_allclose([r.mean()*np.sqrt(252)/r.std(ddof=1),(v[-1]/10000)**(365.2425/(d[-1]-d[start]).days)-1,(1-v/np.maximum.accumulate(v)).max(),fees.sum()],[a.Sharpe,a.CAGR,a.DD,a.costi],rtol=1e-8)
   ratio=abs(u)/np.where(vol[i,j]>0,vol[i,j],np.nan)
   deep.append([m,folder.name,key,sc,(asset/v[1:]).mean(),np.nanmax(ratio),(ratio>.1).sum(),(ratio>.25).sum(),int((u>0).sum()),int((u<0).sum()),np.nanmedian(ratio)])
   if folder!=B and key in ['HE','RU','HU','RE'] and sc in ['combinato','base']:
    prev=np.load(B/f'{m}_nav.npz')
    np.testing.assert_array_equal(v,prev[key+('_liquido' if sc=='base' else '_liquido_stress')])
  checks.append([m,folder.name,len(fore),len(rows),cnt,minimum,err])
pd.DataFrame(deep,columns='area prova modello scenario esposizione max_quota_giorno oltre10 oltre25 acquisti vendite mediana_quota'.split()).to_csv(B/'profondita.csv',index=False)
df=pd.DataFrame(checks,columns='area prova scelte conti movimenti cassa_minima errore'.split());df.to_csv(B/'controlli.csv',index=False)
print(df)
