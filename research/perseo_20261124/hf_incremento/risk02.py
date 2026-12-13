"""Diagnostic HF02B. More demanding price benchmark and tests on existing holdings."""
from scoring import *
import fit02 as fit
ALTS=[m+'_width' for m in MODELS]+['full']
CANDIDATES=['control']+ALTS

def rich(z):
    x,meta=inputs(z)
    ret=x[:,1:].astype('d')/x[:,:-1].astype('d')-1
    additions={}
    for k in (5,10,42):
        additions[f'vol{k}']=ret[:,-k:].std(axis=1,ddof=1)
    for k in (21,63):
        additions[f'mad{k}']=abs(ret[:,-k:]).mean(axis=1)
    wt=.94**np.arange(62,-1,-1)
    additions['ewm']=np.sqrt(ret[:,-63:]**2@(wt/wt.sum()))
    additions['contextvol']=np.nanstd(ret,axis=1,ddof=1)
    z=z.assign(**additions)
    assert np.isfinite(z[list(additions)]).all().all()
    # Existing fields and the frozen model forecasts use exactly the same observation indices.
    saved=fit.TECH
    try:
        fit.TECH=saved+list(additions)
        outputs=[]
        for q,g in z[z.date>=B].groupby(z.date.dt.to_period('Q')):
            train=z[z.valid&z.end.lt(q.start_time)]
            assert train.groupby('market').date.nunique().min()>=12
            out,orth=fit.fit_target(train,g[K+['row']+fit.TECH+SIGNALS+stima.X],'abs')
            outputs.append(out[['row']+CANDIDATES])
        return pd.concat(outputs,ignore_index=True)
    finally:
        fit.TECH=saved

def mask(z):
    # Check only the two actual holdings as a separate sample.
    status=pd.Series(False,index=z.index)
    for m,g in z.groupby('market'):
        a=rettifiche.carica(m,base=True)
        days=pd.DatetimeIndex(a['dates'])
        col=pd.Index(a['names']).get_indexer(g.ticker)
        ok=g.end.notna().to_numpy()
        for label in ('date','end'):
            loc=days.get_indexer(g[label])
            for field in ('open','volume'):
                v=a[field][loc,col]
                ok &= np.isfinite(v)&(v>0)
        status.loc[g.index]=ok
    return (status|~z.incumbent).groupby([z.market,z.date]).transform('all')

def metrics(z,fc):
    z=z.copy()
    z['valid_pair']=mask(z)
    d=z[z.date>=B].drop(columns=SIGNALS).merge(fc,on='row',validate='1:1')
    scores=[]
    for (m,dt),g in d.groupby(K):
        pair=g[g.incumbent]
        assert len(pair)==2
        for tag in ['base','pair','month','d2']:
            field={'base':'y','pair':'y','month':'month','d2':'d2'}[tag]
            flag='valid' if tag=='base' else 'valid_'+tag
            if not g[flag].all():continue
            def values(v):return v[CANDIDATES].to_numpy(),abs(v[field].to_numpy())[:,None]
            f,r=values(pair)
            e=f-r
            actual=(r[0]-r[1]).item()
            pred=f[0]-f[1]
            tests=dict(pair_mag=np.mean(e**2,axis=0),spread=(actual-pred)**2,sign=(1+np.sign(actual*pred))/2)
            if tag!='pair':
                f,r=values(g[g.in10])
                e=f-r
                tests.update(top10=(e**2).mean(axis=0),common=e.mean(axis=0)**2,
                             relative=np.mean((e-e.mean(axis=0))**2,axis=0))
                np.testing.assert_allclose(tests['top10'],tests['common']+tests['relative'],atol=1.e-14)
            for metric,arr in tests.items():
                for a,val in zip(ALTS,arr[1:]):
                    scores.append(dict(market=m,month=dt.strftime('%Y-%m'),metric=metric,arm=a,support=tag,
                                value=val,reference=arr[0],gain=(val-arr[0])*(1 if metric=='sign' else -1)))
    df=pd.DataFrame(scores)
    assert df.notna().all().all()
    save(df,'B_mensili')
    summaries=[]; bands=[]
    for tag in ['base','pair','month','d2','since2023']:
        first='2023-01' if tag=='since2023' else '2022-01'
        data=df[df.support.eq(tag if tag!='since2023' else 'base')&df.month.ge(first)]
        key=['market','metric','arm']
        mat=data.pivot(index='month',columns=key,values='gain').reindex([t for t in GRID if t>=first])
        months=mat.dropna().index
        print(tag,len(months),len(mat.columns),flush=True)
        if tag=='base':assert len(months)==51 and len(mat.columns)==90
        for sample,s in [('own',data),('common',data[data.month.isin(months)])]:
            for (market,metric,arm),a in s.groupby(key):
                a=a.sort_values('gain',ascending=False)
                def pct(n):
                    t=a.iloc[n:]
                    return t.gain.mean()*100/(1 if metric=='sign' else t.reference.mean())
                summaries.append(dict(market=market,arm=arm,sample=sample,n=len(a),support=tag,metric=metric,
                                      value=a.value.mean(),reference=a.reference.mean(),gain=a.gain.mean(),
                                      pct=pct(0),omit1=pct(1),omit3=pct(3),best3='|'.join(a.month.head(3))))
        for b in stats.BLOCCHI:
            bands.append(common_bands(mat,b).reset_index().assign(support=tag))
    s=pd.DataFrame(summaries)
    bd=pd.concat(bands,ignore_index=True)
    save(bd,'B_bande')
    save(s,'B_risultati',False)
    main=s.query('sample=="common" and support=="base"').merge(bd.query('block==6 and support=="base"'),on=key+['n','support'])
    np.testing.assert_allclose(main.gain,main.estimate,atol=1e-14)
    print('positive lower bounds',int((main.lo>0).sum()))
    print(main[main.arm=='large_width'][['market','metric','pct','omit3','lo','hi']].round(7).to_string(index=False))
    save(main,'B_principali',False)

def execute():
    z=pd.read_pickle('tmp/panel.pkl')
    f=rich(z)
    compact(f,'B_stime')
    metrics(z,f)
    # Forecasts and weights go into a decision-only file, with no future labels.
    d=z.loc[z.incumbent&z.date.ge(B),H+['a','b','row','weight_a']].merge(f,on='row')
    rows=[]
    for (m,dt),g in d.groupby(K):
        va=g.loc[g.ticker==g.a].iloc[0]
        vb=g.loc[g.ticker==g.b].iloc[0]
        w=va.weight_a
        def weight(arm):
            x,y=va[arm],vb[arm]
            return w+np.clip(.10*(y-x)/(x+y),-.05,.05) if x+y>0 else w
        rows.append(dict(market=m,date=dt,rowA=va.row,rowB=vb.row,native=w,
                         Rich=weight('control'),RichToto=weight('large_width')))
    a=pd.DataFrame(rows)
    assert len(a)==174 and a.notna().all().all()
    save(a,'B_pesi',False)
if __name__=='__main__':execute()
