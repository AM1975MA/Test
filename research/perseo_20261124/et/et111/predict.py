"""ET111-112. Conditional signed payoff decomposition and price-aware slot size."""
from inputs111 import *
Y=['up','gain','loss','ceded','residual','old_up','loss2','p_loss','p_bad','p_strong','p_old','p_good']
def targets(s,t):
    d=s-t;L=np.maximum(-d,0.);A=np.minimum(L,np.maximum(t,0.))
    return np.column_stack([np.maximum(s,0.),np.maximum(d,0.),L,A,L-A,np.maximum(t,0.),L**2,
           d<0,d<=-.05,s>=.05,t>=.05,(s>=.05)&(d>0)])
def history(db):
    h=[]
    for t in db.values():
        if not t.ready or t.dt<'2020':continue
        i,j=t.sw.T;a,b=np.r_[i,j],np.r_[j,i]
        x=orient(t,a,b)
        y=t.y-np.median(t.y[t.V])
        h.append((t.m,t.dt,t.end,x,targets(y[a],y[b])))
    return h

def fit(history,q):
    blocks=[];scale={};dates=[]
    for m in M:
        a=[r for r in history if r[0]==m and r[2]<q]
        assert len(a)>=12 and all(row[1]<row[2] for row in a)
        w=np.concatenate([np.full(len(r[3]),1/len(r[3])/len(a)) for r in a])
        x=np.concatenate([r[3] for r in a]);y=np.concatenate([r[4] for r in a])
        mu=w@x;std=np.sqrt(w@((x-mu)**2))
        assert np.all(std>0) and np.isclose(w.sum(),1)
        scale[m]=(mu,std,w@y,max(r[2] for r in a),len(a))
        blocks.append((np.clip((x-mu)/std,-4,4),y,w/len(M)))
        dates+=sum([[r[1][:7]]*len(r[3]) for r in a],[])
    x,y,w=[np.concatenate(t) for t in zip(*blocks)]
    return scale,x,y,w,np.unique(dates,return_inverse=True)[1]

def predict(model,m,raw):
    sc,x,y,w,months=model
    mu,std,base,last,n=sc[m]
    z=np.clip((raw-mu)/std,-4,4)
    d=np.square(x-z).sum(axis=1)
    weights=w*np.exp(-.5*(d-d.min()))
    weights/=weights.sum()
    mass=np.bincount(months,weights=weights)
    p=weights@y
    return dict(**dict(zip(Y,p)),**{'hist_'+j:v for j,v in zip(Y,base)},eff_months=1/(mass@mass),
                max_month=mass.max(),local_dates=n,last=last)

def forecast():
    db,meta=z.panel()
    pd.testing.assert_frame_equal(meta.fillna(''),previous('et79/out/coverage').fillna(''),check_dtype=False)
    hist=history(db)
    f=previous('et108/out/decisions')
    cal=previous('et108/out/calendar')
    assert len(cal)==174 and f.shape[0]==154 and cal.eligible.sum()==154
    rows=[];clocks=[];scales=[]
    for q in sorted(f.cut.unique()):
        c=fit(hist,q)
        pre=fit([r for r in hist if r[2]<q],q)
        shock=fit([(m,d,e,x,y if e<q else 1000-y) for m,d,e,x,y in hist],q)
        for m,(mu,sd,base,last,n) in c[0].items():
            names=['diff_'+i for i in ref.X]+['mid_'+i for i in ref.X]
            scales.append(dict(cut=q,market=m,n=n,last=last,**{'mu_'+k:v for k,v in zip(names,mu)},
                     **{'sd_'+k:v for k,v in zip(names,sd)},**dict(zip(Y,base))))
        err=0.
        for r in f[f.cut==q].itertuples():
            m=r.market;t=db[m,r.month]
            assert t.prev==r.latest and t.prev<t.dt==r.date and r.input_utc<r.decision_utc
            i,j=t.sw[list(t.z.action[1:]).index(r.action)]
            assert (t.ix[i],t.ix[j])==(r.challenger,r.old)
            x=orient(t,i,j);p=predict(c,m,x)
            assert p==predict(pre,m,x)==predict(shock,m,x) and p['last']<q<=r.date
            rev=predict(c,m,orient(t,j,i))
            err=max(err,abs(rev['loss']-p['gain']),abs(rev['gain']-p['loss']),abs(p['up']-rev['old_up']))
            assert err<1e-12
            rows.append(dict(market=m,date=r.date,**p))
        clocks.append(dict(cut=q,used=sum(r[2]<q for r in hist),shocked=sum(r[2]>=q for r in hist),
                           n=(f.cut==q).sum(),prefix_delta=0,shock_delta=0,swap_error=err))
    keep=K+['cut','month','action','old','challenger','weight','cost','latest','input_utc','decision_utc',
          'fallback','archive','pair_go','strong_new','sym_est','sym_go']
    d=f[keep].merge(pd.DataFrame(rows),on=K,validate='1:1')
    d['severity']=d.loss/d.p_loss;d['hist_severity']=d.hist_loss/d.hist_p_loss
    d['spread_hat']=d.gain-d.loss
    assert np.allclose(d.loss,d.ceded+d.residual) and np.isfinite(d[Y+['severity']]).all().all()
    return d,cal,clocks,scales

def main():
    with ProcessPoolExecutor(3) as ex: grids=list(ex.map(cost_grid,M))
    d,cal,clocks,scales=forecast()
    d=d.merge(pd.DataFrame(sum(grids,[])),on=K,validate='1:1')
    assert len(d)==154
    for i,f in enumerate(FR):
        x=f*d.weight
        d['score'+str(i)]=x*d.spread_hat-d['cost'+str(i)]-x*x*d.loss2/(2*.05)
    scores=d[['score'+str(i) for i in range(5)]].values
    valid=np.isfinite(scores).all(axis=1);d['available']=valid
    d['dynamic']=np.where(valid,FR[(scores>=scores.max(axis=1,keepdims=True)-1e-12).argmax(axis=1)],0.)
    d['full']=d.dynamic.gt(0).astype(float);d['half']=.5*d.full
    d['Bfull']=d.sym_go.astype(float);d['Bhalf']=.5*d.Bfull
    assert d.Bfull.sum()==69
    assert (d.loc[valid,'cost4']-d.loc[valid,'check_full']).abs().max()<1e-9
    d['old_cost_gap']=d.cost4-d.cost
    print(d.groupby('market').apply(lambda g: (abs(g.cost4-g.cost).max(), abs(g.trailing_full-g.cost).max()),include_groups=False))
    calendar=cal.merge(d[K+MOD],on=K,how='left',validate='1:1')
    calendar[MOD]=calendar[MOD].fillna(0.)
    assert calendar.loc[~calendar.eligible,MOD].sum().sum()==0
    write(calendar,'calendar');write(d,'decisions');write(scales,'scales');write(clocks,'clock')
    print(pd.crosstab(d.market,d.dynamic));print('Missing quotes',(~valid).sum())
if __name__=='__main__':main()
