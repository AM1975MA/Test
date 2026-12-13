"""HF03. Scoring only after immutable forecasts and signal files exist."""
from previsioni import *
from prediction import common_bands
import statistica as stats

KEY=['market','target','arm','ref']
METHODS=['local','price','toto']
def mean_date(x):
    return x.groupby(K).mean(numeric_only=True).reset_index()

def score(fc,support):
    labels,lines=outcomes(fc['forecast'],support)
    panel=fc['date'].merge(labels,on=K,validate='1:1')
    panel['support']=support
    test=panel[panel.date>=START].copy()
    cross=fc['line'].merge(lines,on='row',validate='1:1')
    cross=cross.merge(test[K],on=K,validate='m:1')
    assert len(cross)==10*len(test)
    assert cross.groupby(K).size().eq(10).all()
    pairs=[]; raw=[]
    def record(target,loss,comparisons):
        losses=loss.groupby(K).mean(numeric_only=True).reset_index()
        assert len(losses)==len(test)
        for arm,ref in comparisons:
            tmp=losses[K].assign(support=support,target=target,arm=arm,ref=ref,value=losses[arm],control=losses[ref],
                                  gain=losses[ref]-losses[arm])
            pairs.append(tmp)
    for target in TARGETS+LINE:
        single=target in LINE
        source=cross if single else test
        losses=source[K].copy()
        for arm in METHODS:
            col=('' if single else 'pred_')+target+'_'+arm
            losses[arm]=(source[target]-source[col])**2
        record(target,losses,[('toto','price'),('toto','local')])
    losses=cross[K].copy()
    for arm in SCALES:
        h=cross['half_'+arm]
        gap=(cross.etf_mae-h).clip(lower=0)
        losses[arm]=2*h+10*gap
        z=cross[K].assign(coverage=(gap==0).astype(float),span=2*h,score=losses[arm],
                          outside=gap,mae=cross.etf_mae)
        raw.append(mean_date(z).assign(support=support,arm=arm))
    record('interval80',losses,[(a,b) for a in SCALES for b in ('vol','fixed') if a!=b])
    paired=pd.concat(pairs,ignore_index=True)
    assert paired.notna().all().all()
    return paired,pd.concat(raw,ignore_index=True),panel

def calendar(start):
    return pd.period_range(start,'2026-10',freq='M').astype(str)

def variables(frame,kind):
    return frame[frame.support.eq('base' if kind=='since23' else kind)&
                 frame.date.ge(pd.Timestamp('2023-01-01') if kind=='since23' else START)].copy()

def summarize(df,support,sample):
    out=[]
    for keys,u in df.groupby(KEY):
        v=u.sort_values('gain',ascending=False,kind='stable')
        def pct(k):
            a=v.iloc[k:]
            return 100*a.gain.mean()/a.control.mean() if a.control.mean()>0 else np.nan
        out.append(dict(zip(KEY,keys),support=support,sample=sample,n=len(u),loss=u.value.mean(),
                  control=u.control.mean(),gain=u.gain.mean(),wins=int((u.gain>0).sum()),median=u.gain.median(),
                  pct=pct(0),omit1=pct(1),omit3=pct(3),best3='|'.join(v.month.iloc[:3])))
    return pd.DataFrame(out)

def alerts(data,which,sample):
    rows=[]
    for m,g in data.groupby('market'):
        for arm in SIGNALS:
            if which=='raw' and arm not in SIGNALS[:2]:continue
            for status,sub in g.groupby(arm):
                rows.append(dict(market=m,sample=sample,period=which,alarm=arm,on=status,n=len(sub),
                    **sub[TARGETS+['orig_ic','t2_ic','normalized','selection_edge','tilt_edge','portfolio']].mean().to_dict()))
    return pd.DataFrame(rows)

def discord(data):
    rows=[]
    for m,g in data.groupby('market'):
        for arm,a,b in [('raw','raw_vol','raw_toto'),('mae','mae_price','mae_toto'),('pari','pari_price','pari_toto')]:
            for (prev,new),part in g.groupby([a,b]):
                rows.append(dict(market=m,rule=arm,old=prev,new=new,n=len(part),dates='|'.join(part.month),
                                 **part[TARGETS+['tilt_edge','portfolio']].mean().to_dict()))
    return pd.DataFrame(rows)

