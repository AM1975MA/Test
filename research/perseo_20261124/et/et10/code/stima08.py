"""Two distinct clocks. Training eligibility, scaler and model frozen at each month start."""
from input08 import *
from scipy.optimize import minimize
from scipy.special import softmax
PRE=['log_sigma','alert','slope5','slope_diff','draw','volratio','market5','marketdraw']
POST=PRE+['deepgap','dayfall','bounce','openmove','marketday']
FEATS={'pre0':PRE[:2],'pre':PRE,'post0':PRE[:2]+['deepgap'],'post':POST}
CLASSES=['down','flat','up']
def features(m,period):
    c=data(m,period);q=c.q;days=c.days
    with np.load(D/(m+'.npz'),allow_pickle=False) as src:
        cl=pd.DataFrame(src['close'],index=pd.DatetimeIndex(src['calendar']),columns=q['tickers'][:-2]).loc[:days[-1]]
    cl=cl.where(cl>0);log=np.log(cl);s=c.sig
    def lag(x):return x.shift().loc[days].to_numpy()
    def past_slope(n):
        t=np.arange(n,dtype=float);t-=t.mean()
        return lag(sum(x*log.shift(n-1-j) for j,x in enumerate(t))/(t@t))
    b5=past_slope(5);b21=past_slope(21)
    a=lag(log-log.rolling(63,min_periods=50).max())
    j=cl.columns.get_loc(c.bm)
    scale=np.where(s>0,s,np.nan)
    f={'log_sigma':np.log(scale),'alert':c.ma.astype(float),'slope5':b5/scale,
       'slope_diff':(b5-b21)/scale,'draw':a/scale,'volratio':lag(log.diff().rolling(10,min_periods=8).std())/scale,
       'market5':lag(log.diff(5))[:,j:j+1],'marketdraw':a[:,j:j+1]}
    op,lo,pc=[q[field][:,:-2] for field in ('O','L','PC')]
    seen,ls=[q[field][:,:-2] for field in ('observed','low_observed')]
    close=cl.loc[days].to_numpy()
    low=np.where(ls&(lo>0),np.minimum(op,lo),op)
    fill=np.minimum(op,.945*pc)
    hit=seen&(low<=pc*.945)&(pc>0)
    f.update(deepgap=(op<=.92*pc).astype(float),dayfall=(low/pc-1)/scale,
             bounce=(close/low-1)/scale,openmove=(op/pc-1)/scale,marketday=(close[:,j:j+1]/pc[:,j:j+1]-1))
    # Missing optional fields use the weighted training mean. A valid sigma is required.
    f={key:np.broadcast_to(z,s.shape) for key,z in f.items()}
    active=(c.tape[:,:-2]>1.e-10)
    first=np.where(active.any(0),days.values[np.argmax(active,axis=0)],np.datetime64('NaT','ns'))
    k,t=np.where(hit)
    ev=pd.DataFrame(dict(market=m,date=days[k],k=k,j=t,ticker=q['tickers'][t],first=first[t],sigma=s[k,t],price=fill[k,t],
             loss=1-low[k,t]/pc[k,t],gap=op[k,t]<=.945*pc[k,t],validclose=np.isfinite(close[k,t])&ls[k,t],
             **{a:v[k,t] for a,v in f.items()}))
    ev['mature']=days[np.minimum(k+5,len(days)-1)].where(k+5<len(days))
    for h in [1,2,5,10]:
        u=np.minimum(k+h,len(days)-1);ev['op'+str(h)]=np.where((k+h<len(days))&seen[u,t],op[u,t],np.nan)
    ev['ret_pre']=ev.op5/ev.price-1;ev['ret_post']=ev.op5/ev.op2-1
    for phase in ['pre','post']:
        y=ev['ret_'+phase]
        ok=(ev.sigma>0)&np.isfinite(y)
        if phase=='post':ok&=ev.validclose
        ev['y_'+phase]=np.where(ok,np.select([y<=-ev.sigma,y>=ev.sigma],[0,2],default=1),np.nan)
    return c,f,ev
def fit(x,y,w):
    # Regularized multinomial log likelihood. Centered full 3-class parametrization.
    valid=np.isfinite(x);mu=np.average(np.where(valid,x,0),weights=w,axis=0)/np.maximum(np.average(valid,weights=w,axis=0),1e-10)
    xc=np.where(valid,x-mu,0);sd=np.sqrt(np.average(xc*xc,weights=w,axis=0));sd[sd<1e-9]=1.
    X=np.column_stack([np.ones(len(x)),np.clip(xc/sd,-4,4)])
    Y=np.eye(3)[y];prior=np.average(Y,weights=w,axis=0)
    def fn(b):
        a=b.reshape(-1,3)
        p=softmax(X@a,axis=1)
        loss=-w@np.log(p[np.arange(len(y)),y])+5*np.sum(a[1:]**2)
        grad=X.T@(w[:,None]*(p-Y));grad[1:]+=10*a[1:]
        return loss,grad.ravel()
    sol=minimize(fn,np.zeros(X.shape[1]*3),method='L-BFGS-B',jac=True,options={'ftol':1.e-12,'gtol':1.e-8,'maxiter':250})
    assert sol.success or np.max(abs(sol.jac))<1e-4,sol.message
    return mu,sd,sol.x.reshape(-1,3),prior
