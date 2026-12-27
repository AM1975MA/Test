"""Confronto fra rendiconti, dati delle figure e conti giornalieri. Crea anche un CSV privato leggibile."""
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W18');P=B/'privato'
read=lambda f:pd.read_csv(B/(f+'.csv'))
au=read('verifiche');asolo=read('solo_controlli')
assert len(asolo)==48 and asolo.prefissi.sum()==528 and asolo.cassaMin.min()>=-1e-8
assert len(au)==105 and au.prefissi.sum()==1155
assert max(asolo.scarto.max(),au.errore_max.max())<1e-7
data=read('grafici');charts=[];fits=[];sums=[];curves=[]
for prefix,mode in [('', 'W18'),('solo_','W18B')]:
 mo=read(prefix+'mesi').rename(columns={'regola':'strategia'})
 accounts=read(prefix+'conti').rename(columns={'regola':'strategia'})
 assert not mo.duplicated(['area','strategia','mese']).any()
 for (area,tag),g in mo.groupby(['area','strategia']):
  assert g.mese.to_list()==list(pd.period_range('2024-01','2026-10',freq='M').astype(str))
  z=np.load(P/'solo'/f'{area}.npz');d=pd.DatetimeIndex(z['dates'])
  assert d.is_monotonic_increasing and d.is_unique and d[0]==pd.Timestamp('2024-01-02') and d[-1]==pd.Timestamp('2026-11-02')
  ix=np.flatnonzero(~d.to_period('M').duplicated())
  assert len(ix)==35 and ix[-1]==len(d)-1
  for r in accounts.query('area==@area and strategia==@tag').itertuples():
   key=tag+'_'+r.scenario if prefix else r.scenario
   h=z if prefix else np.load(P/f'{area}_{tag}_conto.npz')
   v=h[key]
   assert len(v)==len(d) and v[0]==10000 and np.all(v>0)
   np.testing.assert_allclose([r.capitale,r.CAGR,r.maxDD],[v[-1],100*((v[-1]/10000)**(365.2425/(d[-1]-d[0]).days)-1),100*(v/np.maximum.accumulate(v)-1).min()],atol=1e-6,rtol=0)
   if r.scenario=='base':
    np.testing.assert_allclose(g.logret,np.diff(np.log(v[ix])),atol=1e-10,rtol=0)
    sums.append(abs(10000*np.exp(g.logret.sum())-r.capitale))
   if prefix:
    o=h[key+'_ord'];assert len(o)==r.ordini and len(set(o['id']))==r.comprati and o['id'].max()<len(z['names'])
   if not prefix:h.close()
  z.close()
for m,n in [('TR',243),('IND',112),('USA',168),('EU',162)]:
 with np.load(P/'solo'/f'{m}.npz') as z:
  names=z['names'];assert len(set(names))==n
  if m=='IND':np.testing.assert_equal(z['libero_base'],z['graduale_base'])
 f=pd.read_csv(P/'solo'/f'{m}_ridge.csv')
 with np.load(P/(('TR' if m=='IND' else m)+'_mercato.npz')) as w:
  D=pd.DatetimeIndex(w['dates']);assert set(names)<=set(w['names'])
 assert (D.get_indexer(pd.to_datetime(f.data))-D.get_indexer(pd.to_datetime(f.scadenza))>=5).all()
 assert f.n_mesi.min()>=12
 a=f[f.data>='2024-01-01'];assert len(a)==34
 sel=pd.read_csv(P/'solo/solo_selettore.csv').query('area==@m')
 assert len(sel)==68 and (pd.PeriodIndex(sel.data,freq='M')-1==pd.PeriodIndex(sel.ultimo,freq='M')).all()
 fits.append((m,len(f),a.n_etf.min(),a.n_etf.max()))
for r in data.itertuples():
 with np.load(P/'solo'/f'{r.area}.npz') as z:
  d=pd.DatetimeIndex(z['dates'])
  if r.pagina<5:v=z[r.modello+'_'+r.scenario]
  elif r.modello.startswith('T123'):
   f='TR_fisso' if r.modello.endswith('f') else 'TR_conti'
   v=np.load(P/'esclusioni/W17/privato/T123'/f'{f}.npz')['G']
  else:v=np.load(P/f'{r.area}_{r.modello.removesuffix("W")}_conto.npz')[r.scenario]
 np.testing.assert_allclose([r.capitale,r.CAGR,r.maxDD,r.rendimento_totale],[v[-1],100*((v[-1]/10000)**(365.2425/(d[-1]-d[0]).days)-1),100*(v/np.maximum.accumulate(v)-1).min(),(v[-1]/10000-1)*100],atol=1e-6,rtol=0)
 curves.append(pd.DataFrame(dict(pagina=r.pagina,area=r.area,modello=r.modello,scenario=r.scenario,data=d,saldo=v,totale_pct=(v/10000-1)*100,calo_pct=100*(v/np.maximum.accumulate(v)-1))))
assert len(sums)==51 and max(sums)<1e-6 and set(data.pagina)==set(range(1,9))
pd.concat(curves).to_csv(P/'curve_giornaliere.csv',index=False,decimal=',',sep=';',float_format='%.8f')
with open(B/'verifica.txt','w') as f:
 print('W18 e W18B. Verifiche interne, esito positivo.',file=f)
 print('Conti e prefissi W18',len(au),au.prefissi.sum(),'W18B',len(asolo),asolo.prefissi.sum(),file=f)
 print('Massimo scarto di cassa e posizioni',max(asolo.scarto.max(),au.errore_max.max()),file=f)
 print('Conti base ricostruiti da 34 rendimenti mensili',len(sums),'scarto massimo',max(sums),file=f)
 print('Curve verificate su 8 pagine',len(curves),file=f)
 print('W18B. Gruppo, stime Ridge con dati maturi, minimo e massimo ETF ammissibili mensili nel periodo esterno',file=f)
 for line in fits:print(*line,file=f)
print((B/'verifica.txt').read_text())
