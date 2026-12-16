"""Private archive verification and prespecified 96-arm return grid. Export aggregates only."""
from rank import *
import sys,hashlib,zipfile,pickle
class Tabular(pickle.Unpickler):
    ALLOW={'pandas.core.frame.DataFrame','pandas.core.internals.managers.BlockManager',
        'pandas._libs.internals._unpickle_block','numpy._core.multiarray._reconstruct',
        'numpy.ndarray','numpy.dtype','numpy._core.numeric._frombuffer',
        'pandas._libs.arrays.__pyx_unpickle_NDArrayBacked','pandas.core.arrays.datetimes.DatetimeArray',
        'builtins.slice','pandas.core.indexes.base._new_Index','pandas.core.indexes.base.Index',
        'pandas.core.indexes.range.RangeIndex'}
    def find_class(self,module,name):
        if module+'.'+name not in self.ALLOW: raise ValueError('unexpected type')
        return super().find_class(module,name)
def main(root):
    hashes={Path(p).name:h for h,p in (s.split() for s in (ET/'et55/inputs.sha256').read_text().splitlines())}
    def unpack(stem,item):
        fn=next(k for k in hashes if k.startswith(stem))
        p=root/fn
        with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==hashes[fn]
        with zipfile.ZipFile(p) as z, z.open('results/'+item+'_full.pkl') as h:
            a=Tabular(h).load()
        return a.set_index(['market','date','ticker']).sort_index()
    r=unpack('Perseo_M4','predictions_return')
    x=read('rank_159'); x.date=pd.to_datetime(x.date)
    x=x.set_index(r.index.names).sort_index()
    checks=[]
    for head,source,col in [('ridge_raw',r,'D_H21_M6_R12'),('top_raw',unpack('Perseo_M4','predictions_top'),'D_H21_M6_R12'),
                           ('D_LIST',unpack('Perseo_M5','predictions'),'D_LIST')]:
        assert x.index.equals(source.index) and x.index.is_unique
        for c,outcome in [('native_logret','native_logret'),(head,col)]:
            np.testing.assert_allclose(x[c],source[outcome],rtol=0,atol=1e-10,equal_nan=True)
            checks.append(dict(head=head,field=c,rows=len(x),both_finite=x[c].count(),max_abs=(x[c]-source[outcome]).abs().max()))
    save(checks,'archive_parity')
    arms=list(r.filter(regex='^[DWM]_H').columns);assert len(arms)==96
    assert (r[arms].notna().all(axis=1)==x.active).all()
    z=r[x.active].reset_index()
    z=z[(z.date>='2022-01-01')&(z.date<'2026-11-01')].dropna(subset=['native_logret'])
    obs=[]
    for (m,d),t in z.groupby(['market','date']):
        if len(t)<10:continue
        X=rankdata(t[arms].to_numpy(),axis=0);X-=X.mean(0)
        y=rankdata(t.native_logret);y-=y.mean()
        ic=(y@X)/(np.linalg.norm(y)*np.linalg.norm(X,axis=0))
        obs.append(dict(market=m,month=d.strftime('%Y-%m'),**dict(zip(arms,ic))))
    v=pd.DataFrame(obs).groupby(['market','month']).mean()
    res=[];sums=[]
    for m in MARKETS:
        t=v.loc[m]
        early=t[t.index<'2024'].mean();late=t[t.index>='2024'].mean();all_ic=t.mean()
        winner=early.idxmax()
        sums.append(dict(market=m,n=len(t),early_n=sum(t.index<'2024'),late_n=sum(t.index>='2024'),
               winner=winner,ic_early=early[winner],ic_late=late[winner],rank_late=late.rank(ascending=False)[winner],
               rho=spearmanr(early,late).statistic,ridge_rank=all_ic.rank(ascending=False)['D_H21_M6_R12'],
               best_ic=all_ic.max(),median_ic=all_ic.median(),best=all_ic.idxmax()))
        for k in arms:
            res.append(dict(market=m,arm=k,n=len(t),early=early[k],late=late[k],ic=all_ic[k],
                        rank_early=early.rank(ascending=False)[k],rank_late=late.rank(ascending=False)[k]))
    save(res,'grid_96')
    print(save(sums,'grid_stability').round(4).to_string(index=False))
    # Additional simultaneous bands for all 288 rerankings, calendar gaps retained.
    q=v.unstack(level='market').reindex(M);q=q.loc[:,q.columns.sort_values()]
    good=q.notna().all(axis=1);assert good.sum()==38
    a=q[good];t=a.mean().values
    result=[]
    for l in [3,6,12]:
        idx=blocks(len(M),l)
        freq=np.zeros((len(idx),len(M)))
        np.add.at(freq,(np.arange(B)[:,None],idx),1)
        w=freq[:,good.to_numpy()]
        b=(w@a.values)/w.sum(1,keepdims=True)
        sd=b.std(0,ddof=1);mx=(abs(b-t)/sd).max(1);c=np.quantile(mx,.95)
        for j,(arm,m) in enumerate(q.columns):
            result.append(dict(market=m,arm=arm,block=l,n=len(a),ic=t[j],low=t[j]-c*sd[j],
                      high=t[j]+c*sd[j],p_max=(1+sum(mx>=abs(t[j]/sd[j])))/(B+1)))
    b=save(result,'grid_bands')
    print(b.groupby('block').agg(positive=('low',lambda s:(s>0).sum()),negative=('high',lambda s:(s<0).sum())))
if __name__=='__main__':main(Path(sys.argv[1]))
