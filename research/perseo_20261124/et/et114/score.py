"""Common clocks, paired scores, attribution and sensitivity for ET114–117."""
from lock import *
from sklearn.metrics import roc_auc_score
def bands(frame,family):
    x=frame.dropna().sort_index()
    n=len(x)
    print(family,n)
    out=[]
    for block in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n
        t=x.mean().values
        b=np.concatenate([x.values[j].mean(1) for j in np.array_split(i.reshape(12000,-1)[:,:n],24)])
        s=b.std(0,ddof=1)
        z=s>1e-14
        critical=np.quantile(np.max(np.abs((b[:,z]-t[z])/s[z]),axis=1),.95)
        for k,(market,metric) in enumerate(x.columns):
            d=s[k]*critical if n>=24 and z[k] else np.nan
            out.append(dict(family=family,market=market,metric=metric,block=block,n=n,mean=t[k],lo=t[k]-d,hi=t[k]+d))
    return out
def joined():
    a=get('plans')
    d=read(102,'details.csv')
    h=read(99,'scored_held.csv').rename(columns={'ticker':'sell','end':'monthly_end'})
    a=a.merge(d[ID+['ok','take','end','net','add','loss','avoid','give','other','fee','ret_buy','ret_sell']],on=ID,validate='1:1')
    a=a.merge(h[K+['sell','monthly_end','scored','gap','up']],on=K+['sell'],validate='1:1')
    assert len(a)==174 and a.ok.sum()==165 and a['take'].eq(a.S!=0).all()
    assert a.loc[a.scored,'up'].eq(a.loc[a.scored,'gap']>=.05).all()
    assert a.loc[a.ok,'net'].sub((a['add']-a.loss+a.avoid-a.give+a.other-a.fee)[a.ok]).abs().max()<1e-10
    a['delta']=a.net*(a['take'].astype(int)-1)*1e4
    a['eligible_month']=a.allowed&a.scored
    a['chosen_pct_pair']=10*a.D.abs()
    for label,v in [('give',a.give),('positive_gap',a['add']-a.give)]:
        for alg in ('pred','mean'):
            y=a[alg+'_give'] if label=='give' else a[alg+'_add']-a[alg+'_give']
            a[alg+'_'+label+'_err2']=((v-y)*1e4)**2
        a['reduction_'+label]=a['mean_'+label+'_err2']-a['pred_'+label+'_err2']
    for k in ('cal','freq','raw'):a[k+'_err']=(a[k+'_up']-a.up)**2
    for k in ('freq','raw'):a['vs_'+k]=a[k+'_err']-a.cal_err
    put(a,'decisions')
    return a
def assess(a):
    al=[];parts=[];pred={};res=[]
    for m in markets:
        u=a[a.market==m].set_index('month')
        pred[m]=u[u.ok & u.eligible_month][['vs_freq','vs_raw','reduction_give','reduction_positive_gap','delta']]
        for label,j in [('all',u),('reinforce',u[u['take']]),('keep',u[~u['take']]),('keep_2024',u[(~u['take'])&(u.date>='2024')])]:
            b=j[j.eligible_month]
            v=j[j.ok]
            for k in ('cal','freq','raw'):
                al.append(dict(market=m,group=label,method=k,n=len(b),strong=int(b.up.sum()),forecast=b[k+'_up'].mean(),
                    observed=b.up.mean(),brier=b[k+'_err'].mean(),auc=roc_auc_score(b.up,b[k+'_up']) if b.up.nunique()>1 else np.nan,
                    strong_beats=int(((b.up==1)&b.ok&(b.ret_sell>b.ret_buy)).sum()),strong_both=int(((b.up==1)&b.ok).sum())))
            w=v.net*1e4
            parts.append(dict(market=m,group=label,n=len(v),win=(w>0).sum(),losses=(w<0).sum(),positive=w.clip(lower=0).sum(),
                negative=-w.clip(upper=0).sum(),keep_sum=-w.sum(),keep_avg=-w.mean(),donor_beats=(v.ret_sell>v.ret_buy).sum(),
                give_exceeds=(v.give>v['add']).sum(),pred_give_gt_add=(v.pred_give>v.pred_add).sum(),
                **{k:v[k].mean()*1e4 for k in ['pred_add','add','pred_give','give','avoid','loss','fee','other','net']},
                **{k:v[k].mean() for k in v if k.endswith('_err2') or k.startswith('reduction_')}))
        for when,b in [('all',u[u.ok]),('2024',u[u.ok & (u.date>='2024')])]:
            for label,v in [('all',b),('top3',b.drop(b.delta.nlargest(3).index))]+[('ticker '+s,b[(b.buy!=s)&(b.sell!=s)]) for s in sorted(set(b.buy)|set(b.sell))]:
                res.append(dict(market=m,period=when,omit=label,n=len(v),sum_bp=v.delta.sum(),mean_bp=v.delta.mean()))
    put(parts,'attribution');put(al,'probabilities');put(res,'omit_isolated')
    return bands(pd.concat(pred,axis=1),'predictive')
def accounts(a):
    months=get('months')
    econ={};checks=[];equal=[]
    for m in markets:
        g=months[months.market==m]
        w=g.pivot(index='month',columns='key',values='log').filter(regex='_base$')
        w.columns=w.columns.str.replace('_base','')
        assert w.shape==(58,7) and w.notna().all().all()
        f=a[a.market==m].set_index('month').loc[w.index]
        diff=pd.DataFrame({x+'-'+y:1200*(w[x]-w[y]) for x,y in [('D','UNICA'),('D','F7'),('D','S'),('D','P'),('S','M')]})
        econ[m]=diff
        for k in ['S-M','D-P']:
            for start in ['2022','2024']:
                b=diff[k].loc[start:]
                for tag,sub in [('all',b),('top3',b.drop(b.nlargest(3).index))]+[('ticker '+s,b.drop(f[(f.sell==s)|(f.buy==s)].index,errors='ignore')) for s in sorted(set(f.sell)|set(f.buy))]:
                    checks.append(dict(market=m,pair=k,start=start,omit=tag,n=len(sub),ann_log_pp=sub.mean(),months_omitted='|'.join(b.index.difference(sub.index))))
        t=np.expm1(w)
        risks={k:(t[k]-t.UNICA).std()*np.sqrt(12) for k in ['D','P']}
        y=get('accounts').query('market==@m and key=="D_base"').years.iat[0]
        gains={k:100*np.expm1(np.log1p(t.UNICA+(t[k]-t.UNICA)*min(risks.values())/risks[k]).sum()/y) for k in risks}
        equal.append(dict(market=m,risk_D=risks['D'],risk_P=risks['P'],D=gains['D'],P=gains['P'],delta=gains['D']-gains['P']))
    put(checks,'omit_months');put(equal,'equal_risk')
    return bands(pd.concat(econ,axis=1),'economic')
if __name__=='__main__':
    a=joined()
    put(assess(a)+accounts(a),'intervals')
