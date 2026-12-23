"""L04S5. Audit da eseguire dalla radice di replica con Python senza -O.
Senza opzioni controlla gli input predittivi senza aprire i rendimenti.
Con --score richiede il deposito s5/locked.sha256 e replica i risultati A2.
"""
from pathlib import Path
import sys
import hashlib
import numpy as np
import pandas as pd

if not __debug__:
    raise RuntimeError("Avviare senza -O")
MARKETS = ('TR', 'USA', 'EU')

def verify(manifest, files=None):
    seen = set()
    for rec in Path(manifest).read_text().splitlines():
        sha, file = rec.split()
        if files is None or file in files:
            assert file not in seen
            assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == sha, file
            seen.add(file)
    assert seen and (files is None or seen == set(files)), manifest

def load(m):
    case = [f's3/log{m}.csv', f'priv3/pred{m}.npz']
    verify('s3/locked.sha256', case+[f's3/time{m}.csv'])
    verify('s4/input.sha256', case+[f'priv2/{m}.npz', 's3/locked.sha256', 's3/results.sha256'])
    verify('s4/locked.sha256', [f'priv4/{m}.npz'])
    verify('s5/input.sha256', case+[f'priv2/{m}.npz',f'priv4/{m}.npz','s4/locked.sha256','s4/input.sha256'])
    base = dict(np.load(f'priv2/{m}.npz'))
    wide = dict(np.load(f'priv3/pred{m}.npz'))
    ref = dict(np.load(f'priv4/{m}.npz'))
    tt = pd.read_csv(f's3/time{m}.csv')
    log = pd.read_csv(f's3/log{m}.csv',float_precision='round_trip')
    assert (tt.m==m).all() and (log.m==m).all()
    assert tt.j.tolist()==list(range(3,58)) and log.j.tolist()==list(range(24,58))
    assert np.array_equal(tt['first'].diff().iloc[1:],tt.days.iloc[:-1])
    assert (tt.last_feature+1==tt['first']).all()
    tt['offset']=(tt.n*tt.days).cumsum()-tt.n*tt.days
    check=log.merge(tt,on=['m','j','date','n'],validate='one_to_one')
    assert len(check)==34 and (check['first']==check.cutoff).all() and (check.last_exit<check.cutoff).all()
    assert np.array_equal(base['dates'],check.date)
    assert pd.to_datetime(check.date).dt.to_period('M').tolist()==list(pd.period_range('2024-01','2026-10',freq='M'))
    df=pd.DataFrame(base['X'],columns=base['fields'])
    assert (df.vol>0).all() and np.array_equal(df.R,wide['mgr'][:,2])
    assert np.array_equal(df.month,np.repeat(np.arange(34),check.n))
    assert len(set(base['names']))==len(base['names']) and df.id.between(0,len(base['names'])-1).all()
    assert (df.id==df.id.astype(int)).all()
    indexes=np.concatenate([np.arange(r.offset,r.offset+r.n) for r in check.itertuples()])
    assert np.array_equal(indexes,wide['idx']) and np.array_equal(indexes-indexes[0],df['index'])
    assert np.array_equal(ref['keys'],df[['id','month']])
    assert np.array_equal(ref['day'],np.repeat(check.cutoff.values,check.n))
    assert np.array_equal(wide['pq'][:,0,0,1],np.repeat(check.q0.values,check.n))
    ix=pd.MultiIndex.from_frame(df[['month','id']])
    assert ix.is_unique
    prev=ix.get_indexer(pd.MultiIndex.from_arrays([df.month-1, df.id]))
    assert np.array_equal(prev,ref['prev'])
    df['s']=wide['pq'][:,0,2,1]-wide['pq'][:,0,0,1]
    df['r']=df.R/(df.vol*np.sqrt(20))
    for k in ['s','r']:
        rank=df[k].abs().groupby(df.month).rank(method='average')
        df[k+'_num']=(2*rank-1)*np.sign(df[k])
    n=df.groupby('month').id.transform('size')
    df['S']=df.s_num/(2*n)
    df['R']=df.r_num/(2*n)
    df['B']=(df.s_num+df.r_num)/(4*n)
    assert np.array_equal(ref['score'],df[['S','R','B']])
    for k in ['S','R','B']:
        assert np.array_equal(np.where(df[k]>=0,1,-1),ref['calls'][:,list(ref['labels']).index(k)])
    df['prev']=prev
    df['start']=ref['day']
    df['A2_dec']=(base['bits'][-1] & (1<<list(base['groups']).index('A2_dec')))>0
    print(m,'date',len(check),'righe',len(df),'A2',df.A2_dec.sum(),'ritardo minimo caratteristica e uscita',
          min(check.cutoff-check.last_feature),min(check.cutoff-check.last_exit),'sedute')
    return df,ref,wide,check

