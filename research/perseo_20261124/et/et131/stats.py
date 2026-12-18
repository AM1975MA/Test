"""One vote per informative calendar month, synchronized circular blocks across all 12 contrasts."""
from pathlib import Path
import numpy as np
import pandas as pd
O=Path('et131/out')
M=['USA','EU','TR']
K=['market','month']
def read(p):
    return pd.read_csv(O/(p+'.csv'),float_precision='round_trip')
def write(df,p):
    pd.DataFrame(df).to_csv(O/(p+'.csv'),index=False,float_format='%.13g')
def infer(test):
    calendar=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals={}
    frames=[]
    for m in M:
        sub=test[test.market==m]
        for metric,up in [('hit',1),('brier',-1)]:
            wide=sub.pivot(index='month',columns='model',values=metric)
            for ref in ['N','neutral']:
                g=up*(wide.P-wide[ref])
                assert g.notna().all()
                vals[(m,metric,ref)]=g.reindex(calendar).to_numpy()
                frames.append(dict(market=m,metric=metric,ref=ref,months=len(g),mean=g.mean(),wins=(g>1e-12).sum(),
                    changed=(abs(g)>1e-12).sum(),omit3=g.nsmallest(len(g)-3).mean(),
                    lowest_leave_one=(g.sum()-g.max())/(len(g)-1),highest_leave_one=(g.sum()-g.min())/(len(g)-1)))
    data=np.array(list(vals.values())).T
    assert data.shape==(34,12)
    B=12000
    rng=np.random.default_rng(131)
    ci=[]
    for size in [6,3,12]:
        draws=[]
        while sum(len(y) for y in draws)<B:
            starts=rng.integers(0,len(data),size=(B,(len(data)+size-1)//size))
            idx=((starts[:,:,None]+np.arange(size))%len(data)).reshape(B,-1)[:,:len(data)]
            sample=data[idx]
            n=np.isfinite(sample).sum(1)
            mask=(n>0).all(1)
            draws.append(np.nansum(sample[mask],axis=1)/n[mask])
        draws=np.vstack(draws)[:B]
        mid=np.nanmean(data,0);se=draws.std(axis=0,ddof=1)
        assert np.min(se)>1e-10
        maxT=(abs(draws-mid)/se).max(1)
        c=np.quantile(maxT,.95)
        for q,center,s in zip(frames,mid,se):
            assert abs(q['mean']-center)<1e-12
            ci.append(dict(**q,block=size,B=B,critical=c,se=s,lo=center-s*c,hi=center+s*c,
                     descriptive=q['months']<24,adjusted_p=(1+np.sum(maxT>=abs(center)/s))/(B+1)))
    write(ci,'intervals')
    return pd.DataFrame(ci)
def main():
    a,c,indi=[read(k) for k in ['monthly','coverage','individual']]
    assert not a.duplicated(K+['sample','model']).any()
    assert not c.duplicated(K+['sample']).any()
    a=a[a.month>='2024'].copy()
    c=c[c.month>='2024'].copy()
    indi=indi[indi.month>='2024'].copy()
    assert a.groupby(K+['sample']).pairs.nunique().eq(1).all()
    z=a[a['sample']=='main']
    band=infer(z)
    print(band[band.block==6][['market','metric','ref','months','wins','changed','mean','omit3','lo','hi']].to_string(index=False))
    months=z.groupby('month').market.nunique()
    groups=[a,z[z.month.isin(months[months==3].index)].assign(sample='common')]
    for year in ['2024','2025','2026']:
        groups.append(z[z.month.str.startswith(year)].assign(sample=year))
    s=pd.concat(groups)
    summary=s.groupby(['market','sample','model'],as_index=False).agg(
        months=('month','size'),pairs=('pairs','sum'),hit=('hit','mean'),brier=('brier','mean'),
        ties=('ties','sum'),confidence=('confidence','mean'),changes=('changes','sum'),
        wins=('wins','sum'),losses=('losses','sum'))
    assert np.isfinite(summary.loc[summary.model!='ORIG','brier']).all()
    both=c[c.pairs>0]
    elig=c[c['sample']!='once'].groupby(['market','sample'],as_index=False).agg(complete=('month','size'),eligible=('eligible','sum'),valid=('valid','sum'),both_extreme=('both_extreme','sum'))
    controls=both.groupby(['market','sample'],as_index=False).agg(months=('month','size'),pairs=('pairs','sum'),
       involved=('involved','sum'),up=('up','sum'),dn=('dn','sum'),families=('families','sum'),
       max_reuse=('reuse','max'),dvol=('dvol','mean'),dprob=('dprob','mean')).merge(elig,on=['market','sample'],how='outer')
    write(controls,'support')
    write(summary,'summary')
    v=indi.groupby(['market','group','model'],as_index=False).agg(months=('month','size'),n=('n','sum'),up=('up','sum'),
                 rate=('rate','mean'),pred=('pred','mean'),hit=('hit','mean'),brier=('brier','mean'),non_neutral=('non_neutral','sum'))
    write(v,'sign')
    print(controls[controls['sample'].isin(['blind','main','once'])].to_string(index=False))
    print(summary[summary.model.isin(['N','P','ORIG','E'])].pivot(index=['market','sample'],columns='model',values='hit').join(summary[summary.model=='P'].set_index(['market','sample'])[['months','pairs','brier']]).to_string())
    print(v[v.model.isin(['N','P','H','E'])].pivot(index=['market','group'],columns='model',values='brier').to_string())
if __name__=='__main__':main()
