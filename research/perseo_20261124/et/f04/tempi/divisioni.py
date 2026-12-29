"""Rigenerazione congiunta delle 15 divisioni W17 e sensibilità all'anno di definizione dell'anzianità."""
from pathlib import Path
import numpy as np,pandas as pd,sys
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
cat=pd.read_csv(a/'W17/privato/universo.csv',parse_dates=['prima'])
index=cat.family.str.split(' | ',regex=False).str[0].str.lower().str.replace(r'\s+',' ',regex=True).str.strip()
assert index.equals(cat.indice)
parent=np.arange(len(cat))
def root(node):
    while parent[node]!=node:node=parent[node]
    return node
for key in [cat['isin'],cat.symbol,index]:
    for group in cat.groupby(key,sort=False).indices.values():
        for j in group[1:]:parent[root(j)]=root(group[0])
comp=pd.Series([root(i) for i in range(len(cat))])
assert comp.equals(cat.gruppo17)
def split_at(cut):
    vintage=cat.prima.lt(cut)
    x=pd.get_dummies(cat.market+'_'+cat.macro+'_'+vintage.astype(str),dtype=int)
    sectors=pd.get_dummies(cat.market,dtype=int)
    g=pd.concat([x,sectors*2],axis=1).groupby(comp).sum()
    labels=g.index.get_indexer(comp)
    buf=g.to_numpy()
    maps=[]
    for seed in range(17001,17016):
        rng=np.random.default_rng(seed)
        gap=np.zeros(buf.shape[1],dtype=int)
        side=np.ones(len(g),dtype=np.int8)
        for i in rng.permutation(len(g)):
            diff=gap@buf[i]
            side[i]=-np.sign(diff) if diff else rng.choice([-1,1])
            gap+=side[i]*buf[i]
        maps.append(side[labels]>0)
    return np.array(maps)
original=split_at('2024-01-01')
assert cat.vecchio.equals(cat.prima.lt('2024-01-01'))
rows=[]
with np.load(a/'W19/privato/universi.npz') as masks:
    for m in ['EU','TR','USA']:
        ids=cat.market.eq(m)
        for j,fold in enumerate(original,start=1):
            for side,sel in [('A',fold),('B',~fold)]:
                key=f'{j:02d}{side}'
                np.testing.assert_array_equal(sel,cat[key])
                np.testing.assert_array_equal(sel[ids],masks[f'{key}_{m}_B'])
for cutoff in ['2020-01-01','2021-01-01','2022-01-01','2023-01-01']:
    alt=split_at(cutoff)
    for j,(r,c) in enumerate(zip(original,alt),start=1):
        diff=r!=c
        # Anche invertendo i nomi A/B nell'intera divisione resta la seguente quota minima.
        align=diff if diff.sum()<=len(diff)/2 else ~diff
        for m in ['EU','TR','USA']:
            ids=cat.market.eq(m)
            valid=ids&cat.prima.lt(cutoff)
            rows.append(dict(anno=int(cutoff[:4]),divisione=j,area=m,linee=ids.sum(),con_storia=valid.sum(),cambio_anzianita=(ids&cat.vecchio&~valid).sum(),scarti_W17_W19=0,spostate=(ids&diff).sum(),spostate_allineate=(ids&align).sum(),con_storia_spostate_allineate=(valid&align).sum()))
v=pd.DataFrame(rows);v.to_csv(out/'divisioni.csv',index=False)
print(v.groupby('anno').sum(numeric_only=True).to_string())
print(v.groupby(['anno','divisione']).spostate_allineate.sum().groupby('anno').agg(['min','median','max']))
