"""ET83. Only the known panel and previously saved proposed trades enter decide()."""
import numpy as np,pandas as pd,sys,os
from pathlib import Path
from sklearn.linear_model import LogisticRegression
H=Path(__file__).resolve().parent
P=H.parent; O=H/'out'; O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et79'))
import core79 as c
M=c.M; D=c.D
def save(df,name):
    pd.DataFrame(df).to_csv(O/(name+'.csv'),index=False,float_format='%.17g')
def read(name):
    return pd.read_csv(O/(name+'.csv'),float_precision='round_trip')
def zipped(x,path):
    import gzip
    b=gzip.compress(x.to_csv(index=False,float_format='%.17g').encode(),mtime=0,compresslevel=6)
    if len(b)>470000:
        h=len(x)//2
        zipped(x.iloc[:h],path+'_a');zipped(x.iloc[h:],path+'_b')
    else:(O/(path+'.csv.gz')).write_bytes(b)
def unzip(prefix):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(prefix+'*.csv.gz'))],ignore_index=True)
def pick(a):
    assert a.action.iloc[0]==0 and a.projected.sum()==int(len(a)>1)
    if len(a)==1:return a.iloc[0]
    b=a.iloc[1:]
    z=b[b.raw>=b.raw.max()-1.e-12].sort_values(['position','slot','challenger']).iloc[0]
    assert z.projected and abs(z.raw-z.ridge*z.weight)<1e-12
    return z
def rankpct(t):return 1-(t.g.position-1)/(len(t.g)-1)
def indicators(t,hist):
    # family rank history only, previous three monthly panels including non-traded ones
    assert len(hist)==3 and all(z.dt<t.dt and z.m==t.m for z in hist)
    assert (t.g.prior<t.dt).all() and (t.g.rank_known<t.dt).all() and (t.g.plan_known<t.dt).all()
    n=len(t.g)
    p=np.stack([pd.Series(rankpct(z).values,index=z.g.family).reindex(t.g.family).to_numpy() for z in hist])
    obs=np.isfinite(p).sum(0)
    prior=np.nansum(p,axis=0)/np.where(obs>=2,obs,np.nan)
    x=t.h.copy()
    assert x.shape==(64,n)
    valid=np.isfinite(x).all(0)&(x>0).all(0)
    x[:,~valid]=1
    y=np.log(x); time=np.arange(64)-31.5
    growth=(np.diff(x[::7],axis=0)>0).mean(0)
    den=np.sqrt((time@time)*np.sum((y-y.mean(0))**2,axis=0))
    corr=np.divide(time@(y-y.mean(0)),den,out=np.zeros(n),where=(den>0)&(np.ptp(x,axis=0)>0))
    path=corr*abs(corr)
    path[~valid]=growth[~valid]=np.nan
    return np.array([growth,path,prior]).T,obs
def vote(d):
    return int(np.sum(d>1.e-12)) if np.isfinite(d).all() else -1
def decide(t,hist,a):
    z=pick(a)
    s,obs=indicators(t,hist);r=rankpct(t).to_numpy()
    top=s[:2].mean(0)-s[2:10].mean(0)
    row=dict(market=t.m,date=t.dt,month=t.mo,latest_close=t.prev,latest_rank=max(t.g.rank_known),
             fallback=t.arch,ref1=t.selected[0],ref2=t.selected[1],orig1=t.ix[0],orig2=t.ix[1],
             pair_votes=vote(top),pair_G=top[0],pair_C=top[1],pair_P=top[2],
             action=int(z.action),old=z.old,challenger=z.challenger,keep=z.keep,
             weight=z.weight,cost=z.cost,raw=z.raw,veto=z.veto,reason=z.reason,
             eligible=bool(z.action and not z.veto),votes=-1,gate=False,greedy=False,both=False,complete=False)
    if z.action:
        assert z.cost_ok and np.isfinite(z.cost) and z.weight>0 and z.old==t.selected[z.slot]
        i,j=t.ix.get_indexer([z.challenger,z.old]);assert min(i,j)>=0
        diff=s[i]-s[j];v=vote(diff)
        for k,f in enumerate(['G','C','P']):
            row[f+'_old']=s[j,k];row[f+'_new']=s[i,k];row[f]=diff[k]
        yes=row['eligible'] and v>=2
        row.update(n_prior_old=obs[j],n_prior_new=obs[i],gap_rank=r[i]-r[j],gap_mom=t.g.MOM.iat[i]-t.g.MOM.iat[j],
                   votes=v,gate=yes,complete=v>=0,greedy=row['eligible'] and z.raw>z.cost+1.e-12,
                   both=yes and z.raw>max(0,z.cost)+1.e-12)
    return row
