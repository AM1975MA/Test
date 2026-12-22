"""Verifica indipendente ET200. Eseguire da lab con python et200/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp200'),Path('et200/out')
M=['UNICA','UO','X']
src=np.load('tmp/prices_TR.npz'); dates=src['dates']; day=pd.DatetimeIndex(dates)
orig=np.load('tmp192/piani_TR.npz')
months=np.flatnonzero((day>='2024') & (day.month!=np.roll(day.month,1)))
assert len(months)==35 and np.array_equal(months,orig['mesi'][24:])
active=orig['ix'][np.searchsorted(orig['ix'],months[:-1])]
family=pd.read_csv('tmp/families_TR.csv')
base=np.vstack((np.ones(len(family),bool),np.load('tmp/mask_TR.npy')))[orig['r']]
assert base[-1].all() and len(base)==91 and np.array_equal(family.ticker,src['tickers'][:-2])
def prices():
    # Ultimo prezzo osservato, senza retropropagazione di una quotazione successiva.
    raw=np.load(T/'olc.npz')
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
        cap[20:,j]=np.floor(.05*np.median(np.lib.stride_tricks.sliding_window_view(np.where(ok,v,0),20,axis=0)[:-1],axis=2))

    return op,lo,pc,obs,dist,div,cap,vol,ids

def audit(case,data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    z=np.load(T/(case+'.npz'))
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];credit=z['credit']
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:3],M) and n.shape==(455,3,4) and n.sum()==len(tr)
    ref=np.load('tmp198/'+case+'.npz')
    for key in ['sizes','nav','azioni','credit']:
        np.testing.assert_array_equal(z[key][:91],ref[key])
    np.testing.assert_array_equal(tr[:n[:91].sum()],ref['fills'])
    fi=months[0];L=len(dates)-fi
    starts=0;bad=0;maxerr=0.;above10=above100=slots=0
    for j,b,s in np.ndindex(n.shape):
        f=tr[starts:starts+n[j,b,s]];starts+=len(f)
        k=f['day'].astype(int);a=f['id'].astype(int);q=np.rint(f['qty']);stop=f['stop']==1;lag=s//2
        assert np.all(np.abs(q-f['qty'])<1.e-8) and np.all(q!=0) and np.all(q[stop]<0) and np.all(obs[k,a]) and np.isin(a,ids).all()
        assert k.min()>=fi and k.max()<len(dates)-1 and np.all(np.diff(k*3+np.where(stop,2,(q>0).astype(int)))>=0)
        assert base[j%91,a].all()
        if case[0]!='A': assert np.all(q<=cap[k,a])
        lim=pc[k,a]*(1-(.055 if b in [0,1] else dist[k-lag,a]))
        expected=op[k,a]
        assert np.all((~stop)|(expected<=lim)|((lo[k,a]>0)&(lo[k,a]<=lim)))
        expected[stop]=np.minimum(lim[stop],expected[stop])*(.998 if s==3 else .999)
        fees=1+abs(q*expected)*(.003 if s%2 else .0015)
        assert np.max(abs(fees-f['fee']))<1e-8 and np.max(abs(expected-f['price']))<1e-8
        flows=q*expected+fees
        assert np.min(10000-np.cumsum(flows)-.05*np.maximum(q*expected,0))>-1e-6
        cash=10000-np.bincount(k-fi,weights=flows,minlength=L).cumsum()
        ii,t=np.unique(a,return_inverse=True)
        holdings=np.zeros((L,len(ii)))
        np.add.at(holdings,(k-fi,t),q);holdings=holdings.cumsum(0)
        assert holdings.min()>=0 and np.all(holdings[k[stop]-fi,t[stop]]==0) and np.all((holdings!=0).sum(1)<=2)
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
    stats.append([case,n.size,starts,int(tr['stop'].sum()),maxerr,slots,above10,above100])
    x=v[...,fi:]
    g=(x[...,-1]/10000)**(365.2425/(day[-1]-day[fi]).days)-1
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)
    r=v[:,:,0,months[1:]]/v[:,:,0,months[:-1]]
    return g,risk,r


def compare(case):
    a=results[case]
    for num,name in enumerate('BCDE',1):
        for group,i in [('catalogo',np.array([90])),('panieri',np.arange(90))]:
            g,d,r=[x[i+91*num] for x in a];h,e,s=[x[i] for x in a]
            for b in range(3):
                excess=g[:,b]-h[:,b]
                dd=d[:,b]-e[:,b]
                rel=np.sort(r[:,b]/s[:,b],axis=1)
                reverse=rel[:,3:].prod(axis=1)-1
                rel[:,-3:]=np.minimum(rel[:,-3:],1.)
                without3=rel.prod(axis=1)-1
                arr=np.c_[excess[:,0],excess[:,1:].min(1),dd.max(1),without3]
                ok=lambda t:(t[...,0]>=.01-1e-12)&(t[...,1]>=-1e-12)&(t[...,2]<=.01+1e-12)&(t[...,3]>1e-12)
                med=np.median(arr,axis=0)
                tests.append([case,name,M[b],group,len(arr),np.median(g[:,b,0]),np.median(d[:,b,0]),*med,ok(med),np.sum(excess[:,0]>1e-12),sum(ok(arr)),np.median(reverse)])

def orders(area):
    from select182 import ranks
    family=pd.read_csv(f'tmp/families_{area}.csv')
    names=pd.Index(family.ticker);fam=family.family.to_numpy()
    z=np.load(f'tmp198/adattivo_{area}.npz');mask=z['mask'];score=z['score'];count=z['count']
    assert fam.min()==0 and len(np.unique(fam))==max(fam)+1
    ranked=ranks(area,fam,names)
    q=np.load(f'tmp/prices_{area}.npz');d=pd.DatetimeIndex(q['dates']);op=q['O'];obs=q['observed']
    assert np.array_equal(names,q['tickers'][:-2])
    ix=np.flatnonzero(d.month!=np.roll(d.month,1))
    assert np.array_equal(d[ix[-35:-1]].to_numpy(),z['dates'])
    assert mask.shape==(92,34,len(fam)) and mask[0].all()
    # Controllo dei punteggi per prefissi, con i soli esiti chiusi prima della decisione.
    prod=np.full((len(ix)-1,max(fam)+1),np.nan)
    w0=np.load(T/f'ordine_{area}.npz')
    B=w0['p'];seq=w0['order']
    assert B.shape==(34,len(fam)) and seq.shape==(3,34,len(fam))
    eligible=np.zeros_like(B,dtype=bool)
    expected=np.zeros_like(B)+.5
    output=[]
    for t,k in enumerate(ix[:-1]):
        key=d[k].strftime('%Y-%m')
        r=ranked[key]
        j=r[~pd.Index(fam[r]).duplicated()]
        f=fam[j]
        if t>=len(ix)-35:
            h=t-(len(ix)-35)
            mature=np.where(ix[:t]+20<k)[0]
            vals=prod[mature]
            w=(.5**((t-mature)/12))[:,None]
            sizes=np.isfinite(vals).sum(0)
            s=np.nansum(vals*w,axis=0)/(12+(np.isfinite(vals)*w).sum(0))
            np.testing.assert_array_equal(sizes,count[h])
            np.testing.assert_allclose(s,score[h],rtol=0,atol=2e-12)
            pool=sorted(f[sizes[f]>=12],key=lambda v:(s[v],v))
            cut=set(pool[:len(pool)//5])
            assert np.array_equal(~mask[1,h],np.isin(fam,list(cut)))
            percentile=(pd.Series(score[h,pool],index=pool).rank(method='average')-.5)/len(pool)
            eligible[h]=np.isin(fam,pool)
            expected[h]=percentile.reindex(fam).fillna(.5).values
            np.testing.assert_allclose(expected[h,eligible[h]],B[h,eligible[h]],atol=1.e-12,rtol=0.)
            # B scorre i vicini e non riutilizza un elemento già scambiato.
            a=list(range(len(f)));b=[];u=0
            while u<len(f):
                if u+1<len(f) and f[u] in percentile and f[u+1] in percentile and percentile[f[u]]<percentile[f[u+1]]:
                    b.extend([u+1,u]);u+=2
                else:b.append(u);u+=1
            c=sorted(a,key=lambda i:i+5*max(0.,1.-2*expected[h,j[i]]))
            for v,ordering in enumerate((a,b,c)):
                rr=pd.Series(np.arange(len(f)),index=f[ordering])
                mapped=rr.reindex(fam).fillna(-1).to_numpy()
                np.testing.assert_array_equal(seq[v,h],mapped)
                picks=j[ordering]
                valid=obs[k,picks]&obs[k+20,picks]
                ret=op[k+20,picks[valid]]/op[k,picks[valid]]-1
                ic=-np.corrcoef(np.arange(len(ret)),pd.Series(ret).rank())[0,1]
                extra=ret[:valid[:10].sum()].mean()-np.median(ret)
                output.append([area,key,'ABC'[v],len(f),len(pool),int(np.sum(np.array(ordering)!=a)),len(set(a[:10])-set(ordering[:10])),ic,extra])
        valid=obs[k,j]&obs[k+20,j]
        y=op[k+20,j[valid]]/op[k,j[valid]]-1
        ranked_y=pd.Series(y).rank(method='average').to_numpy()
        left=1-(2*np.arange(len(j))+1)/len(j)
        right=(2*ranked_y-1)/len(y)-1
        prod[t,f[valid]]=left[valid]*right
    print('Ordini di rango verificati',area,len(output),flush=True)
    return expected,~mask[1],output

def plans(area,confidence,weak):
    # Ricostruzione delle finestre di obiettivo per codice. Cambiare colonna non
    # crea una nuova entrata se il peso rimane strettamente positivo.
    old=np.load(f'tmp192/piani_{area}.npz');new=np.load(T/f'piani_{area}.npz')
    q=np.load(f'tmp/prices_{area}.npz')
    days=pd.DatetimeIndex(q['dates']);length=len(days)
    close=q['close'][-length:]
    available=q['low_observed'][:,:close.shape[1]]&np.isfinite(close)&(close>0)
    confirm=np.zeros_like(available)
    confirm[22:]=available[21:-1]&available[:-22]&(close[21:-1]>close[:-22])
    events=old['ix'];clock=pd.read_csv(f'et186/out/calendario_{area}.csv')
    review=np.isin(np.arange(length),np.union1d(events,clock.k))
    stamp=np.load(f'tmp198/adattivo_{area}.npz')['dates']
    month=stamp.searchsorted(days[events],side='right')-1
    m=month[events.searchsorted(np.arange(length),side='right')-1]
    m[:events[0]]=-1
    first=np.flatnonzero(m>=0)[0];assert m[-1]==33
    cash=close.shape[1]
    p=np.column_stack((confidence,np.full(34,.5)))
    bad=np.column_stack((weak,np.zeros(34,bool)))
    ids=new['ids'];weights=new['w'];alerts=new['alert'];modes=new['mode']
    assert np.array_equal(new['ix'],events)
    refid=old['ids'];refw=old['w'];refm=old['mode']
    rows=[]
    for b in [0,4]:
        target=refid[:,b];value=refw[:,b]
        assert np.array_equal(target,ids[:91,b]) and np.array_equal(value,weights[:91,b])
        assert np.array_equal(refm[:,b],modes[:91,b])
        for z in [3,4]:
            sl=slice(91*z,91*(z+1))
            np.testing.assert_array_equal(target,ids[sl,b])
            np.testing.assert_array_equal(alerts[sl],old['alert'])
            np.testing.assert_array_equal(refm[:,b],modes[sl,b])
        expected=value.copy()
        confidence_day=p[m[first:,None],target[:,first:]]
        expected[:,first:]*=1-.25*np.maximum(0.,1.-2*confidence_day)
        expected[:,-1]=value[:,-1]
        assert np.all(expected>=.75*value)
        np.testing.assert_allclose(expected,weights[273:364,b],rtol=0,atol=1.e-13)
        gated=value.copy()
        for i in range(len(target)):
            inst=target[i];w=value[i]
            positive=(inst!=cash)&(w>0)
            for x in np.unique(inst[first:][positive[first:]]):
                on=(positive&(inst==x)).any(1)
                changes=np.flatnonzero(np.diff(np.r_[False,on,False].astype(int)))
                for a,c in zip(changes[::2],changes[1::2]):
                    if a<first or not bad[m[a],x]:continue
                    span=np.arange(a,c)
                    passes=(review[span]|(span==a)) & (confirm[span,x]|~bad[m[span],x])
                    stop=span[passes][0] if passes.any() else c
                    gated[i,a:stop][inst[a:stop]==x]=0.
        gated[:,-1]=value[:,-1]
        observed=weights[364:,b]
        if not np.all(abs(observed-gated)<1e-12):
            i,k,j=np.argwhere(abs(observed-gated)>1e-12)[0]
            print('Discrepanza E',area,b,i,k,days[k],target[i,k,j],value[i,k,j],gated[i,k,j],observed[i,k,j],np.sum(abs(observed-gated)>1e-12),flush=True)
        np.testing.assert_allclose(gated,observed,rtol=0,atol=1e-13)
        for group,sl in [('catalogo',slice(90,91)),('panieri',slice(90))]:
            for z,name in enumerate('ABCDE'):
                y=ids[91*z:91*(z+1),b][sl,first:-1]
                v=weights[91*z:91*(z+1),b][sl,first:-1]
                baseline=target[sl,first:-1];u=value[sl,first:-1]
                changed=(np.sort(y,axis=2)!=np.sort(baseline,axis=2)).any(2)
                rows.append([area,'UNICA/UO' if b==0 else 'X',group,name,changed.size,int(changed.sum()),int((abs(v-u)>1e-12).any(2).sum()),float((u-v).sum(2).mean())])
    print('Obiettivi D ed E',area,'verificati',flush=True)
    return rows

def check_plans():
    hist=[];plan=[]
    for area in ['TR','EU','USA']:
        p,bad,z=orders(area)
        hist.extend(z)
        plan.extend(plans(area,p,bad))
    hist=pd.DataFrame(hist,columns='area mese filtro famiglie mature spostate ricambio IC extra10'.split())
    ref=pd.read_csv(T/'segnale_mesi.csv')
    ref['mese']=ref.data.str[:7]
    linked=hist.merge(ref,on=['area','mese','filtro'],validate='one_to_one')
    assert len(linked)==306
    for a,b in [('famiglie_x','famiglie_y'),('spostate','famiglie_spostate'),('ricambio','top10_cambiati'),('IC_x','IC_y'),('extra10_x','extra10_y')]:
        np.testing.assert_allclose(linked[a],linked[b],atol=1.e-10,rtol=0)
    hist.groupby(['area','filtro']).agg(mesi=('mese','count'),spostate=('spostate','sum'),ricambio=('ricambio','sum'),IC=('IC','mean'),extra10=('extra10','mean')).to_csv(O/'audit_ordine.csv',float_format='%.12g')
    pd.DataFrame(plan,columns='area modello gruppo variante sedute seduteConCoppiaDiversa seduteConPesiDiversi deltaCassaMedia'.split()).to_csv(O/'audit_piani.csv',index=False,float_format='%.12g')

def cuts(data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    logs=pd.read_csv(T/'tagli.csv',float_precision='round_trip')
    assert set(logs.caso)=={'L'}
    rows=[]
    for case,y in logs.groupby('caso'):
        z=np.load(T/(case+'.npz'))
        lim=cap

        k,a=y.seduta.to_numpy(int),y.id.to_numpy(int)
        assert np.all(lim[k,a]==y.limite) and np.all(op[k,a]==y.prezzo) and np.all(y.richiesti>y.limite)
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
        rows.append([case,len(y),int((y.limite==0).sum()),folded.sum()])
    pd.DataFrame(rows,columns='caso tagli azzerati controvaloreRidotto'.split()).to_csv(O/'audit_tagli.csv',index=False,float_format='%.12g')

def fractions(area):
    z=np.load(T/f'D2_{area}.npz');ref=np.load(f'tmp195/conti_{area}.npz')
    np.testing.assert_array_equal(z['y'][:91],ref['y'][0,:,:3])
    q=np.load(f'tmp/prices_{area}.npz')
    np.testing.assert_array_equal(q['dates'],z['dates'])
    size=z['sizes'];ptr=z['pointers'];tr=z['fills'];nav=z['nav']
    assert size.sum()==len(tr) and size.shape==(ptr.max()+1,4) and len(np.unique(ptr))==len(size)
    assert np.array_equal(nav[ptr[:91][90]],nav[ptr[181]]) and np.array_equal(nav[ptr[90]],nav[ptr[272]])
    assert (nav[:,:,0]==10000).all() and (nav>0).all()
    mo=z['mesi'][24:];dt=pd.DatetimeIndex(z['dates']);years=(dt[mo[-1]]-dt[mo[0]]).days/365.2425
    x=nav[...,mo[0]:]
    g=((x[...,-1]/x[...,0])**(1/years)-1)[ptr]
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)[ptr]
    r=(nav[:,0,mo[1:]]/nav[:,0,mo[:-1]])[ptr]
    results['D2_'+area]=g,risk,r
    compare('D2_'+area)

    # Controllo contabile a campione, un conto per catalogo e per blocco ET195,
    # ciascuno nelle cinque varianti, tre strategie e quattro scenari.
    ixs=np.unique(ptr.reshape(5,91,3)[:,[0,30,60,90]])
    op=q['O'];start=size.ravel().cumsum().reshape(size.shape)-size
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
    sys.path.insert(0,'et182')
    if '--conti' not in sys.argv:check_plans()
    if '--piani' not in sys.argv:
        stats=[];tests=[];results={}
        data=prices()
        for case in ['L','A']:
            results[case]=audit(case,data)
            compare(case)
        cuts(data)
        pd.DataFrame(stats,columns='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100'.split()).to_csv(O/'audit.csv',index=False,float_format='%.12g')
        rs=[fractions(m) for m in ['TR','EU','USA']]
        pd.DataFrame(tests,columns='conto variante modello gruppo n CAGR DD delta stressPeggiore rischioAggiunto senza3 passaMediane superiori passaSingoli senzaTrePeggiori'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
        pd.DataFrame(rs,columns='area contiDistinti eseguiti contiCampione eseguitiCampione maxErroreNAV'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
