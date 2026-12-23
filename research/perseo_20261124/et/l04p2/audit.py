"""Audit indipendente L04P2. Eseguire senza -O dalla radice di replica."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import argparse, hashlib
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import root
from scipy.linalg import svd
from scipy.stats import zscore

if not __debug__:
    raise RuntimeError("Avviare senza -O")
markets=('TR','USA','EU')
eq=np.testing.assert_array_equal

def digest(file):
    with open(file,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify(manifest, files=None, prefix=''):
    entries={p:h for h,p in (s.split() for s in Path(manifest).read_text().splitlines())}
    for path in (entries if files is None else files):
        assert digest(prefix+path)==entries[path], path

def inputs():
    verify('p2/input.sha256')
    verify('p1/prepared.sha256')
    verify('p1/input.sha256',[f'{k}/{m}.npz' for m in markets for k in ('priv2','priv4')]
           +[f's3/log{m}.csv' for m in markets])
    verify('p1/locked.sha256',['p1/trace.csv','p1/spectrum.csv']+[f'privP/{m}.npz' for m in markets])

def check_grid(m):
    base=dict(np.load(f'priv2/{m}.npz'))
    names=base['names']
    archive=dict(np.load(f'privP/{m}_data.npz'))
    quotes_m={k:archive[k[0]] for k in ('open','close','volume')}
    s4=dict(np.load(f'priv4/{m}.npz'))
    full=pd.read_csv(f's3/time{m}.csv')
    log=pd.read_csv(f's3/log{m}.csv')
    old=pd.read_csv('p1/trace.csv').query("m==@m").reset_index(drop=True)
    spec=pd.read_csv('p1/spectrum.csv').query("m==@m")
    eq(spec.j,full.j)
    eq(spec.cut,full['first'])
    eq(spec.n,full.n)
    eq(spec.date,full.date)
    eq(spec.signal_last,full.last_feature)
    assert (old.last_exit<old.cut).all()
    assert len(set(names))==len(names)
    assert all(v.shape==archive['c'].shape for v in quotes_m.values())
    assert archive['c'].shape[1]==len(names)
    eq(archive['cut'],full['first'])
    eq(archive['ptr'],np.r_[0,full.n.cumsum()])
    assert archive['ptr'][-1]==len(archive['ids'])
    eq(full.j,np.arange(3,58))
    eq(log.j,np.arange(24,58))
    eq(full.last_feature+1,full['first'])
    eq(np.diff(full['first']),full.days[:-1])
    assert (full.m==m).all() and (log.m==m).all()
    assert (log.last_exit<log.cutoff).all()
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
    eq(s4['keys'],keys)
    prev_run=dict(np.load(f'privP/{m}.npz'))
    eq(prev_run['labels'][:2],['S','R'])
    eq(prev_run['score'][:,:2],s4['score'][:,:2])
    eq(prev_run['calls'][:,:2],s4['calls'][:,:2])
    index={tuple(k):u for u,k in enumerate(keys)}
    assert len(index)==len(keys)
    eq(s4['prev'],[index.get((i,t-1),-1) for i,t in keys])
    seq=[]
    for u,rec in enumerate(full.itertuples()):
        first=archive['cut'][u]
        ids=archive['ids'][archive['ptr'][u]:archive['ptr'][u+1]]
        assert len(ids)==len(np.unique(ids))==rec.n and ids.min()>=0 and ids.max()<len(names)
        assert first==rec.first and first>=253 and first+19<len(quotes_m['close'])
        if rec.j>=24:
            t=rec.j-24
            eq(frame.id[frame.month==t],ids)
            assert old.mature[t]==sum(i+19<first for i,_ in seq)
        seq.append((first,ids))
    a2=(base['bits'][-1] & (1<<list(base['groups']).index('A2_dec')))!=0
    print(m,'55 calendari ET165, 34 tagli S3/L04P1,',len(keys),'chiavi uniche,',a2.sum(),'A2. OK')
    return quotes_m,seq,frame,a2,s4

def channels(close):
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
    good=active.to_numpy()
    covered=good & (r.iloc[-40:].count().to_numpy()>=36)
    recent=b[-40:]
    sector=regress(v[1:6])[-40:]
    # Pearson su serie complete dopo la sostituzione di P1. I campioni
    # a ritardo positivo hanno colonne bersaglio posteriori alle sorgenti.
    def pearson(y,h):
        def unit(u):
            return np.nan_to_num(zscore(u,axis=0))/np.sqrt(len(u))
        later=unit(y[h:])
        earlier=unit(y[:len(y)-h]) if h else later
        return later.T@earlier
    rho=pearson(a,0)
    eligible=(np.round(np.abs(rho),10)<0.95)&good[None,:]&good[:,None]
    np.fill_diagonal(eligible,False)
    n=len(good)
    def neighbors(w,lower):
        # La chiave intera integra l'indice, così anche il decimo legame
        # ha un ordine univoco. I pesi si calcolano sulle cifre originali.
        scaled=np.rint(w*1e10).astype(np.int64)
        valid=eligible & (scaled>np.rint(lower*1e10))
        sort_key=np.arange(n)-np.where(valid,scaled*n,0)
        cand=np.argpartition(sort_key,9,axis=1)[:,:10]
        permutation=np.argsort(np.take_along_axis(sort_key,cand,axis=1),axis=1)
        order=np.take_along_axis(cand,permutation,axis=1)
        val=np.take_along_axis(np.where(valid,w,0.),order,axis=1)
        tot=val.sum(1,keepdims=True)
        weights=val/np.where(tot==0,1,tot)
        x=np.einsum('tij,ij->ti',recent[:,order],weights)
        return x,order,weights,val
    peers=neighbors(rho,.2)
    delayed=[]
    reverse=[]
    resid=a-a[:,good].mean(axis=1,keepdims=True)
    for lag in (1,5):
        h=pearson(resid,lag)
        delayed.append(neighbors(h-h.T,.05))
        reverse.append(neighbors(h.T-h,.05))
    nets=[peers,*delayed]
    def average_corr(u):
        z=u-u.mean(0)
        norm=np.linalg.norm(z,axis=0)
        z=z/np.where(norm<=1e-10,np.inf,norm)
        return np.einsum('ti,tij,ij->i',z,z[:,peers[1]],peers[2])
    shift=average_corr(recent[20:])-average_corr(recent[:20])
    values=np.stack([recent,sector]+[net[0] for net in nets],axis=2)
    block=values.reshape(8,5,n,5).sum(axis=1)
    series=np.tanh(block/np.sqrt(5)).transpose(1,0,2)
    return series,shift,covered,nets+reverse

def outcome(q,i,ids):
    r=q['close'][i+19,ids]/q['open'][i,ids]-1
    return np.where((q['volume'][i:i+20,ids]>0).all(axis=0),r,np.nan)

def ridge(x,y,w,test):
    # Equazioni del minimo con intercetta libera, stimate tramite MINPACK.
    design=np.column_stack([np.ones(len(x)),x])
    penalty=np.diag(np.r_[0.,np.full(x.shape[1],.05)])
    def equations(beta):
        prob=expit(design@beta)
        gradient=design.T@(w*(prob-y))+penalty@beta
        curvature=design.T@((w*prob*(1-prob))[:,None]*design)+penalty
        return gradient,curvature
    sol=root(equations,np.zeros(design.shape[1]),jac=True,method='lm',tol=1e-11)
    assert sol.success and np.max(np.abs(sol.fun))<1e-9
    return expit(sol.x[0]+test@sol.x[1:]),sol.x

def rebuild(m,q,seq,archive=None):
    net=dict(np.load(f'privP2/{m}_net.npz'))
    if archive is None: archive=net
    offset=0
    features=[]
    indices=[]
    count=0
    maximum=0.
    for j,(i,ids) in enumerate(seq):
        xs,d,cov,graphs=channels(q['close'][i-181:i,ids])
        view=slice(offset,offset+len(ids))
        for k,(_,order,w,_) in enumerate(graphs):
            eq(net['idx'][view,k],np.where(w>0,order,-1))
            np.testing.assert_allclose(net['w'][view,k],w,atol=2e-10,rtol=0)
            count+=np.count_nonzero(w)
        eq(net['valid'][view],cov)
        last=q['close'][i-41:i,ids]
        trading=np.isfinite(last).all(0) & (q['volume'][i-40:i,ids]>0).all(0)
        regular=cov & trading
        for _,order,w,_ in graphs[:3]:
            regular &= (trading[order]*w).sum(axis=1)>=.8-1e-12
        eq(net['regular'][view],regular)
        reverse=np.stack([g[0] for g in graphs[3:]],axis=2).reshape(8,5,len(ids),2).sum(1)
        reverse=np.tanh(reverse/np.sqrt(5)).transpose(1,0,2)
        np.testing.assert_allclose(net['rev'][view],reverse,atol=2e-9,rtol=0)
        maximum=max(maximum,abs(archive['seq'][view]-xs).max(),abs(archive['shift'][view]-d).max())
        np.testing.assert_allclose(archive['seq'][view],xs,atol=2e-9,rtol=0)
        np.testing.assert_allclose(archive['shift'][view],d,atol=2e-9,rtol=0)
        offset+=len(ids)
        prev=np.zeros(len(ids))
        if j>0 and seq[j-1][0]+19<i:
            old,who=seq[j-1]
            ret=outcome(q,old,who)
            signs={k:np.sign(r) for k,r in zip(who,ret) if np.isfinite(r) and abs(r)>=.03}
            prev=np.array([signs.get(k,0) for k in ids])
        active=cov & (prev!=0)
        features.append(np.column_stack([xs.reshape(len(ids),40)*prev[:,None],d]))
        indices.append((active,prev))
    eq(offset,len(archive['seq']))
    eq(net['seq'],archive['seq'])
    eq(net['shift'],archive['shift'])
    print(m,'55 ricostruzioni SVD/Pearson e cinque reti,',count,'archi. Errore massimo canali e D',format(maximum,'.3g'))
    return features,indices

def forecast(m,q,seq,frame,a2,s4):
    archive=dict(np.load(f'privP2/{m}.npz'))
    labels=list(archive['labels'])
    eq(labels,'S G SG B I G8 C8 L1 L5 NET AVG ORD REV X MP DTW SH IG'.split())
    eq(archive['keys'],s4['keys'])
    calls=pd.DataFrame(archive['calls'],columns=labels)
    prob=pd.DataFrame(archive['prob'],columns=labels)
    old=dict(np.load(f'privP/{m}.npz'))
    eq(calls[['S','G','SG']],old['calls'][:,[list(old['labels']).index(k) for k in ['S','G','SG']]])
    features,indices=rebuild(m,q,seq,archive)
    trace=pd.read_csv('p2/trace.csv').query('m==@m').reset_index(drop=True)
    train=pd.read_csv('p2/train.csv').query('m==@m')
    coeff=pd.read_csv('p2/coeff.csv').query('m==@m')
    cuts=np.array([i for i,ids in seq])
    eq(trace.cut,cuts[21:])
    eq(trace.previous_exit,cuts[20:-1]+19)
    eq(trace.previous_closed,trace.previous_exit<trace.cut)
    eq(trace.last_signal,trace.cut-1)
    eq(trace.last_fit,trace.cut-61)
    assert (trace.train_exit<trace.cut).all()
    err=0.
    n=0
    for t,(d,ids) in enumerate(seq[21:]):
        z=frame.month==t
        active,side=indices[t+21]
        eq(archive['active'][z],active)
        eq(archive['orient'][z],np.where(active,side,0))
        subs=[]
        rows=[]
        for j,(i,who) in enumerate(seq):
            if i+19>=d: break
            before,prior=indices[j]
            y=outcome(q,i,who)
            keep=before & np.isfinite(y) & (np.abs(y)>=.03)
            if np.any(keep):
                inverted=(np.sign(y[keep])!=prior[keep])
                subs.append((features[j][keep],inverted,np.full(keep.sum(),1/keep.sum())))
                rows.append([j+3,i+19,len(inverted),inverted.sum()])
        dated=train[train.forecast_j==t+24]
        eq(dated[['origin_j','exit','n','reversed']],rows)
        np.testing.assert_allclose(dated.weight,1/len(rows),atol=2e-12,rtol=0)
        eq(trace.loc[t,['train_exit','months','ntrain','inversions','active','n']].to_numpy(dtype=int),
           [rows[-1][1],len(rows),sum(r[2] for r in rows),sum(r[3] for r in rows),active.sum(),len(ids)])
        baseline=calls.loc[z,'S'].to_numpy()
        chosen=np.full(len(ids),np.nan)
        base=np.full(len(ids),np.nan)
        if len(subs)>=6:
            x,y,w=[np.concatenate(col) for col in zip(*subs)]
            w=w/len(subs)
            if min(y.sum(),(~y).sum())>=10:
                base[active]=w@y
                chosen[active],parameters=ridge(x,y,w,features[t+21][active])
                if active.any():
                    fitted=coeff[coeff.j==t+24].iloc[0,2:].to_numpy(dtype=float)
                    np.testing.assert_allclose(parameters,fitted,rtol=0,atol=5e-8)
                n+=active.sum()
        for k,pred in [('X',chosen),('B',base)]:
            observed=prob.loc[z,k].to_numpy()
            np.testing.assert_allclose(observed,pred,rtol=0,atol=5e-8,equal_nan=True)
            err=max(err,np.nan_to_num(abs(observed-pred)).max())
            signal=np.where(pred<.35,side,np.where(pred>.60,-side,baseline))
            eq(calls.loc[z,k],signal)
    print(m,'X e B su 34 rinnovi,',n,'probabilità per metodo, massimo errore',format(err,'.3g') + ', segni coincidenti.')
    return calls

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
    return dict(BA=(up+down)/2,H=ratio(harm,stable),E=ratio(exact,rev),F=ratio(values[...,10],stable),tpr=up,tnr=down)

def bands(tables):
    a,b=[tables[k].to_numpy() for k in ('S','X')]
    def delta(rows):
        one,two=[metrics(x) for x in rows]
        return {k:two[k]-one[k] for k in ('BA','H','E','F')}
    full=delta((a.sum(0),b.sum(0)))
    omitted=[]
    for year in range(3):
        keep=np.arange(34)//12!=year
        edges=keep & np.r_[False,keep[:-1]]
        omitted.append(delta([np.r_[x[keep,:4].sum(0),x[edges,4:].sum(0)] for x in (a,b)]))
    rng=np.random.default_rng(23072)
    for L in (3,6):
        starts=rng.integers(34,size=(10000,int(np.ceil(34/L))))
        dates=(np.repeat(starts,L,axis=1)[:,:34]+np.arange(34)%L)%34
        simulations=delta((a[dates].sum(1),b[dates].sum(1)))
        for k,values in simulations.items():
            tail=.025/4
            lo,hi=np.nanpercentile(values,[100*tail,100*(1-tail)])
            yield dict(metric=k,L=L,estimate=full[k],lo=lo,hi=hi,nan=np.isnan(values).sum(),
                       omit24=omitted[0][k],omit25=omitted[1][k],omit26=omitted[2][k])

def compare(row,values):
    assert len(row)==1
    for key,value in values.items():
        np.testing.assert_allclose(row[key].iloc[0],value,rtol=0,atol=2e-7,equal_nan=True,err_msg=key)

def scoring(m,q,seq,frame,a2,s4,score):
    y=np.concatenate([outcome(q,i,ids) for i,ids in seq[21:]])
    source=np.load(f'priv3/y{m}.npy')
    np.testing.assert_allclose(source,y,rtol=0,atol=2e-12,equal_nan=True)
    usable=np.isfinite(y)
    extreme=usable&(np.abs(y)>=.03)
    eq(extreme,np.isfinite(source)&(np.abs(source)>=.03))
    sel=a2 & extreme
    tables={}
    for gap,path in [(False,'summary'),(True,'disjoint')]:
        ref=pd.read_csv('p2/'+path+'.csv').query("m==@m and g=='A2_dec'")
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
            if not gap and method in ('S','X'):
                print(m,method,'A2, estremi',sel.sum(),'BA %.7f F %d/%d H %d/%d E %d/%d'%
                    (est['BA'],est['false'],est['stable'],est['harm'],est['stable'],est['exact'],est['reversed']))
    tab=pd.read_csv('p2/bands.csv').query("m==@m")
    for result in bands(tables):
        row=tab.loc[(tab.L==result.pop('L'))&(tab.metric==result.pop('metric'))]
        metric=row.metric.iloc[0]
        estimates=np.array([result['omit24'],result['omit25'],result['omit26']])
        limit={'BA':-2,'E':-5,'H':0,'F':0}[metric]
        if metric in ('BA','E'):
            passed=result['estimate']>limit and result['lo']>limit and min(estimates)>limit
        else:
            passed=result['estimate']<limit and result['hi']<limit and max(estimates)<limit
        assert row.passes.iloc[0]==bool(passed and result['nan']<100)
        compare(row,result)
    print(m,'A2, coppie complessive e disgiunte, 8 bande e omissioni annuali. OK')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--network',action='store_true',help='Verifica anche i canali e le reti storiche')
    parser.add_argument('--inputs',action='store_true',help='Verifica unicamente gli input storici')
    options=parser.parse_args()
    inputs()
    if not options.inputs and not options.network:
        verify('p2/locked.sha256')
        print('Replica dalla radice con python -B p2/audit.py. Verifica di sequenze, archi, logistica X e frequenza B.')
        print('Tolleranze assolute. Canali e D 2e-9, pesi archi 2e-10, stime 5e-8, statistiche CSV 2e-7.')
        print('Metriche A2 su segnali congelati. Selezioni, famiglie e riferimenti sono input storici.')
    for m in markets:
        data=check_grid(m)
        if options.network: rebuild(m,data[0],data[1])
        elif not options.inputs:
            pred=forecast(m,*data)
            scoring(m,*data,pred)
    print('NETWORK_OK' if options.network else 'INPUT_OK' if options.inputs else 'AUDIT_OK')
