"""Verifica indipendente ET205. Da lab eseguire python et205/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp205'),Path('et205/out')
M=['X'];VAR='ACVST';N=len(VAR);refrows=np.arange(273)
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
    assert len(cat)==len(family) and cat.symbol.notna().all() and cat.index.is_unique
    assert np.array_equal(cat.index,src['tickers'][:-2])
    cache=np.load(T/'olc.npz')
    existing=pd.Index(cache['ids'])
    raw=cache['raw']
    assert np.array_equal(cache['cols'],['open','low','high','close','volume','dividend','split_ratio','observed'])
    plans=np.load(T/'piani_TR.npz')['ids'][:,4,months[0]:-1]
    ids=np.unique(plans[plans<len(cat)])
    assert np.isin(ids,existing).all() and cat.symbol.iloc[ids].is_unique
    original_plan=np.load('tmp204/piani_TR.npz')['ids']
    np.testing.assert_array_equal(plans,original_plan[np.r_[refrows,182:273,91:182],4,months[0]:-1])
    prior=np.load('tmp204/olc.npz')['ids']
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
    pd.DataFrame(rows,columns='variante ISINverificati nuoviRispettoEstrattoET204 mancanti'.split()).to_csv(O/'audit_prezzi.csv',index=False)
    print('TR prezzi nominali',rows[-1],flush=True)

def replication(z,ref,target=None):
    if target is None:
        for key in ['sizes','nav','azioni','credit']:
            np.testing.assert_array_equal(z[key][:273,0],ref[key][refrows,0],err_msg=key)
        idx0=np.arange(273);idx1=refrows
    else:
        idx0=z['pointers'][:273,0];idx1=ref['pointers'][refrows,0]
        np.testing.assert_array_equal(z['y'][:273,0],ref['y'][refrows,0])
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
    np.testing.assert_array_equal(left,extract(ref,idx1,0))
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

def stops(pre_open,first,symbols,lag,op,lo,pc,obs,dist,times,assets):
    # Solo posizioni detenute dopo gli scambi di apertura e prima degli stop.
    t,i=np.nonzero(pre_open[:-1]>1.e-7)
    t=t+first
    a=symbols[i]
    barrier=pc[t,a]*(1.-dist[t-lag,a])
    trigger=obs[t,a]&((op[t,a]<=barrier)|((lo[t,a]>0.)&(lo[t,a]<=barrier)))
    expected=t[trigger]*op.shape[1]+a[trigger]
    serial=times*op.shape[1]+assets
    np.testing.assert_array_equal(expected,np.sort(serial))

def audit(case,data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    z=np.load(T/(case+'.npz'))
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];credit=z['credit']
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:1],M) and n.shape==(N*91,1,4) and n.sum()==len(tr)
    mask=np.load(T/'lista_TR.npz')['mask']
    assert mask.all()
    ref=np.load('tmp204/'+case+'.npz')
    count=replication(z,ref)
    buys=np.zeros(N,int);sells=np.zeros(N,int)
    plans=np.load(T/'piani_TR.npz')['ids']
    rate=.01 if case=='P' else .05
    ns=nst=0;total=0.
    fi=months[0];L=len(dates)-fi
    starts=0;maxerr=0.;above10=above100=slots=0
    ratios={k:[] for k in VAR}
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
        units=holdings.copy()
        np.add.at(units,(k[stop]-fi,t[stop]),-q[stop])
        stops(units,fi,ii,lag,op,lo,pc,obs,dist,k[stop],a[stop])
        income=np.einsum('ij,ij->i',holdings[:-1],div[fi+1:,ii]).cumsum()
        assert np.max(abs(income-credit[j,b,s,fi+1:]))<1e-6
        price=np.einsum('ij,ij->i',holdings[:-1],op[fi+1:,ii])
        err=np.max(abs(np.r_[10000,cash[:-1]+income+price]-v[j,b,s,fi:]))
        assert err<1.e-6,(err,j,b,s)
        maxerr=max(err,maxerr)
        assert np.max(abs(p[j,b,s,[0,1,3]]-[len(f),sum(stop),sum(fees)]))<1e-6
        if s==0:
            pos,inverse=np.unique(k*vol.shape[1]+a,return_inverse=True)
            ratio=np.bincount(inverse,weights=abs(q))/vol.ravel()[pos]
            assert np.isfinite(ratio).all()
            counts=[len(pos),sum(ratio>.10+1.e-10),sum(ratio>1+1.e-10),float(ratio.max())]
            if j%91==90:
                volume_checks.append([case,VAR[j//91],*counts,day[pos[np.argmax(ratio)]//vol.shape[1]].date()])
                slots+=counts[0];above10+=counts[1];above100+=counts[2]
            else:
                ratios[VAR[j//91]].append(counts)
        if j%91==90:
            # Valore dei titoli dopo gli ordini di apertura e prima degli stop.
            invested=np.einsum('ij,ij->i',units[:-1],op[fi:-1,ii])
            net=v[j,b,s,fi:-1]-np.bincount(k[~stop]-fi,fees[~stop],minlength=L-1)
            exposures[(case,VAR[j//91],s)]=(invested/net,np.diff(v[j,b,s,fi:])/v[j,b,s,fi:-1],len(f),sum(q>0),sum(stop))
    for letter,items in ratios.items():
        assert len(items)==90
        values=np.array(items)
        volume_baskets.append([case,letter,*values[:,:3].sum(0).astype(int),sum(values[:,1]>0),sum(values[:,2]>0),np.median(values[:,3]),values[:,3].max()])
    print(case,starts,'max',maxerr,slots,above10,above100,flush=True)
    stats.append([case,n.size,starts,int(tr['stop'].sum()),maxerr,slots,above10,above100,ns,nst,total,count,*buys,*sells])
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
    z=np.load(T/f'D2_{area}.npz');ref=np.load(f'tmp204/D2_{area}.npz')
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
    assert mask.all()
    low=np.where(q['low_observed'],q['L'],np.nan)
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
            np.add.at(ht,(days,t[st]),-f['qty'][st])
            stops(ht,0,codes,s//2,op,low,pc,qobs,dist,days,syms)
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

def contrasts():
    # Differenze dirette tra varianti, rilevanza degli incrementi di rendimento.
    direct=pd.read_csv(O/'diretti.csv')
    mono=pd.read_csv(O/'concentrazione.csv')
    trials=[]
    for x in mono.itertuples():
        g,d,r=results[x.conto]
        c,v=map(VAR.index,[x.controllo,x.variante])
        ii=np.arange(91)+91*c;jj=np.arange(91)+91*v
        z=r[jj[-1],0]/r[ii[-1],0]
        ranked=np.sort(z)[::-1]
        z1=z.prod()/ranked[0]-1.
        z3=z.prod()/np.maximum(ranked[:3],1).prod()-1.
        np.testing.assert_allclose([z.prod()-1.,ranked[0]-1.,z1,z3],[x.totale,x.contributo,x.senzaTop,x.senzaTre],rtol=0.,atol=1.e-9)
        for t,label in enumerate(['base','costo','ritardo','congiunto']):
            dg=g[jj,0,t]-g[ii,0,t]
            q=direct.loc[(direct.conto==x.conto)&(direct.scenario==label)&(direct.variante==x.variante)&(direct.controllo==x.controllo)]
            assert len(q)==1
            q=q.iloc[0]
            vals=[dg[-1],np.median(dg[:-1]),sum(dg[:-1]>1.e-12),sum(dg[:-1]<-1.e-12),sum(abs(dg[:-1])<=1.e-12)]
            np.testing.assert_allclose(vals,[q.delta,q.mediana,q.migliori,q.peggiori,q.pari],rtol=0.,atol=1.e-9)
            trials.append([x.conto,label,x.controllo,x.variante,*vals,z1 if t==0 else np.nan,z3 if t==0 else np.nan])
    assert len(trials)==len(direct)==200
    pd.DataFrame(trials,columns='conto scenario controllo variante delta mediana migliori peggiori pari senzaPrimo senzaTre'.split()).to_csv(O/'audit_diretti.csv',index=False,float_format='%.12g')
    print('Confronti diretti verificati',len(trials),flush=True)

def preference():
    # Soglie complementari riferite al catalogo, controllo C nello stesso scenario base.
    table=pd.read_csv(O/'audit_soglie.csv').set_index(['conto','variante'])
    rows=[]
    for case,(g,d,r) in results.items():
        z=np.load(T/(case+'.npz'))
        nav=z['nav']
        if case.startswith('D2'):nav=nav[z['pointers']]
        v=nav[90::91,0,0,z['mesi'][24]:]
        vol=np.sqrt(252)*np.std((v[:,1:]-v[:,:-1])/v[:,:-1],axis=1,ddof=1)
        pre=table.loc[(case,'C')]
        for a,label in enumerate(VAR):
            current=table.loc[(case,label)] if label!='A' else None
            delta_vol=vol[a]-vol[1];delta_dd=d[91*a+90,0,0]-d[181,0,0]
            net=current.senza3 if label!='A' else 0.
            yes=bool(current.passaEconomico) if label!='A' else False
            ok=label in 'VST' and yes and delta_vol<0 and delta_dd<0 and net>pre.senza3
            rows.append([case,label,vol[a],delta_vol,delta_dd,net,net-pre.senza3,int(yes),int(ok)])
    pd.DataFrame(rows,columns='conto variante vol deltaVolC deltaCaloC senzaTreVsA deltaSenzaTreC passaBase preferibileAC'.split()).to_csv(O/'audit_preferenza.csv',index=False,float_format='%.12g')

def paired_paths():
    # L'effetto di una soglia diversa si osserva prima negli eseguiti e poi nel saldo.
    rows=[]
    for case,(g,d,r) in results.items():
        z=np.load(T/(case+'.npz'))
        date=pd.DatetimeIndex(z['dates']);first=z['mesi'][24]
        sizes=z['sizes'].reshape(-1,4)
        offsets=np.r_[0,sizes.ravel().cumsum()]
        fills=z['fills']
        ptr=z['pointers'][:,0] if case.startswith('D2') else np.arange(N*91)
        nav=z['nav'].reshape(len(sizes),4,-1)[ptr]
        def orders(j,s):
            i=4*ptr[j]+s
            return fills[offsets[i]:offsets[i+1]]
        for x,y in [('V','S'),('C','T')]:
            for s,scenario in enumerate(['base','costo','ritardo','congiunto']):
                onset=[];preerr=[];capital=[];changed_dd=[];delta=[];lower=[]
                for j in range(91):
                    a,b=91*VAR.index(x)+j,91*VAR.index(y)+j
                    oa,ob=orders(a,s),orders(b,s)
                    l=min(len(oa),len(ob))
                    diff=np.flatnonzero(oa[:l]!=ob[:l])
                    if diff.size==0 and len(oa)==len(ob):
                        k=-1
                    else:
                        v=diff[0] if len(diff) else l
                        k=min(int(t['day'][v]) for t in (oa,ob) if len(t)>v)
                        assert first<=k<len(date)-1
                    end=k+1 if k>=0 else len(date)
                    er=abs(nav[a,s,:end]-nav[b,s,:end]).max()
                    assert er<1.e-8,(case,x,y,j,s,er)
                    preerr.append(er)
                    onset.append(k);capital.append(abs(nav[a,s,-1]-nav[b,s,-1])>1.e-7)
                    changed_dd.append(abs(d[b,0,s]-d[a,0,s])>1.e-12)
                    lower.append(d[b,0,s]<d[a,0,s]-1.e-12)
                    delta.append(nav[b,s,-1]-nav[a,s,-1])
                for name,ids in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
                    k=[i for i in onset[ids] if i>=0]
                    steps=date[min(k)].date() if k else ''
                    rows.append([case,scenario,x,y,name,len(onset[ids]),len(k),steps,sum(capital[ids]),sum(changed_dd[ids]),sum(lower[ids]),np.median(delta[ids]),max(preerr[ids])])
    pd.DataFrame(rows,columns='conto scenario controllo variante gruppo n eseguitiDiversi primaDivergenza saldiDiversi caliDiversi caliRidotti medianaDeltaCapitale massimoErrorePrecedente'.split()).to_csv(O/'audit_percorsi.csv',index=False,float_format='%.12g')
    print('Percorsi appaiati verificati',len(rows),flush=True)

def gap_audit():
    rows=[]
    for case,(g,d,r) in results.items():
        for i,k in enumerate(['base','costo','ritardo','congiunto']):
            _,c,v,s,t=g[:,0,i].reshape(N,91)
            _,dc,dv,ds,dt=d[:,0,i].reshape(N,91)
            recovery=s-v;reduction=s-c;initial=c-v
            np.testing.assert_allclose(v-c,reduction-recovery,rtol=0.,atol=1.e-12)
            interaction=recovery-(c-t)
            np.testing.assert_allclose(interaction,reduction-(v-t),rtol=0.,atol=1.e-12)
            good=recovery[:-1]>1.e-12
            low=(ds-dv)[:-1]<=.01+1.e-12
            half=initial[-1]>0 and recovery[-1]>=.5*initial[-1]
            score=(ds-dv)[-1]<=.01+1.e-12 and sum(good)>=46 and half
            rows.append([case,k,initial[-1],recovery[-1],reduction[-1],(c-t)[-1],interaction[-1],recovery[-1]/initial[-1] if initial[-1]>0 else np.nan,ds[-1]-dv[-1],int(half),sum(good),sum(good&low),int(score),np.median(recovery[:-1]),np.median(reduction[:-1]),np.median(interaction[:-1])])
    pd.DataFrame(rows,columns='conto scenario CmenoV SmenoV SmenoC CmenoT interazione frazioneRecuperata caloSmenoV meta migliori miglioriConCaloAmmesso passaDiagnosi medianaSmenoV medianaSmenoC medianaInterazione'.split()).to_csv(O/'audit_recupero.csv',index=False,float_format='%.12g')

def intervals(sv=False):
    # Ricalcolo dalle variazioni mensili dirette dei saldi con gli stessi calendari del piano.
    table=pd.read_csv(O/('bande_sv.csv' if sv else 'bande.csv'))
    if sv:assert (table.variante=='S').all() and (table.riferimento=='V').all()
    nout=4 if sv else 16
    years=(day[-1]-day[months[0]]).days/365.2425
    mat=np.stack([results[k][2][:,0].reshape(N,91,34) for k in ['L','P']])
    raw=(mat.prod(-1)**(1/years))
    def changes(v):
        x=v[...,3:4,:]-v[...,2:3,:] if sv else v[...,1:,:]-v[...,:1,:]
        return np.stack((x[...,90],np.median(x[...,:90],axis=-1)),axis=-1).reshape(-1,nout)
    base_values=changes(raw)[0]
    for b in (3,6,12):
        h=table.loc[table.blocco==b]
        assert len(h)==nout
        generator=np.random.default_rng(20270101+b)
        start=generator.integers(0,34,size=(12000,int(np.ceil(34/b))))
        ids=np.column_stack([(start[:,i//b]+i%b)%34 for i in range(34)])
        draws=np.empty((12000,nout))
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
    stats=[];tests=[];results={};exposures={};volume_checks=[];volume_baskets=[]
    data=prices()
    for case in ['L','P']:
        results[case]=audit(case,data)
        compare(case)
    cols='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100 venditePenalizzate stopPenalizzati costoExtra eseguitiACVIdentici'.split()
    for k,names in [('acquisti',VAR),('venditeFuori',VAR)]:
        cols.extend(k+letter for letter in names)
    pd.DataFrame(stats,columns=cols).to_csv(O/'audit.csv',index=False,float_format='%.12g')
    pd.DataFrame(volume_checks,columns='conto variante casiTitoloSeduta oltre10 oltre100 rapportoMassimo dataMassimo'.split()).to_csv(O/'audit_volumi.csv',index=False,float_format='%.12g')
    pd.DataFrame(volume_baskets,columns='conto variante casiTitoloSeduta oltre10 oltre100 panieriOltre10 panieriOltre100 medianaMassimi massimo'.split()).to_csv(O/'audit_volumi_panieri.csv',index=False,float_format='%.12g')
    cuts(data)
    rs=[fractions(m) for m in AREAS]
    pd.DataFrame(tests,columns='conto variante modello riferimento CAGR_A CAGR delta deltaCosto deltaRitardo deltaCongiunto rischioAggiuntoMax senza3 superiori medianaDelta passaSingoli passaEconomico'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
    pd.DataFrame(rs,columns='area contiDistinti eseguiti contiVerificati eseguitiVerificati maxErroreNAV eseguitiACVIdentici'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
    crosscheck()
    contrasts()
    preference()
    paired_paths()
    matched()
    intervals()
    intervals(True)
    gap_audit()

