"""Verifica dell'effetto della soglia di anzianità del 2024 sui soli voti D e NO_CLUSTER delle metà."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from divisioni import original,split_at,a,b,out,cat
work=Path.cwd()
for name,t in [('W10',a/'W10'),('W17',a/'W17'),('W19',a/'W19'),('D2',b/'D2')]:
    if not Path(name).exists():Path(name).symlink_to(t,target_is_directory=True)
sys.path[:0]=[str(b/'D2'),str(a/'W19')]
import piani as p
from piani import sel
p.fc=sel.load_fc()
different=split_at('2020-01-01')
swap=((original!=different).sum(axis=1)>len(cat)/2)
different[swap]=~different[swap]
rows=[]
for m in ['EU','USA','TR']:
    t=p.hist(m);p.H={m:t}
    years=t.ds[t.ix].year
    for j in range(len(original)):
        for side in ['A','B']:
            group=f'{j+1:02d}{side}'
            ok=different[j] if side=='A' else ~different[j]
            keep=ok[cat.market.eq(m).to_numpy()]
            test=p.histplan(t,keep)
            with np.load(b/f'W19/privato/piani/{group}/{m}_B.npz') as f:
                for typ in ['D','NO_CLUSTER']:
                    x,mode=test[typ];ref=f[typ]
                    ids=(x[0,:,:2]!=ref[0,:,:2]).any(1)
                    weights=~np.isclose(x[0,:,2:5],ref[0,:,2:5],atol=1.e-12,rtol=0,equal_nan=True).all(1)
                    act=ref[0,:,0]<t.n
                    assert np.array_equal(act,x[0,:,0]<t.n)
                    for year in range(2020,2027):
                        mask=act&(years==year)
                        rows.append(dict(area=m,gruppo=group,invertita=swap[j],anno=year,piano=typ,formazioni=mask.sum(),nomi_diversi=(mask&ids).sum(),pesi_riserva_diversi=(mask&weights).sum()))
    p.pair.cache_clear();p.fav.cache_clear()
    print(m,'ok',flush=True)
z=pd.DataFrame(rows);z.to_csv(out/'metafisse.csv',index=False)
print(z.groupby(['piano','anno']).sum(numeric_only=True).to_string())
