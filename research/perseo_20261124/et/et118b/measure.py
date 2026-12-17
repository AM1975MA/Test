from strategy import *
import numpy as np
from scipy.stats import spearmanr
x=read(out/'decisions.csv')
raw=read(base/'events.csv.gz')
y=raw[raw.rule.eq('ET105_zero_full')][['market','date','spread','good','pair_go']]
assert y.spread.count()==146 and len(y)==154
z=x.merge(y,on=['market','date'],validate='m:1')
z['month']=z.date.str[:7]
z['result']=(z.spread*z.weight-z.fee)*10000
z['utility']=z.action*z.result
z['sacrificed']=z.result.clip(lower=0)*(1-z.action)
z['bad_changes']=-z.utility.clip(upper=0)
assert np.allclose(z.utility+z.sacrificed+z.bad_changes,z.result.clip(lower=0),equal_nan=True)
d=z.dropna(subset=['spread']).copy()
assert len(d)==146*12
p=d.pivot(index='month',columns=['market','model','gate'],values='utility').dropna()
assert len(p)==35
def save(v,k):pd.DataFrame(v).to_csv(out/(k+'.csv'),index=False,float_format='%.12g')
loc=[];act=[];contr={}
for label,g in [('available',d),('paired',d[d.month.isin(p.index)])]:
    for (m,model),w in g[g.gate=='zero'].groupby(['market','model']):
        err=w.forecast-w.spread
        ref=g[(g.market==m)&(g.gate=='zero')&(g.model=='ET105')]
        assert set(w.date)==set(ref.date)
        loc.append(dict(sample=label,market=m,model=model,n=len(w),bias=err.mean(),mse=(err**2).mean(),
            skill0=1-err.dot(err)/w.spread.dot(w.spread),skill105=1-err.dot(err)/((ref.spread-ref.forecast)**2).sum(),
            rho=spearmanr(w.forecast,w.spread).statistic))
    for (m,model,gate),w in g.groupby(['market','model','gate']):
        act.append(dict(sample=label,market=m,model=model,gate=gate,n=len(w),changes=w.action.sum(),
            gains=(w.utility>0).sum(),losses=(w.utility<0).sum(),good=(w.action*w.good).sum(),
            rescued=(w.action*w.good*(~w.pair_go)).sum(),utility=w.utility.mean(),loss_bp=w.bad_changes.mean(),
            missed_bp=w.sacrificed.mean(),missed_n=((w.action==0)&(w.result>0)).sum()))
save(loc,'local');save(act,'decision')
for m in ['USA','EU','TR']:
    for model in models[1:]:
        old='ET105'
        a=p[m,old,old];b=p[m,model,old];c=p[m,old,model];e=p[m,model,model]
        for k,r in [('old_gate',b-a),('new_gate',e-c),('interaction',(e-c)-(b-a)),('own',e-a),('adapt',e-b)]:
            contr[m,model,k]=r
w=pd.DataFrame(contr)
assert w.shape==(35,30)
v=w.to_numpy();avg=v.mean(0);n=len(w);stats=[]
for block in [6,3,12]:
    rng=np.random.default_rng(20261212)
    ix=(rng.integers(n,size=(12000,-(-n//block),1))+np.arange(block))%n
    sims=np.concatenate([v[k].mean(1) for k in np.array_split(ix.reshape(12000,-1)[:,:n],30)])
    sd=sims.std(0,ddof=1);ok=(sd>1e-14)&(n>=24)
    q=np.quantile(abs((sims[:,ok]-avg[ok])/sd[ok]).max(1),.95)
    for i,(market,model,test) in enumerate(w.columns):
        h=q*sd[i] if ok[i] else np.nan
        stats.append(dict(market=market,model=model,test=test,block=block,n=n,mean=avg[i],lo=avg[i]-h,hi=avg[i]+h,
            omit3=np.sort(v[:,i])[:-3].mean()))
save(stats,'bands')
save(d[['market','date','model','gate','action','utility','sacrificed','bad_changes']].assign(paired=d.month.isin(p.index)),'attribution')
print(pd.DataFrame(loc).round(4).to_string(index=False))
print(pd.DataFrame(act).query("sample=='paired'").round(1).to_string(index=False))
s=pd.DataFrame(stats);print(s[s.block==6].round(1).to_string(index=False));print(s[(s.lo>0)|(s.hi<0)])
