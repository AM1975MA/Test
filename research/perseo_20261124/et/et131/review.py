"""Independent checks for ET131. Run from et/ with --refs or, after scoring, --score.
Read-only. No imports from the forecasting, pair-selection or scoring implementations.
"""
from pathlib import Path
import argparse
import hashlib
import io
import zipfile
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.spatial import cKDTree

ROOT = Path('et131')
M = ['USA','EU','TR']
K = ['market','date']
Q = Path('inputs/ETF/Perseo_Q_Ricerca_20261213.zip')


def verify(file):
    for line in file.read_text().splitlines():
        expected, name = line.split()
        with open(name, 'rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == expected, name


def read(path):
    return pd.read_csv(path, float_precision='round_trip')


def archive():
    def parts(stem):
        return pd.concat([read(p) for p in sorted(Path('et119/out').glob(stem+'_*.csv.gz'))],
                         ignore_index=True)
    f = parts('forecast')
    a = np.vstack([np.load(x, allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(f) == 120814 and f.ok.sum() == len(a)
    f.loc[f.ok, ['lv','N','noA']] = a[:,[0,3,4]]
    f['A'] = f.p + f.down
    f['O'] = f.sign
    f['V'] = f.pvol / f.A
    out = f.merge(parts('outcome'), on=K+['ticker'], how='left', validate='one_to_one')
    assert out.complete.notna().all()
    return out


def matching(g, width=.05, dp=.01):
    # A range search in log volatility, followed by direct checks and index sorting.
    v, a, fam = [g[k].to_numpy() for k in ('lv','A','family_id')]
    i,j = cKDTree(v[:,None]).query_pairs(np.log1p(width)+1.e-12,output_type='ndarray').T
    take = ((fam[i]!=fam[j]) & (np.abs(a[i]-a[j])<=dp) &
            (np.maximum(np.exp(v[i]),np.exp(v[j]))<=
             (1.+width)*np.minimum(np.exp(v[i]),np.exp(v[j]))))
    i,j = i[take],j[take]
    order = np.lexsort((j,i))
    return i[order], j[order]


def oriented(g, pair):
    i,j=pair
    status = g.up.to_numpy(int) - g.dn.to_numpy(int)
    q = status[i]*status[j] == -1
    u,v = i[q], j[q]
    return np.where(status[u]>0,u,v), np.where(status[u]>0,v,u)


def accuracy(score, i, j):
    return ((score[i]>score[j]).sum()+.5*(score[i]==score[j]).sum())/len(i)


def previous(g, name):
    s, b = g.N.to_numpy(), g.O.to_numpy()
    return {'N':s,'O':b,'neutral':np.full(len(g),.5),'NO':(s+b)/2,'O0':(b+.5)/2,
            'N0':(s+.5)/2,'NO0':(s+b+.5)/3}[name]


def refs(frame):
    old = read('et122/out/paired.csv').query("case!='once'").set_index(K+['scope','case'])
    older = read('et130/out/diagnosi.csv').query("item=='pair_auc'").set_index(['market','month'])
    choices = read('et130/lock/scelte.csv').query("layer=='L04'").set_index(K)
    checked = set()
    seen = set()
    for (m,t), allrows in frame.groupby(K):
        g = allrows[allrows.ok]
        assert not g[['N','O','V','A','lv','noA']].isna().any().any()
        if not allrows.complete.all():
            continue
        for case,width,dp in [('tight',.02,.005), ('main',.05,.01), ('wide',.10,.02)]:
            hi,lo = oriented(g, matching(g,width,dp))
            rep = g.rep.to_numpy()
            for scope,sel in [('all',np.ones(len(hi),bool)), ('rep', rep[hi] & rep[lo])]:
                i,j = hi[sel], lo[sel]
                if not len(i):
                    continue
                key = (m,t,scope,case)
                row = old.loc[key]
                assert row.pairs == len(i) and row.involved == len(set(i)|set(j))
                for model in ('O','V','N','noA'):
                    assert abs(accuracy(g[model].to_numpy(),i,j)-row[model])<1.e-11
                checked.add(key)
                if case=='main' and scope=='all' and t>='2024':
                    past = choices.loc[m,t]
                    assert past['last']<past.cut<=t
                    q = older.loc[m,t[:7]]
                    assert q.n == len(i)
                    np.testing.assert_allclose([q.ref,q.new,q.simple],
                        [row.N,accuracy(previous(g,past.selected),i,j),.5],atol=1.e-11,rtol=0.)
                    seen.add((m,t[:7]))
    assert set(old.index)==checked and set(older.index)==seen
    print('ET122 and ET130 matched months x configurations',len(checked),len(seen))
    print('ET130 discordant pairs',older.groupby(level='market').n.sum().to_dict())


def bars(m):
    with zipfile.ZipFile(Q) as archive:
        def table(s):
            return read(io.BytesIO(archive.read('prova/data/'+s+'.csv')))
        with np.load(io.BytesIO(archive.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz'))) as z:
            dates = pd.DatetimeIndex(z['dates'])
            names = pd.Index(z['names'])
            c, o = [z[k].astype(float) for k in ('close','open')]
        if m!='USA':
            mods = [table('d_variazioni')]
            if m=='TR':
                mods.append(table('d_ottobre_locale'))
            for row in pd.concat(mods).query("market==@m and uso=='scambi'").itertuples():
                i,j=dates.get_loc(row.day),names.get_loc(row.ticker)
                assert np.isnan(c[i,j])
                c[i,j],o[i,j]=row.close,row.open
    assert dates.is_monotonic_increasing and dates.is_unique and names.is_unique
    return dates,names,c,o


def design(t,raw):
    dates,names,c,o=raw
    dt=t.date.iat[0]
    k=dates.get_loc(dt)
    assert k>=64 and dates[k-1] < pd.Timestamp(dt)
    j=names.get_indexer(t.ticker)
    assert j.min()>=0 and len(np.unique(j))==len(t)
    C,O=c[k-64:k,j],o[k-63:k,j]
    C=np.where(C>0,C,np.nan)
    O=np.where(O>0,O,np.nan)
    rep=t.rep.to_numpy()
    def centered(x):
        ref=x[:,rep]
        median=np.nanmedian(ref,axis=1)
        median[np.isfinite(ref).sum(1)<10]=np.nan
        return x-median[:,None]
    rr=centered(np.log(C[1:]/C[:-1]))
    intra=centered(np.log(C[1:]/O))
    night=centered(np.log(O/C[:-1]))
    ok=t.ok.to_numpy()
    count=np.isfinite(rr)
    assert np.array_equal(ok,(count.sum(0)>=42)&(count[-21:].sum(0)>=14))
    g=t[ok]
    sd=np.exp(g.lv.to_numpy())
    np.testing.assert_allclose(np.maximum(1.e-6,np.nanstd(rr[:,ok],axis=0,ddof=1)),
                               sd,atol=1.e-12,rtol=0.)
    r=rr[:,ok]
    def block(h):
        return np.nansum(h,axis=0)/(sd*np.sqrt(len(h)))
    first,mid,last=np.split(r,3)
    three=np.array([np.nansum(s,axis=0) for s in (first,mid,last)])
    good=np.all([np.isfinite(x).sum(0)>=14 for x in (first,mid,last)],axis=0)
    persist=np.where(good,np.sign(three).mean(0),0.)
    accel=np.where(good,(three[2]-three[0])/(sd*np.sqrt(42)),0.)
    delta=(intra-night)[-21:,ok]
    factor=np.where(np.isfinite(delta).sum(0)>=14,block(delta),0.)
    x=np.stack((block(r[-5:]),block(r[-21:-5]),block(r[:-21]),persist,accel,factor),axis=1)
    x=np.clip(x,-3.,3.)
    basis=np.column_stack([np.ones(len(g)),g.lv,g.A])
    u,s,_=np.linalg.svd(basis,full_matrices=False)
    assert s.min()>1.e-10
    residual=x-u@(u.T@x)
    assert np.max(np.abs(basis.T@residual))<1.e-7
    scale=residual.std(axis=0)
    z=(residual-residual.mean(0))/np.where(scale>1.e-12,scale,1.)
    return np.clip(z,-3.,3.)


def solve(history, base):
    b=np.zeros(6)
    if len(history)<6:
        return b
    x=np.vstack([d for d,_,_ in history])
    intercept=np.concatenate([a for _,a,_ in history])*base
    wt=np.concatenate([np.full(len(d),1./(len(d)*len(history))) for d,_,_ in history])
    assert abs(wt.sum()-1.)<1.e-10
    for _ in range(25):
        failures=expit(-intercept-x@b)
        grad=b-x.T@(wt*failures)
        if abs(grad).max() < 1.e-12:
            return b
        hessian=np.eye(6)+(x.T*(wt*failures*(1.-failures)))@x
        b-=np.linalg.solve(hessian,grad)
    raise AssertionError('No convergence')


def verify_scores(frame):
    frozen=pd.concat([read(p) for p in sorted((ROOT/'lock').glob('prob_*.csv.gz'))],ignore_index=True)
    assert np.array_equal(frozen.row,frame[frame.ok].index)
    frozen=frozen.set_index('row')
    assert frozen.index.is_unique and ((frozen>0)&(frozen<1)).all().all()
    monthly=read(ROOT/'out/monthly.csv').query("sample=='main'").set_index(['market','month','model'])
    assert monthly.index.is_unique
    largest=0.
    compared=0
    forecasts=0
    fits=0
    expected=set()
    for m in M:
        raw=bars(m)
        history=[]
        for t,g0 in frame[frame.market==m].groupby('date'):
            g=g0[g0.ok]
            cut=str(pd.Period(t,freq='Q').start_time.date())
            obs=[x for x in history if x[2]<cut]
            assert all(x[2]<cut<=t for x in obs)
            X=design(g0,raw)
            base=.5*logit(g.N.to_numpy())
            p=solve(obs,1.)
            d=solve(obs,0.)
            fits+=2
            yhat=expit(np.column_stack([base+X@p,base,X@d]))
            pred=frozen.loc[g.index,['P','H','D']].to_numpy()
            largest=max(largest,abs(pred-yhat).max())
            np.testing.assert_allclose(pred,yhat,atol=1.e-6,rtol=0.)
            forecasts+=len(pred)
            if not g.complete.all():
                continue
            i,j=oriented(g,matching(g))
            if not len(i):
                continue
            assert g.end.nunique()==1 and g.end.iat[0]>t
            history.append((X[i]-X[j],base[i]-base[j],g.end.iat[0]))
            if t<'2024':
                continue
            for name,v in zip(['P','H','D','N'],[*pred.T,g.N.to_numpy()]):
                key=(m,t[:7],name)
                record=monthly.loc[key]
                pr=v[i]*(1.-v[j])/(v[i]*(1.-v[j])+v[j]*(1.-v[i]))
                assert record.pairs==len(i)
                assert abs(accuracy(v,i,j)-record.hit)<1.e-9
                assert abs(np.square(pr-1.).mean()-record.brier)<1.e-9
                expected.add(key)
                compared+=2
    assert set(k for k in monthly.index if k[2] in ['P','H','D','N'] and k[1]>='2024')==expected
    print('Independent forecasts, model calls, maximum absolute difference, paired scores',
          forecasts, fits,largest,compared)


def main():
    parser = argparse.ArgumentParser()
    option = parser.add_mutually_exclusive_group(required=True)
    option.add_argument('--refs',action='store_true')
    option.add_argument('--score',action='store_true')
    opts=parser.parse_args()
    verify(ROOT/'inputs.sha256')
    frame = archive()
    refs(frame)
    if opts.score:
        verify_scores(frame)


if __name__ == '__main__':
    main()
