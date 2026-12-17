"""ET108. Selection correction and exchangeable forecasts. Never use a current-month label."""
import sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent
P=H.parent;O=H/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et79'))
import core79 as z
M=z.M;K=z.D;MOD=['pair','adj','sym']
X=['mom21','MOM','mom126','distance','VOL']
Y=['spread','strong','useful']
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


def orient(t,i,j):
    x=t.g[X].values
    return np.concatenate([x[i]-x[j],(x[i]+x[j])/2],axis=-1)

def history(db,plans):
    proposals=plans.set_index(K)
    moments=[]
    for t in db.values():
        if not t.ready or t.dt<'2020':continue
        assert t.prev<t.dt<t.end
        i,j=t.sw.T
        a,b=np.r_[i,j],np.r_[j,i]
        x=orient(t,a,b)
        y=t.y[a]-t.y[b]
        strong=t.y[a]-np.median(t.y[t.V])>=.05
        targets=np.column_stack([y,strong,strong&(y>0)])
        assert np.isfinite(targets).all() and np.isfinite(x).all()
        ix=(t.m,t.dt)
        selected=None
        if ix in proposals.index:
            r=proposals.loc[ix]
            k=list(t.z.action[1:]).index(r.action)
            assert t.ix[i[k]]==r.challenger and t.ix[j[k]]==r.old
            selected=np.array([y[k]-r.estimate,*targets[k,1:]])
        moments.append((t.m,t.dt,t.end,x,targets,selected))
    return moments

def fit(hist,cut):
    G=np.eye(10);cross=np.zeros((10,3));models={}
    for m in M:
        a=[r for r in hist if r[0]==m and r[2]<cut]
        assert len(a)>=12 and len(set(t[1] for t in a))==len(a)
        w=np.concatenate([np.full(len(r[3]),1/len(r[3])/len(a)) for r in a])
        x=np.concatenate([r[3] for r in a]);y=np.concatenate([r[4] for r in a])
        mu=w@x;std=np.sqrt(w@((x-mu)**2))
        u=np.clip((x-mu)/std,-4,4);adj=w@u;u-=adj
        alpha=w@y
        assert abs(alpha[0])<1e-13 and np.all(std>0)
        G+=u.T@(w[:,None]*u)/len(M)
        cross+=u.T@(w[:,None]*(y-alpha))/len(M)
        old=np.array([r[5] for r in a if r[5] is not None]).reshape(-1,3)
        n=len(old)
        models[m]=dict(market=m,cut=cut,last=max(t[2] for t in a),months=len(a),
                   n_pairs=len(w)//2,n_selected=n,correction=old[:,0].sum()/(12+n),
                   freq_strong=(old[:,1].sum()+alpha[1])/(1+n),
                   freq_useful=(old[:,2].sum()+alpha[2])/(1+n),
                   alpha=alpha,mu=mu,std=std,center=adj)
    beta=np.linalg.solve(G,cross)
    return {m:dict(model,beta=beta) for m,model in models.items()}

def flat(t):
    cols=['d_'+q for q in X]+['avg_'+q for q in X]
    return {**{k:v for k,v in t.items() if np.ndim(v)==0},
            **{k+'_'+col:p for k in ['mu','std','center'] for col,p in zip(cols,t[k])},
            **{'base_'+k:v for k,v in zip(Y,t['alpha'])},
            **{y+'_'+x:t['beta'][i,j] for i,x in enumerate(cols) for j,y in enumerate(Y)}}

def predict(c,t,i,j):
    def score(p,q):
        x=orient(t,p,q)
        h=np.clip((x-c['mu'])/c['std'],-4,4)-c['center']
        return c['alpha']+h@c['beta']
    new=score(i,j);old=score(j,i)
    assert abs(new[0]+old[0])<1e-12
    return np.r_[(new[0]-old[0])/2,np.clip(new[1:],0,1),np.clip(old[1:],0,1)]

