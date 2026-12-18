"""ET134B. Independent partition, availability, access and joint confidence checks."""
import itertools
from pathlib import Path
import numpy as np
import pandas as pd
import review as check

B = Path('et134/b')
v = check.v
MODEL = ['ORIG','I','R','H','U','L07','ET90','VOL']
COUNT = ['out10','out20','up_lost','dn_lost','up_added','dn_added']


def independent_months():
    z,log,days,y = check.reconstruct()
    check.verify_locked(z,log)
    # I uses the induced rank of ORIG on the fixed set rather than a resorted forecast.
    members = z[z.R<=10].join(y[v.K])
    subset = members.groupby(v.K).ORIG.rank().astype(int).rename('I')
    frozen = v.read(B/'first10.csv').set_index('row',verify_integrity=True).I
    pd.testing.assert_series_equal(subset,frozen)
    assert len(subset)==1740
    z['I'] = z.R.copy()
    z.loc[subset.index,'I'] = subset
    late = v.read('et132/b/clock.csv').set_index(v.K)
    results, changes = [], []
    weights = 1/np.log2(2+np.arange(10))
    for (m,d),obs in y.loc[z.index].groupby(v.K):
        if not days.at[(m,d),'complete']:
            continue
        r = z.loc[obs.index]
        known = late.at[(m,d),'known']
        assert known==days.at[(m,d),'known']
        after = late.at[(m,d),'prev'] > known
        ok = obs.valid
        full = (r.loc[~ok]>10).all().all()
        two = (r.loc[~ok,MODEL]>2).all().all()
        if not two:
            assert not full
            continue
        month = d[:7]
        ideal = weights[:int(obs.up.sum())].sum()
        for k in MODEL:
            first = obs.loc[r[k].nsmallest(10).index]
            up,down = first.up.to_numpy(int),first.dn.to_numpy(int)
            t2 = (up[:2]-down[:2])@weights[:2]/weights[:2].sum()
            ndcg = up@weights/ideal if full and 0<obs.up.sum()<ok.sum() else np.nan
            results.append([m,month,full,after,k,t2,sum(up[:2]),sum(down[:2]),ndcg])
        old = r.ORIG<=2
        lost = old & (r['I']>2)
        added = ~old & (r['I']<=2)
        assert lost.equals(old & (r.R>10)) and lost.sum()==added.sum()
        assert not (old & (r.ET90>20) & ~lost).any()
        changes.append([m,month,lost.sum(),(old & (r.ET90>20)).sum(),
                        obs.up[lost].sum(),obs.dn[lost].sum(),obs.up[added].sum(),obs.dn[added].sum()])
    cols = ['market','month']
    out = pd.DataFrame(results,columns=cols+['full','late','model','t2','up2','down2','ndcg10'])
    diff = pd.DataFrame(changes,columns=cols+COUNT).set_index(cols).sort_index()
    def compare_month(frame,file,fields):
        counterpart = v.read(B/file).set_index(cols)
        pd.testing.assert_frame_equal(frame[fields].sort_index(),counterpart[fields].sort_index(),
                                      check_dtype=False,atol=1e-12,rtol=0)
    compare_month(out[out.model=='I'].set_index(cols),'monthly_I.csv',['full','late','t2','up2','down2','ndcg10'])
    compare_month(diff,'changes.csv',COUNT)
    return out[out.month>='2024'].copy(), diff


def verify_sets(out,changes):
    sets = dict(main=out.full,two=out.full|~out.full,known=out.full&~out.late)
    for yr in ['2024','2025','2026']:
        sets[yr] = out.full & out.month.str.startswith(yr)
    summaries, parts = [],[]
    for name,keep in sets.items():
        tab = out[keep].copy()
        tab['sample']=name
        summaries.append(tab.groupby(['market','sample','model']).agg(
            months=('t2','size'),t2=('t2','mean'),up2=('up2','sum'),down2=('down2','sum'),
            ndcg10=('ndcg10','mean'),n10=('ndcg10','count')))
        for m,g in tab.groupby('market'):
            scores = g.pivot(index='month',columns='model',values='t2')
            ch = changes.loc[m].loc[scores.index]
            x = scores['I']-scores.R
            y = scores.ORIG-scores['I']
            assert np.allclose(y[ch.out10==0],0)
            for tag,key in [('up2','up'),('down2','dn')]:
                counts = g.pivot(index='month',columns='model',values=tag)
                assert np.array_equal(counts.ORIG-counts['I'],ch[key+'_lost']-ch[key+'_added'])
            parts.append([m,name,len(g.month.unique()),(x+y).mean(),x.mean(),y.mean(),
                          (ch.out10>0).sum(),*ch[COUNT].sum()])
    split = pd.DataFrame(parts,columns=['market','sample','months','total','order','access','months_out',*COUNT])
    for name,df in [('summary',pd.concat(summaries)),('parts',split.set_index(['market','sample']))]:
        ref = v.read(B/(name+'.csv')).set_index(df.index.names)
        pd.testing.assert_frame_equal(df.sort_index(),ref.sort_index(),check_dtype=False,rtol=0,atol=1e-12)
        print(name,len(df),'entries verified')
    print(split[split['sample']=='main'].round(6).to_string(index=False))


def simultaneous(main):
    by_month = {}
    for market,g in main.groupby('market'):
        a = g.pivot(index='month',columns='model',values='t2')
        for k,j in itertools.combinations(MODEL,2):
            by_month[market,k,j] = a[k]-a[j]
    table = pd.DataFrame(by_month).reindex(v.CAL[-34:]).to_numpy()
    values,valid = np.nan_to_num(table),np.isfinite(table).astype(float)
    delta = values.sum(0)/valid.sum(0)
    omit = [s.nsmallest(len(s)-3).mean() for s in by_month.values()]
    n = len(table)
    rng = np.random.default_rng(1342)
    result = []
    for block in (6,3,12):
        samples = []
        while sum(len(r) for r in samples)<12000:
            starts = rng.integers(0,n,(12000,(n+block-1)//block))
            indices = ((np.repeat(starts,block,axis=1)[:,:n]+np.arange(n)%block)%n)
            counts = np.zeros_like(indices,dtype=float)
            np.add.at(counts,(np.arange(len(indices))[:,None],indices),1)
            den = counts@valid
            good = den.min(1)>0
            samples.append((counts@values)[good]/den[good])
        boot = np.vstack(samples)[:12000]
        sd = boot.std(0,ddof=1)
        active = sd>=1e-12
        q = np.percentile(np.max(np.abs(boot[:,active]-delta[active])/sd[active],axis=1),95.)
        lo = np.where(active,delta-q*sd,np.nan)
        hi = np.where(active,delta+q*sd,np.nan)
        for key,row in zip(by_month,np.column_stack([delta,omit,lo,hi])):
            result.append([*key,block,*row])
    fields = ['market','model','ref','block','delta','omit3','lo','hi']
    replica = pd.DataFrame(result,columns=fields).set_index(fields[:4])
    ref = v.read(B/'bands.csv').set_index(fields[:4])
    assert len(replica)==252
    pd.testing.assert_frame_equal(replica.sort_index(),ref[replica.columns].sort_index(),
                                  check_dtype=False,atol=1e-12,rtol=0)
    print('252 bands verified, excluding zero')
    print(replica[(replica.lo>0)|(replica.hi<0)].round(6))


if __name__=='__main__':
    out,changes = independent_months()
    verify_sets(out,changes)
    simultaneous(out[out.full])
