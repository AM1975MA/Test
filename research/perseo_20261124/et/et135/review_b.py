"""ET135B. Independent binary completions and all cyclic shifts of the first ten."""
from pathlib import Path
import itertools
import numpy as np
import pandas as pd
import review as check

B=Path('et135/b')
def calculate():
    z,width=check.independent()
    check.check(z,width)
    files=[]
    for line in Path('et131/inputs.sha256').read_text().splitlines():
        sha,p=line.split('  ')
        if p.startswith('et119/out/outcome_'):
            assert check.hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha
            files.append(check.read(p))
    y=pd.concat(files,ignore_index=True).loc[z.index]
    cols=check.KEY+['ticker']
    pd.testing.assert_frame_equal(y[cols],check.forecasts()[cols])
    parent=check.read('et134/out/coverage.csv').set_index(['market','month'])
    d=1/np.log2(2+np.arange(10))
    agg=pd.DataFrame(check.contrasts()).reindex(check.METHODS).fillna(0.)
    assert np.all(agg.sum(0)==0.)
    out=[];extra=[]
    for (m,t),g in y.groupby(check.KEY):
        if t<'2024' or not g.complete.all() or not (0<g.up.sum()<g.valid.sum()):continue
        pos=z.loc[g.index,check.METHODS].to_numpy(dtype=int)
        ix=np.argsort(pos,axis=0)[:10,:]
        miss=np.intersect1d(ix.ravel(),np.where(~g.valid.to_numpy())[0])
        main=parent.loc[(m,t[:7]),'status']=='full' and not len(miss)
        if not main:
            assert g.up.sum()>=10
            extra.append((m,t,len(miss),g.up.sum()))
        ideal=d[:int(g.up.sum())].sum()
        # Assign one binary relevance per unknown ETF across all methods.
        scores=[]
        for assignment in itertools.product((0.,1.),repeat=len(miss)):
            labels=g.up.to_numpy(float,copy=True)
            labels[miss]=assignment
            ordered=labels[ix]
            vals=d@ordered/ideal
            scores.append(vals@agg.to_numpy())
        low,high=np.min(scores,axis=0),np.max(scores,axis=0)
        if main:
            # One cycle gives each ETF each rank once, sufficient for a linear score.
            parts=np.stack([d@np.roll(ordered,j,axis=0)/ideal for j in range(10)])
            composition=parts.mean(0)
            within=parts[0]-composition
            front=d[:2]@ordered[:2]/ideal
            tail=d[2:]@ordered[2:]/ideal
            components=np.stack([vals,composition,within,front,tail])@agg.to_numpy()
            np.testing.assert_allclose(components[0],components[1]+components[2],rtol=0,atol=1e-14)
            np.testing.assert_allclose(components[0],components[3]+components[4],rtol=0,atol=1e-14)
        else:
            components=np.full((5,len(agg.columns)),np.nan)
        for k,name in enumerate(agg.columns):
            out.append([m,t,name,main,abs(high[k]-low[k])<1e-12,low[k],high[k],*components[:,k]])
    print('Extra dates and observed winners',extra)
    frame=pd.DataFrame(out,columns=['market','date','contrast','main','certain','low','high','delta','membership','order','first2','rest'])
    frame['month']=frame.date.str[:7]
    keys=['market','month','contrast']
    cols=['main','low','high','exact','delta','membership','order','first2','rest']
    monthly=frame.rename(columns={'certain':'exact'}).set_index(keys)[cols].sort_index()
    other=check.read(B/'monthly.csv').set_index(keys)[cols].sort_index()
    pd.testing.assert_frame_equal(monthly,other,check_dtype=False,rtol=0,atol=1e-12)
    print('Monthly contrasts verified',len(monthly))
    summary=frame.groupby(['market','contrast']).agg(months=('date','size'),main_months=('main','sum'),exact=('certain','sum'),
        low=('low','mean'),high=('high','mean'),delta=('delta','mean'),membership=('membership','mean'),order=('order','mean'),
        first2=('first2','mean'),rest=('rest','mean'))
    print(summary.loc[(slice(None),['D-R','D-X','DI-I','avgD']),:].round(7).to_string())
    print(frame[(frame.contrast=='D-R')&~frame.main].round(7).to_string(index=False))
    assert len(summary)==57
    return summary

if __name__=='__main__':
    expected=calculate()
    report=check.read(B/'summary.csv').set_index(['market','contrast']).sort_index()
    pd.testing.assert_frame_equal(expected,report[expected.columns],rtol=0,atol=1e-12,check_dtype=False)
    print('ET135B verified',len(expected),'contrasts')
