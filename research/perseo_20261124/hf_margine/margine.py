"""HF04. Signed return spread, scales allowing for common movement, sequential ridge blocks."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path('../hf_affidabilita').resolve()))
import previsioni as prev
from previsioni import M, K, B, START, save, counts, weights, standard
from setup_data import P

PRIOR=Path('../hf_affidabilita/results')
ARMS=['old','raw','vol','mix','vvol','vmix']
SIG=['pari_'+a for a in ARMS]
BLOCKS={'raw':['g','abs_g'],'vol':['z_vol','abs_vol'],'mix':['z_mix','abs_mix']}
RISK=['vol5','vol10','vol21','vol42','vol63','contextvol','ewm']
def covariates(a,until=None,shock=False):
    """Daily correlation on exactly matching past closes, separately from single-name scales."""
    pair=a[a.incumbent]
    rows=[]
    for m,sub in pair.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            days=pd.DatetimeIndex(raw['dates'])
            names=pd.Index(raw['names'])
            close=raw['close']
        if until is not None:
            if shock:close[days>=until]=123.
            else:
                close=close[days<until]
                days=days[days<until]
        for date,r in sub.groupby('date'):
            assert len(r)==2 and np.isclose(r.weight.sum(),1)
            if r.weight.max()==.5:
                assert date<B
                continue
            r=r.sort_values('weight',ascending=False)
            idx=names.get_indexer(r.ticker)
            assert min(idx)>=0 and r.weight.iloc[0]>.5
            px=close[:days.searchsorted(date),:][:,idx].astype(float)
            keep=np.flatnonzero((np.isfinite(px)&(px>0)).all(axis=1))[-64:]
            px=px[keep]
            assert len(px) and days[keep[-1]]<date
            rets=px[1:]/px[:-1]-1
            fallback=len(px)<22 or (rets.std(0)==0).any()
            corr=0. if fallback else np.corrcoef(rets.T)[0,1]
            rho=np.clip(corr,-.99,.99)
            v=np.sqrt(21*(r[RISK].to_numpy()**2).mean(axis=1))
            t=r.width.to_numpy()/2.563103
            mix=np.sqrt(v*t)
            g=r.T2.iloc[0]-r.T2.iloc[1]
            row=dict(market=m,date=date,high_row=r.row.iloc[0],low_row=r.row.iloc[1],last=days[keep[-1]],
                joint_n=len(px),fallback=fallback,corr=corr,rho=rho,g=g,abs_g=abs(g),weight_h=r.weight.iloc[0],
                v_h=v[0],v_l=v[1],t_h=t[0],t_l=t[1],s_fixed=1.)
            for tag,(x,y) in [('vol',v),('mix',mix)]:
                scale=max(1e-8,np.sqrt(x*x+y*y-2*rho*x*y))
                row['s_'+tag]=scale
                row['z_'+tag]=g/scale
                row['abs_'+tag]=abs(g)/scale
            rows.append(row)
    q=pd.DataFrame(rows)
    f,_=prev.features(a)
    out=q.merge(f,on=K,validate='1:1')
    assert out.notna().all().all()
    return out

def labels(a,support='base'):
    col,flag,nav=prev.HORIZONS[support]
    r=a[a.incumbent & a[flag] & (a.weight!=.5)].copy()
    h=r[r.weight>.5].set_index(K)
    l=r[r.weight<.5].set_index(K)
    assert h.index.sort_values().equals(l.index.sort_values())
    y=h[col]-l[col]
    x=pd.DataFrame(dict(d=y,bad=(y<0).astype(float),tilt=y*(h.weight-.5),account=h[nav],
                        end=h.month_end if support=='month' else h.end))
    assert x.notna().all().all()
    return x.reset_index()

def fit(train,test):
    w=weights(train)
    fields=['constant','USA','EU']+prev.BY_DATE
    a,b=standard(train,test,w,prev.BY_DATE)
    def base(frame,x):
        return np.column_stack([np.ones(len(frame)),frame.market=='USA',frame.market=='EU',x])
    a,b=base(train,a),base(test,b)
    y=train.bad.to_numpy()
    s=np.sqrt(w)[:,None]
    def coef(a):
        I=np.eye(a.shape[1])*.5
        I[0,0]=0
        return np.linalg.solve((a.T*w)@a+I,(a.T*w)@y)
    beta=coef(a)
    out=test[K].copy()
    p=out.market.map(train.groupby('market').bad.mean())
    out['p_hist']=p
    out['p_old']=np.clip(b@beta,0,1)
    t0=train.assign(weight_fail=train.bad)
    pred,_,_=prev.estimate(t0,test,prev.BY_DATE,prev.TOTO,['weight_fail'])
    out['p_hf03']=pred['weight_fail_toto']
    np.testing.assert_allclose(out.p_old,pred['weight_fail_price'],atol=1.e-12,rtol=0.)
    maxerr=0.
    for tag,cols in BLOCKS.items():
        u,v=standard(train,test,w,cols)
        projection=np.linalg.lstsq(a*s,u*s,rcond=1e-12)[0]
        u,v=u-a@projection,v-b@projection
        maxerr=max(maxerr,np.max(abs((a.T*w)@u)))
        a,b=np.column_stack([a,u]),np.column_stack([b,v])
        fields+=cols
        higher=coef(a)
        maxerr=max(maxerr,abs(higher[:len(beta)]-beta).max())
        beta=higher
        out['p_'+tag]=np.clip(b@beta,0,1)
    assert maxerr<1.e-10
    for m,g in test.groupby('market'):
        h=train[train.market==m]
        for tag in ('fixed','vol','mix'):
            j='s_'+tag
            resid=((h.d-h.g)/h[j]).to_numpy()
            out.loc[g.index,'half_'+tag]=g[j]*np.quantile(abs(resid),.8)
            if tag=='fixed':continue
            u=-g['z_'+tag].to_numpy()
            out.loc[g.index,'p_emp_'+tag]=(np.searchsorted(np.sort(resid),u,side='left')+.5)/(len(resid)+1)
            out.loc[g.index,'median_'+tag]=h['abs_'+tag].median()
    assert out.notna().all().all()
    return out,maxerr,pd.DataFrame(dict(field=fields,beta=beta))

def predict(a,until=None,shock=False):
    x=covariates(a,until,shock)
    y=labels(a)
    archive=x.merge(y,on=K,validate='1:1')
    forecasts=[];journal=[];coeff=[]
    for q,g in x[x.date>=START].groupby(x.date.dt.to_period('Q')):
        cutoff=q.start_time
        h=archive[archive.end<cutoff]
        assert counts(h).min()>=12 and h.end.max()<cutoff and h.date.max()<cutoff
        pred,err,theta=fit(h,g)
        journal.append(dict(quarter=str(q),cut=cutoff,latest=h.end.max(),**counts(h).to_dict(),orth=err))
        coeff.append(theta.assign(quarter=str(q)))
        forecasts.append(pred)
    if not forecasts:return x,None,None,None
    d=x.merge(pd.concat(forecasts),on=K,validate='1:1')
    for tag in ('vol','mix'):
        d['low_'+tag]=d['abs_'+tag]<=d['median_'+tag]
    for tag in ARMS[:4]:
        d['pari_'+tag]=d['p_'+tag]>.5
    for tag in ('vol','mix'):
        d['pari_v'+tag]=d.pari_old & d['pari_'+tag]
    return x,d,pd.DataFrame(journal),pd.concat(coeff,ignore_index=True)

def main():
    z=prev.panel()
    a,table=prev.t2(z)
    frozen=pd.read_csv(PRIOR/'base_T2.csv.xz',float_precision='round_trip').set_index('row')
    np.testing.assert_array_equal(a.T2.to_numpy(),frozen.loc[a.row].T2.to_numpy())
    print('Exact parity T2',len(a),flush=True)
    x,d,log,theta=predict(a)
    assert len(d)==156 and len(log)==18
    old=pd.read_csv(PRIOR/'stime_mensili.csv',float_precision='round_trip',parse_dates=['date'])
    matched=d.merge(old[K+['pred_weight_fail_'+f for f in ('local','price','toto')]],on=K,validate='1:1')
    assert len(matched)==len(d)
    for k,j in [('local','hist'),('price','old'),('toto','hf03')]:
        diff=(matched['p_'+j]-matched['pred_weight_fail_'+k]).abs().max()
        print('Max probability change vs HF03',j,diff)
        assert diff<1e-12
    signals=old[K].merge(d[K+SIG],how='left',on=K,validate='1:1')
    assert len(signals)==174 and signals[SIG].isna().all(axis=1).equals(signals.date.lt(START))
    signals[SIG]=signals[SIG].eq(True)
    assert signals.pari_old.equals(old.pari_price)
    print(signals.groupby('market')[SIG].sum(),flush=True)
    print('Covariates',len(x),'fallback',x.fallback.sum(),'min joint prices',x.joint_n.min())
    z.to_pickle('tmp/inputs.pkl');a.to_pickle('tmp/archive.pkl')
    d.to_pickle('tmp/forecast.pkl')
    save(log,'fit',False);save(theta,'coeff',False)
    save(d.drop(columns=prev.BY_DATE+prev.TOTO),'previsioni',False)
    save(x.drop(columns=prev.BY_DATE+prev.TOTO),'margini',False)
    save(signals,'segnali',False)

if __name__=='__main__':main()
