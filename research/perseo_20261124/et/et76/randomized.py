"""ET78. Nested opportunity sets. Save each distinct ledger once per comparison in plain npz."""
from ledger import *
from io import BytesIO
from math import comb
TRACK=H/'tables'
def random_book(job):
    m,chosen=job
    x=book(m,chosen)
    r=dict(terminal=x.nav[-1],**C.stats(x))
    return r,(x.nav,x.i.astype('<u2'),x.j.astype('<u2'),np.asarray([t['kind'] for t in x.tr],dtype=str),x.v,x.fee)
def store_batch(results,m,rule,start,rows):
    # All arrays are numeric or Unicode and loadable with allow_pickle=False.
    c=inputs(m)[0]
    nv,ix,tk,kind,amount,fee=zip(*results)
    names,cat=np.unique(np.concatenate(kind),return_inverse=True)
    data=dict(trials=np.arange(start,start+len(nv)),date=c.days.strftime('%Y-%m-%d').to_numpy(dtype=str),
              tickers=np.asarray(c.names,dtype=str),kind_labels=names,
              nav=np.stack(nv),offsets=np.cumsum([0]+[len(v) for v in ix]),day=np.concatenate(ix),
              ticker=np.concatenate(tk),kind=cat.astype('u1'),notional=np.concatenate(amount),fee=np.concatenate(fee))
    assert np.max(cat)<256 and c.n<65536 and len(c.names)<65536
    buf=BytesIO()
    np.savez_compressed(buf,**data)
    b=buf.getvalue()
    if len(b)>570000:
        h=len(nv)//2
        store_batch(results[:h],m,rule,start,rows[:h])
        store_batch(results[h:],m,rule,start+h,rows[h:])
        return
    name=f'r_{m}_{rule}_{start:04d}.npz'
    (TRACK/name).write_bytes(b)
    for i,r in enumerate(rows):
        r.update(archive=name,position=i)
        assert r['trial']==start+i and r['terminal']==nv[i][-1]
def main():
    for m in M:inputs(m)
    stats=[]
    with pool(7) as w:
        for m in ['TR','EU','USA']:
            c,_,z,_=inputs(m)
            for k in (2,1,0):
                r=D[k]
                sel=np.flatnonzero(z[r])
                eligible=np.flatnonzero(z[D[k-1]]) if k else np.arange(58)
                assert np.isin(sel,eligible).all()
                a=rd('accounts').query('market==@m and rule==@r and scenario=="base" and year==2022').iloc[0]
                tag=dict(market=m,rule=r,universe=D[k-1] if k else 'all',available=len(eligible),chosen=len(sel),
                         possibilities=comb(len(eligible),len(sel)),observed=a.cagr,mdd=a.mdd)
                if len(sel) in [0,len(eligible)]:
                    stats.append(dict(**tag,trials=0,distinct=0))
                    continue
                rng=np.random.default_rng([781216,M.index(m),k])
                picks=[tuple(np.sort(rng.choice(eligible,len(sel),replace=False))) for _ in range(1000)]
                unique=list(dict.fromkeys(picks))
                print('starting',r,m,len(unique),flush=True)
                # Repeated draws of a subset have the same continuous path.
                rows=[]; paths=[]; index={u:j for j,u in enumerate(unique)}
                for j,(summary,path) in enumerate(w.map(random_book,[(m,s) for s in unique],chunksize=3)):
                    rows.append(dict(trial=j,choices='|'.join(z.month.iloc[list(unique[j])]),**summary))
                    paths.append(path)
                    if len(paths)==26 or j==len(unique)-1:
                        store_batch(paths,m,r,j+1-len(paths),rows[-len(paths):])
                        paths=[]
                records=pd.DataFrame([dict(draw=i,**rows[index[pick]]) for i,pick in enumerate(picks)])
                pack(records,'sim_'+m+'_'+r)
                beats=records.cagr>=a.cagr-1e-10
                safe=records.mdd>=a.mdd-1e-10
                stats.append(dict(**tag,trials=len(picks),distinct=len(unique),at_least=beats.sum(),both=(beats&safe).sum(),
                    median=records.cagr.median(),mean=records.cagr.mean(),q05=records.cagr.quantile(.05),q95=records.cagr.quantile(.95),
                    worst_error=records.error.max()))
                print(stats[-1],flush=True)
                save(stats,'random')
    assert len(stats)==9
    save(stats,'random')
if __name__=='__main__':main()