def evaluate():
    fc=pd.read_pickle('tmp/forecasts.pkl')
    g,iv,panel=[pd.concat(t,ignore_index=True) for t in zip(*(score(fc,k) for k in HORIZONS))]
    for d in (g,iv,panel):
        d['month']=d.date.dt.strftime('%Y-%m')
    compact(g,'confronti_mese')
    save(iv,'intervalli_mese')
    # Only cross-sectional aggregates. No instrument or original market quotes.
    save(panel[K+['support','end']+TARGETS+['orig_ic','t2_ic','portfolio','normalized','selection_edge','tilt_edge']],'esiti')
    all_s=[]; all_b=[]; all_i=[]; all_a=[]; diags=[]
    for sup in ('base','since23','month','d2'):
        f=variables(g,sup)
        grid=calendar('2023-01' if sup=='since23' else '2022-07')
        mat=f.pivot(index='month',columns=KEY,values='gain').reindex(grid)
        assert mat.shape[1]==84
        common=mat.dropna().index
        print(sup,'months',len(common),'columns',mat.shape[1],flush=True)
        for block in (6,3,12):
            bd=common_bands(mat,block).reset_index()
            all_b.append(bd.assign(support=sup))
        for sample in ['own','common']:
            def restrict(x):
                y=variables(x,sup)
                return y[y.month.isin(common)] if sample=='common' else y
            all_s.append(summarize(restrict(g),sup,sample))
            a=restrict(iv).groupby(['market','arm'])
            cols=['coverage','span','score','outside','mae']
            all_i.append(a[cols].mean().assign(n=a.size(),support=sup,sample=sample).reset_index())
            ms=restrict(panel)
            if sup=='base':
                all_a.append(alerts(ms,'active',sample))
                if sample=='common':save(discord(ms),'discordanze',False)
            for m,sub in ms.groupby('market'):
                for target in TARGETS:
                    y=sub[target]
                    for arm in METHODS:
                        pred=sub['pred_'+target+'_'+arm]
                        row=dict(market=m,sample=sample,support=sup,target=target,arm=arm,n=len(sub),actual=y.mean(),
                                 pred=pred.mean(),mse=((pred-y)**2).mean(),mae=abs(pred-y).mean(),
                                 corr=pred.corr(y,method='spearman'))
                        if target in EVENT:
                            row.update(positives=int(y.sum()),alerts=int((pred>.5).sum()),
                                       hits=int(((pred>.5)&(y==1)).sum()),false_alarms=int(((pred>.5)&(y==0)).sum()))
                        if target=='mae':
                            flag=pred>sub.mae_threshold
                            big=y>sub.mae_threshold
                            row.update(positives=int(big.sum()),alerts=int(flag.sum()),hits=int((flag&big).sum()),
                                       false_alarms=int((flag&~big).sum()))
                        diags.append(row)
    raw=panel.query('support=="base"')
    common=raw.groupby('month').market.nunique()
    all_a.extend([alerts(raw,'raw','own'),alerts(raw[raw.month.isin(common[common==3].index)],'raw','common')])
    save(pd.concat(all_a,ignore_index=True),'allarmi',False)
    save(pd.DataFrame(diags),'calibrazione',False)
    save(pd.concat(all_i,ignore_index=True),'intervalli',False)
    bands=pd.concat(all_b,ignore_index=True)
    summaries=pd.concat(all_s,ignore_index=True)
    save(bands,'bande')
    save(summaries,'sintesi')
    main=summaries.query('sample=="common" and support=="base"').merge(
        bands.query('support=="base" and block==6'),on=KEY+['support','n'],validate='1:1')
    assert len(main)==84 and main.n.eq(45).all()
    np.testing.assert_allclose(main.gain,main.estimate,atol=1.e-12)
    save(main,'principale',False)
    screens=[]
    for (target,arm,ref),a in main.groupby(['target','arm','ref']):
        b=summaries[(summaries.target==target)&(summaries.arm==arm)&(summaries.ref==ref)]
        assert len(b)==24
        flags=dict(positive=(a.gain>0).all(),stable=(b.gain>0).all(),omit1=(a.omit1>0).all(),
                   interval=(a.lo>0).any() and a.lo.notna().all() and (a.hi>=0).all())
        screens.append(dict(target=target,arm=arm,ref=ref,**flags,passes=all(flags.values())))
    save(pd.DataFrame(screens),'criteri',False)
    print('positive / negative bands',sum(main.lo>0),sum(main.hi<0))
    print(main.query('ref in ["price","vol"]').pivot(index=['target','arm'],columns='market',values='pct').round(3))
    print('all positive',pd.DataFrame(screens).query('positive').to_string(index=False))
if __name__=='__main__':evaluate()
