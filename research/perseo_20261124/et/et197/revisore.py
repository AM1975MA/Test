"""Revisione ET197 r1 su artefatti congelati. Eseguire da lab."""
from pathlib import Path
import numpy as np
import pandas as pd
T=Path('tmp197')
O=Path('et197/out')
M=['UNICA','UO','X']
def masks():
    # Ricalcolo per prefissi, a partire dai controvalori ET196, senza chiamare il filtro.
    zz=np.load(T/'universi.npz');u=zz['mask'];z=np.load('tmp196/volumi.npz')
    days=pd.DatetimeIndex(z['dates']);volume=z['valori'];codes=z['codici'];family=z['famiglie']
    ff=pd.read_csv('tmp/families_TR.csv')
    s=pd.read_csv('tmp195/mappa_TR.csv')
    assert np.array_equal(codes,s.ticker) and np.array_equal(codes,ff.ticker) and np.array_equal(family,ff.family)
    assert np.array_equal(codes,np.load('tmp/prices_TR.npz')['tickers'][:-2])
    ix=np.flatnonzero((days>='2024') & (days.month != np.roll(days.month,1)))
    assert np.array_equal(zz['dates'],days[ix]) and u.shape==(94,34,1848) and u[0].all()
    count=(volume>0).sum(axis=1)
    good=np.array([v>0 and (t<5 or v>=.5*np.median(count[max(0,t-20):t])) for t,v in enumerate(count)])
    assert np.all(good[ix-1])
    rng=np.random.default_rng(197)
    pr=rng.uniform(size=(90,len(codes)))
    for i,k in enumerate(ix):
        hist=volume[:k][good[:k]];med=np.median(hist[-20:],axis=0)
        seen=hist.max(0)>0
        assert np.array_equal(seen,zz['eligible'][i]) and np.array_equal(med,zz['med'][i])
        liquid=(med>=150000) & (hist[-1]>0)&((hist[-60:]>0).sum(0)>=54)&((hist[-20:]>0).sum(0)>=18)
        assert np.array_equal(liquid,u[1,i])
        for j,allowed in [(2,seen),(3,liquid)]:
            reps={}
            for a in np.flatnonzero(allowed):
                f=family[a]
                key=(-med[a]*(1.2 if i and u[j,i-1,a] else 1.),codes[a],a)
                if f not in reps or reps[f]>key:reps[f]=key
            assert set(x[2] for x in reps.values())==set(np.flatnonzero(u[j,i]))
        for g in s.groupby('settore').indices.values():
            n=u[3,i,g].sum()
            assert np.all(u[4:,i,:][:,g].sum(1)==n)
            pool=g[seen[g]]
            if n>0:
                cut=np.partition(pr[:,pool],n-1,axis=1)[:,n-1]
                assert np.array_equal(u[4:,i,:][:,pool],pr[:,pool]<=cut[:,None])
    pairs=np.load(T/'coppie_TR_0.npz')
    dates=np.load('tmp/prices_TR.npz')['dates']
    events=pairs['ix'];t=zz['dates'].searchsorted(dates[events],side='right')-1
    assert (t>=0).sum()==43
    for kind in ['D','N']:
        x=pairs[kind][:,:,:2].astype(int)
        for e,a in enumerate(t):
            if a<0: assert (x[:,e]==x[0,e]).all()
            else: assert u[np.arange(94)[:,None],a,x[:,e]].all()
    print('Maschere e coppie verificate',flush=True)
    return u,events,dates
def signals():
    a=pd.read_csv(O/'segnali.csv').set_index('filtro')
    for col in ['IC','IR_IC']:
        assert a.loc['D',col]<a.loc['A',col]
