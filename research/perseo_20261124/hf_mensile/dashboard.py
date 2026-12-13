"""Generate an offline reader from the committed research tables."""
import pandas as pd,numpy as np,json
from pathlib import Path
src=Path('results')
def get(k):
 return pd.read_csv(src/k)
s=get('metriche.csv.gz').query("period=='main'")
d=get('d2_metriche.csv.gz').query("period=='main'")
m=get('mesi.csv.gz')
b=get('bande_economiche.csv.gz').query('block==6')
p=get('predittive.csv.gz').query("sample=='own' and metric=='IC' and ref=='orig_score'")
a=get('criteri.csv')
assert not a.ok_economico.any()
raw={}
for rec in s.itertuples():
 arm,market,sc=rec.arm,rec.market,rec.scenario
 ref=arm.split('_')[0] if '_' in arm else 'UNICA'
 net=m[(m.arm==arm)&(m.market==market)&(m.scenario==sc)].sort_values('month')
 level=np.exp(np.r_[0,net.log.cumsum()])*100
 assert len(level)==59 and abs(rec.final/rec.initial*100-level[-1])<1e-8
 sub=b[(b.market==market)&(b.arm==arm)&(b.ref==ref)]
 ic=p[(p.market==market)&(p.arm==arm)].set_index('support')['mean']
 d2=d[(d.market==market)&(d.arm==arm)&(d.scenario==sc)].cagr.item()
 interval=[round(100*y,3) for y in sub.iloc[0][['lo','hi']]] if len(sub) and sub.lo.notna().all() else None
 raw[market+'_'+sc+'_'+arm]=[round(100*rec.cagr,5),round(100*rec.maxdd,4),int(rec.changes),np.round(level,2).tolist(),round(100*d2,5),interval,round(ic.get('primary',0),4),round(ic.get('month',0),4)]
template=Path('dashboard.tpl').read_text()
Path('Perseo_HF01.html').write_text(template.replace('DATA_HERE',json.dumps(raw,separators=(',',':'),allow_nan=False)))
