"""HF02 – frozen HF01 forecasts, purged expanding windows, incremental regressions."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path('../hf_mensile').resolve()))
from setup_data import *
import stima,ranking
sys.path.insert(0,str(Q/'prova'))
import rettifiche
from evaluate import save
from publish import compact
REF=Path('../hf_mensile/results')
MODELS=['exa','chr','large','toto']
TECH=['ret21','ret63','vol21','vol63']
TERMS=['med','width','asym']
SPEC={m+'_'+k:[m+'_'+k] for m in MODELS for k in TERMS}
SPEC.update({m+'_all':[m+'_'+k for k in TERMS] for m in MODELS})
SPEC['disagreement']=['disagreement']
SPEC['full']=sum((SPEC[m+'_all'] for m in MODELS[:3]),[])+['disagreement']
SIGNALS=sorted(set(sum(SPEC.values(),[])))
ARMS=['T2','Price','Price_HF']
KEYS=['market','date','action']
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def prepare():
    for line in (REF/'SHA256SUMS').read_text().splitlines():
        h,f=line.split()
        assert sha(REF/f)==h,f
    assert sha(REF/'previsioni.csv.gz')=='028d12c8f5734751a26179904cfedc8b4b6347c611c48a2dee842fbc307de116'
    z=select_panel()
    x,meta=inputs(z)
    q=pd.read_csv(REF/'previsioni.csv.gz',float_precision='round_trip',parse_dates=['date','last'])
    orig=pd.read_csv(REF/'origini.csv.gz')
    assert orig.sha256.equals(meta.sha256) and meta['last'].equals(q['last'])
    assert z[K+['in10','position','incumbent']].equals(q[K+['in10','position','incumbent']])
    assert np.array_equal(q.row,z.index)
    z['row']=q.row
    for m in MODELS:
        lo,md,hi=[q[m+'_q'+str(k)] for k in (10,50,90)]
        z[m+'_med']=md
        z[m+'_width']=hi-lo
        z[m+'_asym']=hi+lo-2*md
        z[m+'_lo']=lo
        z[m+'_hi']=hi
        assert (lo<=md).all() and (md<=hi).all()
    z['disagreement']=z[[m+'_med' for m in MODELS[:3]]].std(axis=1,ddof=0)
    # Use double precision for the price control. Verify the exact model inputs after conversion.
    x64=np.zeros((len(z),64))
    for m,g in z.groupby('market'):
        a=rettifiche.carica(m,base=True)
        dates=pd.DatetimeIndex(a['dates'])
        names=pd.Index(a['names'])
        for r in g.itertuples():
            v=a['close'][:dates.searchsorted(r.date),names.get_loc(r.ticker)]
            v=v[np.isfinite(v)&(v>0)][-64:]
            x64[r.Index]=v/v[-1]
    assert np.array_equal(x64.astype('f'),x[:,-64:])
    daily=x64[:,1:]/x64[:,:-1]-1
    for n in (21,63):
        z[f'ret{n}']=1/x64[:,-1-n]-1
        z[f'vol{n}']=daily[:,-n:].std(axis=1,ddof=1)
    roster=stima.rose()
    cal=roster[K].drop_duplicates().sort_values(K)
    cal['month_end']=cal.groupby('market').date.shift(-1)
    z=z.merge(roster[H+stima.X],on=H,validate='1:1').merge(cal,on=K,validate='m:1')
    plan=pd.read_csv(Q/'strategia/risultati/regole_piani.csv',parse_dates=['date','known'],float_precision='round_trip')
    z=z.merge(plan[K+['a','b','weight_a','known']],on=K,validate='m:1')
    assert (z.known<z.date).all()
    z['weight']=np.where(z.ticker.eq(z.a),z.weight_a,np.where(z.ticker.eq(z.b),1-z.weight_a,0.))
    assert np.allclose(z.groupby(K).weight.sum(),1.)
    z=z.merge(stima.etichette(z),on=H,validate='1:1')
    z['abs_y']=abs(z.y)
    # Evaluation-only sensitivities. Never pass these columns to the forecasting code.
    for m,g in z.groupby('market'):
        nav=pd.read_pickle('tmp/base_'+m+'_nav.pkl').query('arm=="UNICA" and scenario=="base"').set_index('date').nav
        v=pd.read_csv(REF/f'nav_{m}.csv.xz',parse_dates=['date']).query('arm=="UNICA" and scenario=="base"').set_index('date').nav
        assert nav.index.equals(v.index) and abs(nav-v).max()<5.01e-7
        nav_d2=pd.read_csv(Q/'prova/out/e_nav.csv.gz',parse_dates=['date']).query('arm=="UNICA" and scenario=="base" and market==@m').set_index('date').nav
        for label,target,curve in [('base','end',nav),('month','month_end',nav),('d2','end',nav_d2)]:
            z.loc[g.index,'nav_'+label]=g[target].map(curve)/g.date.map(curve)-1
            if label=='base':continue
            raw=rettifiche.carica(m,base=label=='month')
            dates=pd.DatetimeIndex(raw['dates'])
            i=dates.get_indexer(g.date)
            j=dates.get_indexer(g[target])
            t=pd.Index(raw['names']).get_indexer(g.ticker)
            assert min(i.min(),t.min())>=0
            valid=(j>=0)
            for col in ['open','volume']:
                for k in [i,j]:
                    a=raw[col][k,t]
                    valid &= np.isfinite(a)&(a>0)
            z.loc[g.index,label]=np.where(valid,raw['open'][j,t]/raw['open'][i,t]-1,np.nan)
    for k in ['d2','month']:
        z['valid_'+k]=z[k].notna().groupby([z.market,z.date]).transform('all')
    z['loss']=z.nav_base.lt(0).astype(float).where(z.nav_base.notna())
    assert z[TECH+SIGNALS+stima.X].notna().all().all() and len(z)==2640
    assert z.end.isna().equals(z.nav_base.isna())
    assert (z.end.dropna()<=D).all()
    assert z.groupby(K).in10.sum().eq(10).all()
    return z

def weights(t):
    w=1/(3*t.groupby('market').date.transform('nunique')*t.groupby(K).date.transform('size')).to_numpy()
    assert abs(w.sum()-1)<1e-12
    return w

def summarize(z,mode):
    f=z.copy()
    cols=TECH+SIGNALS
    if mode=='mean':
        f=f[f.in10]
        return f.groupby(K,as_index=False)[cols+['y']].mean()
    assert mode=='loss'
    f[cols]=f[cols].mul(f.weight,axis=0)
    return f.groupby(K,as_index=False)[cols].sum().merge(f[K+['loss']].drop_duplicates(),on=K,validate='1:1')

def center(df,cols):
    return (df[cols]-df.groupby(K)[cols].transform('mean')).to_numpy(float)

def fit_target(t,g,mode):
    """The control is fixed across all 18 incremental fits."""
    if mode in ('mean','loss'):
        t,g=summarize(t,mode),summarize(g,mode)
    w=weights(t)
    h=np.sqrt(w)
    relative=mode in ('rel','direct')
    def fields(cols):
        x=t[cols].to_numpy(float)
        sd=np.sqrt(w@((x-w@x)**2))
        sd=np.where(sd>1.e-12,sd,1.)
        if relative:return center(t,cols)/sd, center(g,cols)/sd
        return (x-w@x)/sd,(g[cols].to_numpy(float)-w@x)/sd
    def control(d):
        parts=[]
        if not relative:
            parts.extend([np.ones((len(d),1)),np.column_stack([d.market.eq(m) for m in M[:2]])])
        if relative or mode=='abs':parts.append(d[stima.X].to_numpy())
        return np.column_stack(parts)
    a,b=control(t),control(g)
    if mode!='direct':
        u,v=fields(TECH)
        a,b=np.column_stack([a,u]),np.column_stack([b,v])
    y=center(t,['y']).ravel() if relative else t[{'loss':'loss','mean':'y','abs':'abs_y'}[mode]].to_numpy()
    reg=np.eye(a.shape[1])*.10
    if not relative:reg[0,0]=0
    beta=np.linalg.solve((a.T*w)@a+reg,(a.T*w)@y)
    x,x1=fields(SIGNALS)
    projection=np.linalg.lstsq(a*h[:,None],x*h[:,None],rcond=1e-12)[0]
    x=x-a@projection
    x1=x1-b@projection
    orth=np.abs((a.T*w)@x).max()
    assert orth<1e-10
    e=y-a@beta
    p={'control':b@beta}
    for arm,cols in SPEC.items():
        jj=[SIGNALS.index(c) for c in cols]
        gamma=stima.regressione(x[:,jj],e,w)
        p[arm]=p['control']+x1[:,jj]@gamma
    if mode in ('mean','loss'):
        local=t.groupby('market')['loss' if mode=='loss' else 'y'].mean()
        p['local']=g.market.map(local).values
    out=pd.DataFrame(p)
    if mode=='loss':out=out.clip(0,1)
    if mode=='abs':out=out.clip(lower=0)
    assert np.isfinite(out.to_numpy()).all()
    key=K if mode in ('mean','loss') else ['row']
    return pd.concat([g[key].reset_index(drop=True),out],axis=1),orth

def forecast(z):
    parts={k:[] for k in ['rel','direct','mean','abs','loss']}
    record=[]
    # Output and eligibility from distinct objects. No labels included in test designs.
    exogenous=K+['row','in10','weight']+TECH+SIGNALS+stima.X
    for q,g in z[z.date>=B].groupby(z.date.dt.to_period('Q')):
        first=q.start_time
        eligible=z.end.lt(first)
        t=z[eligible&z.valid].copy()
        L=z[eligible&z.nav_base.notna()].copy()
        tsize=t.groupby('market').date.nunique()
        assert tsize.reindex(M,fill_value=0).min()>=12 and t.end.max()<first
        assert L.groupby('market').date.nunique().reindex(M,fill_value=0).min()>=12
        level=t.groupby(K).y.mean().groupby('market').mean()
        # Missing labels are deliberately passed as NaN to the aggregation functions.
        test=g[exogenous].copy().assign(y=np.nan,loss=np.nan)
        for k in parts:
            train=L if k=='loss' else t
            out,orth=fit_target(train,test,k)
            if k=='direct':
                out['level']=((g.market.map(level)+level.mean())/2).to_numpy()
                out['T2']=out.control+out.level
                out['local_y']=g.market.map(level).to_numpy()
                out['q_hist']=g.market.map(t[t.in10].groupby('market').y.quantile(.1)).to_numpy()
            parts[k].append(out)
            record.append(dict(q=str(q),task=k,latest=train.end.max(),cut=first,orth=orth,
                               **train.groupby('market').date.nunique().to_dict()))
    return {k:pd.concat(v,ignore_index=True) for k,v in parts.items()},pd.DataFrame(record)

def parity(z,fc):
    expected=pd.read_csv(REF/'punteggi.csv.xz',float_precision='round_trip').sort_values('row')
    direct=fc['direct'].sort_values('row')
    assert np.array_equal(expected.row,direct.row)
    diff=np.max(abs(expected.T2.values-direct.T2.values))
    assert diff<1e-12
    print('T2 parity',len(direct),diff,flush=True)
    data=z.loc[z.date>=B,H+['row','y','valid','month','d2','end']].merge(direct[['row','T2','level']],on='row',validate='1:1').merge(
        fc['rel'][['row','control','full']],on='row',validate='1:1')
    data['Price']=data.level+data.control
    data['Price_HF']=data.level+data.full
    cols=KEYS+['slot','challenger','old','keep','position','weight','cost','veto','reason','cost_ok','quarter','latest','fit']
    scores=pd.read_csv(S/'r01_previsioni.csv.gz',parse_dates=['date','latest'],usecols=cols,float_precision='round_trip')
    scores=scores.loc[scores.date<D].copy().reset_index(drop=True)
    scores=scores[cols]
    scores['latest']=scores.date.dt.to_period('Q').map(lambda q:z.loc[z.valid&z.end.lt(q.start_time),'end'].max())
    active=scores.action.ne(0)
    for arm in ARMS:
        sel=scores.loc[active]
        y=data.set_index(H)[arm]
        def side(s):return y.reindex(pd.MultiIndex.from_frame(sel[K+[s]])).to_numpy()
        scores[arm]=0.
        scores.loc[active,arm]=(side('challenger')-side('old'))*sel.weight
        assert np.isfinite(scores[arm]).all()
        export=scores[cols].copy()
        export['r01_gross']=scores[arm]
        export['r01']=scores[arm]-scores.cost
        export.to_pickle('tmp/score_'+arm+'.pkl')
    ref=pd.read_csv(REF/'azioni.csv.xz',parse_dates=['date'],float_precision='round_trip')
    comp=scores.merge(ref,on=KEYS,validate='1:1')
    assert len(comp)==len(scores)==len(ref)==2619
    for c in ('cost','weight','veto','T2'):
        np.testing.assert_allclose(comp[c+'_x'],comp[c+'_y'],atol=1.e-12,rtol=0.)
    Path('tmp/arms.json').write_text(json.dumps(ARMS))
    compact(scores.drop(columns=['challenger','old','keep']),'azioni')
    scores.to_pickle('tmp/scores.pkl')
    rows=[]
    for (m,d),v in scores.groupby(K):
        for arm in ARMS:
            proposal,action=ranking.choose(v.assign(net=v[arm]-v.cost),'net')
            rows.append(dict(market=m,date=d,arm=arm,action=action,proposal=proposal,vetoed=action!=proposal))
    save(pd.DataFrame(rows),'scelte_comuni')
    print('Actions verified',len(comp),flush=True)

if __name__=='__main__':
    z=prepare()
    z.to_pickle('tmp/panel.pkl')
    fc,log=forecast(z)
    save(log,'fit',False)
    for name,p in fc.items():compact(p,'pred_'+name)
    parity(z,fc)
    pd.to_pickle(fc,'tmp/pred.pkl')
    cov=z.loc[z.date>=B,K+['end','month_end','valid','valid_month','valid_d2','archive_fallback']].drop_duplicates()
    print(cov.groupby('market')[['valid','valid_month','valid_d2']].sum())
    save(cov,'copertura',False)
