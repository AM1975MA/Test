"""Independent audit of ET136. Run from et/ with python -B."""
import argparse
import hashlib
import importlib.util
import itertools
from pathlib import Path
import numpy as np
import pandas as pd

spec=importlib.util.spec_from_file_location('audit132','et132/review.py')
v=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
D=Path('et136')
EXPERTS=['R','I','Q','P','T','B']
METHODS=EXPERTS+['U','A']
REFS='A-R A-I A-U A-Q A-P A-T A-B A-random Q-R P-R T-R B-R U-R B-Q I-R'.split()
def scale(r):
    return (5.5-r)/4.5

def rank_desc(x):
    return pd.Series(np.round(x,10)).rank(ascending=False,method='first').to_numpy(int)

def credit(ret,k):
    cut=np.sort(ret)[-k]
    z=(ret>cut).astype(float)
    tie=(ret==cut)
    z[tie]=(k-z.sum())/tie.sum()
    assert abs(z.sum()-k)<1e-12
    return z

def estimate(training):
    # Solve the augmented least-squares problem using the SVD.
    if len(training)<6:return None
    data=[np.column_stack([x,y])/np.sqrt(len(x)*len(training)) for x,y in training]
    stacked=np.vstack(data+[np.column_stack([np.eye(5)*np.sqrt(.1),np.zeros(5)])])
    return np.linalg.lstsq(stacked[:,:5],stacked[:,-1],rcond=None)[0]

def inputs():
    f,y,days=v.check_sources()
    l4=v.read('et130/lock/scelte.csv').query("layer=='L04'").fillna({'last':''}).set_index(v.K)
    assert (l4['last']<l4.cut).all() and len(l4)==174
    rref=v.read('et132/b/orders.csv.gz').set_index('row',verify_integrity=True).R
    iref=v.read('et134/b/first10.csv').set_index('row',verify_integrity=True).I
    prices={m:v.prices(m) for m in v.M}
    clock=v.read(D/'lock/clock.csv').set_index(v.K,verify_integrity=True)
    panels={}
    for m,date,g,_,order,_ in v.forecasts(f,days):
        key=m,date
        day=days.loc[key];rule=l4.loc[key]
        assert day.cut==rule.cut and day.known<date
        eligible=order.sort_values('ET90').iloc[:20]
        prod=eligible.ET90*eligible.ORIG
        ids=prod.sort_values(kind='stable').index[:10]
        np.testing.assert_array_equal(rref.loc[ids],np.arange(1,11))
        byorig=order.ORIG.loc[ids].rank().to_numpy(int)
        np.testing.assert_array_equal(iref.loc[ids],byorig)
        h=g.loc[ids]
        signal={'neutral':np.full(10,.5),'N':h.N,'O':h.sign,'N0':(h.N+.5)/2,'O0':(h.sign+.5)/2}[rule.selected]
        raw=pd.DataFrame(dict(et90=-order.ET90.loc[ids],orig=-order.ORIG.loc[ids],lv=h.lv,extreme=h.A,E=signal))
        x=-scale(raw.rank().to_numpy())
        tail=prod.sort_values(kind='stable').index[10:].append(order.sort_values('ET90').index[20:])
        np.testing.assert_array_equal(rref.loc[tail],np.arange(11,len(g)+1))
        assert clock.loc[key,'tail']==hashlib.sha256(np.array(tail,dtype='<i4').tobytes()).hexdigest()
        assert clock.loc[key,'features']==hashlib.sha256((x+0.).astype('<f8').tobytes()).hexdigest()
        risk=np.array([[i,j] for i,j in itertools.combinations(range(10),2)
                     if np.exp(abs(h.lv.iloc[i]-h.lv.iloc[j]))<=1.05 and
                     abs(h.A.iloc[i]-h.A.iloc[j])<=.01],dtype=int).reshape(-1,2)
        panels[key]=dict(m=m,date=date,cut=day.cut,end=day.end,complete=day.complete,ids=ids,orig=byorig,
                       x=x,risk=risk,scorable=day.complete and y.loc[ids,'valid'].all(),
                       allids=g.index,cols=h.ticker.to_numpy())
    assert len(panels)==174
    return panels,y,prices

