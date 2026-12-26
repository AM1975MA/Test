"""Confronto finale a parità d'ammissioni con U76, incluse componenti U55 e U59."""
from pathlib import Path
import numpy as np,pandas as pd,sys
P=Path('output');P=P/'prova' if 'pre' in sys.argv else P
q=pd.read_csv(P/'locali.csv.gz')
rows=[]
for m in ['TR','EU']:
 a=q[q.market.eq(m)]
 x=pd.read_csv('../old/W06/ingressi/'+('TR.csv.gz' if m=='TR' else 'EU.csv'))
 delta=(x.score-(.475*x.return_rank+.525*x.hybrid_smooth)).abs()
 assert delta.max()<1e-12
 print(m,'coda',len(x),delta.max())
 x['score']=.475*x.return_rank+.525*x.hybrid_smooth
 source=pd.concat([a,x[x.signal_date>a.signal_date.max()]],ignore_index=True)
 source[['market','signal_date','ticker','score']].to_csv(P/(m+'_score.csv.gz'),index=False)
 h=pd.concat(pd.read_csv(k) for k in sorted(Path('../workhist').glob(('' if m=='TR' else 'EU')+'CANDIDATI_20*.csv.gz')))
 for day,t in h[h.date<'2026-11-02'].groupby('date'):
  sd=source.loc[source.signal_date<day,'signal_date'].max()
  assert t.score_date.eq(sd).all()
  y=source[source.signal_date==sd].set_index('ticker').score.reindex(t.ticker).to_numpy()
  rank=pd.Series(np.where(t.eligible,y,np.nan)).rank(method='max',ascending=False).fillna(0).to_numpy()
  diff=rank!=t['rank'].fillna(0).to_numpy();err=abs(t.score.to_numpy()-y)
  rows.append([m,day,sd,'U19' if sd<=a.signal_date.max() else 'estensione',len(t),np.isfinite(y).sum(),np.nanmax(err),sum(~np.isclose(t.score,y,atol=1.e-9,rtol=0,equal_nan=True)),sum(diff),sum(diff&(rank>0)&(rank<=10))])
r=pd.DataFrame(rows,columns='area formazione punteggio fonte righe validi errore errori ranghi primi10'.split())
r.to_csv(P/'confronto.csv',index=False)
print(r.groupby(['area','fonte']).agg({'formazione':'size','righe':'sum','validi':'sum','errore':'max','errori':'sum','ranghi':'sum','primi10':'sum'}).to_string())
