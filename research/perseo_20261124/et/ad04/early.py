"""AD04C. A shadow ledger cut at opening 5 and a conditional prediction before opening 6."""
from paths import C,frozen,tapes,mp,ProcessPoolExecutor
from base04 import *
from scipy.special import expit
from scipy.optimize import minimize
def prefix(key):
    m,i=key;c=C.load(m);s,e=c.bound[i:i+2]
    assert s+5<e
    t=c.original[:e+1].copy();t[s:e]=tapes(m)['Solo'][s:e]
    def run(last):
        a=C.trim(c,last)
        return C.simulate(a,t[:last+1],a.dist).nav[s:]
    v=run(s+4);u=run(e)
    np.testing.assert_allclose(v,u[:5],atol=2e-6,rtol=0.)
    assert abs(v[0]-c.unit.nav[s])<2e-6
    v=v/v[0]
    return dict(market=m,month=MONTH[i],date=c.days[s],observed=c.days[s+4],
        act=c.days[s+5],current=v[-1]-1,observed_depth=1-v.min(),eligible=(1-v.min())<=.05)
def conditional(h,u,names):
    count=h.groupby('market').size().loc[M];n=len(h)
    w=(n/3)/h.market.map(count).to_numpy()
    mu=np.average(h[names],weights=w,axis=0)
    sd=np.sqrt(np.average((h[names]-mu)**2,weights=w,axis=0))
    sd[sd<1e-10]=1.
    def design(x):
        return np.column_stack([np.clip(((x[names]-mu)/sd).fillna(0.).to_numpy(),-3,3),
                                *(x.market==m for m in M)])
    x=design(h);z=design(u)
    pri=np.eye(x.shape[1])[-3:]
    x=np.vstack([x,pri,pri]);w=np.r_[w,np.ones(6)]
    y=np.r_[h.event.values,np.ones(3),np.zeros(3)]
    reg=np.r_[np.full(len(names),.25*n),np.zeros(3)]
    def f(b):
        v=x@b
        return (w@(np.logaddexp(0,v)-y*v)+.5*reg@(b*b), x.T@(w*(expit(v)-y))+reg*b)
    res=minimize(f,np.zeros(x.shape[1]),method='BFGS',jac=True,options={'gtol':1e-9})
    assert np.abs(res.jac).max()<2e-5
    return expit(z@res.x),pd.DataFrame(dict(feature=names+M,center=np.r_[mu,np.zeros(3)],scale=np.r_[sd,np.ones(3)],beta=res.x))
def monthly(features,y,i):
    u=features[features.month==MONTH[i]].set_index('market').loc[M].reset_index()
    old=y[y.month<MONTH[i-1]].copy()
    old=old[old.groupby('month').end.transform('max')<MONTH[i]+'-01']
    past=features[features.month<MONTH[i-1]].copy()
    h=old.merge(past,on=['market','date','month'],validate='one_to_one')
    h=h[h.eligible]
    assert h.end.max()<MONTH[i]+'-01' and (u.observed<u.act).all()
    agg=h.groupby('market').event.agg(['sum','size']).reindex(M,fill_value=0)
    a=u[['market','month','date','observed','act','eligible','current','observed_depth']].copy()
    a['last_mature']=h.end.max();a['n_train']=agg['size'].to_numpy()
    a['usable']=a.eligible&(min(agg['size'])>=12)
    a['Freq_p']=((agg['sum']+1)/(agg['size']+2)).to_numpy()
    co=[]
    for name,F in [('Start',['lnvol']),('Distance',['current']),('Live',['lnvol','current','observed_depth'])]:
        if min(agg['size'])<12:a[name+'_p']=np.nan
        else:
            p,c=conditional(h,u,F)
            a[name+'_p']=p;c['month']=MONTH[i];c['model']=name;co.append(c)
    for r in ['Freq','Start','Distance','Live']:
        a.loc[~a.usable,r+'_p']=np.nan
        a[r]=a.usable&(a[r+'_p']>=1/3)
    a['Half']=a.usable&(a.current<=-.025)
    return a,co
def main():
    for m in M:C.load(m);tapes(m)
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        a=list(pool.map(prefix,[(m,i) for i in range(82) for m in M]))
    save(a,'early_inputs')
    x=get('early_inputs').merge(get('signals')[['market','month','date','lnvol']],on=['market','month','date'],validate='one_to_one')
    assert len(x)==246
    y=labels();pred=[];params=[]
    for i in range(24,82):
        a,co=monthly(x,y,i)
        b,_=monthly(x[x.month<=MONTH[i]],y[y.month<MONTH[i-1]],i)
        pd.testing.assert_frame_equal(a,b,check_exact=True)
        pred.append(a);params.extend(co)
    f=pd.concat(pred)
    assert len(f)==174
    save(f,'early_forecasts');save(pd.concat(params),'early_coefs')
    print('AD04C checked 246 truncated shadow accounts, 58 expanding fits',flush=True)
if __name__=='__main__':main()
