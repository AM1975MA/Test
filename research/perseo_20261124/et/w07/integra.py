"""Verifica congiunta ammissioni da prezzi, punteggi ricostruiti, graduatorie e top 10."""
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W07')
qa=[]
for m in ['TR','USA','EU']:
 raw=np.load('adm/'+m+'.npz');h=pd.DataFrame(raw['cl'],index=pd.DatetimeIndex(raw['dates']),columns=raw['names'])
 d=h.loc['2020':].index;d=d[~d.to_period('M').duplicated()]
 src=Path('usa/results/usa.csv.gz') if m=='USA' else Path('scores/output/prova')/(m+'_score.csv.gz')
 a=pd.read_csv(src,parse_dates=['signal_date']).pivot(index='signal_date',columns='ticker',values='score')
 ref=pd.concat([pd.read_csv(x,parse_dates=['date','known','score_date']) for x in sorted(Path('workhist').glob(('' if m=='TR' else m)+'CANDIDATI_20*.csv.gz'))],ignore_index=True)
 rows=[]
 for t in d[d<'2026-11-02']:
  cutoff=h.index.searchsorted(t);p=h.iloc[cutoff-1];eligible=p.gt(0)
  first=a.index.searchsorted(t)-1;sig=a.index[first];v=a.loc[sig].reindex(h.columns)
  rank=v.where(eligible).rank(method='max',ascending=False)
  q=ref[ref.date==t].set_index('ticker').loc[h.columns]
  assert (q.known==p.name).all() and (q.score_date==sig).all() and max(sig,p.name)<t
  diff=(rank.fillna(0)!=q['rank'].fillna(0))
  qa.append([m,t,p.name,sig,len(q),int(eligible.sum()),int((eligible!=q.eligible).sum()),int(diff.sum()),int((diff&((rank<=10)|(q['rank']<=10))).sum()),int(((v>0)!=(q.score>0)).sum())])
  rows.append(pd.DataFrame(dict(ticker=h.columns,date=t,known=p.name,score_date=sig,eligible=eligible.values,score=v.values,rank=rank.values)))
 pd.concat(rows).to_csv(B/(m+'_ricalcolo.csv.gz'),index=False)
z=pd.DataFrame(qa,columns='area formazione noto punteggio righe ammessi scarti_ammissioni scarti_rango scarti_top10 scarti_segno'.split())
z.to_csv(B/'integrazione.csv',index=False)
print(z.groupby('area').sum(numeric_only=True).to_string())
assert len(z)==246 and z.righe.sum()==177120 and not z.filter(regex='scarti').values.any()
