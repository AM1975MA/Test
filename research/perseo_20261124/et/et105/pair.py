"""ET105. Direct monthly challenger minus incumbent price return, prequential quarterly fits."""
import sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent
P=H.parent;O=H/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et79'))
import core79 as z
M=z.M;K=z.D;MOD=['role','b','prior','pair']
X=['move21','move63','direction','vol_ratio','position_ratio']
def previous(n):
    return pd.read_csv(P/(n+'.csv'),float_precision='round_trip')
def read(n):
    return pd.read_csv(O/(n+'.csv'),float_precision='round_trip')
def write(data,n):
    pd.DataFrame(data).to_csv(O/(n+'.csv'),index=False,float_format='%.17g')
def pack(v,n):
    b=gzip.compress(v.to_csv(index=False,float_format='%.17g').encode(),compresslevel=6,mtime=0)
    if len(b)>350000:
        h=len(v)//2;pack(v.iloc[:h],n+'_a');pack(v.iloc[h:],n+'_b')
    else:(O/(n+'.csv.gz')).write_bytes(b)
def unpack(n):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(n+'*.csv.gz'))],ignore_index=True)

def features(h,i,j):
    a=h[:,[i,j]]
    valid=np.isfinite(a).all(1)
    if not valid[-5:].any():return np.full(5,np.nan)
    r=np.diff(np.log(a),axis=0)
    out=[]
    for d,minimum in [(21,14),(63,42)]:
        u=r[-d:]
        u=u[np.isfinite(u).all(1)]
        if len(u)<minimum:return np.full(5,np.nan)
        dx=u[:,0]-u[:,1]
        out.append(dx.sum()/(np.sqrt(len(dx))*max(1e-6,dx.std(ddof=1))))
    sig=np.maximum(1e-6,u.std(0,ddof=1))
    return np.array(out+[np.sign(dx).mean(),np.log(sig[0]/sig[1]),np.log((j+1)/(i+1))])

def history(db):
    rows=[]
    for t in db.values():
        if not t.ready or t.dt<'2020':continue
        assert t.prev<t.dt<t.end and t.h.shape[0]==64
        ij=t.sw
        x=np.array([features(t.h,i,j) for i,j in ij])
        good=np.isfinite(x).all(1)
        if not good.any():continue
        dy=t.y[ij[:,0]]-t.y[ij[:,1]]
        assert np.isfinite(dy).all()
        rows.append((t.m,t.dt,t.end,x[good],dy[good]))
    return rows

def fit(history,cut):
    coef=[];G=np.zeros((5,5));rhs=np.zeros(5)
    for m in M:
        a=[r for r in history if r[0]==m and r[2]<cut]
        assert len(a)>=12 and len(set(t[1] for t in a))==len(a)
        w=np.concatenate([np.full(len(y),1/len(y)/len(a)) for _,_,_,x,y in a])
        x=np.concatenate([t[3] for t in a]);y=np.concatenate([t[4] for t in a])
        mu=w@x;std=np.sqrt(w@((x-mu)**2))
        u=np.clip((x-mu)/std,-4,4);adj=w@u;u-=adj
        alpha=w@y
        G+=u.T@(w[:,None]*u)/len(M)
        rhs+=u.T@(w*(y-alpha))/len(M)
        coef.append(dict(market=m,cut=cut,last=max(t[2] for t in a),months=len(a),observations=len(y),
                         alpha=alpha,mu=mu,std=std,adj=adj))
    beta=np.linalg.solve(G+np.eye(len(X)),rhs)
    return {t['market']:dict(t,beta=beta) for t in coef}
def predict(t,x):
    return t['alpha']+(np.clip((x-t['mu'])/t['std'],-4,4)-t['adj'])@t['beta']
def flat(t):
    return {**{k:v for k,v in t.items() if np.ndim(v)==0},
            **{k+'_'+col:p for k,v in t.items() if np.ndim(v)>0 for col,p in zip(X,v)}}

def main():
    db,meta=z.panel()
    pd.testing.assert_frame_equal(meta.fillna(''),previous('et79/out/coverage').fillna(''),check_dtype=False)
    hist=history(db)
    f=previous('et83/out/forecast')
    b=previous('et83/out/observed_forecast')[K+['gate']].rename(columns={'gate':'b_go'})
    f=f.merge(b,on=K,validate='1:1')
    assert len(f)==174 and (f.gate<=f.b_go).all() and (f.b_go<=f.eligible).all()
    assert (f.cut==pd.to_datetime(f.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d')).all()
    write(f[K+['month','cut','action','old','challenger','veto','reason','eligible','gate','b_go']],'calendar')
    old=previous('et99/out/wider')
    p=previous('et99/out/params').pivot(index=['market','cut'],columns='role',values='n').min(axis=1)
    f=f.loc[f.eligible,K+['month','cut','action','old','challenger','weight','cost','raw','gate','b_go','fallback']].copy()
    f=f.merge(old[K+['action','old','challenger','gate','cal_gross','cal_net','cal_go']],
              on=K+['action','old','challenger','gate'],validate='1:1')
    assert len(f)==154 and f.gate.sum()==55 and f.cal_gross.notna().all()
    f['prior_go']=f.cal_go&f.gate;f['prior_gross']=f.cal_gross
    f['ridge_go']=f.raw-f.cost>1e-12
    ps=[];coef=[];audit=[]
    for q in sorted(f.cut.unique()):
        c=fit(hist,q)
        prefix=fit([r for r in hist if r[2]<q],q)
        shock=fit([(m,d,e,x,y if e<q else 1000-y) for m,d,e,x,y in hist],q)
        for m in M:
            assert flat(c[m])==flat(prefix[m])==flat(shock[m])
            coef.append(flat(c[m]))
        for r in f[f.cut==q].itertuples(index=False):
            m=r.market;t=db[m,r.month]
            assert t.prev<t.dt==r.date and t.g.plan_known.max()<t.dt and t.g.rank_known.max()<t.dt
            i,j=t.sw[list(t.z.action[1:]).index(r.action)];assert (t.ix[i],t.ix[j])==(r.challenger,r.old)
            x=features(t.h,i,j)
            y=predict(c[m],x)
            np.testing.assert_equal([y,y],[predict(prefix[m],x),predict(shock[m],x)])
            ps.append(dict(**r._asdict(),**dict(zip(X,x)),rank_new=i+1,rank_old=j+1,latest=t.prev,
                           archive=t.arch,n99=int(p.loc[(m,q)]),role=c[m]['alpha'],estimate=y))
        audit.append(dict(cut=q,dates_used=sum(t[2]<q for t in hist),dates_shocked=sum(t[2]>=q for t in hist),
                          forecasts=int((f.cut==q).sum()),max_delta_prefix=0,max_delta_shock=0))
    d=pd.DataFrame(ps).sort_values(K)
    for label,col in [('role','role'),('pair','estimate')]:
        d[label+'_gross']=d.weight*d[col]
        d[label+'_net']=d[label+'_gross']-d.cost
        d[label+'_go']=d[label+'_net']>1e-12
    assert (d.latest<d.date).all()
    write(d,'decisions');write(coef,'coefficients');write(audit,'clock')
    print(d.groupby('market')[['gate','b_go','prior_go','role_go','pair_go','estimate']].agg(['count','sum']).to_string())
if __name__=='__main__':main()