def outcome(row,prices):
    # Called only after maturity (or during post-lock evaluation).
    prices=prices[row['m']]
    op,vol=[prices[c].loc[[row['date'],row['end']],row['cols']].to_numpy() for c in ('open','volume')]
    assert np.isfinite(op).all() and np.isfinite(vol).all() and (op>0).all() and (vol>0).all()
    ret=op[1]/op[0]-1.
    r=pd.Series(ret).rank(ascending=False).to_numpy()
    return ret,r

def construct():
    panels,y,prices=inputs()
    orders={};wlog=[];fits=[];scores={}
    for q in sorted(set(h['cut'] for h in panels.values())):
        betas={};weights={}
        for m in v.M:
            rows=sorted((r for r in panels.values() if r['m']==m and r['scorable'] and r['end']<q),key=lambda r:r['date'])
            qtrain=[];ptrain=[];ttrain=[];err=np.zeros(6)
            for rec in rows:
                assert rec['date']<rec['end']<q
                key=m,rec['date']
                if key not in scores:scores[key]=outcome(rec,prices)
                ret,r=scores[key]
                target=scale(r)
                x=rec['x']
                qtrain.append((x,target))
                ttrain.append((x,credit(ret,2)-.2))
                ix,jx=rec['risk'].T
                cmp=np.sign(ret[ix]-ret[jx])
                if np.any(cmp):
                    ptrain.append(((x[ix]-x[jx])[cmp!=0],cmp[cmp!=0]))
                errors=scale(orders[key][EXPERTS].to_numpy())-target[:,None]
                err=.9*err+np.mean(errors**2,axis=0)
            b={k:estimate(t) for k,t in zip(['Q','P','T'],[qtrain,ptrain,ttrain])}
            betas[m]=b
            w=np.exp(-err)
            weights[m]=.5*(w/w.sum()+1/6) if len(rows)>=6 else np.full(6,1/6)
            last=max([r['end'] for r in rows],default='')
            wlog.append([m,q,len(rows),last,*weights[m]])
        for m in v.M:
            b=betas[m]
            b['B']=b['Q']
            if all(betas[s]['Q'] is not None for s in v.M):
                b['B']=.5*b['Q']+.25*sum(betas[s]['Q'] for s in v.M if s!=m)
            for k,value in b.items():
                fits.append((m,q,k,*([0.]*5 if value is None else value)))
            for key,rec in panels.items():
                if rec['m']!=m or rec['cut']!=q:continue
                pred=dict(R=np.arange(1,11),I=rec['orig'])
                for k,coef in b.items():
                    pred[k]=pred['R'] if coef is None else rank_desc(rec['x']@coef)
                mat=scale(np.column_stack([pred[k] for k in EXPERTS]))
                pred['U']=rank_desc(mat.mean(axis=1))
                pred['A']=rank_desc(mat@weights[m])
                orders[key]=pd.DataFrame(pred,index=rec['ids'])
    w=pd.DataFrame(wlog,columns=['market','cut','months','last',*EXPERTS])
    assert len(w)==60 and len(fits)==240
    z=pd.concat(orders.values()).sort_index()
    assert len(z)==1740 and z.index.is_unique and z.notna().all().all()
    return panels,y,prices,orders,z,w,fits

