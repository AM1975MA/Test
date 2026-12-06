"""Confronti binari fra strumenti e stime mensili usando soltanto esiti maturi."""
import argparse
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from dati import FEATURES, MARKETS, read_one, save

METHODS=('RANGO','ROSA','PANNELLO')


def design(x,mi,incumbent=True):
    out=np.zeros((len(x),x.shape[1]+len(MARKETS)))
    out[:,:x.shape[1]]=x
    if incumbent:out[:,x.shape[1]+mi]=1
    return out


def datasets(data,features=FEATURES):
    all_x=[];all_y=[];all_w=[];plans=[];legs=[];shorts=[]
    for pid,((day,m),df) in enumerate(data.groupby(['date','market'],sort=True)):
        mi=MARKETS.index(m)
        g=df.set_index('ticker')
        old=g[g.incumbent].iloc[0]
        short=g[g['rank']>0].sort_values('rank').copy()
        x0=old[features].to_numpy(dtype=float)
        xs=short[features].to_numpy()
        xx=design(xs-x0,mi)
        spread=short.ret.to_numpy()-old.ret
        short=short.reset_index()[['ticker','rank','date','known','end','market','old','weight','ms','keep']]
        short['id']=pid;short['spread']=spread
        for j in range(len(features)):short['x_'+features[j]]=xx[:,j]
        shorts.append(short)
        parts=[]
        sr=g.loc[short.ticker,'ret'].to_numpy()
        a=np.isfinite(spread)
        if a.any():parts.append(('legs',xx[a],(spread[a]>0).astype(float)))
        inside_x=[];inside_y=[]
        for i,j in combinations(range(3),2):
            if np.isfinite(sr[i]) and np.isfinite(sr[j]):
                inside_x.append(xs[i]-xs[j]);inside_y.append(float(sr[i]>sr[j])+.5*(sr[i]==sr[j]))
        if inside_x:parts.append(('within',design(np.array(inside_x),mi,False),np.array(inside_y)))
        rest=g[(g['rank']==0)&~g.incumbent&g.ret.notna()]
        if np.isfinite(old.ret) and len(rest):
            parts.append(('other',design(rest[features].to_numpy()-x0,mi),(rest.ret.to_numpy()>old.ret).astype(float)))
        end=old.end
        plans.append(dict(id=pid,date=day,market=m,end=end,month=day.to_period('M')))
        if not parts:continue
        sizes={'legs':(.5,.25),'within':(.5,.25),'other':(0.,.5)}
        totals=np.sum([sizes[key] for key,_,_ in parts],axis=0)
        for key,x,y in parts:
            share=np.divide(sizes[key],totals,out=np.zeros(2),where=totals>0)
            all_x.append(x);all_y.append(y)
            all_w.append(np.repeat((share/len(y))[None,:],len(y),axis=0))
            legs.append(np.full(len(y),pid))
    return (np.concatenate(all_x),np.concatenate(all_y),np.vstack(all_w),np.concatenate(legs),
            pd.DataFrame(plans).set_index('id'),pd.concat(shorts,ignore_index=True))


def plan_weights(plans,local=False):
    if plans.empty:return pd.Series(dtype=float,index=plans.index)
    count=plans.groupby(['month','market']).market.transform('size')
    markets=1 if local else plans.groupby('month').market.transform('nunique')
    return 1/(count*markets)


def logistic(x,y,w):
    def objective(b):
        z=x@b
        return float(w@(np.logaddexp(0.,z)-y*z)+.5*b@b),x.T@(w*(expit(z)-y))+b
    beta=np.zeros(x.shape[1])
    for _ in range(50):
        value,gradient=objective(beta)
        if np.max(np.abs(gradient))<2e-8:return beta
        prob=expit(x@beta)
        hessian=np.eye(x.shape[1])+x.T@((w*prob*(1-prob))[:,None]*x)
        step=np.linalg.solve(hessian,gradient)
        scale=1.
        while scale>1e-6 and objective(beta-scale*step)[0]>value+1e-13:
            scale*=.5
        beta-=scale*step
    if np.max(np.abs(objective(beta)[1]))>2e-7:
        raise RuntimeError("Gradiente residuo troppo elevato")
    return beta


