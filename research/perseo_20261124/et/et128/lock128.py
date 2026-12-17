"""Generate prior-only distances. Run from et/."""
import os,sys,hashlib,tempfile
sys.path.insert(0,'et127')
import sim as prior
from sim import M,rd,Path,ProcessPoolExecutor,pd,np
out=Path('et128/out');out.mkdir(exist_ok=True)
def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def estimates(cl,lo):
    sd=np.log(cl).diff().rolling(63,min_periods=50).std().shift()
    loss=(1-lo/cl.shift()).where((lo>0)&(cl.shift()>0))
    quant=loss.rolling(126,min_periods=100).quantile(.975).shift()
    return {'vol':3*sd,'tail':quant}
def prepare(h,names,check=False):
    idx=pd.DatetimeIndex(h.raw['dates']);cols=names[:-2]
    j=pd.Index(h.raw['names']).get_indexer(cols);assert min(j)>=0
    cl,lo=[pd.DataFrame(h.raw[f][:,j],index=idx,columns=cols) for f in ('close','low')]
    pred=estimates(cl,lo)
    if check:
        for dt in ['2022-01-03','2023-02-01','2024-06-14','2025-06-30','2026-01-30']:
            k=idx.searchsorted(dt)
            short=estimates(cl.iloc[:k+1],lo.iloc[:k+1])
            for s,x in short.items():np.testing.assert_allclose(x.iloc[-1],pred[s].iloc[k],atol=1.e-12,rtol=0)
        # Direct computation of the two statistics on prefixes strictly before the decision.
        for k in range(idx.searchsorted('2022'),len(idx),43):
            px=cl.iloc[k-127:k].to_numpy();l=lo.iloc[k-126:k].to_numpy()
            valid=np.isfinite(px[:-1])&(px[:-1]>0)&(l>0)&np.isfinite(l)
            for col in range(len(cols)):
                logret=np.diff(np.log(px[-64:,col]));logret=logret[np.isfinite(logret)]
                moves=(1-l[:,col]/px[:-1,col])[valid[:,col]]
                for s,t in [('vol',3*np.std(logret,ddof=1) if len(logret)>=50 else np.nan),('tail',np.quantile(moves,.975) if len(moves)>=100 else np.nan)]:
                    a=pred[s].iat[k,col]
                    assert (np.isnan(a) and np.isnan(t)) or abs(a-t)<1.e-10
    dist={};missing={};lines=[h.m+' names '+hashlib.sha256('|'.join(names).encode()).hexdigest()]
    for s,x in pred.items():
        w=x.loc[h.days]
        missing[s]=np.column_stack([w.isna(),np.zeros((len(w),2),bool)])
        d=np.column_stack([w.clip(.055,.12).fillna(.055),np.full((len(w),2),.055)])
        d[h.days.year<2022]=.055
        assert np.isfinite(d).all() and d.min()>=.055 and d.max()<=.12
        dist[s]=d;lines.append(' '.join([h.m,s,digest(d),digest(missing[s])]))
    return dist,missing,lines
def locked(m):
    import engine96 as e
    with e.data(m) as h:
        p=rd('et127/out/plans.csv').query('market==@m')
        _,_,names=prior.widen(h,p)
        return prepare(h,names,True)[2]
def launch(fn):
    with tempfile.TemporaryDirectory() as work:
        os.environ['ET79_Q']=work
        import core79
        core79.restore()
        with ProcessPoolExecutor(3) as pool:return list(pool.map(fn,M))
if __name__=='__main__':
    lines=sum(launch(locked),[])
    (out/'frozen.txt').write_text('\n'.join(lines)+'\n')
