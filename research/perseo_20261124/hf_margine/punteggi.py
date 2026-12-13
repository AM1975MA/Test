"""Paired HF04 losses and pre-specified group diagnostics. Positive gain means lower loss."""
from margine import *
from prediction import common_bands

PROBS=['hist','old','hf03','raw','vol','mix','emp_vol','emp_mix']
SCALES=['fixed','vol','mix']
PTEST=[('raw','old'),('vol','raw'),('mix','vol'),('mix','raw'),('mix','old'),('mix','hf03'),
       ('mix','hist'),('emp_mix','emp_vol'),('emp_mix','hist')]
ITEST=[('mix','vol'),('mix','fixed'),('vol','fixed')]
KEY=['market','metric','arm','ref']

def score(d):
    x=d.copy()
    x['month']=x.date.dt.strftime('%Y-%m')
    x['error']=x.d-x.g
    x['miss']=np.where(x.g==0,np.nan,(x.g*x.d<0).astype(float))
    x['loss']=(x.account<0).astype(float)
    x['opposed']=x.g<0
    x['changed']=x.low_vol!=x.low_mix
    x['movement']=x.p_mix-x.p_vol
    x['switch']=x.pari_mix!=x.pari_vol
    x['veto_switch']=x.pari_vmix!=x.pari_vvol
    x['margin_closer']=(x.p_mix-x.bad).abs()<(x.p_vol-x.bad).abs()
    for arm in PROBS:
        x['brier_'+arm]=(x.bad-x['p_'+arm])**2
    for arm in SCALES:
        h=x['half_'+arm]
        x['int_'+arm]=2*h+10*(x.error.abs()-h).clip(lower=0)
        x['cover_'+arm]=x.error.abs()<=h
        x['exclude_zero_'+arm]=x.g.abs()>h
    return x

def summarize(u,keys,sample,support):
    r=u.sort_values('gain',ascending=False,kind='stable')
    def pct(k):
        a=r.iloc[k:]
        return 100*a.gain.mean()/a.control.mean()
    return dict(zip(KEY,keys),support=support,sample=sample,n=len(u),loss=u.value.mean(),
              control=u.control.mean(),gain=u.gain.mean(),wins=int((u.gain>0).sum()),median=u.gain.median(),
              pct=pct(0),omit1=pct(1),omit3=pct(3),best3='|'.join(r.month.iloc[:3]))

def diagnostics(d,sample,support):
    risk=[];groups=[];interval=[];changes=[]
    for m,r in d.groupby('market'):
        info=dict(market=m,sample=sample,support=support)
        for tag in PROBS:
            p=r['p_'+tag]
            flag=p>.5
            z=r.bad>0
            risk.append(dict(**info,arm=tag,n=len(r),cases=z.sum(),mean=p.mean(),brier=r['brier_'+tag].mean(),
                 bias=(p-r.bad).mean(),alerts=flag.sum(),hits=(flag&z).sum(),false_alarms=(flag&~z).sum(),
                 errors=(flag!=z).sum(),auc=(p.rank()[z].sum()-z.sum()*(z.sum()+1)/2)/(z.sum()*(~z).sum())))
        for tag in SCALES:
            h=r['half_'+tag]
            interval.append(dict(**info,arm=tag,n=len(r),coverage=r['cover_'+tag].mean(),
                 above=(r.error>h).sum(),below=(r.error< -h).sum(),span=h.mean()*2,score=r['int_'+tag].mean(),
                 excludes=r['exclude_zero_'+tag].sum(),median_ratio=(r.abs_g/h).median(),max_ratio=(r.abs_g/h).max()))
        for group in ('all','low_vol','low_mix','opposed','changed','pari_mix','pari_vmix'):
            split=[('all',r)] if group=='all' else r.groupby(group)
            for value,g in split:
                groups.append(dict(**info,group=group,value=value,n=len(g),t2_n=g.miss.count(),ties=(g.d==0).sum(),
                   wrong=g.miss.sum(),t2_error=g.miss.mean(),bad=g.bad.sum(),rate=g.bad.mean(),loss=g.loss.mean(),
                   d=g.d.mean(),g=g.g.mean(),abs_g=g.abs_g.median(),abs_d=g.d.abs().median(),tilt=g.tilt.mean(),
                   avg_portfolio=g.account.mean(),abs_vol=g.abs_vol.median(),abs_mix=g.abs_mix.median(),
                   p_vol=g.p_vol.mean(),p_mix=g.p_mix.mean()))
        changes.append(dict(**info,n=len(r),changed=r.changed.sum(),switched=r.switch.sum(),veto=r.veto_switch.sum(),
                            delta_avg=r.movement.abs().mean(),delta_max=r.movement.abs().max(),
                            better=r.margin_closer.sum(),worst=r.loc[r.movement.abs().idxmax(),'date']))
    return risk,groups,interval,changes

