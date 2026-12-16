"""Only M4 and M5 heads used by the frozen F7 generator. No tuning."""
from u55 import *
from scipy.optimize import minimize
import pickle
C=['beta','alpha_ctrl','volratio','risk_neutral','W21'];K=['market','date','ticker']
def top(y):
    c=np.partition(y,-2)[-2];z=(y>c).astype(float);z[y==c]=(2-z.sum())/sum(y==c)
    return z
def listfit(t,weights):
    # Negative log likelihood of the unordered pair, with the original L2 penalty.
    X=np.vstack([u[4]-u[4].mean(0) for u in t])
    y=np.concatenate([top(u[5]) for u in t])
    lens=np.array([len(u[5]) for u in t]);ix=np.r_[0,np.cumsum(lens)[:-1]]
    ii=np.repeat(np.arange(len(ix)),lens);w=weights[ii]
    def objective(b):
        s=X@b;mx=np.maximum.reduceat(s,ix);a=np.exp(s-mx[ii])
        total=np.add.reduceat(a,ix);z=.5*(total**2-np.add.reduceat(a*a,ix))
        assert np.all(z>1.e-9)
        p=a*(total[ii]-a)/z[ii]
        return weights@(np.log(z)+2*mx)-(y*w)@s+b@b/24,X.T@((p-y)*w)+b/12
    ans=minimize(objective,np.zeros(5),jac=True,method='L-BFGS-B',options=dict(maxiter=60,ftol=1.e-10,gtol=1.e-6,maxls=40))
    assert ans.success
    return ans.x,ans.nit,np.abs(ans.jac).max()
def rank(n):
    daily=n.startswith('D')
    v=[pickle.load((W/m/'origin.pkl').open('rb')) for m in (n.lstrip('D'),'TR','USA')]
    def cat(i):return pd.concat([x[i] for x in v],ignore_index=True)
    stats=cat(0);ev=cat(1).sort_values(K).reset_index(drop=True);cal=cat(3)
    t=sum([x[5] for x in v],[]);assert len(t)==len(stats)
    assert all(r[1]==d and r[0]==m for r,d,m in zip(t,stats.date,stats.market))
    cal=cal[cal.h==21].groupby('origin_month').last_possible_maturity.agg(lambda v:v.max() if len(v)==3 and v.notna().all() else pd.NaT).dropna()
    for a in ([stats] if daily else [stats,stats[stats.weekly],stats[stats.monthly]]):
        ct=a.groupby('origin_month').market.nunique()
        cal=cal[cal.index.isin(ct[ct==3].index)]
    orig=pd.read_pickle(DEP/'M4/results/predictions_return_full.pkl')
    # Preserve the M4 common calendar gate across all 96 historical specifications.
    ok=orig.filter(regex='^[DWM]_H').notna().all(axis=1)
    gate=ok.groupby(orig.date.dt.to_period('M'));assert (gate.nunique()==1).all()
    ev['active']=ev.date.dt.to_period('M').map(gate.first()).astype(bool)
    sc=['s'+str(i) for i in range(25)];rc=['r'+str(i) for i in range(5)];qc=['q'+str(i) for i in range(5)]
    out=[]
    for mon,g in ev.groupby(ev.date.dt.to_period('M')):
        dates=cal[cal<mon.start_time]
        if len(dates)<6:continue
        use=pd.period_range(end=dates.index[-1],periods=6,freq='M').astype(str)
        if not set(use)<=set(dates.index):continue
        a=stats[stats.origin_month.isin(use)]
        wt=1/a.groupby(['origin_month','market']).n.transform('size').values/18
        assert np.isclose(wt.sum(),1.) and a.maturity.max()<mon.start_time
        wf=wt*a.n.values/(a.n.values-1);wf/=wf.sum()
        S=a[sc].values;pen=np.eye(5)/12
        r=np.linalg.solve((wf@S).reshape(5,5)+pen,wf@a[rc].values)
        q=np.linalg.solve((wt@S).reshape(5,5)+pen,wt@a[qc].values)
        b,it,err=listfit([t[j] for j in a.index],wt)
        X=g[C].values-g.groupby(['market','date'])[C].transform('mean').values
        ev.loc[g.index,['D_LIST','ridge_raw','top_raw']]=np.column_stack([X@b,X@r,.1+X@q])
        for method,beta in zip(('list','ridge','top'),(b,r,q)):
            out.append(dict(month=str(mon),method=method,first=use[0],last=use[-1],max_end=a.maturity.max(),origins=len(a),observations=a.n.sum(),iterations=it if method=='list' else 1,grad=err if method=='list' else 0.,**dict(zip(C,beta))))
    if daily:ev['active']=ev[['D_LIST','ridge_raw','top_raw']].notna().all(axis=1)
    if n=='159':
        assert orig[K].equals(ev[K])
        for name,ref in [('D_LIST',pd.read_pickle(DEP/'M5/results/predictions_full.pkl').D_LIST),('ridge_raw',orig.D_H21_M6_R12),('top_raw',pd.read_pickle(DEP/'M4/results/predictions_top_full.pkl').D_H21_M6_R12)]:
            print('parity',name,(ev[name]-ref).abs().max(),flush=True)
            np.testing.assert_allclose(ev[name],ref,rtol=0,atol=1.e-8,equal_nan=True)
    assert (ev.known<ev.date).all()
    save(out,'rank_fit_'+n)
    (W/n).mkdir(exist_ok=True)
    ev.to_pickle(W/n/'scores.pkl')
    z=ev.query("market=='EU' and date>='2022-01-01' and date<'2026-11-01'").copy()
    for col in ['D_LIST','ridge_raw','top_raw']:z[col+'_rank']=z.groupby('date')[col].rank(ascending=False)
    save(z[['date','known','ticker','active','D_LIST','ridge_raw','top_raw','D_LIST_rank','ridge_raw_rank','top_raw_rank','native_end','native_logret']],'scores_'+n)
    print(n,len(ev),len(out),flush=True)
if __name__=='__main__':rank(sys.argv[1])
