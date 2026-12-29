from panel_f import *
import gc
def label(p,t,h,k,B):
    entry=t+1
    end=t+1+h
    assert end<len(p['d'])
    sl=slice(entry+1,end+1)
    buy=p['open'][entry,k]
    close=p['open'][end,k].copy()
    # No dependence of features or the universe on the following observations.
    stops=p['kill'][entry:end,k]
    hit=stops.any(axis=0)
    offset=np.where(hit,stops.argmax(axis=0),h)
    idx=entry+offset
    close[hit]=p['end_px'][idx[hit],k[hit]]
    held=np.arange(1,h+1)[:,None]<=offset
    amount=np.where(held,p['div'][sl,k],0).sum(axis=0)
    valid=p['valid'][entry,k] & (np.where(held,p.get('outcome_clean',p['clean'])[sl,k],True)).all(axis=0)
    valid&=np.isfinite(buy+close+amount)&(buy>0)&(close>0)
    raw=np.full(len(k),np.nan)
    raw[valid]=(close[valid]+amount[valid])/buy[valid]-1
    scaled=raw/(p['feat']['sd21'][t,k]*np.sqrt(h))
    res=np.full(len(k),np.nan)
    if valid.sum()>=10 and valid.mean()>=.8:
        # Keep the loadings as of t. Estimate only the realized factor premium on observed labels.
        coef,_,rank,_=np.linalg.lstsq(B[valid],raw[valid],rcond=1e-10)
        if rank==3:res[valid]=raw[valid]-B[valid]@coef
    return raw,scaled,res,hit,idx
def base_arrays(p,market):
    d=p['d']
    ready=p['ready'] if market!='TR' else p['ready']&p['tr']
    stress=p['stress'] if market!='TR' else p['stress']&p['tr']
    return ready,stress
def make(p,market):
    print('start',market,flush=True)
    ready,stress=base_arrays(p,market)
    ids=p['ids'].to_numpy()
    d=p['d']
    schedule={}
    for h in [5,21]:
        for train,test in folds(h,len(d)):
            for kind,ts in [('train',train),('test',test)]:
                for t in ts:
                    if d[t]>=pd.Timestamp('2020-01-02'):
                        schedule.setdefault(t,{}).setdefault(h,set()).add(kind)
    # Include every train and OOS signal date. Never shift a missing day.
    alerts=[]
    features_out=[]
    outcomes=[]
    membership=[]
    past={}
    def jac(x,y):
        u=np.union1d(x,y)
        return len(np.intersect1d(x,y))/len(u) if len(u) else np.nan
    for t,hs in sorted(schedule.items()):
        pools={}
        for view,mask in zip(views,[ready,stress]):
            k,pre,cluster=winners(p['ret'][t-62:t+1],p['adv'][t],mask[t],ids)
            pools[view]=[pre,k]
            membership.append(pd.DataFrame(dict(sid=t,view=view,asset=ids[pre],
                adv21=p['adv'][t,pre],cluster=cluster,keep=np.isin(pre,k))))
            if len(k)<10:continue
            hist=p['ret'][t-251:t+1,k]
            assert hist.shape==(252,len(k)) and np.isfinite(hist).all()
            B=pca_basis(hist)
            assert np.allclose(B.T@B,np.eye(3),atol=1e-6)
            a=pd.DataFrame({x:r[t,k] for x,r in p['feat'].items()})
            a['asset']=ids[k]
            a['view']=view
            a['sid']=t
            a['date']=d[t]
            a['adv21']=p['adv'][t,k]
            for field,r in p['costs'].items():a[field]=r[t,k]
            a[['pc1','pc2','pc3']]=B
            a['approved_for_model']=False
            features_out.append(a)
            for h in hs:
                raw,scaled,res,hit,idx=label(p,t,h,k,B)
                outcomes.append(pd.DataFrame(dict(asset=ids[k],sid=t,H=h,view=view,
                    entry=d[t+1],exit=d[idx],maturity=d[t+1+h],early=hit,
                    fwd=raw,y_vol=scaled,y_resid=res,approved_for_model=False)))
        for h,kind in hs.items():
            if 'test' not in kind:continue
            for i,phase in enumerate(['pre','post']):
                a,b=(pools[v][i] for v in views)
                row=dict(market=market,H=h,date=d[t],sid=t,phase=phase,strict=0,research=len(a),
                     stress=len(b),intersection=len(np.intersect1d(a,b)),jaccard=jac(a,b),stress_only=len(np.setdiff1d(b,a)))
                for view in views:
                    key=h,phase,view
                    row['persistence_'+view]=jac(past[key],pools[view][i]) if key in past else np.nan
                    past[key]=pools[view][i]
                alerts.append(row)
    for name,rows in [('members',membership),('features',features_out),('outcomes',outcomes)]:
        tab=pd.concat(rows,ignore_index=True)
        for col in ['view','asset']:tab[col]=tab[col].astype('category')
        tab.to_parquet(P/(market+'_'+name+'.parquet'),compression='zstd',index=False)
        print(market,name,len(tab),flush=True)
    pd.DataFrame(alerts).to_csv(P/(market+'_dates.csv'),index=False)
    return dict(rows=int(ready.sum()),stress=int(stress.sum()),sessions=len(d),first=str(d[0].date()),last=str(d[-1].date()),
        strict=0,strict_reason='no certified vintage panel',asset_class_available=False)
if __name__=='__main__':
    out={'prior_files':audit(),'panels':{}}
    for us in (False,True):
        p=add_features(load(us))
        for market in (['USA'] if us else ['TR','EU']):
            out['panels'][market]=make(p,market)
        del p
        gc.collect()
    a=pd.concat([pd.read_csv(P/(m+'_dates.csv')) for m in ['TR','USA','EU']])
    a.groupby(['market','H','phase']).agg(dates=('sid','count'),strict=('strict','median'),
          research=('research','median'),stress=('stress','median'),jaccard=('jaccard','median'),
          p10=('jaccard',lambda v:v.quantile(.1)),new=('stress_only','sum'),
          persistence_research=('persistence_RESEARCH','median'),persistence_stress=('persistence_STRESS','median'),
          insufficient=('stress',lambda v:(v<10).sum())).to_csv(R/'stability.csv')
    (R/'panels.json').write_text(json.dumps(out,indent=2)+'\n')
