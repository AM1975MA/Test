"""HF05: pair predictions with labels only after fitting. Calendar blocks shared across 42 contrasts."""
from valore import *
from preventivo import read_fc
from prediction import common_bands
TESTS=[('mix',a) for a in ('vol','base','direct','hist','zero','t2','direct_mix')]+[
        ('vol','base'),('vol','direct'),('prob_only','vol'),('size_only','vol'),('direct_mix','direct')]
ID=['market','metric','arm','ref']
def summarise(d,support,sample):
    records=[]
    for keys,u in d.groupby(ID):
        x=u.sort_values('gain',ascending=False,kind='stable')
        def pct(k):
            a=x.iloc[k:]
            return 100*a.gain.mean()/a.control.mean()
        records.append(dict(zip(ID,keys),support=support,sample=sample,n=len(u),loss=u.value.mean(),
                       control=u.control.mean(),gain=u.gain.mean(),wins=int((u.gain>0).sum()),median=u.gain.median(),
                       pct=pct(0),omit1=pct(1),omit3=pct(3),best3='|'.join(x.month.iloc[:3])))
    return records

def details(g,support,sample):
    out=[]
    for m,d in g.groupby('market'):
        def record(what,a,x,y):
            err=x-y
            applicable=what=='ev' and a!='zero'
            out.append(dict(market=m,support=support,sample=sample,metric=what,arm=a,n=len(y),actual=y.mean(),
                       prediction=x.mean(),mae=err.abs().mean(),bias=err.mean(),mse=(err**2).mean(),
                       correct=int((x*y>0).sum()) if applicable else None,
                       wrong=int((x*y<0).sum()) if applicable else None,
                       largest_error=err.abs().max(),worst=d.loc[err.abs().idxmax(),'date'],
                       median_error=err.abs().median()))
        for a in MODELS:record('ev',a,d['ev_'+a],d.actual)
        for a in ('hist','vol','mix'):
            record('bad',a,d['p_'+a],d.bad)
            for key,mask in [('G',d.d>=0),('L',d.d<0)]:
                record(key,a,d.loc[mask,key+'_'+a],d.loc[mask,'d'].abs())
            for key in ('up','down'):record(key,a,d[key+'_'+a],d[key])
    return out

def main():
    archive=pd.read_pickle('tmp/archive.pkl')
    f=read_fc()
    signals=pd.read_csv('results/decisioni.csv',parse_dates=['date'],float_precision='round_trip')
    all_s=[];all_d=[];all_b=[];all_c=[];all_l=[]
    for sup in ('base','since23','month','d2'):
        y=h.labels(archive,'base' if sup=='since23' else sup)
        y=y.rename(columns={'tilt':'actual'})
        x=f.merge(y,on=K,validate='1:1').merge(signals,on=K,validate='1:1')
        x['month']=x.date.dt.strftime('%Y-%m')
        if sup=='since23':x=x[x.month.ge('2023-01')].copy()
        x['up']=x.actual.clip(lower=0);x['down']=(-x.actual).clip(lower=0)
        x['ev']=x.actual
        np.testing.assert_allclose(x.tilt*x.d,x.ev,atol=1.e-12)
        x['support']=sup
        records=[]
        for metric,tests in [('ev',TESTS),('up',[('mix','vol')]),('down',[('mix','vol')])]:
            for a,b in tests:
                v=(x[metric+'_'+a]-x[metric])**2
                c=(x[metric+'_'+b]-x[metric])**2
                records.append(x[K+['month','support']].assign(metric=metric,arm=a,ref=b,value=v,control=c,gain=c-v))
        d=pd.concat(records,ignore_index=True)
        grid=pd.period_range('2023-01' if sup=='since23' else '2022-07','2026-10',freq='M').astype(str)
        mat=d.pivot(index='month',columns=ID,values='gain').reindex(grid)
        assert mat.shape[1]==42
        common=mat.dropna().index
        print(sup,len(common))
        for block in (6,3,12):
            all_b.append(common_bands(mat,block).reset_index().assign(support=sup))
        x['common']=x.month.isin(common);d['common']=d.month.isin(common)
        for sample in ['own','common']:
            all_s.extend(summarise(d if sample=='own' else d[d.common],sup,sample))
            all_d.extend(details(x if sample=='own' else x[x.common],sup,sample))
        all_l.append(x)
        all_c.append(d)
    events=pd.concat(all_l,ignore_index=True)
    save(events,'esiti')
    save(pd.DataFrame(all_d),'componenti',False)
    save(pd.concat(all_c,ignore_index=True),'confronti_mese')
    b=pd.concat(all_b,ignore_index=True);s=pd.DataFrame(all_s)
    save(b,'bande',False);save(s,'sintesi',False)
    r=s.query('sample=="common" and support=="base"').merge(b.query('support=="base" and block==6'),
                           on=ID+['support','n'],validate='1:1')
    np.testing.assert_allclose(r.gain,r.estimate,atol=1.e-12,rtol=0.)
    assert len(r)==42 and (r.n==45).all()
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
    print('positive / negative bands',sum(r.lo>0),sum(r.hi<0))
    observed=events.query('support=="base" and common').copy()
    observed['regret']=np.where(observed.pari_mix,observed.actual.clip(lower=0),(-observed.actual).clip(lower=0))
    observed['wrong_sign']=observed.ev*observed.ev_mix<0
    observed['direction_error_cost']=observed.actual.abs()*observed.wrong_sign
    observed['difference']=observed.pari_mix!=observed.pari_vol
    save(observed[K+['eligible','cost','exposure','pari_vol','pari_mix','ev_vol','ev_mix','actual','regret','wrong_sign',
                   'direction_error_cost','difference']].sort_values(['market','direction_error_cost'],ascending=[True,False]),'errori',False)
    review=[]
    for market,g in signals.groupby('market'):
        for arm in EVAL:
            review.append(dict(market=market,arm=arm,n=len(g),eligible=g.eligible.sum(),
                      free=g['free_'+arm].sum(),entry=g['no_return_'+arm].sum(),both=g['pari_'+arm].sum(),
                      changes=(g['no_return_'+arm]!=g['pari_'+arm]).sum(),mean_fee=g.cost.mean()))
    save(pd.DataFrame(review),'costi',False)
if __name__=='__main__':main()
