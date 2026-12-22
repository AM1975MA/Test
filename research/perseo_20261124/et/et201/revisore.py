"""Verifica indipendente ET201. Da lab eseguire python et201/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp201'),Path('et201/out')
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
    q=np.load(f'tmp/prices_{area}.npz');d=pd.DatetimeIndex(q['dates'])
    reduced=np.load(T/f'riduzione_{area}.npz')
    n=len(q['tickers'])-2;names=pd.Index(q['tickers'][:n])
    mo=np.flatnonzero((d>='2024-01-01')&(d<'2026-11-01')&~d.to_period('M').duplicated())
    assert len(mo)==34 and np.array_equal(reduced['dates'],d[mo].values)
    a=original(area)
    f=Path('inputs/Perseo_F29')
    rank=pd.concat([pd.read_csv(x) for x in sorted((f/'frozen/project/u76/results'/area).glob('CANDIDATI_*.csv.gz'))])
    assert (rank.known<rank.date).all() and (rank.score_date<rank.date).all()
    if area=='EU':
        local=pd.read_csv(f/'results/calendar_eu.csv.gz')
        assert (local.last_local_session<local.date).all()
        rank=pd.concat([local,rank[~rank.date.isin(local.date)]])
    rank=rank.loc[rank.eligible & rank['rank'].notna() & rank.ticker.isin(names)].sort_values(['date','rank','ticker'])
    order=reduced['rankings'];lead=reduced['leaders'];mask=reduced['mask']
    assert np.all(mask[:91]==a[:,None,:]) and np.all(mask[91:182]<=a[:,None,:]) and np.all(mask[182:]<=a[:,None,:])
    assert np.array_equal(mask[91:182].sum(-1),mask[182:].sum(-1))
    close=q['close'][-len(d):];valid=q['low_observed'][:,:n]&(close>0)
    op=q['O'];seen=q['observed']
    rows=[];sample_dates=[3,12,25,32]
    for t,k in enumerate(mo):
        date=d[k].strftime('%Y-%m-%d')
        r=names.get_indexer(rank[rank.date==date].ticker)
        assert np.all(r>=0) and np.array_equal(order[t,r],np.arange(len(r))) and len(r)==(order[t]>=0).sum()
        assert np.array_equal(lead[t]>=0,order[t]>=0)
        if t in sample_dates:
            # Estremi osservati. Correlazione per coppia calcolata con pandas.
            v=pd.DataFrame(close[k-127:k],columns=names).where(valid[k-127:k])
            corr=np.log(v.iloc[:,r]).diff().corr(min_periods=110).values
            free=np.ones(len(r),bool);check=np.full(n,-1)
            for i,code in enumerate(r):
                if not free[i]:continue
                assigned=free&(corr[i]>=.95)
                assigned[i]=True
                check[r[assigned]]=code
                free[assigned]=False
            np.testing.assert_array_equal(check,lead[t])
        # Tutte le date. Scelta per gruppo dopo intersezione.
        alt=np.repeat(a[None],2,axis=0)
        for group in np.unique(lead[t,r]):
            ordinals=r[lead[t,r]==group]
            assert len(ordinals) and group==ordinals[0]
            if len(ordinals)==1:continue
            for j in range(len(a)):
                members=ordinals[a[j,ordinals]]
                if len(members)<2:continue
                alt[0,j,members[1:]]=False
                alt[1,j,members]=False
                alt[1,j,members[(len(members)-1)//2]]=True
        np.testing.assert_array_equal(alt.reshape(182,n),mask[91:,t])
        source_ok=seen[k,r]&seen[k+20,r]
        returns=pd.Series(np.where(source_ok,op[k+20,r]/op[k,r]-1,np.nan))
        med=returns.median()
        for g,model in enumerate('AHM'):
            idx=np.flatnonzero(mask[90+91*g,t,r]);x=returns.iloc[idx]
            ic=-np.corrcoef(x.dropna().rank(),np.arange(x.notna().sum()))[0,1]
            rows.append([area,date,model,len(x),int(t in sample_dates),ic,x.iloc[:10].mean()-med,int(returns.idxmax() not in idx)])
    print('Maschere e segnale',area,'verificati',flush=True)
    return rows

def signals():
    a=pd.DataFrame([x for m in AREAS for x in masks(m)],columns='area data filtro classificati ricalcoloRho IC extra10 prima_persa'.split())
    ref=pd.read_csv(T/'rumore_mesi.csv')
    twin=a.merge(ref,on=['area','data','filtro'],validate='one_to_one')
    assert len(twin)==306
    for name in ['classificati','IC','extra10','prima_persa']:
        np.testing.assert_allclose(twin[name+'_x'],twin[name+'_y'],rtol=0,atol=1.e-10)
    b=a.groupby(['area','filtro']).agg(mesi=('data','size'),ricalcoloRho=('ricalcoloRho','sum'),classificati=('classificati','mean'),IC=('IC','mean'),dev=('IC','std'),extra10=('extra10','mean'),prima_persa=('prima_persa','sum'))
    b['IR_IC']=b.IC/b.dev
    b.to_csv(O/'audit_maschere.csv',float_format='%.12g')

def plans():
    rows=[]
    for area in AREAS:
        m=np.load(T/f'riduzione_{area}.npz')
        p=np.load(T/f'piani_{area}.npz')
        q=np.load(f'tmp/prices_{area}.npz')
        ref=np.load(f'tmp192/piani_{area}.npz')
        ix=p['ix'];t=m['dates'].searchsorted(q['dates'][ix],side='right')-1
        e=ix[t>=0];clock=t[t>=0]
        mask=m['mask'];n=mask.shape[-1]
        ids=p['ids'];w=p['w'];mode=p['mode']
        for k in (0,4):
            for x,key in [(ids,'ids'),(w,'w'),(mode,'mode')]:
                np.testing.assert_array_equal(x[:91,k],ref[key][:,k])
                for i in [1,2]:np.testing.assert_array_equal(x[91*i:91*i+91,k,:e[0]],x[:91,k,:e[0]])
            pair=ids[:,k][:,e]
            a,b,c=np.where(pair<n)
            assert np.all(mask[a,clock[b],pair[a,b,c]])
            np.testing.assert_array_equal(p['alert'][:91],ref['alert'])
            for h,name in enumerate('AHM'):
                for label,start,stop in [('catalogo',90,91),('panieri',0,90)]:
                    a0=pair[start:stop]
                    a1=pair[start+91*h:stop+91*h]
                    changes=(np.sort(a0,axis=2)!=np.sort(a1,axis=2)).any(2)
                    rows.append([area,'UNICA/UO' if k==0 else 'X',name,label,changes.size,changes.sum(),changes.any(1).sum()])
    pd.DataFrame(rows,columns='area modello variante gruppo piani coppieDiverse panieriConCambio'.split()).to_csv(O/'audit_piani.csv',index=False)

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
        cap[20:,j]=np.median(np.lib.stride_tricks.sliding_window_view(np.where(ok,v,0),20,axis=0)[:-1],axis=2)

    return op,lo,pc,obs,dist,div,cap,vol,ids

def audit(case,data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    z=np.load(T/(case+'.npz'))
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];credit=z['credit']
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:3],M) and n.shape==(273,3,4) and n.sum()==len(tr)
    if case=="L":
        ref=np.load("tmp198/L.npz")
        for key in ['sizes','nav','azioni','credit']:
            np.testing.assert_array_equal(z[key][:91],ref[key])
        np.testing.assert_array_equal(tr[:n[:91].sum()],ref['fills'])
    rate=.01 if case=='P' else .05
    ns=nst=0;total=0.
    fi=months[0];L=len(dates)-fi
    starts=0;bad=0;maxerr=0.;above10=above100=slots=0
    for j,b,s in np.ndindex(n.shape):
        f=tr[starts:starts+n[j,b,s]];starts+=len(f)
        k=f['day'].astype(int);a=f['id'].astype(int);q=np.rint(f['qty']);stop=f['stop']==1;lag=s//2
        assert np.all(np.abs(q-f['qty'])<1.e-8) and np.all(q!=0) and np.all(q[stop]<0) and np.all(obs[k,a]) and np.isin(a,ids).all()
        assert k.min()>=fi and k.max()<len(dates)-1 and np.all(np.diff(k*3+np.where(stop,2,(q>0).astype(int)))>=0)
        assert base[j%91,a].all()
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
    stats.append([case,n.size,starts,int(tr['stop'].sum()),maxerr,slots,above10,above100,ns,nst,total])
    x=v[...,fi:]
    g=(x[...,-1]/10000)**(365.2425/(day[-1]-day[fi]).days)-1
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)
    r=v[:,:,0,months[1:]]/v[:,:,0,months[:-1]]
    return g,risk,r


def compare(case):
    g,d,r=results[case]
    area=case[3:] if case.startswith('D2_') else 'TR'
    sig=pd.read_csv(O/'audit_maschere.csv')
    sig=sig[sig.area==area].set_index('filtro')
    for num,name in enumerate('AHM'):
        for b in range(int(num==0),3):
            c=b if num else 0
            v=91*num
            i=np.arange(v,v+91)
            excess=g[i,b]-g[:91,c]
            dd=d[i,b]-d[:91,c]
            monthly=r[i,b]/r[:91,c]
            rel=np.sort(monthly,axis=1)
            reverse=rel[:,3:].prod(axis=1)-1
            remfeb=monthly.prod(axis=1)/monthly[:,25]-1
            rempeak=rel[:,:-1].prod(axis=1)-1
            worst=rel[:,1:].prod(axis=1)-1
            rel[:,-3:]=np.minimum(rel[:,-3:],1.)
            without3=rel.prod(axis=1)-1
            arr=np.c_[excess[:,0],excess[:,1:].min(1),dd.max(1),without3,remfeb,rempeak,worst,reverse]
            ok=lambda t:(t[...,0]>=.01-1e-12)&(t[...,1]>=-1e-12)&(t[...,2]<=.01+1e-12)&(t[...,3]>1e-12)
            joint=ok(arr[-1]) and (excess[:90,0]>1e-12).sum()>=46
            signal=num==0 or (sig.loc[name,'IR_IC']>sig.loc['A','IR_IC'] and sig.loc[name,'extra10']>=sig.loc['A','extra10'])
            for group,j in [('catalogo',slice(90,91)),('panieri',slice(0,90))]:
                tests.append([case,name,M[b],M[c],group,len(arr[j]),np.median(g[i[j],b,0]),np.median(d[i[j],b,0]),*np.median(arr[j],axis=0),int((excess[j,0]>1e-12).sum()),int(ok(arr[j]).sum()),int(joint),int(signal and joint)])

def cuts(data):
    op,lo,pc,obs,dist,div,cap,vol,ids=data
    logs=pd.read_csv(T/'tagli.csv',float_precision='round_trip')
    assert set(logs.caso)=={'L','P'}
    rows=[]
    for case,y in logs.groupby('caso'):
        z=np.load(T/(case+'.npz'))
        lim=np.floor(cap*(.05 if case=="L" else .01))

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


def starts():
    p=pd.read_csv(O/'partenze.csv',parse_dates=['inizio','fine'])
    assert len(p)==624 and not p.duplicated(['conto','capitale','inizio','fine','modello','scenario']).any()
    assert p.groupby(['conto','modello','scenario']).size().eq(26).all()
    grow=p.finale/p.capitale
    np.testing.assert_allclose(p.rendimento,grow-1,rtol=0,atol=1.e-9)
    np.testing.assert_allclose(p.cagr,grow**(365.2425/(p.fine-p.inizio).dt.days)-1,rtol=0,atol=1.e-9)
    for (case,model,scenario),v in p.groupby(['conto','modello','scenario']):
        full=v[(v.inizio==day[months[0]])&(v.fine==day[-1])]
        assert sorted(full.capitale)==[5000,10000,25000]
        subs=v.drop(full.index).sort_values('inizio')
        assert subs.capitale.eq(10000).all() and np.array_equal(day[months[:-12]],subs.inizio) and np.array_equal(day[months[12:]],subs.fine)
        g,d,r=results[case]
        b=M.index(model);s=['base','costo','ritardo','congiunto'].index(scenario)
        actual=full[full.capitale==10000].iloc[0]
        np.testing.assert_allclose([actual.cagr,actual.calo],[g[90,b,s],d[90,b,s]],rtol=0,atol=1.e-10)

if __name__=='__main__':
    if '--conti' not in sys.argv:
        signals()
        plans()
    if '--piani' not in sys.argv:
        stats=[];tests=[];results={}
        data=prices()
        for case in ['L','P']:
            results[case]=audit(case,data)
            compare(case)
        cuts(data)
        starts()
        pd.DataFrame(stats,columns='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100 venditePenalizzate stopPenalizzati costoExtra'.split()).to_csv(O/'audit.csv',index=False,float_format='%.12g')
        rs=[fractions(m) for m in AREAS]
        pd.DataFrame(tests,columns='conto variante modello riferimento gruppo n CAGR DD delta stressPeggiore rischioAggiunto senza3 senzaFeb26 senzaMigliore senzaPeggiore senzaTrePeggiori superiori passaSingoli passaEconomico passaConSegnale'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
        pd.DataFrame(rs,columns='area contiDistinti eseguiti contiCampione eseguitiCampione maxErroreNAV'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