def prices(nom):
    src=np.load('tmp/prices_TR.npz')
    op,lo,pc,obs,lobs,dist=[src[k] for k in ['O','L','PC','observed','low_observed','dist']]
    div,cap=np.zeros_like(op),np.zeros_like(op)
    if nom:
        data=np.load(T/'olc.npz')
        j=data['ids']; raw=data['raw']
        o,l,h,c,v,d,s,a=np.moveaxis(raw,2,0)
        assert np.all(np.isnan(s[dates>=np.datetime64('2024-01-02')]) | (s[dates>=np.datetime64('2024-01-02')]==1))
        ok=(a==1)&(v>0)&(o>0)&(l>0)&(c>0)&(h>=l)&(o>=l-1e-6)&(o<=h+1e-6)
        k=np.arange(len(o))[:,None]
        prev=np.maximum.accumulate(np.where(ok,k,-1),axis=0)
        prev=np.vstack([np.full(len(j),-1),prev[:-1]])
        obs[:,j]&=ok&(prev>=0)
        last=np.maximum.accumulate(np.where(obs[:,j],k,-1),axis=0)
        op[:,j]=np.where(last<0,1.,np.take_along_axis(o,last,axis=0))
        pc[:,j]=np.where(prev<0,op[:,j],np.take_along_axis(c,prev,axis=0))
        lobs[:,j]=obs[:,j];lo[:,j]=l;div[:,j]=np.nan_to_num(d)
        cap[20:,j]=np.floor(.05*np.median(np.lib.stride_tricks.sliding_window_view(np.where(ok,v,0),20,axis=0)[:-1],axis=2))
    return op,lo,pc,obs,lobs,dist,div,cap
