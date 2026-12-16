"""AD03. Monthly expansion with shared block counts; no forward labels in forecast()."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit
HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
M=['USA','EU','TR']
MONTH=pd.period_range('2020-01','2026-10',freq='M').astype(str)
BASE=['share','m21','m63','corr','vol_ratio']
FULL=BASE+['eff','smooth','protect']
def get(f):
    return pd.read_csv(OUT/(f+'.csv'),float_precision='round_trip')
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.16g')
def panels():
    idx=pd.MultiIndex.from_product([MONTH,M],names=['month','market'])
    X=get('signals').set_index(['month','market']).reindex(idx).reset_index()
    ep=get('episodes')
    assert ep.groupby(['month','market']).end.nunique().eq(1).all()
    g=ep.pivot(index=['month','market'],columns='rule',values=['logret','floor']).reindex(idx)
    y=ep[ep.rule=='E14'].set_index(['month','market']).reindex(idx)[['date','end']].reset_index()
    assert y.date.equals(X.date) and (y.date<y.end).all() and (X.cutoff<y.date).all()
    y['total']=g.logret.E14.values-g.logret.Solo.values
    y['asset']=g.logret.E14.values-g.logret.Cassa.values
    y['floor_gain']=g.floor.E14.values-g.floor.Solo.values
    y['floor_asset']=g.floor.E14.values-g.floor.Cassa.values
    y['utility']=y.total+.5*y.floor_gain
    y['solo_low']=np.expm1(g.floor.Solo.values)
    for k,j in [('win','total'),('cashwin','asset')]:
        y[k]=np.where(y[j].abs()<=1e-12,.5,(y[j]>0).astype(float))
    assert y.notna().all().all() and len(X)==len(y)==246
    return X,y
def blocks(n,B,k,seed):
    a=np.random.default_rng(seed).integers(n,size=(B,(n+k-1)//k))
    return ((a[:,:,None]+np.arange(k))%n).reshape(B,-1)[:,:n]
def fit(train,now,y,features,w):
    # w includes multiplicities from the common month draw, divided equally among markets.
    n=len(train);p=len(features);q=len(w)
    x=train[features].to_numpy(float)
    obs=np.isfinite(x)
    mean=(w@np.nan_to_num(x))/(w@obs.astype(float))
    scale=np.sqrt(np.maximum(0,(w@np.nan_to_num(x**2))/(w@obs.astype(float))-mean**2))
    scale[scale<1e-10]=1.
    def design(a):
        h=np.clip(np.nan_to_num((a[None,:,:]-mean[:,None,:])/scale[:,None,:]),-3,3)
        return np.concatenate([h,np.broadcast_to(np.eye(3)[np.arange(len(a))%3],(q,len(a),3))],axis=2)
    d=design(x);t=design(now[features].to_numpy(float));dt=d.transpose(0,2,1)
    penalty=np.diag(np.r_[np.ones(p),np.full(3,.1)])
    assert n%3==0 and np.allclose(w.reshape(q,-1,3).sum(1),1/3)
    probs=[];coef=[]
    for label in ('win','cashwin'):
        b=np.zeros((q,p+3,1))
        for _ in range(12):
            pr=expit(d@b)
            grad=dt@(w[:,:,None]*(pr-y[label].to_numpy()[None,:,None]))+.25*penalty@b
            if np.max(np.abs(grad))<1e-11:break
            H=dt@((w[:,:,None]*pr*(1-pr))*d)+.25*penalty
            b-=np.linalg.solve(H,grad)
        assert np.max(np.abs(grad))<1e-10
        probs.append(expit(t@b)[:,:,0]);coef.append(b[0,:,0])
    Y=y[['total','asset','floor_gain','utility']].to_numpy()
    vals=Y.reshape(-1,3,4)
    rms=np.sqrt(np.maximum(1e-20,np.einsum('bn,nij->bij',3*w[:,::3],vals**2)))
    z=np.clip(Y[None,:,:]/np.tile(rms,(1,n//3,1)),-3,3)
    beta=np.linalg.solve(dt@(w[:,:,None]*d)+penalty,dt@(w[:,:,None]*z))
    s=(t@beta)*rms
    assert np.isfinite(s).all()
    params=pd.DataFrame(dict(feature=features+M,center=np.r_[mean[0],[0]*3],scale=np.r_[scale[0],[1]*3],
                            win=coef[0],cashwin=coef[1],delta=beta[0,:,0],asset=beta[0,:,1],
                            floor=beta[0,:,2],utility=beta[0,:,3]))
    return probs[0],probs[1],s,params,rms[0]
def forecast(train,now,y,i,B=500):
    assert set(now.market)==set(M) and now.month.eq(MONTH[i]).all()
    assert (y.month<MONTH[i-1]).all() and (y.end<MONTH[i]+'-01').all()
    assert y[['month','market']].equals(train[['month','market']])
    n=len(train)//3
    assert n>=12 and y.groupby('month').size().eq(3).all()
    picks=blocks(n,B,6,[31612,i])
    count=np.zeros((B,n))
    np.add.at(count,(np.arange(B)[:,None],picks),1)
    w=np.repeat(np.vstack((np.ones(n),count)),3,axis=1)/(3*n)
    a=now[['month','date','cutoff','market','fav','other','complete']].copy().reset_index(drop=True)
    a['train_months']=n;a['last_month']=y.month.max();a['last_end']=y.end.max()
    a['local']=(y.win.to_numpy().reshape(n,3).sum(0)+1)/(n+2)
    a['cashlocal']=(y.cashwin.to_numpy().reshape(n,3).sum(0)+1)/(n+2)
    a['local_mean']=y.total.to_numpy().reshape(n,3).mean(0)
    a['Momentum']=(now.m63.to_numpy()<0)&a.complete
    params=[]
    for name,F,rule in [('base',BASE,'Base'),('path',FULL,'Prudente')]:
        p,pc,s,co,rms=fit(train,now,y,F,w)
        co['model']=name;co['month']=MONTH[i];params.append(co)
        a[name+'_p']=p[0];a[name+'_pcash']=pc[0]
        for j,k in enumerate(['delta','asset','floor','score']):
            a[name+'_'+k]=s[0,:,j]
            if name=='path':a['rms_'+k]=rms[:,j]
        action=(p<.5)&(s[:,:,3]<0)
        a[name+'_votes']=action[1:].sum(0)
        a[rule]=action[0]&(action[1:].mean(0)>=.75)&a.complete
        if name=='path':a['Diretto']=action[0]&a.complete
    return a,pd.concat(params)
def run(X,Y,i,B=500):
    # Truncate both inputs before choosing the last fully mature common month.
    xt=X.iloc[:3*(i+1)].copy()
    old=Y.iloc[:3*(i-1)].copy()
    eligible=old.groupby('month').end.transform('max')<MONTH[i]+'-01'
    train=xt.iloc[:len(old)].loc[eligible].copy()
    return forecast(train,xt.iloc[-3:],old.loc[eligible],i,B)
def main():
    X,Y=panels();forecasts=[];coef=[]
    for i in range(24,82):
        a,b=run(X,Y,i)
        forecasts.append(a);coef.append(b)
        if i in (24,36,48,53,60,65,72,81):
            aa,bb=run(X.iloc[:3*(i+1)],Y.iloc[:3*(i-1)],i)
            pd.testing.assert_frame_equal(aa,a,check_exact=True)
            testX=X.copy();testY=Y.copy()
            testX.loc[3*(i+1):,FULL]=1e8
            testY.loc[3*(i-1):,['win','cashwin','total','asset','floor_gain','utility']]=-1e8
            ac,bc=run(testX,testY,i)
            pd.testing.assert_frame_equal(ac,a,check_exact=True)
            pd.testing.assert_frame_equal(bc,b,check_exact=True)
            print('Prefix and future replacement checked',MONTH[i],flush=True)
    f=pd.concat(forecasts)
    assert len(f)==174 and f.complete.all() and (f.last_end<f.month+'-01').all()
    assert (~f.Prudente|f.Diretto).all()
    save(f,'forecasts');save(pd.concat(coef),'coefficients')
    save(Y,'labels')
    print('Forecasts saved',len(f),flush=True)
if __name__=='__main__':main()
