"""Simula la liquidazione dal vero saldo terminale TR. Nessun uso nelle scelte prima della data finale."""
import pandas as pd,numpy as np,zipfile
from pathlib import Path
H=Path('../ht');p=Path('privati')
holds=pd.read_csv(p/'finali.csv').query("area=='TR'")
full=pd.read_csv(p/'completi.csv').query("area=='TR'")
cat=pd.read_csv(H/'origin/W17/privato/universo.csv').query("market=='TR'").reset_index(drop=True)
ids=sorted(holds.id.unique())
with np.load(H/'base109/TR.npz') as z: ds=pd.DatetimeIndex(z['dates']);ds=ds[ds>='2026-11-02'];np.testing.assert_equal(z['names'],cat.ticker.values)
with np.load(H/'work/conto_TR/barre.npz') as z:
 o,l,h,c,v,d,sp,obs=np.moveaxis(z['raw'][-21:,ids,:],2,0)
 valid=(obs==1)&(v>0)&(l>0)&(h>=l)&(c>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
 hist=np.where(valid,v,0)
with zipfile.ZipFile(next(Path('../verify').glob('OLC108*.zip'))) as arc:
 bars={j:pd.read_csv(arc.open('OLC108/data/prices/'+cat.symbol.iloc[j]+'.csv.gz'),compression='gzip',parse_dates=['date']).set_index('date').reindex(ds) for j in ids}
events=[];summary=[];traces=np.load(p/'tracce_TR.npz')
for r in full.itertuples():
 case=r.prova;sc=r.scenario;model=r.modello;tag='_'.join(['TR',model,sc,case])
 lots={int(z.id):int(z.q) for z in holds.query('prova==@case and modello==@model and scenario==@sc').itertuples()}
 assert abs(sum(q*o[-1,ids.index(j)] for j,q in lots.items())-r.quote)<1e-5
 cash=r.cassa;rights=r.diritti;tr=traces[tag]
 urgency=set()
 for j in lots:
  recent=tr[(tr[:,1]==j)&((tr[:,2]==3)|(tr[:,6]>0))]
  if recent[-1,2]==3 or recent[-1,9]==1:urgency.add(j)
 assert len(urgency)==r.aperti_finali
 med={j:hist[:-1,ids.index(j)].tolist() for j in lots}
 fr,fee,slip=(.1,.0015,.001) if sc[0]=='c' else (.01,.003,.005)
 for ix,day in enumerate(ds):
  rest=0.;units=0
  for j,q in list(lots.items()):
   if not q:continue
   line=bars[j].loc[day]
   assert line.split_ratio==1 and line.observed and line.high>=line.open>=line.low>0 and line.volume>0,(j,day)
   if ix==0:
    assert line.open==o[-1,ids.index(j)] and line.volume==v[-1,ids.index(j)]
   else:rights+=q*line.dividend
   history=np.quantile(med[j][-20:],.25 if 'Q' in case else .50)
   qty=min(q,int(fr*min(history,line.volume)))
   price=line.open*(1.-slip if j in urgency else 1.)*(.999 if '10pb' in case else 1.)
   if qty:cash+=qty*price*(1-fee)-1
   med[j].append(line.volume);lots[j]-=qty;units+=lots[j];rest+=lots[j]*line.open
   events.append(dict(serie=tag,data=day.date(),simbolo=cat.symbol.iloc[j],inizio=q,vendute=qty,fine=lots[j],urgente=j in urgency,storico=history,volume=line.volume,controvalore=qty*price))
  summary.append(dict(modello=model,scenario=sc,prova=case,apertura=ix+1,data=day.date(),cassa=cash,diritti=rights,residuo=rest,totale=cash+rights+rest,residuo_pct=100*rest/(cash+rights+rest),linee=sum(x>0 for x in lots.values())))
a=pd.DataFrame(summary)
base=a.query("modello=='Z' and scenario=='c1' and prova=='G7'")
np.testing.assert_allclose(base[['cassa','diritti','residuo','totale']].values,pd.read_csv(H/'risultati/smobilizzo.csv')[['cassa','diritti','residuo','totale']].values,rtol=0,atol=1.e-7)
a.to_csv(p/'smobilizzo.csv',index=False)
pd.DataFrame(events).to_csv(p/'vendite_finali.csv',index=False)
b=a[(a.apertura.isin([5,len(ds)]))&(a.prova.isin(['G7','QDP','P','DP']))]
b.to_csv('out/liquidazione.csv',index=False,float_format='%.10g')
print(b.query("modello=='Z' and scenario in ['c1','s1']").round(2).to_string(index=False))
