from pathlib import Path
import numpy as np,pandas as pd,hashlib
B=Path('W18');P=B/'privato'
m=pd.read_csv(B/'mesi.csv');au=pd.read_csv(B/'verifiche.csv');cl=pd.read_csv(B/'conti.csv');df=pd.read_csv(P/'anagrafica.csv');orig=pd.read_csv('W17/privato/universo.csv')
assert len(df)==891
assert not set(df.loc[df.ammesso,'ticker'])&set(orig.symbol)
assert not set(df.loc[df.ammesso,'id'])&set(orig['isin'])
assert df.loc[df.ammesso,'ticker'].is_unique
assert df.loc[df.ammesso,'id'].is_unique
assert len(m)==(11*3+2)*34 and len(cl)==len(au)==(11*3+2)*3
assert max(au.errore_max)<1e-6
assert au.prefissi.sum()==35*33
assert np.isfinite(cl[['CAGR','maxDD','Sharpe','capitale']]).all().all()
raw=pd.read_csv(P/'verifica/riscontro.csv');assert len(raw)==160 and raw.ticker.nunique()==44 and raw[['delta','delta_min']].abs().max().max()<1.e-6
print('Prezzi dei 44 ETF TR originari. Delta massimo su 160 aperture e 160 minimi',raw[['delta','delta_min']].abs().max().max())
print('Movimenti maggiori del volume giornaliero di riferimento',sum(raw.quantita>raw.volume))
print('Errore massimo patrimoniale',au.errore_max.max(),'prefissi',au.prefissi.sum(),'conti',len(au))
for area in ['TR','USA','EU']:
 z=np.load(P/f'{area}_mercato.npz');x=z['daily'];D=pd.DatetimeIndex(z['dates']);N=int(sum(orig.market==area))
 q=np.load('rebuild/senza/grid_'+area+'d2.npz')
 d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
 base=pd.read_csv('W17/privato/FULL/mesi.csv').query('area==@area')
 for tag in ['G','M']:
  v=m.query('area==@area and strategia==@tag').logret
  np.testing.assert_allclose(v,base.query('modello==@tag').logret,atol=1.e-11,rtol=0)
 fits=pd.read_csv(P/f'{area}_ridge.csv');assert (fits.scadenza<fits.data).all()
 sc=pd.read_csv(P/f'{area}_selezione.csv');assert len(sc)==68 and (sc.ultima<sc.data).all()
 # Ricontrollo per singola associazione locale con formule scalari e senza dati di esito.
 tab=pd.read_csv(P/f'{area}_Nuovi.csv')
 g=np.load('D2/inputs/Perseo_F29/frozen/corrette/'+area+'.npz');src=g['close'];dates=pd.DatetimeIndex(g['dates']);labels=list(g['names'])
 count=0
 for r in tab.dropna(subset=['corr']).itertuples():
  h=D.get_loc(r.data);days=D[:h][-253:][::-5][::-1]
  assert days.max()<D[h]
  j=list(z['names']).index(r.nuovo)
  a=np.diff(np.log(x[D.get_indexer(days),j,1]));b=np.diff(np.log(src[dates.get_indexer(days),labels.index(r.fonte)]))
  valid=np.isfinite(a+b);a=a[valid];b=b[valid]
  assert len(a)==r.n and len(a)>=26
  np.testing.assert_allclose([np.corrcoef(a,b)[0,1],(a-b).std()/b.std()],[r.corr,r.errore],atol=1.e-10,rtol=0)
  count+=1
 print(area,'G e M identici, abbinamenti ricontrollati',count,'selezioni',len(sc),'fit Ridge',len(fits))
print('Prezzi mancanti a fine percorso',au.assenze_finali.sum())
print('Identificativi duplicati o comuni rilevati 0. Limite sugli ISIN USA e indici equivalenti.')
