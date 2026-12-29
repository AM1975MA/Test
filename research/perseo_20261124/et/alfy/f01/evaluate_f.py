"""Experimental signal only. Common outcomes and common cross-section each date."""
from panel_f import P,R,calendar,green,views,transforms
from models import *
from scipy.stats import t as student
import pandas as pd
import json
def stats(v):
    a=np.asarray(v,dtype=float)
    a=a[np.isfinite(a)]
    if len(a)<5:return [len(a),*([np.nan]*6)]
    mu=a.mean()
    s=a.std(ddof=1)
    z=a-mu
    L=3
    var=z@z+sum(2*(1-j/(L+1))*(z[j:]@z[:-j]) for j in range(1,L+1))
    se=np.sqrt(max(0,var)/(len(z)*(len(z)-1)))
    t=mu/se if se>0 else np.nan
    return [len(a),mu,mu/s if s>0 else np.nan,(a>1.e-12).mean(),se,t,2*student.sf(abs(t),len(a)-1)]
def runs(m,log,miss,scores):
    d=calendar(m=='USA')
    x=pd.read_parquet(P/(m+'_features.parquet'))
    y=pd.read_parquet(P/(m+'_outcomes.parquet'))
    cols=x.columns[:16].tolist()
    assert cols[0]=='rev1' and cols[-1]=='vrel21' and len(cols)==16
    for v in views:
        sub=x[x.view.eq(v)].reset_index(drop=True)
        a={}
        scale=[]
        for t,g in sub.groupby('sid',sort=True):
            z=transforms(g[cols].to_numpy(),np.full(len(g),''))
            k=g.asset.to_numpy().astype(str)
            assert np.isfinite(z).all() and len(set(k))==len(k)
            a[t]=z,g.mom63.to_numpy(),k
            scale.append(pd.DataFrame(np.column_stack((np.full(len(g),t),z[:,:32])).astype(np.float32),
                columns=['sid']+['rank_'+j for j in cols]+['z_'+j for j in cols]))
        saved=pd.concat(scale,ignore_index=True)
        assert np.array_equal(saved.sid,sub.sid)
        saved['asset']=sub.asset
        saved.to_parquet(P/(m+'_'+v+'_transformed.parquet'),compression='zstd',index=False)
        del saved,scale
        for h in [5,21]:
            q=y[y.view.eq(v)&y.H.eq(h)]
            rows={}
            usable=set()
            for t,g in q.groupby('sid',sort=True):
                z,mom,k=a[t]
                assert np.array_equal(k,g.asset.to_numpy()) and g.maturity.eq(d[t+h+1]).all()
                Y=g[['fwd','y_vol','y_resid']].to_numpy()
                rows[t]=z,Y,mom
                ok=np.isfinite(Y).all(axis=1)
                if ok.sum()>=10 and ok.mean()>=.8:usable.add(t)
            forecasts=[]
            for fold,(f,ts) in enumerate(folds(h,len(d))):
                fit=[t for t in f if t in usable]
                test=[t for t in ts if t in rows]
                if fit:assert fit[-1]+1+h+h<ts[0] and (np.diff(fit)>=h).all()
                log.append(dict(market=m,view=v,H=h,fold=fold,train_n=len(fit),
                    first_fit=fit[0] if fit else None,last_fit=fit[-1] if fit else None,
                    max_label=fit[-1]+1+h if fit else None,first_test=ts[0],last_test=ts[-1],scheduled=len(ts),
                    train_rows=sum(np.isfinite(rows[t][1][:,2]).sum() for t in fit)))
                # Forecast all available sections regardless of whether a future outcome exists.
                yhat=score(rows,fit,test) if len(fit)>=5 and test else {}
                for t in ts:
                    n=len(a[t][1]) if t in a else 0
                    valid=np.isfinite(rows[t][1][:,0]) if t in rows else np.array([],bool)
                    status='ok'
                    if t not in rows:status='breadth'
                    elif len(fit)<5:status='train'
                    elif t not in usable:status='coverage'
                    miss.append((m,v,h,t,d[t],n,valid.sum(),status))
                    if t not in yhat:continue
                    Z=yhat[t]
                    assert np.isfinite(Z).all()
                    sc=pd.DataFrame(Z,columns=names)
                    sc['sid']=t
                    sc['asset']=a[t][2]
                    sc['fold']=fold
                    sc['fwd']=rows[t][1][:,0]
                    sc['used']=status=='ok'
                    forecasts.append(sc)
                    if status!='ok':continue
                    ic=icmat(Z[valid],rows[t][1][valid,0])
                    scores.append([m,v,h,t,d[t],n,valid.sum(),valid.all(),*ic])
            if forecasts:
                aout=pd.concat(forecasts,ignore_index=True)
                aout['asset']=aout.asset.astype('category')
                aout.to_parquet(P/f'{m}_{v}_{h}_scores.parquet',index=False,compression='zstd')
            print(m,v,h,len(usable),len(forecasts),flush=True)
def summarize(g):
    result=[]
    keys=['market','view','H']
    for ix,d in g.groupby(keys):
        for method in names:
            mod,_,target=method.partition('_')
            obs=d[method].values
            diff=obs-d.mom63.values
            row=dict(zip(keys,ix))
            row.update(model=mod,target=target or 'raw')
            row.update(dict(zip(['n','rank_ic','icir','hit','se','t','p'],stats(obs))))
            dt=stats(diff)
            row.update(delta=dt[1],t_delta=dt[-2],p_delta=dt[-1],full_n=int(d.complete.sum()),
                full_ic=d.loc[d.complete,method].mean(),first=d.date.min(),last=d.date.max())
            result.append(row)
    q=pd.DataFrame(result)
    test=q.model.ne('mom63')
    for field in ['p_delta','p']:
        q.loc[test,field+'_holm']=holm(q.loc[test,field].fillna(1),72)
    q['nominal']=test&q.t.gt(2)&q.delta.gt(0)
    q['robust']=q.nominal&q.p_delta_holm.lt(.05)&q.p_holm.lt(.05)
    q['official']=False
    q.to_csv(R/'signal.csv',index=False)
    q.to_json(R/'signal.json',orient='records',indent=2,date_format='iso')
    g2=g.assign(year=pd.to_datetime(g.date).dt.year)
    g2.groupby(keys+['year'])[names].mean().join(g2.groupby(keys+['year']).size().rename('n')).to_csv(R/'years.csv')
    return q
if __name__=='__main__':
    green()
    assert (R/'panels.json').exists()
    log=[];miss=[];scores=[]
    for m in ['TR','EU','USA']:runs(m,log,miss,scores)
    pd.DataFrame(log).to_csv(R/'folds.csv',index=False)
    z=pd.DataFrame(miss,columns=['market','view','H','sid','date','n','observed','status'])
    z.to_csv(P/'coverage.csv',index=False)
    z.groupby(['market','view','H','status']).size().unstack(fill_value=0).to_csv(R/'coverage.csv')
    g=pd.DataFrame(scores,columns=['market','view','H','sid','date','n','observed','complete']+names)
    g.to_parquet(P/'ic.parquet',index=False)
    q=summarize(g)
    print(q.groupby(['market','view','H'])[['nominal','robust']].sum())