def references(archive,plans,market_name):
    q=archive.dropna(subset=['spread']).copy()
    pp=plans.loc[q.id.unique()]
    size=q.groupby('id').id.transform('size')
    global_w=q.id.map(plan_weights(pp))/size
    local=q.market.eq(market_name)
    if not local.any():return None
    local_pp=pp[pp.market.eq(market_name)]
    local_plan_w=plan_weights(local_pp,local=True)
    loc_weight=q.id.map(local_plan_w).fillna(0)/size
    w=loc_weight+12*global_w/global_w.sum()
    win=q.spread>0
    G=np.average(q.spread[win],weights=w[win]) if w[win].sum()>0 else np.nan
    L=-np.average(q.spread[~win],weights=w[~win]) if w[~win].sum()>0 else np.nan
    base=(loc_weight@win+1)/(loc_weight.sum()+2)
    probabilities={}
    for rank in (1,2,3):
        one=q[local & q['rank'].eq(rank)]
        # Each local month contributes one per rank with an observable result.
        wr=one.id.map(plan_weights(plans.loc[one.id],local=True))
        probabilities[rank]=(wr@(one.spread>0)+12*base)/(wr.sum()+12)
    return probabilities,G,L


def run(out,span,factors=False):
    data=pd.concat([read_one(out,m,span) for m in MARKETS],ignore_index=True)
    features=FEATURES
    methods=METHODS
    fit_methods=list(enumerate(methods[1:]))
    tag=''
    if factors:
        from fattori import F,augment
        data=augment(data,out,span);features=FEATURES+F
        methods=('RANGO','FATTORI');fit_methods=[(1,'FATTORI')];tag='fattori_'
    X,Y,W,id_row,plans,short=datasets(data,features)
    publish=[];fits=[]
    for month,current in short.groupby(short.date.dt.to_period('M')):
        first=month.start_time
        eligible=plans[plans.end<first]
        history=short[short.id.isin(eligible.index)]
        used=np.isin(id_row,eligible.index)
        terms={}
        for count,rule in fit_methods:
            mask=used & (W[:,count]>0)
            ii=id_row[mask]
            prev=plans.loc[np.unique(ii)]
            if prev.month.nunique()<24:continue
            w=plan_weights(prev).reindex(plans.index,fill_value=0.).to_numpy()[ii]*W[mask,count]
            beta=logistic(X[mask],Y[mask],w)
            terms[rule]=beta
            fits.append(dict(month=str(month),rule=rule,n_plans=len(prev),n_months=prev.month.nunique(),
                             n_pairs=mask.sum(),last_label=prev.end.max(),**dict(zip(features+list(MARKETS),beta))))
        for m,g in current.groupby('market'):
            x=design(g[['x_'+v for v in features]].to_numpy(),MARKETS.index(m))
            formed=len(terms)==len(fit_methods)
            ref=references(history,plans,m) if formed else None
            for rule in methods:
                h=g.drop(columns=['x_'+v for v in features]).copy()
                h['method']=rule;h['formed']=formed and ref is not None
                h['p']=h['G']=h['L']=np.nan
                if formed and ref is not None:
                    byrank,G,L=ref
                    h['G']=G;h['L']=L
                    h['p']=h['rank'].map(byrank) if rule=='RANGO' else expit(x@terms[rule])
                h['last_training_end']=eligible.end.max()
                publish.append(h)
    preds=pd.concat(publish,ignore_index=True)
    save(preds,out/f'previsioni_{tag}{span}.csv.gz')
    save(pd.DataFrame(fits),out/f'coefficienti_{tag}{span}.csv')
    return preds,pd.DataFrame(fits)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--fattori',action='store_true');args=p.parse_args()
    full,fit=run(args.out,'full',args.fattori);short,small=run(args.out,'prefix',args.fattori)
    common=full[full.date<='2024-06-14'].reset_index(drop=True)
    pd.testing.assert_frame_equal(short.drop(columns=['end','spread']),common.drop(columns=['end','spread']),atol=1e-9,rtol=1e-9)
    mature=short.end.notna()
    pd.testing.assert_frame_equal(short.loc[mature,['end','spread']],common.loc[mature,['end','spread']])
    pd.testing.assert_frame_equal(small,fit[fit.month<='2024-06'].reset_index(drop=True),atol=1e-9,rtol=1e-9)
