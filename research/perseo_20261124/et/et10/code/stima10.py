"""Chronological forecasts conditional on a -5.5% barrier crossing."""
from stima08 import *
from scipy.special import expit
FIELDS={'E8':PRE,'E10':PRE+['acc21']}
def panel(m,period):
    c,f,a=features(m,period)
    k=a.k.to_numpy();j=a.j.to_numpy();q=c.q;n=len(c.days)
    f['acc21']=context(m,period=='cut').feat['acc'][:n]/np.where(c.sig>0,c.sig,np.nan)
    a['acc21']=f['acc21'][k,j]
    for h in (5,21):
        u=k+h;v=np.minimum(u,n-1)
        a['ret'+str(h)]=np.where((u<n)&q['observed'][v,j],q['O'][v,j]/a.price-1,np.nan)
        a['time'+str(h)]=c.days[v].where(u<n)
    a['persistent']=np.where((a.sigma>0)&np.isfinite(a.ret5+a.ret21),((a.ret5<=-a.sigma)&(a.ret21<=-a.sigma)).astype(float),np.nan)
    with np.load(D/(m+'.npz')) as z:
        bench=pd.Series(z['close'][:,list(q['tickers']).index(c.bm)],index=pd.DatetimeIndex(z['calendar'])).loc[:c.days[-1]]
    b0=bench.shift().loc[c.days].to_numpy()[k]
    worst=np.min(c.cl[np.minimum(k[:,None]+np.arange(5),n-1)],axis=1)/b0-1
    a['systemic']=np.where((k+4<n)&np.isfinite(worst),(worst<=-.05).astype(float),np.nan)
    a['pure']=np.where(a.systemic.notna()&a.persistent.notna(),a.persistent*(1-a.systemic),np.nan)
    d=np.where((a.alert==0)&(a.sigma>0),np.clip(3*a.sigma,.055,.12),.055)
    pc=q['PC'][k,j];op=q['O'][k,j];bar=pc*(1-d)
    low=np.where(q['low_observed'][k,j],np.minimum(op,q['L'][k,j]),op)
    a['distance']=d;a['opening']=op;a['barrier']=bar;a['eligible']=(d>.055)&(op>bar)
    a['wide_hit']=low<=bar
    a['proxy']=np.where(a.eligible&(a.ret5.notna()),np.where(a.wide_hit,1-bar/a.price,-a.ret5-.0032),np.nan)
    return c,f,a
def fit10(a,fields,mode):
    w=1/a.groupby('date').date.transform('size').to_numpy()
    x=a[fields].to_numpy();ok=np.isfinite(x)
    mean=(w@np.where(ok,x,0.))/np.maximum(w@ok,1e-10)
    xc=np.where(ok,x-mean,0.);s=np.sqrt(np.average(xc*xc,weights=w,axis=0));s[s<1e-9]=1.
    X=np.column_stack([np.ones(len(x)),np.clip(xc/s,-4,4)])
    if mode=='risk':
        y=a.persistent.to_numpy()
        def fn(b):
            z=X@b
            v=w@(np.logaddexp(0.,z)-y*z)+5*(b[1:]@b[1:])
            g=X.T@(w*(expit(z)-y));g[1:]+=10*b[1:]
            return v,g
        sol=minimize(fn,np.zeros(X.shape[1]),method='L-BFGS-B',jac=True,options={'ftol':1.e-12,'gtol':1.e-8,'maxiter':250})
        assert sol.success or abs(sol.jac).max()<1.e-4
        B=sol.x[:,None];avg=[np.average(y,weights=w)]
    else:
        y=a.proxy.to_numpy()
        Y=np.column_stack([np.maximum(0,y),np.maximum(0,-y)])
        B=np.linalg.solve(X.T@(w[:,None]*X)+np.diag([0]+[10]*len(fields)),X.T@(w[:,None]*Y))
        avg=np.average(Y,axis=0,weights=w)
    return mean,s,B,avg
