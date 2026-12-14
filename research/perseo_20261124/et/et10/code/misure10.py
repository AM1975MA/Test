from conti10 import *
from scipy.stats import rankdata
import math
FILTERS=RULES[2:]
def ratio(x,y):return x/y if y else np.nan
def auc(y,x):
    n=y.sum();z=len(y)-n
    return ratio(rankdata(x)[y].sum()-n*(n+1)/2,n*z)
def stats(x):
    a=x[x.scenario=='base'];ev=read(R/'cadute.csv.gz')
    ev=ev[pd.to_datetime(ev['first']).lt(ev.date)]
    rows=[];cost=[]
    for name,p in [('book',a),('panel',ev[ev.eligible]),('all_hits',ev)]:
        for m in ['All']+MARKETS:
            t=p if m=='All' else p[p.market==m]
            for sample,q in [('all',t),('early',t[t.date.dt.year<2025]),('late',t[t.date.dt.year>=2025])]:
                for label in ['persistent','pure']:
                    z=q[q[label].notna()&q.risk_E10.notna()]
                    if label=='pure':z=z[z.systemic==0]
                    if z.empty:continue
                    y=z[label].to_numpy(bool)
                    for key in ['prior_E10','risk_E8','risk_E10']:
                        v=z[key].to_numpy()
                        rows.append(dict(sample=sample,scope=name,market=m,label=label,model=key,n=len(z),dates=z.date.nunique(),
                          cases=y.sum(),rate=y.mean(),forecast=v.mean(),brier=np.mean((v-y)**2),auc=auc(y,v)))
                if name=='all_hits':continue
                for target in (['proxy','delta5','saved5'] if name=='book' else ['proxy']):
                    z=q[q[target].notna()&q.benefit_E10.notna()]
                    if z.empty:continue
                    y=z[target].to_numpy()
                    for method,b,c in [('mean','avgplus_E10','avgminus_E10'),('E8','benefit_E8','cost_E8'),('E10','benefit_E10','cost_E10')]:
                        scale=z.initial_weight.to_numpy() if target!='proxy' else 1.
                        u=z[b].to_numpy()*scale;v=z[c].to_numpy()*scale
                        cost.append(dict(sample=sample,scope=name,market=m,target=target,method=method,n=len(z),avg_gain=u.mean(),
                            avg_cost=v.mean(),observed_gain=y.clip(min=0).mean(),observed_cost=(-y).clip(min=0).mean(),
                            mse_plus=np.mean((y.clip(min=0)-u)**2),mse_minus=np.mean(((-y).clip(min=0)-v)**2),mse_net=np.mean((y-u+v)**2),
                            accuracy=np.mean((u>v)==(y>0)),auc=auc(y>0,u-v)))
    save(pd.DataFrame(rows),'previsione.csv');save(pd.DataFrame(cost),'stime_importi.csv')
@lru_cache(maxsize=3)
def boot(block):
    rng=np.random.default_rng(20261212);n=58
    a=rng.integers(0,n,(12000,math.ceil(n/block)))
    take=((a[:,:,None]+np.arange(block))%n).reshape(len(a),-1)[:,:n]
    return np.array([np.bincount(row,minlength=n) for row in take],dtype=float)
def intervals(z,sel,values):
    t=(z.date.dt.year-2022)*12+z.date.dt.month-1
    assert t.min()>=0 and t.max()<58
    for b in [6,3,12]:
        w=boot(b)[:,t.to_numpy()]
        den=w.sum(1)
        V=values*sel[:,None]
        raw=w@V
        expected=np.zeros_like(raw)
        for m in MARKETS:
            idx=z.market.to_numpy()==m
            if idx.any():
                ww=w[:,idx]
                rates=(ww@sel[idx].astype(float))/np.maximum(ww.sum(1),1)
                expected+=(ww@values[idx])*rates[:,None]
        u=(raw-expected)/np.maximum(den,1)[:,None]
        for j,nm in enumerate(('saved5','delta5')):
            lo,hi=np.quantile(u[den>0,j],[.025,.975])
            yield dict(metric=nm,block=b,lo=lo,hi=hi,empty=(w@sel.astype(float)==0).mean())
def random_check(z,r,rng,groups):
    selected=z[r].to_numpy(bool)
    v=z[['saved5','delta5']].to_numpy()
    null=np.zeros((20000,2));expect=np.zeros(2)
    for idx in z.groupby(groups,sort=True).indices.values():
        n=int(selected[idx].sum())
        if not n:continue
        expect+=v[idx].mean(0)*n
        if n==len(idx):null+=v[idx].sum(0)
        else:
            picks=np.argpartition(rng.random((len(null),len(idx))),n-1,axis=1)[:,:n]
            null+=v[idx][picks].sum(1)
    count=int(selected.sum())
    for j,key in enumerate(['saved5','delta5']):
        observed=v[selected,j].sum()
        # Ties count against the claim of exceptional performance.
        beats=np.sum(null[:,j]>=observed-1.e-12)
        yield dict(metric=key,n=len(z),selected=count,total=observed,avg=ratio(observed,count),random_avg=ratio(expect[j],count),
             excess_per_opportunity=(observed-expect[j])/len(z),frac_ge=(1+beats)/(len(null)+1) if count and np.ptp(null[:,j])>1e-10 else np.nan,
             q05=ratio(np.quantile(null[:,j],.05),count),q95=ratio(np.quantile(null[:,j],.95),count))