if __name__=='__main__' and len(sys.argv)==1:
    for m in MARKETS:
        load(m)

def monthly(df,y,signs,probs,omit=0,distinct=False):
    """Aggregazione via gruppi data-famiglia, pesi ricalcolati sugli estremi."""
    use=df.A2_dec & np.isfinite(y) & (np.abs(y)>=0.03) & (2024+df.month//12!=omit)
    group=df[use].copy()
    group['actual']=np.sign(y[group.index]).astype(int)
    ix=group.index.to_numpy()
    a=group.loc[group.prev.isin(ix)]
    if distinct:
        a=a[a.start.to_numpy()-df.start.to_numpy()[a.prev]>19]
    i=a.index.to_numpy()
    h=a.prev.to_numpy()
    now=np.sign(y[i])
    old=np.sign(y[h])
    same=now==old
    nobias=old==signs['S'][h]
    truth=np.column_stack([same & nobias, ~same, same & ~nobias])
    assert truth.sum(axis=1).min()==truth.sum(axis=1).max()==1
    data={}
    for model,z in signs.items():
        right=z[ix]==group.actual
        pos=group.actual==1
        confusion=pd.DataFrame({'tp':pos&right, 'p':pos, 'tn':~pos&right, 'n':~pos})
        c=confusion.groupby([group.month,group.family]).mean().groupby(level=0).mean()
        good=z[i]==now
        before=z[h]==old
        stats=pd.DataFrame(dict(harm=same & before & ~good,stable=same,
                              exact=~same & before & good,inverted=~same,
                              fix=same & ~before & good,eligible=same & ~before,
                              f=same & (z[i]!=z[h]),t=~same & (z[i]!=z[h]),pairs=np.ones(len(i))),index=i)
        assert np.array_equal(stats.f,stats.harm | stats.fix)
        if model in probs:
            p=probs[model][i]
            assert (p>=-1.e-13).all() and np.allclose(p.sum(1),1,atol=1.e-12,rtol=0)
            stats[['P','I','C']]=(p-truth)**2
        else:
            stats[['P','I','C']]=np.nan
        v=stats.groupby(a.month).sum(min_count=1)
        data[model]=c.join(v,how='outer').reindex(range(34),fill_value=0)
        data[model].loc[:,v.columns]=data[model].loc[:,v.columns].fillna(0)
        if model not in probs:
            data[model][['P','I','C']]=np.nan
    return data

def evaluate(arr):
    tp,p,tn,n,harm,stable,exact,inv,fix,eligible,f,t,pairs,P,I,C=np.moveaxis(arr,-1,0)
    with np.errstate(divide='ignore',invalid='ignore'):
        return np.stack([50*(tp/p+tn/n),100*harm/stable,100*exact/inv,100*fix/eligible,(P+I+C)/pairs],axis=-1)

def compare(v):
    return evaluate(v['D'])-evaluate(v['S'])

def margins(v):
    return np.array([v[0]>-2,v[1]<0,v[2]>-5,v[3]>-5,v[4]<0])

def pretty(v):
    return ' '.join(f'{u:.9f}' for u in v)

def bootstrap(monthly,block,rng):
    # Estraggo la successione dei mesi, senza ricucire le coppie a ogni inizio di blocco.
    starts=rng.integers(34,size=(10000,(33+block)//block))
    sample=(starts[:,:,None]+np.arange(block))%34
    rows=sample.reshape(10000,-1)[:,:34]
    stats={m:monthly[m].to_numpy()[rows].sum(axis=1) for m in ['D','S']}
    delta=compare(stats)
    bad=np.mean(~np.isfinite(delta),axis=0)
    low,high=np.nanquantile(delta,[.005,.995],axis=0)
    limit=np.where([True,False,True,True,False],low,high)
    ok=margins(limit) & (bad<.01)
    print('blocchi',block,'inferiori',pretty(low),'superiori',pretty(high),'quota indefinita',pretty(bad),'passa',ok)
    return ok.all()

def report(df,y,signs,probs):
    full=monthly(df,y,signs,probs)
    print('A2_dec   BA H E Ceff Brier | danni/stabili esatte/inversioni riparazioni/eleggibili falsi cambi_segnalati | Brier P I C')
    tot={m:f.to_numpy().sum(axis=0) for m,f in full.items()}
    for m,z in tot.items():
        print(m,pretty(evaluate(z)),'|',' '.join(str(int(v)) for v in z[4:12]),'|',pretty(z[13:]/z[12]))
    delta=compare(tot)
    print('D-S',pretty(delta),'passa',margins(delta))
    ok=margins(delta).all()
    for year in (2024,2025,2026,0):
        v=monthly(df,y,{m:signs[m] for m in ['D','S']},probs,omit=year,distinct=(year==0))
        delta=compare({m:f.to_numpy().sum(axis=0) for m,f in v.items()})
        print('D-S',('escluso '+str(year) if year else 'coppie disgiunte'),pretty(delta),'passa',margins(delta))
        if year:
            ok &= margins(delta).all()
    rng=np.random.default_rng(17209)
    for block in (3,6):
        ok &= bootstrap(full,block,rng)
    print('Tutti i criteri superati:',bool(ok))

def reconstruct(df,wide,calendar,y):
    # Marginale del regime via matrice di transizione a tre stati.
    # Per ogni taglio riparto dal prior e rileggo esclusivamente lo storico maturato.
    prior=np.array([.25,.5,.25])
    transition=.875*np.eye(3)+.125*np.tile(prior,(3,1))
    q=wide['pq'][:,0,2,1]
    threshold=wide['pq'][:,0,0,1]
    assert np.all((q>0)&(q<1))
    month=df.month.values.astype(int)
    end=df.start.to_numpy()+19
    prev=df.prev.to_numpy()
    indicators={a:np.where(df[a]>=0,1,-1) for a in ('S','R','B')}
    signals={a:indicators[a].copy() for a in ('S','R')}
    for code in ('U','W','H20','M','K','D'):
        signals[code]=signals['S'].copy()
    signals['H20']=indicators['B'].copy()
    probs={a:np.full((len(q),3),np.nan) for a in ('S','M','K','D')}
    post={a:q.copy() for a in probs}
    by_regime=np.full((len(q),3),np.nan)
    weights=[]
    for t,cut in enumerate(calendar.cutoff):
        known=np.full(len(y),np.nan)
        known[end<cut]=y[end<cut]
        extreme=np.isfinite(known)&(abs(known)>=.03)
        train=np.flatnonzero(extreme & (prev>=0) & extreme[prev])
        assert (month[train]<t).all()
        w=prior.copy()
        wc=prior.copy()
        if len(train):
            likelihood=np.where(known[train,None]>0,by_regime[train],1-by_regime[train])
            ll=pd.DataFrame(np.log(likelihood),index=train)
            scores=ll.groupby([df.month,df.family]).mean().groupby(level=0).mean()*6
        for j in range(t):
            if len(train) and j in scores.index:
                cur=np.exp(scores.loc[j].to_numpy())
                wc*=cur
                wc/=wc.sum()
                w*=cur
                w/=w.sum()
            w=w@transition
        weights.append(w)
        i=np.flatnonzero((month==t)&(prev>=0))
        h=prev[i]
        change=(signals['S'][i]!=signals['R'][i]) & (abs(df.S.to_numpy()[i])<=.20)
        signals['W'][i[change]]=signals['W'][h[change]]
        sticky=abs(df.B.to_numpy()[i])<=.20
        signals['H20'][i[sticky]]=signals['H20'][h[sticky]]
        seen=np.isfinite(known[h]) & (known[h]!=0)
        signals['U'][i[seen]]=np.sign(known[h[seen]])
        pu=np.where(seen,known[h]>0,q[h])
        odds=(q[i]/(1-q[i]))[:,None]*np.exp([-.7,0.,.7])
        rise=odds/(1+odds)
        fall=rise[:,::-1]
        by_regime[i]=pu[:,None]*rise+(1-pu[:,None])*fall
        for name,pi in [('S',np.array([0.,1.,0.])),('M',prior),('D',w),('K',wc)]:
            pplus=rise@pi
            pminus=fall@pi
            upup=pu*pplus
            downdown=(1-pu)*(1-pminus)
            su=signals['S'][h]==1
            probs[name][i]=np.c_[np.where(su,upup,downdown),pu*(1-pplus)+(1-pu)*pminus,np.where(su,downdown,upup)]
            if name!='S':
                post[name][i]=upup+(1-pu)*pminus
                signals[name][i]=np.where(post[name][i]>=threshold[i],1,-1)
    return signals,probs,post,np.array(weights)

def score(m):
    verify('s3/results.sha256',[f'priv3/y{m}.npy'])
    df,ref,wide,calendar=load(m)
    y=np.load(f'priv3/y{m}.npy')
    assert y.shape==(len(df),)
    s,p,q,w=reconstruct(df,wide,calendar,y)
    frozen=dict(np.load(f'priv5/{m}.npz'))
    trace=pd.read_csv('s5/trace.csv').query('m==@m')
    assert np.array_equal(trace.cut,calendar.cutoff)
    assert np.array_equal(trace.date,calendar.date)
    assert np.array_equal(trace.n,calendar.n)
    assert (trace.last_exit<trace.cut).all()
    np.testing.assert_allclose(w,trace[['reversal','neutral','persistence']],atol=1.e-11,rtol=0)
    h=df.prev.values
    day=df.start.values
    seen=(h>=0)&(day[h]+19<day)&np.isfinite(y[h])&(y[h]!=0)
    np.testing.assert_array_equal(seen,frozen['seen'])
    np.testing.assert_array_equal(np.bincount(df.month.values.astype(int),weights=seen),trace.known)
    np.testing.assert_array_equal(np.bincount(df.month.values.astype(int),weights=(h>=0)),trace.adjacent)
    good=np.isfinite(y)&(np.abs(y)>=.03)
    mature=good & (h>=0) & good[h]
    for r in trace.itertuples():
        assert r.last_exit==max(day[day+19<r.cut]+19,default=-1)
        assert r.pairs==np.sum(mature&(day+19<r.cut))
    for j,k in enumerate(frozen['labels']):
        np.testing.assert_array_equal(s[k],frozen['calls'][:,j])
        if k in q:
            np.testing.assert_allclose(p[k],frozen['events'][:,j,:],atol=2.e-13,rtol=0)
            np.testing.assert_allclose(q[k],frozen['prob'][:,j],atol=2.e-13,rtol=0)
    print(m,'decisioni identiche',frozen['calls'].size,'P/I/C e probabilità entro 2e-13, regimi entro 1e-11')
    print('Precedente assente',sum(h<0),'non chiuso',sum((h>=0)&(day[h]+19>=day)),
          'chiuso mancante o nullo',sum((h>=0)&(day[h]+19<day)&~seen),'noto',sum(seen))
    report(df,y,s,p)

if __name__=='__main__' and len(sys.argv)>1:
    assert sys.argv[1:]==['--score']
    verify('s5/input.sha256')
    verify('s5/locked.sha256')
    print('L04S5 · Verifica indipendente A2_dec. Bootstrap appaiato, 10000 campioni, seme 17209 per mercato.')
    for m in MARKETS:
        score(m)