def predict(x,mu,sd,b):
    v=np.where(np.isfinite(x),np.clip((x-mu)/sd,-4,4),0)
    return softmax(b[0]+v@b[1:],axis=-1)
def build(p,horizon=5):
    items={m:features(m,p) for m in MARKETS}
    panel=pd.concat([x[2] for x in items.values()],ignore_index=True)
    if horizon==1:
        panel['ret_pre']=panel.op1/panel.price-1
        z=panel.ret_pre
        panel['y_pre']=np.where((panel.sigma>0)&np.isfinite(z),np.select([z<=-panel.sigma,z>=panel.sigma],[0,2],default=1),np.nan)
        panel['mature']=pd.NaT
        for m,(c,_,_) in items.items():
            idx=panel.market==m;k=panel.loc[idx,'k'].values
            panel.loc[idx,'mature']=c.days[np.minimum(k+1,len(c.days)-1)].where(k+1<len(c.days))
    records=[];pars=[]
    pred={m:{key:np.full(x[0].sig.shape+(3,),np.nan) for key in [*FEATS,'pre_prior','post_prior']} for m,x in items.items()}
    for month in pd.date_range(BEGIN.replace(day=1),end=min(u[0].days[-1] for u in items.values()),freq='MS'):
        hist=panel[(panel.mature<month)&(panel['first']<month)]
        for model,fields in FEATS.items():
            if horizon==1 and model.startswith("post"):continue
            phase=model.rstrip('0')
            a=hist[hist['y_'+phase].notna()]
            y=a['y_'+phase].to_numpy(int)
            assert a.date.nunique()>=40 and len(np.unique(y))==3
            w=(1./a.groupby('date').date.transform('size')).to_numpy()
            mu,sd,b,prior=fit(a[fields].to_numpy(float),y,w)
            records.append(dict(month=month,model=model,n=len(a),dates=a.date.nunique(),last_target=a.mature.max(),
                                last_admission=a['first'].max(),**dict(zip(CLASSES,prior))))
            for h,feature in enumerate(['intercept']+fields):
                pars.append(dict(month=month,model=model,feature=feature,center=mu[h-1] if h else 0,scale=sd[h-1] if h else 1,**dict(zip(CLASSES,b[h]))))
            for m,(c,f,_) in items.items():
                mask=(c.days>=month)&(c.days<month+pd.offsets.MonthBegin())
                if not mask.any():continue
                x=np.stack([f[k][mask] for k in fields],axis=-1)
                prob=predict(x,mu,sd,b)
                prob[~(c.sig[mask]>0)]=np.nan
                if phase=='post':
                    prob[~np.isfinite(f['bounce'][mask])|~c.q['low_observed'][mask,:-2]]=np.nan
                pred[m][model][mask]=prob
                pred[m][phase+'_prior'][mask]=prior
    assert (pd.DataFrame(records).last_target<pd.DataFrame(records).month).all()
    return pred,panel,pd.DataFrame(records),pd.DataFrame(pars)
def main():
    R.mkdir(exist_ok=True)
    pred,ev,train,params=build('main')
    small,_,_,_=build('cut')
    checks=[];outputs=[]
    for m in MARKETS:
        cx=data(m,'cut');c=data(m)
        g=ev[(ev.market==m)&(ev.date>=BEGIN)].copy()
        for key,z in pred[m].items():
            before=small[m][key];n=len(before)
            # Ignore the very last open for evening decisions.
            np.testing.assert_allclose(z[:n],before,rtol=0,atol=1.e-10,equal_nan=True)
            checks.append(dict(market=m,model=key,err=np.nanmax(abs(z[:n]-before)),until=cx.days[-1]))
            scores=z[g.k,g.j,:]
            for i,k in enumerate(CLASSES):g[key+'_'+k]=scores[:,i]
        outputs.append(g)
        np.savez_compressed(R/(m+'_prob.npz'),**{k:v for k,v in pred[m].items() if k in FEATS})
    save(pd.concat(outputs),'cadute.csv.gz')
    save(train,'stima.csv');save(params,'parametri.csv.gz');save(pd.DataFrame(checks),'prefissi_stima.csv')
    print(train.iloc[[0,1,-1]].to_string(index=False),len(ev),len(pd.concat(outputs)))
if __name__=='__main__':main()
