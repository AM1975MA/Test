"""Verifica indipendente ET202A. Da lab eseguire python et202/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp202'),Path('et202/out')
M=['UNICA','UO','X']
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


def masks(area):
    q=np.load(f'tmp/prices_{area}.npz')
    d=pd.DatetimeIndex(q['dates'])
    saved=np.load(T/f'lista_{area}.npz')
    np.testing.assert_array_equal(saved['dates'],d.values)
    np.testing.assert_array_equal(saved['tickers'],q['tickers'][:-2])
    np.testing.assert_array_equal(q['calendar'][-len(d):],d.values)
    n=len(saved['tickers'])
    close=pd.DataFrame(q['close'][-len(d):],index=d)
    close=close.where((close>0)&q['low_observed'][:,:n]&np.isfinite(close))
    # I gruppi settimanali sono costruiti dalla data del lunedì, senza osservare la fine settimana.
    monday=d-pd.to_timedelta(d.weekday,unit='D')
    ix=np.flatnonzero((d>='2023')&~monday.duplicated()&(d<d[-1]))
    checks=ix[d[ix]>='2024']
    np.testing.assert_array_equal(checks,saved['ks'])
    mask=saved['mask']
    assert mask[0].all() and mask[:,:checks[0]].all() and (mask[2]<=mask[1]).all()
    qual=np.zeros(n,bool)
    active=np.zeros(n,bool)
    run=np.zeros(n,int)
    ever=np.zeros((2,n),bool)
    prev=ever.copy()
    entered=saved['entra'];left=saved['esce'];reentry=saved['rientra']
    j=0
    z=saved['z'];state=saved['stato'];weak=saved['debole'];susp=saved['sospesa']
    for k in ix:
        w=close.iloc[k-64:k]
        assert len(w)==64 and w.index[-1]<d[k]
        logs=np.log(w)
        delta=logs.diff()
        std=delta.std(ddof=1)
        good=(w.count()>=60)&(delta.count()>=55)&(std>0)&(w.iloc[[-1,-6,-22,-64]].count()==4)
        scores=np.stack([((logs.iloc[-1]-logs.iloc[-1-h])/std.where(good)/np.sqrt(h)).values for h in (5,21,63)])
        count=w.count(axis=1)
        pause=count.iloc[-1]*2 < count.iloc[-21:-1].median()
        if not pause:
            qual=good.to_numpy()
            enter=(scores>=np.array([1.5,1.,1.])[:,None]).any(axis=0)
            run=np.where(qual&active&(scores<.5).all(axis=0),run+1,0)
            active=(active|enter)&qual&(run<2)
        now=np.stack([qual,active])
        newly=now&~prev
        exit_now=prev&~now
        returning=newly&ever
        ever|=now
        prev=now
        if k<checks[0]:continue
        np.testing.assert_array_equal(entered[j],newly)
        np.testing.assert_array_equal(left[j],exit_now)
        np.testing.assert_array_equal(reentry[j],returning)
        assert pause==susp[j]
        np.testing.assert_allclose(scores,z[j],rtol=0,atol=1.e-10,equal_nan=True)
        np.testing.assert_array_equal(state[j],np.stack([qual,active]))
        np.testing.assert_array_equal(weak[j],active&(run==1))
        end=checks[j+1] if j+1<len(checks) else len(d)
        permitted=state[j] if not pause else np.zeros((2,n),bool)
        assert np.all(mask[1:,k:end]==permitted[:,None,:])
        j+=1
    assert j==len(checks)
    print(area,j,'letture verificate',flush=True)
    return [area,n,len(ix)-j,j,int(susp.sum()),n*j,len(d)-1-checks[0],int(mask[1,checks].sum()),int(mask[2,checks].sum())]

def prices():
    # Ultimo prezzo osservato, senza retropropagazione di una quotazione successiva.
    raw=np.load('tmp201/olc.npz')
    op,lo,pc,obs,dist=[src[k] for k in ['O','L','PC','observed','dist']]
    div,cap,vol=np.zeros_like(op),np.zeros_like(op),np.zeros_like(op)
    ids=raw['ids']
    series=raw['raw']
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
    assert np.array_equal(z['models'][:3],M) and n.shape==(273,3,4) and n.sum()==len(tr)
    mask=np.load(T/'lista_TR.npz')['mask']
    ref=np.load('tmp201/'+case+'.npz')
    for key in ['sizes','nav','azioni','credit']:
        np.testing.assert_array_equal(z[key][:91],ref[key][:91])
    count=n[:91].sum()
    np.testing.assert_array_equal(tr[:count],ref['fills'][:count])
    buys=np.zeros(3,int);sells=np.zeros(3,int);lost=np.zeros(3,int);kept=np.zeros(3,int)
    plans=np.load('tmp201/piani_TR.npz')['ids'][:91]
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
        chosen=plans[j%91,4 if b==2 else 0,k-lag]
        assert np.all((q<0)|(chosen==a[:,None]).any(axis=1)),(case,j,b,s,k[(q>0)&~(chosen==a[:,None]).any(axis=1)])

        assert np.all(q<=np.floor(cap[k,a]*rate))
        lim=pc[k,a]*(1-(.055 if b in [0,1] else dist[k-lag,a]))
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
        if s==0 and j%91==90:
            pos,inverse=np.unique(k*vol.shape[1]+a,return_inverse=True)
            ratio=np.bincount(inverse,weights=abs(q))/vol.ravel()[pos]
            assert np.isfinite(ratio).all()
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
    for num,name in [(1,'Q'),(2,'D')]:
        for b in range(3):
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
        for j,name in enumerate('AQD'):
            run=y.j.to_numpy(int)//91==j
            veto=run&~permitted
            lost=np.minimum(y.richiesti.to_numpy(),lim[k,a])
            rows.append([case,name,int(run.sum()),int((run&(y.limite==0)).sum()),float(folded[91*j:91*(j+1)].sum()),int(veto.sum()),int((veto&(lost>0)).sum()),float((lost[veto]*op[k[veto],a[veto]]).sum())])
    pd.DataFrame(rows,columns='caso variante tagli azzerati controvaloreRidotto fuoriLista fuoriListaConCapienza importoConCapienza'.split()).to_csv(O/'audit_tagli.csv',index=False,float_format='%.12g')

def fractions(area):
    z=np.load(T/f'D2_{area}.npz');ref=np.load(f'tmp201/D2_{area}.npz')
    np.testing.assert_array_equal(z['y'][:91],ref['y'][:91])
    q=np.load(f'tmp/prices_{area}.npz')
    np.testing.assert_array_equal(q['dates'],z['dates'])
    size=z['sizes'];ptr=z['pointers'];tr=z['fills'];nav=z['nav']
    assert size.sum()==len(tr) and size.shape==(ptr.max()+1,4) and len(np.unique(ptr))==len(size)
    assert ptr.shape==(273,3)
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

    # Controllo contabile a campione, un conto per catalogo e per blocco ET195,
    # ciascuno nelle tre varianti, tre strategie e quattro scenari.
    ixs=np.unique(ptr.reshape(3,91,3)[:,[0,30,60,90]])
    mask=np.load(T/f'lista_{area}.npz')['mask']
    op=q['O'];start=size.ravel().cumsum().reshape(size.shape)-size
    # Controllo dell’ammissibilità per tutti gli acquisti D2, inclusi gli indici condivisi.
    orig=original(area)
    plans=np.load(f'tmp201/piani_{area}.npz')['ids'][:91]
    for j,b in np.ndindex(ptr.shape):
        i=ptr[j,b]
        for s in range(4):
            k=start[i,s];f=tr[k:k+size[i,s]]
            buy=f[f['qty']>0]
            ix=buy['day'].astype(int);v=buy['id'].astype(int)
            assert orig[j%91,v].all() and mask[j//91,ix,v].all()
            assert (plans[j%91,4 if b==2 else 0,ix-s//2]==v[:,None]).any(axis=1).all()
    err=0.;nf=0
    for i in ixs:
        for s in range(4):
            k=start[i,s];f=tr[k:k+size[i,s]]
            nf+=len(f)
            ix=f['day'].astype(int);v=f['id'].astype(int)
            cash=10000-np.bincount(ix,f['price']*f['qty']+f['fee'],minlength=len(op)).cumsum()
            codes,t=np.unique(v,return_inverse=True)
            steps=np.zeros((len(op),len(codes)))
            np.add.at(steps,(ix,t),f['qty'])
            value=np.einsum('ij,ij->i',steps.cumsum(0)[:-1],op[1:,codes])
            err=max(err,abs(value+cash[:-1]-nav[i,s,1:]).max())
    assert err<1.e-6
    print('D2',area,'campione',len(ixs)*4,'errore',err,flush=True)
    return [area,size.size,len(tr),len(ixs)*4,nf,err]



if __name__=='__main__':
    if '--conti' not in sys.argv:
        rows=[masks(m) for m in AREAS]
        pd.DataFrame(rows,columns='area etf lettureIniziali letture sospese tickerSettimane sedute Q D'.split()).to_csv(O/'audit_maschere.csv',index=False)
    if '--liste' not in sys.argv:
        stats=[];tests=[];results={}
        data=prices()
        for case in ['L','P']:
            results[case]=audit(case,data)
            compare(case)
        pd.DataFrame(stats,columns='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100 venditePenalizzate stopPenalizzati costoExtra eseguitiAIdentici acquistiA acquistiQ acquistiD venditeFuoriA venditeFuoriQ venditeFuoriD esclusioniDetenutiQ esclusioniDetenutiD ancoraInPortafoglioQ ancoraInPortafoglioD'.split()).to_csv(O/'audit.csv',index=False,float_format='%.12g')
        cuts(data)
        rs=[fractions(m) for m in AREAS]
        pd.DataFrame(tests,columns='conto variante modello riferimento CAGR_A CAGR delta deltaCosto deltaRitardo deltaCongiunto rischioAggiuntoMax senza3 superiori medianaDelta passaSingoli passaEconomico'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
        pd.DataFrame(rs,columns='area contiDistinti eseguiti contiCampione eseguitiCampione maxErroreNAV'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
