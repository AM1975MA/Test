"""Diagnosi successiva al test sui soli nomi e sulla riserva di C senza F7."""
from conto.motore import run,targets,names,dates
import pandas as pd,numpy as np,sys
from pathlib import Path
sys.path.insert(0,'inputs/Perseo_F29/frozen/project/u92')
from bars import metadata
R=Path('et208')
p=pd.read_csv(R/'storia/traccia105.csv');h=dict(np.load(R/'f7/coppie.npz'))
c=pd.Index(names[:-2]);fam=metadata('TR').loc[c].family
u=pd.concat([pd.read_csv(x,usecols=['date','ticker','eligible','rank','score_date','known']) for x in sorted(Path('workhist').glob('CANDIDATI_20*.csv.gz'))])
u=u.reset_index(drop=True)
assert (u.score_date<u.date).all() and (u.known<u.date).all()
top={mon:set(fam.loc[g.sort_values(['rank','ticker']).ticker].drop_duplicates().head(10)) for mon,g in u[u.eligible&u['rank'].notna()&u.ticker.isin(c)].groupby(u.date.str[:7])}
def encode(pair):return np.array([c.get_indexer(x) for x in pair])
def sim(k,z,mask):
    assert z.min()>=0 and np.all(z[:,0]!=z[:,1])
    ix=h['C_ix']
    confirm=np.array([set(fam.iloc[x])<=top[str(d)[:7]] for x,d in zip(z,dates[ix])])
    a,nav,f=run(ix[mask],z[mask],confirm=confirm[mask],ramo='C')
    a.update(variante=k,n=len(ix[mask]),differenti=np.sum(np.any(np.sort(z[mask])!=np.sort(h['C_pre'][-1,mask]),axis=1)))
    return a
rows=[]
for k in ['','csv_','full_']:
    z=encode(p[[k+'a',k+'b']].values)
    rows.append(sim(k or 'rif',z,np.ones(len(p),bool)))
monthly=p.kind.values=='M';reg=p.region.str.split('|')
sel=encode([pair if isinstance(pair,list) and len(pair)==2 else [x.a,x.b] for pair,x in zip(reg,p.itertuples())])
rows.append(sim('mensile',h['C_pre'][-1],monthly))
rows.append(sim('U91+1_ripiego',sel,monthly))
ref=pd.read_csv(R/'sintesi.csv').query('modello=="U-A" and scenario=="base"').set_index('variante')
for i,name in [(0,'C_noF7'),(3,'CM_noF7')]:
    assert abs(rows[i]['finale']-ref.loc[name,'finale'])<1e-7
df=pd.DataFrame(rows);df.to_csv(R/'precisione.csv',index=False)
print(df[['variante','differenti','n','cagr','finale','calo']])
