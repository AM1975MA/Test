"""Rebuild inputs with truncated history and recompute quarterly fits without future outcomes."""
from fit import *
from pathlib import Path
import json
models=['chr','toto','exa','large']
z,fields,a,y,support,fits=read(models)
u=select_panel(); x=np.load('tmp/x.npy')
sc=pd.read_pickle('tmp/scores.pkl')
arms=json.loads(Path('tmp/arms.json').read_text())
rows=[]
quarter_cuts=z[z.date>=B].groupby(z.date.dt.to_period('Q')).date.min().tolist()
cuts=sorted(set(quarter_cuts+[pd.Timestamp(x) for x in ('2024-06-14','2025-06-30')]+[z[z.date.dt.year==year].date.min() for year in (2020,2021)]))
for cut in cuts:
 keep=u.date.le(cut)
 alt,audit=inputs(u.loc[keep].reset_index(drop=True),cut)
 np.testing.assert_array_equal(x[keep],alt)
 err=0.;n=0
 if cut>=B:
  q=cut.to_period('Q')
  p=z.copy()
  p.loc[~p.end.lt(cut),['valid','y']]=[False,1234.]
  ss=support[support.available.lt(cut)]
  yy=y.merge(ss[K],on=K,validate='m:1')
  new=train((p,fields,a,yy,ss,fits),until=cut,only=q)[0]
  old=sc[sc.date.le(cut)&sc.quarter.eq(str(q))].reset_index(drop=True)
  pd.testing.assert_frame_equal(old[rs.KEY],new[rs.KEY])
  n=len(old);err=abs(new[arms]-old[arms]).to_numpy().max()
  assert err<1e-12
 rows.append(dict(cut=cut,n_input=len(alt),input_changed=0,actions=n,max_diff=err))
pd.DataFrame(rows).to_csv('results/prefissi_dati.csv',index=False)
