"""HF03. Estimate the errors of genuine prior quarterly forecasts, never in-sample residuals."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path('../hf_incremento').resolve()))
import fit02 as hf
from fit02 import K,M,stima,weights,save,compact,B,D,inputs
from scipy.stats import rankdata

FIRST=pd.Timestamp('2021-04-01')
START=pd.Timestamp('2022-07-01')
TECH=hf.TECH+['vol5','vol10','vol42','mad21','mad63','ewm','contextvol']
BY_DATE=TECH+['vol_sd','abs_t2','sd_t2','max_weight','vol_gap']
TOTO=['width','width_sd','pair_width','width_gap']
BY_LINE=TECH+['T2','abs_t2','position','weight']
CONT=['mae','rel','excess']
EVENT=['orig_fail','t2_fail','selection_fail','weight_fail','nav_loss']
TARGETS=CONT+EVENT
LINE=['etf_mae','etf_rel','etf_excess']
SCALES=['fixed','vol','toto','geom']
SIGNALS=['raw_vol','raw_toto','mae_price','mae_toto','pari_price','pari_toto']
HORIZONS={'base':('y','valid','nav_base'),'month':('month','valid_month','nav_month'),'d2':('d2','valid_d2','nav_d2')}

def panel():
    z=hf.prepare()
    x,a=inputs(z)
    assert np.array_equal(z.row,np.arange(len(z)))
    ret=x[:,1:].astype('d')/x[:,:-1].astype('d')-1
    for k in (5,10,42):
        z[f'vol{k}']=ret[:,-k:].std(axis=1,ddof=1)
    for k in (21,63):
        z[f'mad{k}']=abs(ret[:,-k:]).mean(axis=1)
    wt=.94**np.arange(62,-1,-1)
    z['ewm']=np.sqrt(ret[:,-63:]**2@(wt/wt.sum()))
    z['contextvol']=np.nanstd(ret,axis=1,ddof=1)
    z['width']=z.large_width
    assert (z.width>0).all() and (z.vol63>0).all()
    assert np.isfinite(z[TECH]).all().all()
    assert (a['last']<z.date).all() and (z.plan_known<z.date).all()
    return z

def counts(t):
    return t.groupby('market').date.nunique().reindex(M,fill_value=0)

def t2(z):
    log=[]; pieces=[]
    for q,g in z[z.date.ge(FIRST)].groupby(z.date.dt.to_period('Q')):
        cut=q.start_time
        t=z[z.valid&z.end.lt(cut)]
        assert counts(t).min()>=12 and t.end.max()<cut
        beta=stima.fit(t)
        avg=t.groupby(K).y.mean().groupby('market').mean()
        pred=(g.market.map(avg)+avg.mean())/2+g[stima.X].to_numpy()@beta
        pieces.append(g.assign(T2=pred,abs_t2=abs(pred)))
        log.append(dict(quarter=str(q),cut=cut,latest=t.end.max(),**counts(t).to_dict(),
                        **dict(zip(stima.X,beta)),**{'mean_'+k:u for k,u in avg.items()}))
    return pd.concat(pieces,ignore_index=True),pd.DataFrame(log)

def features(z):
    g=z[z.in10].copy()
    f=g.groupby(K)[TECH+['abs_t2','width']].mean()
    f[['vol_sd','sd_t2','width_sd']]=g.groupby(K)[['vol63','T2','width']].std(ddof=0)
    hi=z[z.incumbent&z.weight.gt(.5)].set_index(K)
    lo=z[z.incumbent&z.weight.lt(.5)].set_index(K)
    tie=z[z.incumbent&z.weight.eq(.5)].groupby(K).width.mean()
    assert hi.index.is_unique and lo.index.is_unique and len(hi)==len(lo)==len(f)-len(tie)
    assert (tie.index.get_level_values('date')<B).all()
    f['max_weight']=hi.weight
    f['pair_width']=(hi.width+lo.width)/2
    f['width_gap']=hi.width-lo.width
    f['vol_gap']=hi.vol63-lo.vol63
    if len(tie):
        f.loc[tie.index,'max_weight']=.5
        f.loc[tie.index,['vol_gap','width_gap']]=0.
        f.loc[tie.index,'pair_width']=tie
    assert f.notna().all().all()
    f=f.reset_index()
    return f,g

def rho(x,y):
    a=rankdata(x)-5.5
    b=rankdata(y)-5.5
    return (a@b)/np.sqrt((a@a)*(b@b))

def outcomes(z,which):
    col,flag,nav=HORIZONS[which]
    rows=[]; lines=[]
    for (m,d),v in z[z[flag]].groupby(K):
        g=v[v.in10].sort_values('position')
        assert len(g)==10 and g[col].notna().all()
        pair=v[v.incumbent].sort_values('weight',ascending=False)
        y=g[col].to_numpy()
        p=g.T2.to_numpy()
        e=y-p
        abs_e=abs(e)
        rel=abs(e-e.mean())
        delta=abs_e-abs(y)
        pc=pair.weight@pair[col]
        ic0=rho(-g.position.to_numpy(),y)
        ic=rho(p,y)
        dt=v.end.iat[0] if which!='month' else v.month_end.iat[0]
        rn=g[nav].iat[0]
        assert pd.notna(rn) and dt>d
        rows.append(dict(market=m,date=d,end=dt,mae=abs_e.mean(),rel=rel.mean(),excess=delta.mean(),
                         normalized=np.mean(abs_e/np.maximum(g.vol63.to_numpy()*np.sqrt(21),1e-8)),
                         orig_ic=ic0,t2_ic=ic,orig_fail=float(ic0<=0),t2_fail=float(ic<=0),
                         selection_fail=float(pc<y.mean()),weight_fail=float(pair[col].iat[0]<pair[col].iat[1]) if pair.weight.iat[0]>.5 else np.nan,
                         nav_loss=float(rn<0),portfolio=rn,selection_edge=pc-y.mean(),tilt_edge=pc-pair[col].mean()))
        lines.append(g[['row']].assign(etf_mae=abs_e,etf_rel=rel,etf_excess=delta))
    return pd.DataFrame(rows),pd.concat(lines,ignore_index=True)

def standard(train,test,w,fields):
    a=train[fields].to_numpy(dtype=float)
    b=test[fields].to_numpy(dtype=float)
    mu=w@a
    sd=np.sqrt(w@((a-mu)**2))
    sd=np.where(sd>1e-12,sd,1.)
    return (a-mu)/sd,(b-mu)/sd

def estimate(train,test,controls,external,targets):
    w=weights(train)
    a,b=standard(train,test,w,controls)
    def design(t,x):
        return np.column_stack([np.ones(len(t)),t.market.eq('USA'),t.market.eq('EU'),x])
    a,b=design(train,a),design(test,b)
    u,v=standard(train,test,w,external)
    s=np.sqrt(w)[:,None]
    proj=np.linalg.lstsq(a*s,u*s,rcond=1e-12)[0]
    u,v=u-a@proj,v-b@proj
    orth=np.abs((a.T*w)@u).max()
    assert orth<1e-10
    y=train[targets].to_numpy()
    local=train.groupby('market')[targets].mean().reindex(test.market).to_numpy()
    def ridge(x,xt):
        reg=.5*np.eye(x.shape[1])
        reg[0,0]=0
        coef=np.linalg.solve((x.T*w)@x+reg,(x.T*w)@y)
        return xt@coef,coef
    base,beta=ridge(a,b)
    added,gamma=ridge(np.column_stack([a,u]),np.column_stack([b,v]))
    assert np.max(abs(gamma[:len(beta)]-beta))<1e-10
    out={}
    for arm,p in [('local',local),('price',base),('toto',added)]:
        for i,k in enumerate(targets):
            r=p[:,i]
            if k in EVENT:r=np.clip(r,0.,1.)
            elif 'excess' not in k:r=np.maximum(r,0.)
            out[k+'_'+arm]=r
    assert np.isfinite(list(out.values())).all()
    coefs=pd.DataFrame(gamma,index=['intercept','USA','EU']+controls+external,columns=targets)
    return out,orth,coefs.rename_axis('field').reset_index()

def scales(d):
    v=np.maximum(d.vol63.to_numpy(),1e-8)
    u=np.maximum(d.width.to_numpy(),1e-8)
    return np.column_stack([np.ones(len(d)),v,u,np.sqrt(v*u)])

def run(z,check=True):
    forecast,first_log=t2(z)
    if check:
        archived=pd.read_csv('../hf_incremento/results/pred_direct.csv.xz',float_precision='round_trip')
        compare=archived.merge(forecast[['row','T2']],on='row',validate='1:1')
        err=abs(compare.T2_x-compare.T2_y).max()
        assert len(compare)==1869 and err<1e-12
        print('T2',len(compare),'max error',err,flush=True)
    cov,etfs=features(forecast)
    train_y,line_y=outcomes(forecast,'base')
    archive=cov.merge(train_y,on=K,validate='1:1')
    training=etfs[K+['row','end']+BY_LINE+['width']].merge(line_y,on='row',validate='1:1')
    history=z[z.in10].groupby(K,as_index=False)[['width','vol63']].mean()
    panels=[]; stocks=[]; journal=[]; fits=[]
    for q,current in cov[cov.date.ge(B)].groupby(cov.date.dt.to_period('Q')):
        cut=q.start_time
        state=current[K].copy()
        past=history[history.date<cut]
        for k,key in [('vol63','vol'),('width','toto')]:
            threshold=past.groupby('market')[k].quantile(.75)
            state[key]=current[k]
            state['threshold_'+key]=current.market.map(threshold)
            state['raw_'+key]=state[key]>state['threshold_'+key]
        prev=archive[archive.end<cut]
        counts0=counts(prev)
        status=counts0.min()>=12
        assert status==(cut>=START)
        rec=dict(quarter=str(q),cut=cut,latest=prev.end.max(),active=status,**counts0.to_dict())
        for s in SIGNALS[2:]:state[s]=False
        if status:
            pred,err,theta=estimate(prev,current[BY_DATE+TOTO+K],BY_DATE,TOTO,[k for k in TARGETS if k!='weight_fail'])
            known=prev.dropna(subset=['weight_fail'])
            assert counts(known).min()>=12
            weights_pred,err2,theta_w=estimate(known,current[BY_DATE+TOTO+K],BY_DATE,TOTO,['weight_fail'])
            rec.update({'weighted_'+m:n for m,n in counts(known).items()})
            pred.update(weights_pred)
            theta=theta.merge(theta_w,on='field',validate='1:1')
            err=max(err,err2)
            threshold=prev.groupby('market').mae.quantile(.75)
            state['mae_threshold']=current.market.map(threshold)
            for s in ('price','toto'):
                state['mae_'+s]=pred['mae_'+s]>state.mae_threshold
                state['pari_'+s]=pred['weight_fail_'+s]>.5
            for key,vals in pred.items():state['pred_'+key]=vals
            fits.append(theta.melt(id_vars='field',var_name='target',value_name='coef').assign(quarter=str(q)))
            t=training[training.end<cut]
            assert counts(t).equals(counts0) and len(t)==10*len(prev) and t.end.max()<cut
            g=etfs.loc[etfs.date.dt.to_period('Q')==q,K+['row']+BY_LINE+['width']]
            p,ep,theta=estimate(t,g,BY_LINE,['width'],LINE)
            fits.append(theta.melt(id_vars='field',var_name='target',value_name='coef').assign(quarter=str(q)))
            line=g[K+['row','T2']].assign(**p)
            for m,sub in g.groupby('market'):
                tm=t[t.market.eq(m)]
                thresholds=np.quantile(tm.etf_mae.to_numpy()[:,None]/scales(tm),.8,axis=0)
                line.loc[sub.index,['half_'+k for k in SCALES]]=scales(sub)*thresholds
                for name,val in zip(SCALES,thresholds):rec['q80_'+m+'_'+name]=val
            rec.update(date_orth=err,line_orth=ep)
            assert line.notna().all().all()
            stocks.append(line)
        panels.append(state)
        journal.append(rec)
    return dict(date=pd.concat(panels,ignore_index=True),line=pd.concat(stocks,ignore_index=True) if stocks else pd.DataFrame({'row':pd.Series(dtype=int),'date':pd.Series(dtype='datetime64[ns]')}),
        forecast=forecast,fit_first=first_log,fit_second=pd.DataFrame(journal),coeff=pd.concat(fits,ignore_index=True) if fits else pd.DataFrame())

def main():
    z=panel()
    z.to_pickle('tmp/inputs.pkl')
    out=run(z)
    d=out['date']
    assert len(d)==174 and not d.duplicated(K).any()
    assert d[SIGNALS].notna().all().all() and d[SIGNALS].dtypes.eq(bool).all()
    assert d.loc[d.date.ge(START)].notna().all().all()
    assert not d.loc[d.date.lt(START),SIGNALS[2:]].any().any()
    save(d[K+SIGNALS],'segnali',False)
    print(d.groupby('market')[SIGNALS].sum(),flush=True)
    save(d,'stime_mensili',False)
    save(out['line'],'stime_etf')
    for key in ('fit_first','fit_second','coeff'):save(out[key],key,False)
    compact(out['forecast'][K+['row','T2']],'base_T2')
    pd.to_pickle(out,'tmp/forecasts.pkl')
    print(out['fit_second'][['quarter','active','latest']+M].to_string(index=False),flush=True)

if __name__=='__main__':main()
