"""Revisione L04P1. Avviare dalla radice di replica con assert attivi."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import argparse, csv, hashlib, io, zipfile
import numpy as np
import pandas as pd
from scipy.linalg import svd
from scipy.spatial.distance import cdist

if not __debug__:
    raise RuntimeError("Avviare senza -O")
markets=('TR','USA','EU')
path_q='data/ETF/Perseo_Q_Ricerca_20261213.zip'
path_et='data/ETF/Perseo_ET165.zip'
eq=np.testing.assert_array_equal

def digest(file):
    with open(file,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify(manifest, files=None, prefix=''):
    entries={p:h for h,p in (s.split() for s in Path(manifest).read_text().splitlines())}
    for path in (entries if files is None else files):
        assert digest(prefix+path)==entries[path], path

def inputs(raw):
    if raw:
        verify('sc/sc/input.sha256',[path_q,path_et])
        verify('p1/fonti.sha256',[path_q,path_et])
    verify('sc/sc/locked.sha256',prefix='sc/')
    verify('p1/input.sha256')
    verify('p1/prepared.sha256')
    verify('s3/locked.sha256',[f's3/{k}{m}.csv' for k in ('time','log') for m in markets])
    verify('s5/input.sha256',[f'{k}/{m}.npz' for k in ('priv2','priv4') for m in markets])

def quotes(m):
    # Correzioni di Q applicate singolarmente, con chiavi di calendario e di strumento.
    with zipfile.ZipFile(path_q) as q:
        raw=q.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
        with np.load(io.BytesIO(raw)) as z:
            dates=z['dates'].astype('datetime64[D]').astype(str)
            names=z['names']
            matrix={k:z[k].astype(float) for k in ['open','close','volume']}
        rows={v:i for i,v in enumerate(dates)}
        cols={v:i for i,v in enumerate(names)}
        assert len(rows)==len(dates) and len(cols)==len(names) and (dates[1:]>dates[:-1]).all()
        changed=set()
        for filename,scope in [('d_variazioni',('TR','EU')),('d_ottobre_locale',('TR',))]:
            if m not in scope: continue
            with io.TextIOWrapper(q.open('prova/data/'+filename+'.csv'),encoding='utf-8-sig') as f:
                for r in csv.DictReader(f):
                    if r['market']!=m: continue
                    key=(rows[r['day']],cols[r['ticker']])
                    assert key not in changed
                    changed.add(key)
                    assert r['uso'] in ('scambi','solo_prezzo')
                    for k in (matrix if r['uso']=='scambi' else ['close']):
                        matrix[k][key]=float(r[k])
    assert len(changed)=={'TR':100,'EU':24,'USA':0}[m]
    for k in ['open','close']:
        matrix[k][matrix[k]<=0]=np.nan
    return dates,names,matrix

def check_grid(m,raw):
    base=dict(np.load(f'priv2/{m}.npz'))
    names=base['names']
    archive=dict(np.load(f'privP/{m}_data.npz'))
    quotes_m={k:archive[k[0]] for k in ('open','close','volume')}
    if raw:
        dates,source_names,matrix=quotes(m)
        eq(source_names,names)
        for k in matrix: eq(matrix[k],quotes_m[k])
    s4=dict(np.load(f'priv4/{m}.npz'))
    sc=dict(np.load(f'sc/privsc/{m}.npz'))
    full=pd.read_csv(f's3/time{m}.csv')
    log=pd.read_csv(f's3/log{m}.csv')
    old=pd.read_csv(f'sc/sc/time_{m}.csv')
    eq(archive['cut'],full['first'])
    eq(archive['ptr'],np.r_[0,full.n.cumsum()])
    assert archive['ptr'][-1]==len(archive['ids'])
    eq(full.j,np.arange(3,58))
    eq(log.j,np.arange(24,58))
    eq(full.last_feature+1,full['first'])
    eq(np.diff(full['first']),full.days[:-1])
    assert (full.m==m).all() and (log.m==m).all() and (old.market==m).all()
    assert (log.last_exit<log.cutoff).all() and (old.last_train_exit<old.cut).all()
    eq(old.last_feature+1,old.cut)
    for arr in (log.date,old.date,full.date[21:]):
        eq(base['dates'],arr)
    eq(pd.to_datetime(log.date).dt.to_period('M'),pd.period_range('2024-01','2026-10',freq='M'))
    for arr in (old.cut,full['first'][21:]):
        eq(log.cutoff,arr)
    for arr in (old.n,full.n[21:]):
        eq(log.n,arr)
    eq(s4['day'],np.repeat(log.cutoff.to_numpy(),log.n))
    frame=pd.DataFrame(base['X'],columns=base['fields'])
    keys=frame[['id','month']].to_numpy(dtype=int)
    eq(frame[['id','month']],keys)
    for data in [s4,sc]: eq(data['keys'],keys)
    index={tuple(k):u for u,k in enumerate(keys)}
    assert len(index)==len(keys)
    eq(s4['prev'],[index.get((i,t-1),-1) for i,t in keys])
    eq(sc['labels'][:2],['S','R'])
    eq(s4['labels'][:2],['S','R'])
    eq(sc['scores'][:,:2],s4['score'][:,:2])
    eq(sc['scores'][:,:2]>=0,s4['calls'][:,:2]>0)
    seq=[]
    for u,rec in enumerate(full.itertuples()):
        first=archive['cut'][u]
        ids=archive['ids'][archive['ptr'][u]:archive['ptr'][u+1]]
        assert len(ids)==len(np.unique(ids))==rec.n and ids.min()>=0 and ids.max()<len(names)
        assert first==rec.first and first>=253 and first+19<len(quotes_m['close'])
        if rec.j>=24:
            t=rec.j-24
            eq(frame.id[frame.month==t],ids)
            assert old.mature_months[t]==sum(i+19<first for i,_ in seq)
        seq.append((first,ids))
    if raw:
        with zipfile.ZipFile(path_et) as et:
            for j,(first,ids) in enumerate(seq,3):
                with np.load(io.BytesIO(et.read(f'et165/{m}{j}.npz'))) as z:
                    eq(first,z['first'])
                    eq(ids,z['tick'])
                    assert dates[first]==full.date[j-3]
    a2=(base['bits'][-1] & (1<<list(base['groups']).index('A2_dec')))!=0
    print(m,'55 calendari ET165, 34 tagli S3/SC1,',len(keys),'chiavi uniche,',a2.sum(),'A2. OK')
    return quotes_m,seq,frame,a2,sc,s4

def pca(close):
    # SVD della matrice rettangolare. Si annulla la diagonale del proiettore
    # prima della moltiplicazione, così il rendimento proprio resta escluso.
    assert close.shape[0]==181
    r=pd.DataFrame(np.log(close)).diff().iloc[1:]
    fit=r.iloc[:120]
    scale=fit.std(ddof=0)
    active=(fit.count()>=100)&(scale>1e-8)
    z=((r-fit.mean())/scale.where(active)).fillna(0).clip(-6,6).to_numpy()
    a=z[:120]-z[:120].mean(axis=0)
    b=z[120:]
    _,sigma,v=svd(a,full_matrices=False)
    assert sigma[5]>0 and sigma[5]>sigma[6]
    def regress(basis):
        proj=basis.T@basis
        np.fill_diagonal(proj,0.)
        proj[:,~active]=0.
        return b@proj
    def ranks(y):
        draws=[y[-d:].sum(0)/np.sqrt(d) for d in (5,10,20,40,60)]
        rank=pd.DataFrame(np.array(draws).T).rank().to_numpy()
        return (2*rank-1)/len(rank)-1
    x=np.stack([ranks(y) for y in [b,regress(v[:1]),regress(v[1:6]),regress(v[:6])]],axis=1)
    lam=sigma**2
    return x,[active.sum(),lam[0]/lam.sum(),lam[1:6].sum()/lam.sum(),1-lam[6]/lam[5]]

def outcome(q,i,ids):
    r=q['close'][i+19,ids]/q['open'][i,ids]-1
    return np.where((q['volume'][i:i+20,ids]>0).all(axis=0),r,np.nan)

def vote(start,q,seq,features,test):
    train=[]
    for (i,ids),x in zip(seq,features):
        if i+19>=start: break
        y=outcome(q,i,ids)
        up=np.isfinite(y)&(y>=.03)
        dn=np.isfinite(y)&(y<=-.03)
        if up.any() and dn.any():
            train.append((x[up,2],x[dn,2]))
    total=np.zeros(len(test))
    for positive,negative in train:
        def average(u):
            d=cdist(test,u,metric='sqeuclidean')
            return np.exp(d/(-1.6)).mean(1)
        total+=average(positive)-average(negative)
    return total/len(train)

def forecast(m,q,seq,frame,a2,sc,s4):
    out=dict(np.load(f'privP/{m}.npz'))
    labels=list(out['labels'])
    eq(labels,'S R P I M G F SI SM SG SF SX'.split())
    score=pd.DataFrame(out['score'],columns=labels)
    eq(score[['S','R','P']],sc['scores'][:,[0,1,list(sc['labels']).index('P')]])
    eq(out['calls'],np.where(out['score']>=0,1,-1))
    rebuilt,spec=zip(*(pca(q['close'][i-181:i,ids]) for i,ids in seq))
    sp=pd.read_csv('p1/spectrum.csv').query('m==@m')
    trace=pd.read_csv('p1/trace.csv').query('m==@m').reset_index(drop=True)
    wt=pd.read_csv('p1/weights.csv').query('m==@m')
    np.testing.assert_allclose(sp[['active','pc1','pc2_6','gap6']],spec,rtol=0,atol=2e-11)
    cuts=np.array([i for i,ids in seq])
    eq(sp[['cut','fit_first','fit_last','signal_first','signal_last']],cuts[:,None]+[0,-180,-61,-60,-1])
    eq(trace.cut,cuts[21:])
    eq(trace.last_feature,trace.cut-1)
    assert (trace.last_exit<trace.cut).all()
    np.testing.assert_allclose(np.concatenate(rebuilt),out['features'],rtol=0,atol=2e-13)
    diff=0.
    flips=[]
    rng=np.random.default_rng(23061)
    for t,(i,ids) in enumerate(seq[21:]):
        z=score.loc[frame.month==t]
        rows=[]
        for j,(past,who) in enumerate(seq):
            if past+19>=i: break
            returns=outcome(q,past,who)
            rise=(returns>=.03).sum()
            fall=(returns<=-.03).sum()
            if rise and fall: rows.append([j+3,past+19,rise,fall])
        dated=wt.loc[wt.target_j==t+24]
        eq(dated[['train_j','exit','rise','fall']],rows)
        np.testing.assert_allclose(dated.weight,1/len(rows),atol=1e-12,rtol=0)
        eq(trace.loc[t,['mature','used','extremes','last_exit']].to_numpy(dtype=int),
           [j,len(rows),np.sum(np.array(rows)[:,2:]),rows[-1][1]])
        g=vote(i,q,seq,rebuilt,rebuilt[t+21][:,2])
        diff=max(diff,np.max(np.abs(g-z.G)))
        np.testing.assert_allclose(g,z.G,rtol=0,atol=1e-11)
        def signed(x):
            return np.sign(x)*(pd.Series(abs(x)).rank().to_numpy()-.5)/len(x)
        # La somma per mese e il prodotto matrice-vettore possono sciogliere
        # diversamente i pareggi. Si verificano sia il ricalcolo completo sia
        # il rango davvero congelato, dopo verifica di G entro la tolleranza.
        independent=(2*z.S.to_numpy()+signed(g))/3
        flips.extend(z.index[(independent>=0)!=(z.SG.to_numpy()>=0)])
        ag=signed(z.G.to_numpy())
        for k,r in [('SG',ag),('SX',rng.permutation(ag)),('SI',signed(z.I.to_numpy())),
                    ('SM',signed(z.M.to_numpy())),('SF',signed(z.F.to_numpy()))]:
            value=(2*z.S.to_numpy()+r)/3
            np.testing.assert_allclose(value,z[k],rtol=0,atol=2e-13)
            eq(value>=0,z[k]>=0)
    print(m,'SVD diretta su 55 date, 4 gruppi di ranghi. G e SG su 34 rinnovi. Errore massimo G',format(diff,'.3g'))
    print(m,'SG da G ricalcolato, differenze di segno',len(flips),'di cui A2',a2[flips].sum(),
          'indici da zero',flips)
    assert a2[flips].sum()==0
    return score

def contributions(frame,select,side,call,day,gap=False):
    # Le chiavi delle coppie sono ricostruite via join per codice e mese adiacente.
    z=frame.loc[select,['month','family','id']].astype(int).copy()
    z['pos']=side[select]
    z['correct']=z.pos==call[select]
    z['day']=day[select]
    cm=pd.DataFrame(dict(tp=z.correct & z.pos,p=z.pos,tn=z.correct & ~z.pos,n=~z.pos))
    conf=cm.groupby([z.month,z.family]).mean().groupby(level=0).mean()
    pair=z.merge(z.assign(month=z.month+1),on=['month','id'],suffixes=('','_old'),validate='1:1')
    if gap:
        pair=pair[pair.day-pair.day_old>=20]
    stable=pair.pos==pair.pos_old
    fixed=stable & pair.correct & ~pair.correct_old
    harm=stable & ~pair.correct & pair.correct_old
    switched=(pair.correct==pair.pos)!=(pair.correct_old==pair.pos_old)
    eq(switched & stable,harm|fixed)
    transition=pd.DataFrame(dict(harm=harm, stable=stable, exact=~stable & pair.correct & pair.correct_old,
        reversed=~stable, fix=fixed, hit=~stable & switched, false=stable & switched))
    sums=transition.groupby(pair.month).sum()
    return conf.join(sums,how='outer').reindex(range(34)).fillna(0)

def metrics(values):
    def ratio(a,b):
        with np.errstate(divide='ignore',invalid='ignore'):
            return 100*a/b
    tp,p,tn,n,harm,stable,exact,rev=values[...,0:8].T
    up,down=ratio(tp,p),ratio(tn,n)
    return dict(BA=(up+down)/2,H=ratio(harm,stable),E=ratio(exact,rev),tpr=up,tnr=down)

def bands(tables):
    a,b=[tables[k].to_numpy() for k in ('S','SG')]
    def delta(rows):
        one,two=[metrics(x) for x in rows]
        return {k:two[k]-one[k] for k in ('BA','H','E')}
    full=delta((a.sum(0),b.sum(0)))
    omitted=[]
    for year in range(3):
        keep=np.arange(34)//12!=year
        edges=keep & np.r_[False,keep[:-1]]
        omitted.append(delta([np.r_[x[keep,:4].sum(0),x[edges,4:].sum(0)] for x in (a,b)]))
    rng=np.random.default_rng(23062)
    for L in (3,6):
        starts=rng.integers(34,size=(10000,int(np.ceil(34/L))))
        dates=(np.repeat(starts,L,axis=1)[:,:34]+np.arange(34)%L)%34
        simulations=delta((a[dates].sum(1),b[dates].sum(1)))
        for k,values in simulations.items():
            tail=.025/3
            lo,hi=np.nanpercentile(values,[100*tail,100*(1-tail)])
            yield dict(metric=k,L=L,estimate=full[k],lo=lo,hi=hi,nan=np.isnan(values).sum(),
                       omit24=omitted[0][k],omit25=omitted[1][k],omit26=omitted[2][k])

def compare(row,values):
    assert len(row)==1
    for key,value in values.items():
        np.testing.assert_allclose(row[key].iloc[0],value,rtol=0,atol=2e-7,equal_nan=True,err_msg=key)

def scoring(m,q,seq,frame,a2,sc,s4,score):
    y=np.concatenate([outcome(q,i,ids) for i,ids in seq[21:]])
    source=np.load(f'priv3/y{m}.npy')
    np.testing.assert_allclose(source,y,rtol=0,atol=2e-12,equal_nan=True)
    usable=np.isfinite(y)
    extreme=usable&(np.abs(y)>=.03)
    eq(extreme,np.isfinite(source)&(np.abs(source)>=.03))
    sel=a2 & extreme
    tables={}
    for gap,path in [(False,'summary'),(True,'disjoint')]:
        ref=pd.read_csv('p1/'+path+'.csv').query("m==@m and g=='A2_dec'")
        for method in score.columns:
            call=score[method].to_numpy()>=0
            c=contributions(frame,sel,y>0,call,s4['day'],gap)
            if not gap: tables[method]=c
            total=c.sum()
            est=metrics(total.to_numpy())
            est.update(total.iloc[4:].to_dict())
            est.update(dict(n=a2.sum(),valid=(a2&usable).sum(),ext=sel.sum(),ext_pairs=total.stable+total.reversed))
            est={k:v for k,v in est.items() if k in ref.columns}
            assert {'BA','H','E','harm','exact','stable','reversed'}<=set(est)
            compare(ref.loc[ref.method==method],est)
            if not gap and method in ('S','SG'):
                print(m,method,'A2, estremi',sel.sum(),'BA %.7f H %d/%d E %d/%d'%
                    (est['BA'],est['harm'],est['stable'],est['exact'],est['reversed']))
    tab=pd.read_csv('p1/bands.csv').query("m==@m")
    for result in bands(tables):
        row=tab.loc[(tab.L==result.pop('L'))&(tab.metric==result.pop('metric'))]
        metric=row.metric.iloc[0]
        estimates=np.array([result['omit24'],result['omit25'],result['omit26']])
        if metric=='BA':
            passed=result['estimate']>=3 and result['lo']>0 and min(estimates)>0
        elif metric=='H':
            passed=result['estimate']<2 and result['hi']<2 and max(estimates)<2
        else:
            passed=result['estimate']>-5 and result['lo']>-5 and min(estimates)>-5
        assert row.passes.iloc[0]==bool(passed and result['nan']<100)
        compare(row,result)
    print(m,'A2 sui 12 metodi, coppie complessive e disgiunte, 6 bande e omissioni annuali. OK')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--raw',action='store_true',help='Verifica anche gli archivi originali Q ed ET165')
    parser.add_argument('--inputs',action='store_true',help='Verifica unicamente gli input storici')
    options=parser.parse_args()
    inputs(options.raw)
    if not options.inputs:
        verify('p1/locked.sha256')
        print('Replica dalla radice con python -B p1/audit.py. Aggiungere --raw per gli archivi originali Q ed ET165.')
        print('Verifica indipendente delle proiezioni, del voto G e del confronto A2. Selezioni, famiglie e riferimenti sono input storici.')
        print('Tolleranze assolute. G 1e-11, SG da rango di G congelato 2e-13, statistiche CSV 2e-7.')
        print('I quasi pareggi possono cambiare rango. Si contano separatamente i segni SG da G ricalcolato.')
    for m in markets:
        data=check_grid(m,options.raw)
        if not options.inputs:
            pred=forecast(m,*data)
            scoring(m,*data,pred)
    if options.raw: print('Verifica indipendente Q ed ET165 superata.')
    print('INPUT_OK' if options.inputs else 'AUDIT_OK')