def check(z,w,fits):
    a=v.read(D/'lock/orders.csv.gz').set_index('row',verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(z,a[METHODS],check_dtype=False,check_exact=True)
    b=v.read(D/'lock/weights.csv').fillna({'last':''})
    keys=['market','cut']
    c=w.set_index(keys).sort_index()
    b=b.set_index(keys).sort_index()[c.columns]
    pd.testing.assert_frame_equal(c,b,check_dtype=False,rtol=0,atol=1.e-12)
    cols=['et90','orig','lv','extreme','sign']
    training=pd.DataFrame(fits,columns=keys+['model']+cols).set_index(keys+['model']).sort_index()
    raw=v.read(D/'lock/fit.csv').fillna({'last':''})
    assert (raw['last']<raw.cut).all()
    target=raw.set_index(keys+['model']).sort_index()[cols]
    pd.testing.assert_frame_equal(training,target,check_dtype=False,rtol=0,atol=1.e-12)
    print('Maximum fit deviation',np.max(abs(training.to_numpy()-target.to_numpy())))
    print('ET136 orders, training clock and weights verified',len(z),len(w))

def measures(panels,y,prices,orders):
    monthly=[]
    prior=v.read('et135/out/monthly.csv').set_index(['market','month','model'])
    cov=v.read('et135/out/coverage.csv').set_index(['market','month'])
    d=1/np.log2(2+np.arange(10))
    for (m,t),g in panels.items():
        if not g['scorable']:continue
        obs=y.loc[g['ids']]
        ret,r=outcome(g,prices)
        up=obs.up.to_numpy(int);dn=obs.dn.to_numpy(int)
        ideal=d[:int(y.loc[g['allids'],'up'].sum())].sum()
        assert not (up*dn).any()
        assert np.isclose(r.sum(),55) and r.std()>0
        # Compare each unordered pair once. Credit the winner at the earlier rank.
        winners=np.array([(i,j) for i in range(10) for j in range(10) if ret[i]>ret[j]])
        risk={tuple(sorted(ij)) for ij in g['risk']}
        near=np.array([tuple(sorted(ij)) in risk for ij in winners])
        extreme=near & ((up[winners[:,0]]*dn[winners[:,1]])==1)
        for k,pos in orders[m,t].items():
            rk=pos.to_numpy()
            ii,jj=winners.T
            placed=(rk[ii]<rk[jj])
            top=rk<3
            weights=d[rk-1]
            head=np.where(top,weights,0.)
            rho=((rk-5.5)@(r-5.5))/(np.linalg.norm(rk-5.5)*np.linalg.norm(r-5.5))
            rec=dict(market=m,month=t[:7],model=k,
                     rho=rho,mae=abs(rk-r).mean(),hit2=credit(ret,2)[top].mean(),
                     top1=credit(ret,1)[top].sum(),rank2=r[top].mean(),
                     pair=placed.mean(),near=placed[near].mean() if near.any() else np.nan,
                     extreme=placed[extreme].mean() if extreme.any() else np.nan,
                     pairs=len(winners),near_n=near.sum(),extreme_n=extreme.sum(),
                     t2=(up-dn)@head/head.sum(),up2=up[top].sum(),down2=dn[top].sum(),
                     ndcg10=up@weights/ideal if ideal>0 else np.nan,
                     late=cov.loc[m,t[:7]].late,matched=cov.loc[m,t[:7]].status=='full')
            if k in ('R','I') and rec['matched']:
                previous=prior.loc[m,t[:7],k]
                for field in ('t2','up2','down2','ndcg10'):
                    np.testing.assert_allclose(rec[field],previous[field],atol=1e-12,rtol=0,equal_nan=True)
            monthly.append(rec)
        expected_mae=np.abs(np.arange(1,11)-r[:,None]).mean()
        monthly.append(dict(market=m,month=t[:7],model='random',rho=0.,mae=expected_mae,hit2=.2,
                      top1=.2,rank2=5.5,pair=.5,near=.5 if near.any() else np.nan,
                      extreme=.5 if extreme.any() else np.nan,pairs=len(winners),near_n=near.sum(),
                      extreme_n=extreme.sum(),t2=(up-dn).mean(),up2=up.mean()*2,down2=dn.mean()*2,
                      ndcg10=up.sum()*d.mean()/ideal if ideal>0 else np.nan,
                      late=cov.loc[m,t[:7]].late,matched=cov.loc[m,t[:7]].status=='full'))
    return pd.DataFrame(monthly)

def summarize(df):
    return df.groupby(['market','model']).agg(months=('month','size'),rho=('rho','mean'),
           mae=('mae','mean'),hit2=('hit2','mean'),top1=('top1','mean'),rank2=('rank2','mean'),
           pair=('pair','mean'),near=('near','mean'),extreme=('extreme','mean'),
           pairs=('pairs','sum'),near_n=('near_n','sum'),extreme_n=('extreme_n','sum'),
           t2=('t2','mean'),up2=('up2','sum'),down2=('down2','sum'),
           n10=('ndcg10','count'),ndcg10=('ndcg10','mean'))

def uncertainty(main):
    dates=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals={}
    for m,g in main.groupby('market'):
        for metric,level in (('rho',0.),('hit2',.2)):
            table=g.pivot(index='month',columns='model',values=metric)
            table['random']=level
            for contrast in REFS:
                k,ref=contrast.split('-')
                vals[m,metric,contrast]=table[k]-table[ref]
    arr=pd.DataFrame(vals).reindex(dates).to_numpy()
    assert arr.shape==(34,90)
    center=np.nanmean(arr,axis=0)
    omit=[r.nsmallest(len(r)-3).mean() for r in vals.values()]
    rgen=np.random.default_rng(136);out=[]
    for block in (6,3,12):
        chunks=[]
        while sum(len(y) for y in chunks)<12000:
            starts=rgen.integers(0,34,size=(12000,(34+block-1)//block))
            ix=(np.repeat(starts,block,axis=1)[:,:34]+np.arange(34)%block)%34
            for chunk in np.array_split(ix,40):
                tile=arr[chunk]
                valid=np.count_nonzero(np.isfinite(tile),axis=1)
                ok=(valid>0).all(axis=1)
                chunks.append(np.nansum(tile[ok],axis=1)/valid[ok])
        boots=np.vstack(chunks)[:12000]
        se=boots.std(axis=0,ddof=1);active=se>=1e-12
        crit=np.quantile((abs(boots[:,active]-center[active])/se[active]).max(axis=1),.95)
        for j,key in enumerate(vals):
            radius=crit*se[j] if active[j] else np.nan
            out.append([*key,block,center[j],omit[j],center[j]-radius,center[j]+radius])
    cols=['market','metric','contrast','block','delta','omit3','lo','hi']
    return pd.DataFrame(out,columns=cols).set_index(cols[:4]).sort_index()

def verify_score(df):
    main=df[df.month>='2024']
    report=summarize(main)
    print(report.round(5).to_string())
    bands=uncertainty(main)
    print('Nonzero bands')
    print(bands[(bands.lo>0)|(bands.hi<0)].round(5).to_string())
    print(bands.loc[(slice(None),'rho',['A-R','A-I','A-U','A-random'],6),:].round(5))
    result=v.read(D/'out/summary.csv').set_index(['sample','market','model'])
    assert len(result)==243
    common=main.groupby('month').market.nunique()
    groups=dict(main=main,dev=df[df.month<'2024'],whole=df,known=main[~main.late],
                et135=main[main.matched],common=main[main.month.isin(common[common==3].index)])
    groups.update({yr:main[main.month.str.startswith(yr)] for yr in ['2024','2025','2026']})
    for sample,g in groups.items():
        tab=summarize(g).rename(columns={'top1':'first','rank2':'future2','pair':'pairs',
                   'extreme':'opp','pairs':'n_pairs','near_n':'n_near','extreme_n':'n_opp'})
        tab[['months_near','months_opp']]=g.groupby(['market','model'])[['near','extreme']].count()
        pd.testing.assert_frame_equal(tab,result.loc[sample,tab.columns].sort_index(),
                                   check_dtype=False,rtol=0,atol=1.e-12)
    target=v.read(D/'out/bands.csv').set_index(['market','metric','contrast','block']).sort_index()
    pd.testing.assert_frame_equal(bands,target[bands.columns],check_dtype=False,rtol=0,atol=1.e-12)
    print('ET136 summaries and',len(bands),'bands verified')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--score',action='store_true')
    args=parser.parse_args()
    panels,y,prices,orders,z,w,fits=construct()
    check(z,w,fits)
    if args.score:verify_score(measures(panels,y,prices,orders))