def outcomes(t,row):
    if not (t.ready and row['eligible']):return np.nan
    i,j=t.ix.get_indexer([row['challenger'],row['old']])
    assert min(i,j)>=0 and np.isfinite(t.y[[i,j]]).all()
    return row['weight']*(t.y[i]-t.y[j])-row['cost']
BASE=['raw','cost','gap_rank','gap_mom']
EXT=BASE+['G','C','P']
def fit_predict(train,test,X):
    y=train.win.to_numpy(float)
    if np.ptp(y)==0:return np.full(len(test),y[0]),np.r_[np.nan,np.zeros(len(X))]
    a=train[X].to_numpy(float);b=test[X].to_numpy(float)
    mean=a.mean(0);sd=a.std(0);sd[sd<1.e-12]=1
    model=LogisticRegression(C=10/len(train),max_iter=1000,tol=1.e-11).fit((a-mean)/sd,y)
    slope=model.coef_.ravel()/sd
    return model.predict_proba((b-mean)/sd)[:,1],np.r_[model.intercept_[0]-slope@mean,slope]
def predict(df,truth):
    out=df.copy();audit=[]
    for col in ['hist','basic','plus']:out[col]=np.nan
    out['n_fit']=0;out['last_fit']='';out['cut']=pd.to_datetime(out.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d')
    for (m,cut),g in out.groupby(['market','cut']):
        ids=truth.index[(df.market==m)&df.complete&df.eligible&truth.margin.notna()&(truth.end.fillna('9999')<cut)]
        test=g[g.eligible&g.complete]
        assert (df.loc[ids,'date']<cut).all()
        last=truth.loc[ids,'end'].max() if len(ids) else ''
        out.loc[g.index,'n_fit']=len(ids);out.loc[g.index,'last_fit']=last
        rec=dict(market=m,cut=cut,n_fit=len(ids),last=last,n_test=len(test))
        if len(ids)>=12 and len(test):
            t=df.loc[ids].assign(win=truth.loc[ids,'margin']>0)
            out.loc[test.index,'hist']=t.win.mean()
            for col,X in [('basic',BASE),('plus',EXT)]:
                p,b=fit_predict(t,test,X)
                out.loc[test.index,col]=p
                rec.update({col+'_'+k:v for k,v in zip(['constant']+X,b)})
        audit.append(rec)
    return out,pd.DataFrame(audit)
def main():
    db,_=c.panel();a=c.unpack('actions')
    rows=[];labels=[];symbols=[];aud=[]
    for m in M:
        raw=c.carica(m);days=pd.DatetimeIndex(raw['dates'])
        work=[db[k] for k in sorted(db) if k[0]==m]
        for j,t in enumerate(work):
            if t.dt<'2022':continue
            hist=work[j-3:j];b=a[(a.market==m)&(a.date==t.dt)].sort_values('action')
            k=days.get_loc(t.dt)
            assert days[k-1]<pd.Timestamp(t.dt)
            assert np.array_equal(t.h,np.where(t.h>0,t.h,np.nan),equal_nan=True)
            assert t.prev==str(days[k-1].date()),(t.dt,t.prev,days[k-1])
            row=decide(t,hist,b);rows.append(row)
            labels.append(dict(end=t.end,margin=outcomes(t,row)))
            ss,obs=indicators(t,hist)
            ix=np.union1d(np.arange(10),t.ii[t.ii>=0])
            symbols.extend(dict(market=m,date=t.dt,ticker=t.ix[l],position=l+1,family=t.g.family.iat[l],
                prior=t.g.prior.iat[l],n_rank=obs[l],G=ss[l,0],C=ss[l,1],P=ss[l,2]) for l in ix)
            # Changing contemporaneous/future outcomes cannot affect the current selection.
            old=t.y.copy();t.y[:]=np.nan
            pd.testing.assert_series_equal(pd.Series(row),pd.Series(decide(t,hist,b)))
            t.y[:]=old
    f=pd.DataFrame(rows);truth=pd.DataFrame(labels)
    assert len(f)==174 and not f.duplicated(D).any()
    pred,coeff=predict(f,truth)
    for cut in ['2023-07-01','2024-07-01','2025-07-01','2026-07-01']:
        alt=truth.copy();alt.loc[alt.end.fillna('9999')>=cut,'margin']=.9
        fake=f.copy();fake.loc[pred.cut>cut,EXT]=-7
        t,_=predict(fake,alt)
        for m in M:
            mask=(pred.cut<=cut)&(pred.market==m)
            pd.testing.assert_frame_equal(t[mask],pred[mask])
            aud.append(dict(market=m,cut=cut,n=len(t[mask]),max_change=0))
    save(pred,'forecast');save(coeff,'fit');save(aud,'prefix')
    zipped(pd.DataFrame(symbols),'features')
    print(pred.groupby('market')[['eligible','complete','gate','greedy','both']].sum())
if __name__=='__main__':main()