def episodes(z):
    ids=[]
    for _,g in z.sort_values(['market','k','j']).groupby('market'):
        last=-10
        for row in g.itertuples():
            if row.k>=last+5:ids.append(row.Index);last=row.k
    return z.loc[ids]
def performance(y):
    rows=[];cover=[];random=[];bands=[];rng=np.random.default_rng(20261214)
    for sc in CASES:
        frame=y[y.scenario==sc].copy()
        frame['era']=(frame.date.dt.year>=2025).astype(int);frame['band']=(frame.distance>.08).astype(int)
        for m in ['All']+MARKETS:
            a=frame if m=='All' else frame[frame.market==m]
            for r in FILTERS+['UNICA']:
                a=a.copy();a['UNICA']=True
                tag=dict(scenario=sc,market=m,rule=r)
                for h in [1,5,21]:
                    z=a[a['delta'+str(h)].notna()]
                    s=z[r].to_numpy(bool);sel=z[s]
                    for field in ['saved','delta']:
                        v=z[field+str(h)].to_numpy();v[abs(v)<1.e-10]=0
                        benefit=np.maximum(v,0.);harm=np.maximum(-v,0.)
                        rows.append(dict(**tag,h=h,metric=field,n=len(z),dates=z.date.nunique(),selected=int(s.sum()),sel_dates=sel.date.nunique(),
                           favorable=int((v>0).sum()),good=int((v[s]>0).sum()),bad=int((v[s]<0).sum()),neutral=int((v[s]==0).sum()),
                           precision=ratio((v[s]>0).sum(),s.sum()),recall=ratio((v[s]>0).sum(),(v>0).sum()),
                           possible=benefit.sum(),captured=benefit[s].sum(),missed=benefit[~s].sum(),adverse=harm[s].sum(),
                           net=v[s].sum(),per_action=ratio(v[s].sum(),s.sum()),per_opportunity=ratio(v[s].sum(),len(z)),
                           share=ratio(benefit[s].sum(),benefit.sum()),cost_ratio=ratio(harm[s].sum(),benefit[s].sum()),
                           net_share=ratio(v[s].sum(),benefit.sum()),max_gain=v[s].max() if s.sum() else np.nan,max_cost=-v[s].min() if s.sum() and v[s].min()<0 else 0))
                for label in ['persistent','pure','systemic']:
                    z=a[a[label].notna()]
                    if label=='pure':z=z[z.systemic==0]
                    s=z[r].to_numpy(bool);obs=z[label].to_numpy(bool)
                    cover.append(dict(**tag,label=label,n=len(z),selected=s.sum(),cases=obs.sum(),correct=(s&obs).sum(),
                              missed=(~s&obs).sum(),precision=ratio((s&obs).sum(),s.sum()),recall=ratio((s&obs).sum(),obs.sum()),freq=ratio(obs.sum(),len(z))))
                if r=='UNICA' or sc!='base':continue
                z=a[a.saved5.notna()].copy()
                if not z[r].sum():continue
                for strat,sub,group in [('market',z,['market']),('period',z,['market','era']),('severity',z,['market','band']),('episodes',episodes(z),['market'])]:
                    for rec in random_check(sub,r,rng,group):random.append(dict(**tag,match=strat,**rec))
                if m=='All':
                    for rec in intervals(z,z[r].to_numpy(bool),z[['saved5','delta5']].to_numpy()):bands.append(dict(**tag,**rec))
    for label,seq in [('protezione',rows),('copertura',cover),('casuale',random),('incertezza',bands)]:save(pd.DataFrame(seq),label+'.csv')
def account():
    rows=[];strs=[];windows=[]
    s=pd.read_csv(R/'conti.csv').set_index(['market','scenario','rule'])
    for m in MARKETS:
        series=read(R/(m+'_serie.csv.gz')).set_index('date')
        for col in series:
            r,sc=col.split('__');v=series[col].to_numpy()
            for year in range(2022,2027):
                ii=np.flatnonzero(series.index.year==year);i=ii[0];j=min(len(v)-1,ii[-1]+1)
                rows.append(dict(market=m,scenario=sc,rule=r,year=year,start=series.index[i],end=series.index[j],ret=v[j]/v[i]-1))
            delta=s.loc[(m,sc,r)]-s.loc[(m,sc,M)]
            strs.append(dict(market=m,scenario=sc,rule=r,**delta[['cagr','mdd','worst1','worst5','es5','orders','fees','stops']].to_dict()))
            # Use ET07 as the sole clock for the comparison of the worst five-session episodes.
            ref=series[M+'__'+sc].to_numpy()
            bad=ref[5:]/ref[:-5]-1
            keep=[]
            for i in np.argsort(bad):
                if all(abs(i-j)>=5 for j in keep):keep.append(i)
                if len(keep)==5:break
            for n,i in enumerate(keep):
                rr=v[i+5]/v[i]-1
                windows.append(dict(market=m,scenario=sc,rule=r,rank=n+1,start=series.index[i],end=series.index[i+5],reference=bad[i],ret=rr,delta=rr-bad[i]))
    save(pd.DataFrame(rows),'annuali.csv');save(pd.DataFrame(strs),'differenze.csv');save(pd.DataFrame(windows),'episodi.csv')
if __name__=='__main__':
    y=read(R/'controfattuali.csv')
    stats(y);performance(y);account()
