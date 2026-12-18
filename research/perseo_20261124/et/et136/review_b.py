"""Independent audit of ET136B using the reproduced ET136 predictions and price archive."""
from pathlib import Path
import numpy as np
import pandas as pd
import review as check

B=Path('et136/b')
BASE={'rho':0.,'high':.2,'low':.2,'tails':.4,'net':0.}

def calculate():
    panels,y,prices,orders,z,w,fits=check.construct()
    check.check(z,w,fits)
    original=check.v.read('et136/out/monthly.csv').set_index(['market','month','model'])
    rows=[]
    for (m,t),g in panels.items():
        if t<'2024' or not g['scorable']:continue
        ret,r=check.outcome(g,prices)
        high=check.credit(ret,2)
        low=check.credit(-ret,2)
        assert np.isclose(low.sum(),2) and np.isclose(high.sum(),2)
        for k,pos in orders[m,t].items():
            ix=pos.nsmallest(2).index
            selected=g['ids'].get_indexer(ix)
            assert min(selected)>=0
            a=high[selected].mean()
            b=low[selected].mean()
            actual=r[np.argsort(pos.to_numpy())]
            rho=np.corrcoef(actual,np.arange(1,11))[0,1]
            row=original.loc[m,t[:7],k]
            assert abs(a-row.hit2)<1e-12 and abs(rho-row.rho)<1e-12
            positions=np.argsort(pos.to_numpy())
            rows.append([m,t[:7],k,rho,a,b,1-a-b,a+b,a-b,*actual,*high[positions],*low[positions]])
    cols=['market','month','model','rho','high','low','mid','tails','net']+list(range(1,11))
    cols.extend([kind+str(n) for kind in ['high','low'] for n in range(1,11)])
    df=pd.DataFrame(rows,columns=cols)
    assert len(df)==792 and np.allclose(df.high+df.low+df.mid,1.)
    return df

def uncertainty(df):
    cols={}
    for (m,k),g in df.groupby(['market','model']):
        x=g.set_index('month')
        for metric,level in BASE.items():cols[m,k,metric]=x[metric]-level
    months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=pd.DataFrame(cols).reindex(months).to_numpy()
    assert vals.shape==(34,120)
    delta=np.nanmean(vals,axis=0)
    rng=np.random.default_rng(1362)
    result=[]
    for block in (6,3,12):
        samples=[]
        while sum(len(y) for y in samples)<12000:
            start=rng.integers(0,34,size=(12000,(34+block-1)//block))
            ix=(np.repeat(start,block,axis=1)[:,:34]+np.arange(34)%block)%34
            for batch in np.array_split(ix,40):
                chunk=vals[batch]
                valid=np.count_nonzero(np.isfinite(chunk),axis=1)
                ok=(valid>0).all(axis=1)
                samples.append(np.nansum(chunk[ok],axis=1)/valid[ok])
        boots=np.vstack(samples)[:12000]
        se=boots.std(axis=0,ddof=1)
        active=se>=1e-12
        crit=np.quantile((abs(boots[:,active]-delta[active])/se[active]).max(axis=1),.95)
        for j,key in enumerate(cols):
            radius=crit*se[j] if active[j] else np.nan
            result.append([*key,block,delta[j],delta[j]-radius,delta[j]+radius])
    names=['market','model','metric','block','delta','lo','hi']
    return pd.DataFrame(result,columns=names).set_index(names[:4]).sort_index()

def summary(df):
    grouped=df.groupby(['market','model'])
    table=grouped[['rho','high','low','mid','tails','net']].mean()
    table['months']=grouped.size()
    profile=grouped[list(range(1,11))].mean()
    assert np.allclose(profile.mean(axis=1),5.5)
    return table,profile

if __name__=='__main__':
    df=calculate()
    report,profile=summary(df)
    bands=uncertainty(df)
    print(report.round(6).to_string())
    print(profile.round(3).to_string())
    print(bands[(bands.lo>0)|(bands.hi<0)].round(6).to_string())
    target=check.v.read(B/'summary.csv').set_index(['market','model']).sort_index()
    pd.testing.assert_frame_equal(report,target[report.columns],check_dtype=False,rtol=0,atol=1.e-12)
    target=check.v.read(B/'bands.csv').set_index(['market','model','metric','block']).sort_index()
    pd.testing.assert_frame_equal(bands,target[bands.columns],check_dtype=False,rtol=0,atol=1.e-12)
    details=check.v.read(B/'monthly.csv').set_index(['market','month','model']).sort_index()
    pd.testing.assert_frame_equal(df.set_index(['market','month','model']).sort_index()[details.columns],details,
                                  check_dtype=False,rtol=0,atol=1.e-12)
    target=check.v.read(B/'positions.csv').set_index(['market','model','place']).sort_index()
    for field in ('future','high','low'):
        cols=[i if field=='future' else field+str(i) for i in range(1,11)]
        val=df.groupby(['market','model'])[cols].mean().to_numpy().ravel()
        np.testing.assert_allclose(val,target[field].to_numpy(),atol=1e-12,rtol=0)
    print('ET136B verified',len(report),'summaries and',len(bands),'bands')
