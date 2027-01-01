from pathlib import Path
import numpy as np,pandas as pd,zipfile,functools
d=Path('privati');out=Path('risultati');cf=pd.read_csv(out/'conti.csv');pf=pd.read_csv(d/'valori.csv')
with np.load('sim8/TR_mercato.npz') as z:e=dict(z)
with np.load('work/conto_TR/barre.npz') as z:raw=z['raw']
cat=pd.read_csv('origin/W17/privato/universo.csv').query("market=='TR'").reset_index(drop=True)
with zipfile.ZipFile(next(Path('../verify').glob('OLC108*.zip'))) as arc:
 @functools.cache
 def orig(t):
  return pd.read_csv(arc.open('OLC108/data/prices/'+t+'.csv.gz'),compression='gzip',float_precision='round_trip').set_index('date')
 def day(k):return str(e['days'][k])[:10]
 rows=[];obs=[];stoprows=[];exits=[];byetf=[]
 for r in cf.itertuples():
  name,lag,pc=r.modello,r.ritardo,r.limite
  if name=='H0':continue
  key=dict(modello=name,ritardo=lag,limite=pc)
  tag=f'{name}_{lag}_{pc}'
  x=pd.read_csv(d/(tag+'.csv'),float_precision='round_trip')
  u=x[x.eseguite>0].copy()
  assert u.shape[0]==r.eseguiti and x.k.is_monotonic_increasing
  lot=np.zeros(e['op'].shape,dtype=int)
  np.add.at(lot,(u.k+1,u.j),np.where(u.tipo==1,1,-1)*u.eseguite);lots=lot.cumsum(0)
  assert lots.min()==0
  records=[]
  for sym,g in u.groupby('simbolo'):
   j=g.j.iloc[0];assert g.j.nunique()==1
   b=orig(sym).reindex(g.data)
   report=raw[g.k,j]
   for i,col in enumerate(('open','low','high','close','volume')):
    same=np.isclose(b[col],report[:,i],rtol=1.e-7,atol=1.e-6)
    u.loc[g.index,'ok_'+col]=same
   u.loc[g.index,'soglia_nella_barra']=((g.riferimento>=report[:,1]-1e-6)&(g.riferimento<=report[:,2]+1e-6)).values
   u.loc[g.index,'minimo']=report[:,1]
   u.loc[g.index,'massimo']=report[:,2]
   byetf.append(dict(**key,isin=cat.ticker.iloc[j],simbolo=sym,eseguiti=len(g),euro=g.euro.sum(),costi=g.costo.sum(),stop=g.tipo.eq(3).sum(),vol_massimo_pct=g.volume_pct.max(),periodi_in_posizione=(lots[:,j]>0).sum()))
  same=u[['ok_'+v for v in ['open','high','low','close','volume']]].all(axis=1)
  last=lots[-1];cap=np.floor(pc*.01*e['med']);ex=[]
  for end in e['mo'][1:]:
   st=end-4
   for j in np.flatnonzero(lots[st]>0):
    left=lots[st,j]
    for k in range(st,end+1):
     v=e['vol'][k,j];m=e['med'][k,j];ok=e['ok'][k,j] and v>0 and m>0
     qty=min(left,int(pc*.01*min(v,m))) if ok else 0
     ex.append(dict(**key,fine=day(end),data=day(k),isin=cat.ticker.iloc[j],simbolo=cat.symbol.iloc[j],inizio=left,vendute=qty,fine_seduta=left-qty,residuo=(left-qty)*e['op'][k,j],volume=v,mediana=m))
     left-=qty
  ex=pd.DataFrame(ex);exits.append(ex);lastv=ex[ex.data==ex.fine].groupby('fine').residuo.sum()
  assert abs(lastv.iloc[-1]-r.uscita_residuo)<1e-5 and (lastv>0).sum()==r.uscite_incomplete
  for s in x[(x.tipo==3)&(x.eseguite<x.richieste)].itertuples():
   k=s.k+1
   while k<len(lots)-1 and lots[k,s.j]>0:k+=1
   stoprows.append(dict(**key,isin=s.isin,stop=s.data,residuo=s.richieste-s.eseguite,chiusa=day(k-1) if lots[k,s.j]==0 else None,sedute_aggiuntive=k-1-s.k if lots[k,s.j]==0 else None,censurata=lots[k,s.j]>0))
  first=np.where(lots>0,e['op'],0)*lots
  pct=100*first.sum(1)/pf[tag].values
  valid=(raw[:,:,7]==1)&(raw[:,:,4]>0)&e['ok']
  coverage=100*first[valid].sum()/first.sum()
  lagged=x.loc[(x.prima_consuntivo>x.eseguite)]
  s=u[u.fuori_barra]
  recent=x[(x.tipo==1)&(x.stato=='non inviata')]
  volpct=100*r.euro_oltre_1pct_seduta/r.controvalore
  v=u.groupby(['k','j']).agg(q=('eseguite','sum'),volume=('volume','first'),euro=('euro','sum'))
  assert (v.q<=np.floor(v.volume*pc*.01+1e-9)).all()
  vals=pf[tag].to_numpy()
  d0=dict(**key,ordini=len(u),strumenti=u['isin'].nunique(),OHLCV_alt=same.sum(),importo_alt=u.loc[same,'euro'].sum(),volumi_alt=u.ok_volume.sum(),soglie_fuori=(~u.soglia_nella_barra.astype(bool)).sum(),prezzi_fuori=len(s),sotto_minimo_eur=((s.minimo-s.prezzo).clip(lower=0)*s.eseguite).sum(),esposizione_media_pct=pct.mean(),copertura_barre_capitale_tempo_pct=coverage,eseguiti_oltre_uno_pct_euro=volpct,controvalore_giorni_oltre_1_pct=100*v.euro[v.q>np.floor(.01*v.volume)].sum()/v.euro.sum(),ordini_ridotti_dal_consuntivo=len(lagged),zero_per_volume_seduta=(lagged.eseguite==0).sum(),delta_euro_al_prezzo_di_riferimento=(lagged.riferimento*lagged.taglio_consuntivo).sum(),non_inviate=len(recent),volumi_pregressi_insufficienti=(~(recent.mediana*pc*.01>=1)).sum(),primo_scarto_saldo_H0=next(iter(pf.data[(abs(pf['H0_'+str(lag)+'_'+str(pc)]-vals)>1e-7)]),'') if name=='H' else '',margine_su_H0=vals[-1]-pf['H0_'+str(lag)+'_'+str(pc)].iloc[-1] if name=='H' else None)
  rows.append(d0)
  u['fonte_concorde']=same
  obs.append(u.assign(**key))
pd.DataFrame(rows).to_csv(out/'controlli.csv',index=False)
pd.DataFrame(byetf).to_csv(d/'strumenti.csv',index=False)
pd.DataFrame(stoprows).to_csv(d/'stop_residui.csv',index=False)
pd.concat(exits).to_csv(d/'liquidazioni.csv',index=False)
pd.concat(obs).to_csv(d/'incroci.csv',index=False)