def audit(case,data):
    op,lo,pc,obs,lobs,dist,div,cap=data
    z=np.load(T/(case+'.npz'));ref=np.load('tmp196/'+('grezzo' if case=='chiusa' else case)+'.npz')
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];nom=case!='base'
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:3],M) and n.shape==(94,5,4) and n.sum()==len(tr)
    assert np.array_equal(n[0],ref['sizes'][-1]) and np.array_equal(v[0],ref['nav'][-1])
    assert np.array_equal(tr[:n[0].sum()],ref['fills'][-n[0].sum():])
    assert np.array_equal(z['azioni'][0],ref['azioni'][-1])
    credit=z['credit'] if nom else np.zeros_like(v)
    fi=months[0];L=len(dates)-fi
    active=events[np.searchsorted(events,months[:-1])]
    starts=0;bad=np.zeros_like(n);maxerr=0.
    for j,b,s in np.ndindex(n.shape):
        f=tr[starts:starts+n[j,b,s]];starts+=len(f)
        k=f['day'].astype(int);a=f['id'].astype(int);q=np.rint(f['qty']);stop=f['stop']==1;lag=s//2
        assert np.all(np.abs(q-f['qty'])<1.e-8) and np.all(q!=0) and np.all(q[stop]<0) and np.all(obs[k,a])
        assert k.min()>=fi and k.max()<len(dates)-1 and np.all(np.diff(k*3+np.where(stop,2,(q>0).astype(int)))>=0)
        if case=='capienza': assert np.all(q<=cap[k,a])
        m=active.searchsorted(k-lag,'right')-1
        assert np.all(u[j,m,a]|(m<0)|(q<0))
        bad[j,b,s]=((q>0)&~u[j,months.searchsorted(k,'right')-1,a]).sum()
        lim=pc[k,a]*(1-(.055 if b in [0,1,3] else dist[k-lag,a]))
        expected=op[k,a]
        assert np.all((~stop)|(expected<=lim)|(lobs[k,a]&(lo[k,a]>0)&(lo[k,a]<=lim)))
        expected[stop]=np.minimum(lim[stop],expected[stop])*(.998 if s==3 else .999)
        fees=1+abs(q*expected)*(.003 if s%2 else .0015)
        assert np.max(abs(fees-f['fee']))<1e-8 and np.max(abs(expected-f['price']))<1e-8
        flows=q*expected+fees
        assert np.min(10000-np.cumsum(flows)-.05*np.maximum(q*expected,0))>-1e-6
        cash=10000-np.bincount(k-fi,weights=flows,minlength=L).cumsum()
        ids,t=np.unique(a,return_inverse=True)
        holdings=np.zeros((L,len(ids)))
        np.add.at(holdings,(k-fi,t),q);holdings=holdings.cumsum(0)
        assert holdings.min()>=0 and np.all(holdings[k[stop]-fi,t[stop]]==0) and np.all((holdings!=0).sum(1)<=2)
        income=np.einsum('ij,ij->i',holdings[:-1],div[fi+1:,ids]).cumsum()
        assert np.max(abs(income-credit[j,b,s,fi+1:]))<1e-6
        price=np.einsum('ij,ij->i',holdings[:-1],op[fi+1:,ids])
        err=np.max(abs(np.r_[10000,cash[:-1]+income+price]-v[j,b,s,fi:]))
        assert err<1.e-6,(err,j,b,s)
        maxerr=max(err,maxerr)
        assert np.max(abs(p[j,b,s,[0,1,3]]-[len(f),sum(stop),sum(fees)]))<1e-6
    if case=="chiusa":assert bad.sum()==0
    print(case,starts,'max',maxerr,'acquisti fuori nuovo elenco',bad.sum(),bad[1:4,:3],flush=True)
    stats.append([case,n.size,starts,int(tr['stop'].sum()),maxerr,0,bad.sum(),bad[1:4,:3,0].sum(),bad[1:4,:3,1:].sum()])
    x=v[:,:3,:,fi:]
    g=(x[...,-1]/10000)**(365.2425/(day[-1]-day[fi]).days)-1
    risk=np.max(1-x/np.maximum.accumulate(x,axis=-1),axis=-1)
    r=v[:,:3,0,months[1:]]/v[:,:3,0,months[:-1]]
    for j,c in [(1,[0]),(2,[0]),(3,[0]),(3,np.arange(4,94))]:
        for b in range(3):
            excess=g[j,b]-g[c,b]
            dd=risk[j,b]-risk[c,b]
            rel=np.sort(r[j,b]/r[c,b],axis=1)
            reverse=rel[:,3:].prod(axis=1)-1
            rel[:,-3:]=np.minimum(rel[:,-3:],1.)
            without3=rel.prod(axis=1)-1
            base,stress,worst,three=np.median(np.c_[excess[:,0],excess[:,1:].min(1),dd.max(1),without3],axis=0)
            ok=(base>=.01-1e-12 and stress>=-1e-12 and worst<=.01+1e-12 and three>1e-12)
            tests.append([case,M[b],'ABCD'[j],'A' if len(c)==1 else 'E',g[j,b,0],risk[j,b,0],base,stress,worst,three,ok,np.sum(excess[:,0]>1e-12),np.median(reverse)])
if __name__=='__main__':
    u,events,dates=masks();signals()
    day=pd.DatetimeIndex(dates)
    months=np.flatnonzero((day>='2024') & (day.month!=np.roll(day.month,1)))
    assert np.array_equal(dates[months[:-1]],np.load(T/'universi.npz')['dates']) and months[-1]==len(dates)-1
    stats=[];tests=[]
    p=prices(True)
    for case in ['grezzo','capienza','chiusa']:audit(case,p)
    del p
    audit('base',prices(False))
    pd.DataFrame(stats,columns='caso conti eseguiti stop maxErroreNAV fuoriPiano fuoriNuovaListaTutti fuoriListaBCDBaseTreModelli fuoriListaBCDStressTreModelli'.split()).to_csv(O/'revisione.csv',index=False,float_format='%.12g')
    pd.DataFrame(tests,columns='caso modello filtro controllo CAGR DD delta stressPeggiore rischioAggiunto senza3 passa superiori senzaTrePeggiori'.split()).to_csv(O/'revisione_soglie.csv',index=False,float_format='%.12g')