def main():
    db,meta=z.panel()
    pd.testing.assert_frame_equal(meta.fillna(''),previous('et79/out/coverage').fillna(''),check_dtype=False)
    f=previous('et105/out/decisions')
    cal=previous('et105/out/calendar')
    assert len(cal)==174 and len(f)==154 and cal.eligible.sum()==154
    assert (f.latest<f.date).all() and f.estimate.notna().all()
    hist=history(db,f)
    out=[];audit=[];coef=[]
    for q in sorted(f.cut.unique()):
        c=fit(hist,q)
        pre=fit([r for r in hist if r[2]<q],q)
        shock=fit([(m,d,e,x,y if e<q else 1000-y,s if e<q or s is None else 1000-s)
                   for m,d,e,x,y,s in hist],q)
        for m in M:
            assert flat(c[m])==flat(pre[m])==flat(shock[m])
            coef.append(flat(c[m]))
        for r in f[f.cut==q].itertuples():
            m=r.market;t=db[m,r.month];v=c[m]
            assert t.dt==r.date and t.prev==r.latest and t.g.plan_known.max()<t.dt and t.g.rank_known.max()<t.dt
            assert v['last']<q<=r.date
            i,j=t.sw[list(t.z.action[1:]).index(r.action)]
            assert (t.ix[i],t.ix[j])==(r.challenger,r.old)
            h=predict(v,t,i,j)
            np.testing.assert_array_equal(h,predict(pre[m],t,i,j))
            np.testing.assert_array_equal(h,predict(shock[m],t,i,j))
            y,p,s,l,b=h
            np.testing.assert_array_equal([-y,l,b,p,s],predict(v,t,j,i))
            source=t.g.input_utc_proxy.max();decision=t.g.decision_utc_proxy.min()
            assert pd.Timestamp(source)<pd.Timestamp(decision)
            out.append(dict(market=m,date=r.date,input_utc=source,decision_utc=decision,cut=q,last=v['last'],
                n_selected=v['n_selected'],vol_gap=t.g.VOL.iat[i]-t.g.VOL.iat[j],
                shift=v['correction'],adj_est=r.estimate+v['correction'],sym_est=y,
                strong_new=p,useful_new=s,strong_old=l,useful_old=b,
                freq_strong=v['freq_strong'],freq_useful=v['freq_useful']))
        audit.append(dict(cut=q,dates_used=sum(t[2]<q for t in hist),dates_shocked=sum(t[2]>=q for t in hist),
                          forecasts=int((f.cut==q).sum()),max_delta_prefix=0,max_delta_shock=0,symmetry_error=0))
    keep=K+['cut','month','action','old','challenger','weight','cost','latest','fallback','archive','b_go',
            'rank_new','rank_old','role','estimate','pair_gross','pair_net','pair_go']
    d=f[keep].merge(pd.DataFrame(out),on=K+['cut'],validate='1:1')
    for p in ['adj','sym']:
        d[p+'_gross']=d[p+'_est']*d.weight
        d[p+'_net']=d[p+'_gross']-d.cost
        d[p+'_go']=d[p+'_net']>1.e-12
    d['bare_go']=d.sym_go;d['prob_go']=d.useful_new>d.useful_old
    d['sym_go']=d.bare_go&d.prob_go
    assert len(d)==154 and d[['sym_est','adj_est','strong_new','useful_new']].notna().all().all()
    flags=['pair_go','adj_go','sym_go']
    calendar=cal.merge(d[K+flags],on=K,how='left',validate='1:1')
    for p in flags:calendar[p]=calendar[p].eq(True)
    assert not calendar.loc[~calendar.eligible,flags].any().any()
    write(d,'decisions');write(coef,'coefficients');write(audit,'clock');write(calendar,'calendar')
    print(d.groupby('market')[['pair_go','adj_go','bare_go','sym_go']].sum())
if __name__=='__main__':main()
