"""Verifica indipendente ET203. Da lab eseguire python et203/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp203'),Path('et203/out')
M=['X'];VAR='ABCDQ';N=len(VAR);refrows=np.r_[0:91,182:273]
AREAS=['TR','EU','USA']
src=np.load('tmp/prices_TR.npz');dates=src['dates'];day=pd.DatetimeIndex(dates)
months=np.flatnonzero((day>='2024') & (day.month!=np.roll(day.month,1)))
assert len(months)==35 and np.array_equal(months,np.load('tmp192/piani_TR.npz')['mesi'][24:])
family=pd.read_csv('tmp/families_TR.csv')
def original(area):
    a=np.load(f'tmp/mask_{area}.npy')
    return np.vstack([a[70:100],a[170:200],a[270:300],np.ones(a.shape[1],bool)])
base=original('TR')
assert base[-1].all() and len(base)==91 and np.array_equal(family.ticker,src['tickers'][:-2])


def coverage():
    import zipfile
    cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[src['tickers'][:-2]]
    assert len(cat)==len(family) and cat.symbol.notna().all()
    cache=np.load(T/'olc.npz')
    existing=pd.Index(cache['ids'])
    raw=cache['raw']
    assert np.array_equal(cache['cols'],['open','low','high','close','volume','dividend','split_ratio','observed'])
    plans=np.load(T/'piani_TR.npz')['ids'][:,4,months[0]:-1]
    ids=np.unique(plans[plans<len(cat)])
    assert np.isin(ids,existing).all()
    prior=np.load('tmp202b/olc.npz')['ids']
    with zipfile.ZipFile('../input/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as archive:
        for i in ids:
            path='OLC108/data/prices/'+cat.symbol.iloc[i]+'.csv.gz'
            frame=pd.read_csv(archive.open(path),compression='gzip',parse_dates=['date']).set_index('date')
            assert frame.index.is_unique and frame.index.is_monotonic_increasing
            x=frame.reindex(day)
            assert x.split_ratio.iloc[months[0]:].fillna(1).eq(1).all()
            np.testing.assert_array_equal(x[cache['cols']].to_numpy(float),raw[:,existing.get_loc(i)])
    rows=[]
    for j in [*range(N),N]:
        p=plans[j*91:(j+1)*91] if j<N else plans
        current=np.unique(p[p<len(cat)])
        rows.append([VAR[j] if j<N else 'totale',len(current),len(np.setdiff1d(current,prior)),len(np.setdiff1d(current,existing))])
    pd.DataFrame(rows,columns='variante ISINverificati nuoviRispettoEstrattoET202B mancanti'.split()).to_csv(O/'audit_prezzi.csv',index=False)
    print('TR prezzi nominali',rows[-1],flush=True)

def replication(z,ref,target=None):
    if target is None:
        for key in ['sizes','nav','azioni','credit']:
            np.testing.assert_array_equal(z[key][:182,0],ref[key][refrows,2],err_msg=key)
        idx0=np.arange(182);idx1=refrows
    else:
        idx0=z['pointers'][:182,0];idx1=ref['pointers'][refrows,2]
        np.testing.assert_array_equal(z['y'][:182,0],ref['y'][refrows,2])
        for key in ['sizes','nav','azioni']:
            np.testing.assert_array_equal(z[key][idx0],ref[key][idx1],err_msg=key)
    def extract(obj,rows,model):
        sizes=obj['sizes']
        fill=obj['fills']
        offsets=np.r_[0,sizes.ravel().cumsum()]
        indices=np.arange(sizes.size).reshape(sizes.shape)
        block=indices[rows,model] if target is None else indices[rows]
        return np.concatenate([fill[offsets[i]:offsets[i+1]] for i in block.ravel()])
    left=extract(z,idx0,0)
    np.testing.assert_array_equal(left,extract(ref,idx1,2))
    return len(left)

def prices():
    # Ultimo prezzo osservato, senza retropropagazione di una quotazione successiva.
    raw=np.load(T/'olc.npz')
    op,lo,pc,obs,dist=[src[k] for k in ['O','L','PC','observed','dist']]
    div,cap,vol=np.zeros_like(op),np.zeros_like(op),np.zeros_like(op)
    ids=raw['ids']
    series=raw['raw']
    p=np.load(T/'piani_TR.npz');chosen=p['ids'][:,4,months[0]:-1]
    assert np.isin(chosen[chosen<len(family)],ids).all()
    assert np.unique(ids).size==len(ids) and np.array_equal(dates,raw['dates'])
    for group in np.array_split(np.arange(len(ids)),max(1,len(ids)//120)):
        j=ids[group]
        o,l,h,c,v,d,s,a=np.moveaxis(series[:,group],2,0)
        ok=(a==1)&(v>0)&(o>0)&(l>0)&(c>0)&(h>=l)&(o>=l-1e-6)&(o<=h+1e-6)
        k=np.arange(len(o))[:,None]
        prev=np.maximum.accumulate(np.where(ok,k,-1),axis=0)
        prev=np.vstack([np.full(len(j),-1),prev[:-1]])
        obs[:,j]&=ok&(prev>=0)
        last=np.maximum.accumulate(np.where(obs[:,j],k,-1),axis=0)
        op[:,j]=np.where(last<0,1.,np.take_along_axis(o,last,axis=0))
        pc[:,j]=np.where(prev<0,op[:,j],np.take_along_axis(c,prev,axis=0))
        lo[:,j]=l;div[:,j]=np.nan_to_num(d);vol[:,j]=v
        cap[20:,j]=np.median(np.lib.stride_tricks.sliding_window_view(np.where(ok,v,0),20,axis=0)[:-1],axis=2)

    return op,lo,pc,obs,dist,div,cap,vol,ids

def audit(case,data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    z=np.load(T/(case+'.npz'))
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];credit=z['credit']
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:1],M) and n.shape==(N*91,1,4) and n.sum()==len(tr)
    mask=np.load(T/'lista_TR.npz')['mask']
    ref=np.load('tmp202b/'+case+'.npz')
    count=replication(z,ref)
    buys=np.zeros(N,int);sells=np.zeros(N,int);lost=np.zeros(N,int);kept=np.zeros(N,int)
    plans=np.load(T/'piani_TR.npz')['ids']
    rate=.01 if case=='P' else .05
    ns=nst=0;total=0.
    fi=months[0];L=len(dates)-fi
    starts=0;maxerr=0.;above10=above100=slots=0
    for j,b,s in np.ndindex(n.shape):
        f=tr[starts:starts+n[j,b,s]];starts+=len(f)
        k=f['day'].astype(int);a=f['id'].astype(int);q=np.rint(f['qty']);stop=f['stop']==1;lag=s//2
        assert np.all(np.abs(q-f['qty'])<1.e-8) and np.all(q!=0) and np.all(q[stop]<0) and np.all(obs[k,a]) and np.isin(a,ids).all()
        assert k.min()>=fi and k.max()<len(dates)-1 and np.all(np.diff(k*3+np.where(stop,2,(q>0).astype(int)))>=0)
        assert base[j%91,a].all()
        allowed=mask[j//91,k,a]
        assert np.all((q<0)|allowed)
        buys[j//91]+=np.count_nonzero(q>0)
        sells[j//91]+=np.count_nonzero((q<0)&~allowed)
        chosen=plans[j,4,k-lag]
        assert np.all((q<0)|(chosen==a[:,None]).any(axis=1)),(case,j,b,s,k[(q>0)&~(chosen==a[:,None]).any(axis=1)])

        assert np.all(q<=np.floor(cap[k,a]*rate))
        lim=pc[k,a]*(1-dist[k-lag,a])
        expected=op[k,a]
        assert np.all((~stop)|(expected<=lim)|((lo[k,a]>0)&(lo[k,a]<=lim)))
        expected[stop]=np.minimum(lim[stop],expected[stop])*(.998 if s==3 else .999)
        fees=1+abs(q*expected)*(.003 if s%2 else .0015)
        extra=(-q>cap[k,a]*.05)&(case=='P')
        fees[extra]+=.005*abs(q[extra]*expected[extra])
        ns+=int(extra.sum());nst+=int((stop&extra).sum());total+=.005*abs(q[extra]*expected[extra]).sum()
        assert np.max(abs(fees-f['fee']))<1e-8 and np.max(abs(expected-f['price']))<1e-8,(case,j,b,s,max(abs(fees-f['fee'])))

        flows=q*expected+fees
        assert np.min(10000-np.cumsum(flows)-.05*np.maximum(q*expected,0))>-1e-6
        cash=10000-np.bincount(k-fi,weights=flows,minlength=L).cumsum()
        ii,t=np.unique(a,return_inverse=True)
        holdings=np.zeros((L,len(ii)))
        np.add.at(holdings,(k-fi,t),q);holdings=holdings.cumsum(0)
        assert holdings.min()>=0 and np.all(holdings[k[stop]-fi,t[stop]]==0) and np.all((holdings!=0).sum(1)<=2)
        if j>=91:
            # Cambio di permesso tra due aperture. La seduta finale è di sola valorizzazione.
            daily=mask[j//91,fi:-1][:,ii]
            removed=daily[:-1]&~daily[1:]&(holdings[:-2]>0)
            lost[j//91]+=removed.sum()
            kept[j//91]+=(removed&(holdings[1:-1]>0)).sum()
        income=np.einsum('ij,ij->i',holdings[:-1],div[fi+1:,ii]).cumsum()
        assert np.max(abs(income-credit[j,b,s,fi+1:]))<1e-6
        price=np.einsum('ij,ij->i',holdings[:-1],op[fi+1:,ii])
        err=np.max(abs(np.r_[10000,cash[:-1]+income+price]-v[j,b,s,fi:]))
        assert err<1.e-6,(err,j,b,s)
        maxerr=max(err,maxerr)
        assert np.max(abs(p[j,b,s,[0,1,3]]-[len(f),sum(stop),sum(fees)]))<1e-6
        if j%91==90:
            # Valore dei titoli dopo gli ordini di apertura e prima degli stop.
            units=holdings.copy()
            np.add.at(units,(k[stop]-fi,t[stop]),-q[stop])
            invested=np.einsum('ij,ij->i',units[:-1],op[fi:-1,ii])
            net=v[j,b,s,fi:-1]-np.bincount(k[~stop]-fi,fees[~stop],minlength=L-1)
            exposures[(case,VAR[j//91],s)]=(invested/net,np.diff(v[j,b,s,fi:])/v[j,b,s,fi:-1],len(f),sum(q>0),sum(stop))
            if s:continue
            pos,inverse=np.unique(k*vol.shape[1]+a,return_inverse=True)
            ratio=np.bincount(inverse,weights=abs(q))/vol.ravel()[pos]
            assert np.isfinite(ratio).all()
            volume_checks.append([case,VAR[j//91],len(pos),sum(ratio>.10+1.e-10),sum(ratio>1+1.e-10),float(ratio.max()),day[pos[np.argmax(ratio)]//vol.shape[1]].date()])
            slots+=len(pos);above10+=sum(ratio>.10+1e-10);above100+=sum(ratio>1+1e-10)
    print(case,starts,'max',maxerr,slots,above10,above100,flush=True)
    stats.append([case,n.size,starts,int(tr['stop'].sum()),maxerr,slots,above10,above100,ns,nst,total,count,*buys,*sells,*lost[1:],*kept[1:]])
    x=v[...,fi:]
    g=(x[...,-1]/10000)**(365.2425/(day[-1]-day[fi]).days)-1
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)
    r=v[:,:,0,months[1:]]/v[:,:,0,months[:-1]]
    return g,risk,r



def compare(case):
    g,d,r=results[case]
    for num,name in enumerate(VAR[1:],1):
        for b in range(1):
            i=np.arange(91*num,91*(num+1))
            delta=g[i,b]-g[:91,b]
            dd=d[i,b]-d[:91,b]
            relative=np.sort(r[i,b]/r[:91,b],axis=1)
            assert relative.shape==(91,34)
            relative[:,-3:]=np.minimum(relative[:,-3:],1.)
            without3=relative.prod(axis=1)-1
            ok=(delta[:,0]>=.01-1e-12)&(delta[:,1:].min(axis=1)>=-1e-12)&(dd.max(axis=1)<=.01+1e-12)&(without3>1e-12)
            better=(delta[:90,0]>1e-12).sum()
            tests.append([case,name,M[b],'A',g[90,b,0],g[i[-1],b,0],delta[-1,0],*delta[-1,1:],dd[-1].max(),without3[-1],int(better),np.median(delta[:90,0]),int(ok[:90].sum()),int(ok[-1] and better>=46)])

def cuts(data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    logs=pd.read_csv(T/'tagli.csv',float_precision='round_trip')
    assert set(logs.caso)=={'L','P'}
    rows=[]
    mask=np.load(T/'lista_TR.npz')['mask']
    for case,y in logs.groupby('caso'):
        z=np.load(T/(case+'.npz'))
        lim=np.floor(cap*(.05 if case=="L" else .01))

        k,a=y.seduta.to_numpy(int),y.id.to_numpy(int)
        permitted=mask[y.j.to_numpy(int)//91,k,a]
        assert np.all(np.where(permitted,lim[k,a],0)==y.limite) and np.all(op[k,a]==y.prezzo) and np.all(y.richiesti>y.limite)
        folded=np.zeros(z['sizes'].shape)
        np.add.at(folded,(y.j,y.b,y.s),(y.richiesti-y.limite)*y.prezzo)
        np.testing.assert_allclose(folded,z['info'][...,11],rtol=0,atol=1.e-6)
        sizes=z['sizes'];tr=z['fills']
        tag=np.repeat(np.arange(sizes.size),sizes.flatten())
        buy=tr['qty']>0
        def key(ix,d,c):return ((ix*len(day)+d)*len(family)+c).astype(np.int64)
        observed=pd.Series(np.rint(tr['qty'][buy]),index=key(tag[buy],tr['day'][buy],tr['id'][buy]))
        lookup=key(np.ravel_multi_index((y.j,y.b,y.s),sizes.shape),k,a)
        assert observed.index.is_unique and np.array_equal(observed.reindex(lookup,fill_value=0).values,y.limite)
        for j,name in enumerate(VAR):
            run=y.j.to_numpy(int)//91==j
            veto=run&~permitted
            lost=np.minimum(y.richiesti.to_numpy(),lim[k,a])
            rows.append([case,name,int(run.sum()),int((run&(y.limite==0)).sum()),float(folded[91*j:91*(j+1)].sum()),int(veto.sum()),int((veto&(lost>0)).sum()),float((lost[veto]*op[k[veto],a[veto]]).sum())])
    pd.DataFrame(rows,columns='caso variante tagli azzerati controvaloreRidotto fuoriLista fuoriListaConCapienza importoConCapienza'.split()).to_csv(O/'audit_tagli.csv',index=False,float_format='%.12g')

def fractions(area):
    z=np.load(T/f'D2_{area}.npz');ref=np.load(f'tmp202b/D2_{area}.npz')
    nrep=replication(z,ref,area)
    q=np.load(f'tmp/prices_{area}.npz')
    np.testing.assert_array_equal(q['dates'],z['dates'])
    size=z['sizes'];ptr=z['pointers'];tr=z['fills'];nav=z['nav']
    assert size.sum()==len(tr) and size.shape==(ptr.max()+1,4) and len(np.unique(ptr))==len(size)
    assert ptr.shape==(N*91,1)
    assert (nav[:,:,0]==10000).all() and (nav>0).all()
    mo=z['mesi'][24:];dt=pd.DatetimeIndex(z['dates']);years=(dt[mo[-1]]-dt[mo[0]]).days/365.2425
    x=nav[...,mo[0]:]
    g=((x[...,-1]/x[...,0])**(1/years)-1)[ptr]
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)[ptr]
    r=(nav[:,0,mo[1:]]/nav[:,0,mo[:-1]])[ptr]
    y=z['y']
    np.testing.assert_allclose(g,y[...,9],rtol=0,atol=1.e-10)
    np.testing.assert_allclose(risk,y[...,10],rtol=0,atol=1.e-10)
    results['D2_'+area]=g,risk,r
    compare('D2_'+area)

    # Controllo contabile esteso a ciascun conto.
    ixs=np.unique(ptr)
    mask=np.load(T/f'lista_{area}.npz')['mask']
    qobs=q['observed'];pc=q['PC'];dist=q['dist'];op=q['O'];start=size.ravel().cumsum().reshape(size.shape)-size
    # Controllo dell’ammissibilità per tutti gli acquisti D2, inclusi gli indici condivisi.
    orig=original(area)
    plans=np.load(T/f'piani_{area}.npz')['ids']
    for j,b in np.ndindex(ptr.shape):
        i=ptr[j,b]
        for s in range(4):
            k=start[i,s];f=tr[k:k+size[i,s]]
            buy=f[f['qty']>0]
            ix=buy['day'].astype(int);v=buy['id'].astype(int)
            assert orig[j%91,v].all() and mask[j//91,ix,v].all()
            assert (plans[j,4,ix-s//2]==v[:,None]).any(axis=1).all()
    err=0.;nf=0
    for i in ixs:
        for s in range(4):
            k=start[i,s];f=tr[k:k+size[i,s]]
            nf+=len(f)
            ix=f['day'].astype(int);v=f['id'].astype(int)
            assert qobs[ix,v].all()
            px=op[ix,v].copy()
            st=f['stop']>0;days=ix[st];syms=v[st]
            px[st]=np.minimum(px[st],pc[days,syms]*(1-dist[days-s//2,syms].astype(float)))*(.999 if s==3 else 1.)
            np.testing.assert_allclose(f['price'],px,rtol=1.e-10,atol=1.e-8)
            np.testing.assert_allclose(f['fee'],1+abs(px*f['qty'])*(.003 if s%2 else .0015),rtol=1.e-10,atol=1.e-8)
            cash=10000-np.bincount(ix,f['price']*f['qty']+f['fee'],minlength=len(op)).cumsum()
            codes,t=np.unique(v,return_inverse=True)
            steps=np.zeros((len(op),len(codes)))
            np.add.at(steps,(ix,t),f['qty'])
            ht=steps.cumsum(0);assert cash.min()>-1.e-6 and ht.min()>-1.e-6
            value=np.einsum('ij,ij->i',ht[:-1],op[1:,codes])
            err=max(err,abs(value+cash[:-1]-nav[i,s,1:]).max())
    assert err<1.e-6
    print('D2',area,'conti',len(ixs)*4,'errore',err,flush=True)
    return [area,size.size,len(tr),len(ixs)*4,nf,err,nrep]



def crosscheck():
    # Ricalcolo dai livelli del conto e confronto con le tabelle principali.
    cols=['conto','variante','modello']
    agg=pd.read_csv(O/'metriche.csv')
    cmp=pd.read_csv(O/'confronti.csv')
    exposure=[]
    for case,(g,d,r) in results.items():
        returns=r-1
        seq=np.sqrt(12)*np.sum(returns,axis=2)/returns.shape[2]
        sharpe=seq/np.std(returns,axis=2,ddof=1)
        sortino=seq/np.sqrt((np.where(returns<0,returns,0)**2).mean(axis=2))
        for a,b in np.ndindex(N,1):
            block=np.arange(91*a,91*(a+1))
            for lab,ix in [('panieri',block[:90]),('catalogo',block[-1:])]:
                result=[np.median(v[ix,b]) for v in [g[...,0],d[...,0],sharpe,sortino]]
                exposure.append([case,VAR[a],M[b],lab,*result])
    key=cols+['gruppo'];a=pd.DataFrame(exposure,columns=key+['cagr','calo','sharpe','sortino'])
    b=agg.query("scenario=='base'")
    np.testing.assert_allclose(a.set_index(key).sort_index().values,b.set_index(key).sort_index()[['cagr','calo','sharpe','sortino']].values,rtol=1.e-10,atol=1.e-9)
    tab=pd.read_csv(O/'audit_soglie.csv').set_index(cols).sort_index()
    cat=cmp.query("gruppo=='catalogo'").set_index(cols).sort_index()
    pan=cmp.query("gruppo=='panieri'").set_index(cols).sort_index()
    assert cat.index.equals(tab.index) and pan.index.equals(tab.index)
    np.testing.assert_allclose(tab[['delta','deltaCosto','deltaRitardo','deltaCongiunto','rischioAggiuntoMax','senza3','passaEconomico']].values,cat[['delta','costo','ritardo','congiunto','rischioAggiunto','senza3','passaEconomico']].values,atol=1.e-9,rtol=1.e-10)
    np.testing.assert_allclose(tab[['superiori','medianaDelta','passaSingoli']].values,pan[['superiori','delta','passaSingoli']].values,atol=1.e-9,rtol=1.e-10)
    print('Soglie e metriche riconciliate',len(tab),len(a),flush=True)

def intervals():
    # Ricalcolo dalle variazioni mensili dirette dei saldi con gli stessi calendari del piano.
    table=pd.read_csv(O/'bande.csv')
    years=(day[-1]-day[months[0]]).days/365.2425
    mat=np.stack([results[k][2][:,0].reshape(N,91,34) for k in ['L','P']])
    raw=(mat.prod(-1)**(1/years))
    def changes(v):
        x=v[...,1:,:]-v[...,:1,:]
        return np.stack((x[...,90],np.median(x[...,:90],axis=-1)),axis=-1).reshape(-1,16)
    base_values=changes(raw)[0]
    for b in (3,6,12):
        h=table.loc[table.blocco==b]
        assert len(h)==16
        generator=np.random.default_rng(20261230+b)
        start=generator.integers(0,34,size=(12000,int(np.ceil(34/b))))
        ids=np.column_stack([(start[:,i//b]+i%b)%34 for i in range(34)])
        draws=np.empty((12000,16))
        ln=np.log(mat).reshape(-1,34)/years
        for t in range(0,len(ids),300):
            count=np.zeros((300,34))
            np.add.at(count,(np.arange(300)[:,None],ids[t:t+300]),1.)
            wealth=np.exp((ln@count.T).T).reshape(300,2,N,91)
            draws[t:t+300]=changes(wealth)
        sig=draws.std(axis=0,ddof=1)
        used=sig>1.e-13
        deviation=np.abs((draws-base_values)[:,used]/sig[used])
        margin=np.percentile(np.max(deviation,axis=1),95.)
        np.testing.assert_allclose(h.delta,base_values,atol=1.e-9,rtol=0.)
        np.testing.assert_allclose(h.critico,margin,atol=1.e-9,rtol=0.)
        np.testing.assert_allclose(h.basso,base_values-margin*sig,atol=1.e-9,rtol=0.)
        np.testing.assert_allclose(h.alto,base_values+margin*sig,atol=1.e-9,rtol=0.)
    print('Bande simultanee verificate',len(table),flush=True)

def matched():
    # Esposizione dai titoli, volatilità dalle sole osservazioni anteriori.
    d=day[months[0]:]
    act=pd.read_csv(O/'attivita.csv')
    eq=pd.read_csv(O/'parita.csv')
    scenarios=['base','costo','ritardo','congiunto']
    moves=[];compares=[]
    def sigma(y):
        return np.array([np.std(y[max(0,t-63):t],ddof=1) for t in range(20,len(y))])
    for key,(a,y,n,b,l) in exposures.items():
        name,letter,s=key
        moves.append([name,letter,scenarios[s],n,b,l,a.mean(),sum(a<1e-8),sum(a>.9)])
    cols=['conto','variante','scenario']
    stats=['ordini','acquisti','stop','esposizione','seduteLiquide','seduteOltre90']
    left=pd.DataFrame(moves,columns=cols+stats).set_index(cols).sort_index()
    right=act.set_index(cols).sort_index()[stats]
    assert left.index.equals(right.index)
    np.testing.assert_allclose(left.to_numpy(),right.to_numpy(),atol=1.e-9,rtol=0.)
    risks={key:sigma(value[1]) for key,value in exposures.items()}
    for x in eq.itertuples():
        t=scenarios.index(x.scenario);key=[(x.conto,a,t) for a in (x.controllo,x.variante)]
        returns=np.stack([exposures[k][1] for k in key])
        if x.prova=='rischio':
            measure=np.stack([risks[k] for k in key]);returns=returns[:,20:]
        elif x.prova=='esposizione':measure=np.stack([exposures[k][0] for k in key])
        else:
            assert x.prova=='effettivo'
            measure=np.ones_like(returns)
        floor=measure.min(0);active=floor>=1.e-8
        scale=np.zeros_like(measure)
        scale[:,active]=floor[active]/measure[:,active]
        y=returns*scale
        years=(d[-1]-d[-y.shape[1]-1]).days/365.2425
        ga=(1+y).prod(1)**(1/years)-1
        unc=(1+returns).prod(1)**(1/years)-1
        sd=y.std(1,ddof=1)*np.sqrt(252)
        actual=np.r_[y.shape[1],sum(active),ga,ga[1]-ga[0],sd,scale.mean(1)]
        arch=np.array([x.sedute,x.attive,x.cagr0,x.cagr1,x.delta,x.vol0,x.vol1,x.scala0,x.scala1])
        np.testing.assert_allclose(actual,arch,atol=1.e-9,rtol=0,err_msg=str(x))
        compares.append([x.conto,x.scenario,x.controllo,x.variante,x.prova,y.shape[1],unc[1]-unc[0],ga[1]-ga[0],abs(actual-arch).max()])
    ans=pd.DataFrame(compares,columns='conto scenario controllo variante prova sedute deltaSenza deltaCon erroreMax'.split())
    ans.to_csv(O/'audit_parita.csv',index=False,float_format='%.12g')
    print('Attività e parità',len(moves),len(compares),flush=True)

if __name__=='__main__':
    coverage()
    if '--prezzi' in sys.argv:sys.exit(0)
    stats=[];tests=[];results={};exposures={};volume_checks=[]
    data=prices()
    for case in ['L','P']:
        results[case]=audit(case,data)
        compare(case)
    cols='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100 venditePenalizzate stopPenalizzati costoExtra eseguitiABIdentici'.split()
    for k,names in [('acquisti',VAR),('venditeFuori',VAR),('esclusioniDetenuti',VAR[1:]),('ancoraInPortafoglio',VAR[1:])]:
        cols.extend(k+letter for letter in names)
    pd.DataFrame(stats,columns=cols).to_csv(O/'audit.csv',index=False,float_format='%.12g')
    pd.DataFrame(volume_checks,columns='conto variante casiTitoloSeduta oltre10 oltre100 rapportoMassimo dataMassimo'.split()).to_csv(O/'audit_volumi.csv',index=False,float_format='%.12g')
    cuts(data)
    rs=[fractions(m) for m in AREAS]
    pd.DataFrame(tests,columns='conto variante modello riferimento CAGR_A CAGR delta deltaCosto deltaRitardo deltaCongiunto rischioAggiuntoMax senza3 superiori medianaDelta passaSingoli passaEconomico'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
    pd.DataFrame(rs,columns='area contiDistinti eseguiti contiVerificati eseguitiVerificati maxErroreNAV eseguitiABIdentici'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
    crosscheck()
    matched()
    intervals()