def run():
    archive=pd.read_pickle('tmp/archive.pkl')
    f=pd.read_pickle('tmp/forecast.pkl')
    outcomes=[];all_s=[];all_b=[];all_p=[];diags=[[],[],[],[]]
    old=pd.read_csv(PRIOR/'esiti.csv.gz',parse_dates=['date','end'],float_precision='round_trip')
    for support in ('base','month','d2','since23'):
        tag='base' if support=='since23' else support
        d=score(f.merge(labels(archive,tag),on=K,validate='1:1'))
        if support=='since23':d=d[d.month.ge('2023-01')].copy()
        same=old[(old.support==tag)&(old.date>=d.date.min())].merge(d,on=K,validate='1:1')
        assert len(d)==len(same)
        for p,q in [('bad','weight_fail'),('tilt','tilt_edge'),('account','portfolio')]:
            np.testing.assert_allclose(same[p],same[q],atol=1.e-12,rtol=0.)
        records=[]
        for metric,tests in [('brier',PTEST),('int',ITEST)]:
            for arm,ref in tests:
                v=d[metric+'_'+arm];b=d[metric+'_'+ref]
                records.append(d[K+['month']].assign(support=support,metric=metric,arm=arm,ref=ref,value=v,control=b,gain=b-v))
        g=pd.concat(records,ignore_index=True)
        grid=pd.period_range('2023-01' if support=='since23' else '2022-07','2026-10',freq='M').astype(str)
        mat=g.pivot(index='month',columns=KEY,values='gain').reindex(grid)
        assert mat.shape[1]==36
        common=mat.dropna().index
        print(support,len(common))
        for block in (6,3,12):
            all_b.append(common_bands(mat,block).reset_index().assign(support=support))
        g['common']=g.month.isin(common)
        d['common']=d.month.isin(common)
        for sample in ['own','common']:
            sub=d if sample=='own' else d[d.common]
            for a,b in zip(diags,diagnostics(sub,sample,support)):a.extend(b)
            for k,sub in (g if sample=='own' else g[g.common]).groupby(KEY):
                all_s.append(summarize(sub,k,sample,support))
        outcomes.append(d.drop(columns=prev.BY_DATE+prev.TOTO).assign(support=support))
        all_p.append(g)
    for name,lst in zip(['calibrazione','gruppi','fasce','cambi'],diags):save(pd.DataFrame(lst),name,False)
    final=pd.concat(outcomes,ignore_index=True)
    save(final,'esiti')
    save(final.query('support=="base" and changed')[K+['common','low_vol','low_mix','abs_vol','abs_mix',
        'median_vol','median_mix','g','d','miss','bad','tilt','account']],'cambi_gruppo',False)
    save(pd.concat(all_p,ignore_index=True),'confronti_mese')
    b=pd.concat(all_b,ignore_index=True);s=pd.DataFrame(all_s)
    save(b,'bande',False);save(s,'sintesi',False)
    r=s.query('sample=="common" and support=="base"').merge(b.query('support=="base" and block==6'),
                           on=KEY+['support','n'],validate='1:1')
    np.testing.assert_allclose(r.gain,r.estimate,atol=1.e-12,rtol=0.)
    assert len(r)==36 and (r.n==45).all()
    save(r,'principale',False)
    checks=[]
    for (met,t,ref),a in r.groupby(['metric','arm','ref']):
        sub=s[(s.metric==met)&(s.arm==t)&(s.ref==ref)]
        assert len(sub)==24
        flags=dict(positive=(a.gain>0).all(),stable=(sub.gain>0).all(),omit1=(a.omit1>0).all(),
                   interval=(a.lo>0).any() and a.lo.notna().all() and (a.hi>=0).all())
        checks.append(dict(metric=met,arm=t,ref=ref,**flags,passes=all(flags.values())))
    save(pd.DataFrame(checks),'criteri',False)
    print(r.pivot(index=['metric','arm','ref'],columns='market',values='pct').round(4))
    print('Positive, negative bands',sum(r.lo>0),sum(r.hi<0))

if __name__=='__main__':run()
