"""Re-use HF01 accounting. Inference for paired choices and autonomous accounts."""
from scoring import *
import evaluate as ev, publish
def run():
    ev.economic(ARMS)
    publish.ledger(ARMS)
    scores=pd.read_pickle('tmp/scores.pkl')
    z=pd.read_pickle('tmp/panel.pkl')
    picks=pd.read_csv('results/scelte_comuni.csv.gz',parse_dates=['date'])
    matched=picks.merge(scores,on=KEYS,validate='m:1')
    assert len(matched)==522
    labels=z.set_index(H).y
    active=matched.action.ne(0)
    def side(key):
        return labels.reindex(pd.MultiIndex.from_frame(matched[K+[key]])).to_numpy()
    matched['choice']=np.where(active,matched.weight*(side('challenger')-side('old'))-matched.cost,0)
    matched=matched.merge(z[K+['valid']].drop_duplicates(),on=K,validate='m:1')
    w=matched[matched.valid].copy()
    assert w.choice.notna().all()
    w['month']=w.date.dt.strftime('%Y-%m')
    choice=w.pivot(index=['market','month'],columns='arm',values='choice')
    change=w.pivot(index=['market','month'],columns='arm',values='action')
    choice['UNICA']=0
    change['UNICA']=0
    v=ev.get('mesi',ARMS)
    v=v[v.scenario=='base'].pivot(index=['market','month'],columns='arm',values='log')
    main=pd.read_csv('results/principale.csv')
    old=pd.read_csv(REF/'principale.csv')
    match=main[main.arm.isin(['UNICA','F7','T2'])].merge(old,on=['market','arm'])
    assert len(match)==9
    for col in ['cagr','maxdd','final','orders','fees']:
        np.testing.assert_allclose(match[col+'_x'],match[col+'_y'],atol=1e-7,rtol=0.)
    # Compare every daily control and T2 NAV to HF01.
    nav=ev.get('nav',ARMS)
    checks=[]
    for m in M:
        orig=pd.read_csv(REF/f'nav_{m}.csv.xz',parse_dates=['date'])
        d=nav[nav.market.eq(m)&nav.arm.isin(['UNICA','F7','T2'])]
        comp=d.merge(orig,on=['market','date','scenario','arm'],validate='1:1')
        assert len(d)==len(comp) and (comp.nav_x-comp.nav_y).abs().max()<5.01e-7
        checks.append(dict(market=m,n=len(comp),max_diff=(comp.nav_x-comp.nav_y).abs().max()))
    save(pd.DataFrame(checks),'parita_nav',False)
    frames=[]
    for arm,refs in [('Price_HF',['T2','Price','UNICA','F7']),('Price',['T2','UNICA','F7']),('T2',['UNICA','F7'])]:
        for ref in refs:
            for met,p in [('delta_log',v*12),('choice',choice)]:
                if ref not in p:continue
                entry=pd.DataFrame(dict(value=p[arm],reference=p[ref],gain=p[arm]-p[ref]))
                entry.loc[entry.gain.abs()<1e-12,'gain']=0
                if met=='choice':entry['discordant']=(change[arm]!=change[ref]).astype(int)
                frames.append(entry.reset_index().assign(arm=arm,metric=met,ref=ref,support='base'))
    f=pd.concat(frames,ignore_index=True)
    save(f,'mesi_utilita')
    _,bands=report(f,'conto_comune')
    # Standalone all-58-month simultaneous intervals for all account contrasts.
    a=f[f.metric.eq('delta_log')].pivot(index='month',columns=COLS,values='gain')
    assert a.shape==(58,27)
    save(pd.concat([common_bands(a,b).reset_index() for b in stats.BLOCCHI]),'bande_conto_58')
    sel=bands.query('metric=="delta_log" and ref in ["F7","UNICA"]')
    metrics=ev.get('metriche',ARMS)
    om=ev.get('omissioni',ARMS)
    cs=ev.t3.schermo(metrics,sel,pd.read_csv('results/confronti.csv'),om)
    save(cs,'criteri',False)
    # From the all-path comparisons, also isolate the incremental effect of HF over T2.
    v0=main.set_index(['market','arm'])
    for ref in ['Price','T2','UNICA','F7']:
        print('Price_HF vs',ref,(100*(v0.xs('Price_HF',level=1).cagr-v0.xs(ref,level=1).cagr)).round(2).to_dict())
if __name__=='__main__':run()