def build(period):
    items={m:panel(m,period) for m in MARKETS}
    a=pd.concat([x[2] for x in items.values()],ignore_index=True)
    daily={m:{v+'_'+key:np.full(c.sig.shape,np.nan) for v in ['risk','benefit','cost','prior','avgplus','avgminus'] for key in FIELDS} for m,(c,_,_) in items.items()}
    fits=[];params=[];cuts=[]
    for mo in pd.date_range('2022-01-01',min(o[0].days[-1] for o in items.values()),freq='MS'):
        for label,target,when,keys,priors in [('risk','persistent','time21',['risk'],['prior']),('amount','proxy','time5',['benefit','cost'],['avgplus','avgminus'])]:
            t=a[(a['first']<mo)&(a[when]<mo)&a[target].notna()]
            count=t.date.nunique()
            fits.append(dict(month=mo,kind=label,events=len(t),dates=count,last=t[when].max(),admission=t['first'].max()))
            if count<40:continue
            for key,fields in FIELDS.items():
                mu,sd,B,avg=fit10(t,fields,label)
                if key=='E10':
                    past=t[t.eligible].copy()
                    xx=past[fields].to_numpy()
                    zz=np.where(np.isfinite(xx),np.clip((xx-mu)/sd,-4,4),0)
                    v=B[0]+zz@B[1:]
                    score=expit(v[:,0]) if label=='risk' else np.maximum(0,v[:,0])-np.maximum(0,v[:,1])
                    w=1/past.groupby('date').date.transform('size').to_numpy()
                    ix=np.argsort(score)
                    cut=score[ix[np.searchsorted(np.cumsum(w[ix]),.90*w.sum())]]
                    cuts.append(dict(month=mo,kind=label,threshold=cut,n=len(past),dates=past.date.nunique(),latest=past[when].max()))
                for j,name in enumerate(keys):
                    for i,fld in enumerate(['constant']+fields):
                        params.append(dict(month=mo,model=key,target=name,variable=fld,center=mu[i-1] if i else 0,scale=sd[i-1] if i else 1,b=B[i,j],prior=avg[j]))
                for m,(c,f,_) in items.items():
                    mask=(c.days>=mo)&(c.days<mo+pd.offsets.MonthBegin())
                    if not mask.any():continue
                    x=np.stack([f[k][mask] for k in fields],axis=-1)
                    z=np.where(np.isfinite(x),np.clip((x-mu)/sd,-4,4),0)
                    val=B[0]+z@B[1:]
                    val=expit(val) if label=='risk' else np.maximum(val,0)
                    val[~(c.sig[mask]>0)]=np.nan
                    if key=='E10':
                        col='cut_'+label
                        if col not in daily[m]:daily[m][col]=np.full(c.sig.shape,np.nan)
                        daily[m][col][mask]=cut
                    for j,name in enumerate(keys):
                        daily[m][name+'_'+key][mask]=val[:,:,j]
                        daily[m][priors[j]+'_'+key][mask]=avg[j]
    for m,(c,f,_) in items.items():
        v=daily[m]
        for model in FIELDS:
            risk=v['risk_'+model]>=2*v['prior_'+model]
            net=v['benefit_'+model]>v['cost_'+model]
            v['ET10' if model=='E10' else 'SenzaCurva']=risk & net
            if model=='E10':
                v['Persistenza']=risk;v['Valore']=net
        v['DecileRischio']=(v['risk_E10']>=v['cut_risk'])&v['Valore']
        v['DecileValore']=(v['benefit_E10']-v['cost_E10']>=v['cut_amount'])&v['Valore']
        with np.load(D/(m+'_09.npz')) as z:
            for tag in ['F8','R8','F9','R9']:v[tag]=z[tag][:len(c.days)]>=.10
        idx=(a.market==m)&(a.date>=BEGIN)
        for name,value in v.items():a.loc[idx,name]=value[a.loc[idx,'k'],a.loc[idx,'j']]
    if period=='main':
        cuts=pd.DataFrame(cuts)
        assert (cuts.latest<cuts.month).all()
        save(cuts,'soglie.csv')
    return daily,a[a.date>=BEGIN].copy(),pd.DataFrame(fits),pd.DataFrame(params)
def main():
    R.mkdir(exist_ok=True)
    v,a,t,p=build('main');s,b,u,q=build('cut')
    checks=[]
    assert (t['last']<t.month).all() and (t.admission<t.month).all()
    pd.testing.assert_frame_equal(p[p.month<=CUT].reset_index(drop=True),q,rtol=0,atol=1.e-10)
    for m in MARKETS:
        for name,y in s[m].items():
            f=v[m][name][:len(y)]
            np.testing.assert_allclose(f,y,rtol=0,atol=1.e-10,equal_nan=True)
            checks.append(dict(market=m,key=name,error=np.nanmax(abs(f.astype(float)-y.astype(float))),until=CUT))
        np.savez_compressed(R/(m+'_pre.npz'),**v[m])
    save(a,'cadute.csv.gz');save(t,'stima.csv');save(p,'parametri.csv.gz');save(pd.DataFrame(checks),'prefissi.csv')
    print(t.groupby('kind').dates.agg(['min','max']))
if __name__=='__main__':main()
