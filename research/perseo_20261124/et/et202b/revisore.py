"""Verifica indipendente ET202B. Da lab eseguire python et202b/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp202b'),Path('et202b/out')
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


def history(area,names,d,q):
    # Ricostruzione dei ranghi dalle date e dagli archivi, indipendente dal generatore.
    root=Path('inputs/Perseo_F29')
    files=(root/'frozen/project/u76/results'/area).glob('CANDIDATI_*.csv.gz')
    archive=pd.concat([pd.read_csv(x) for x in sorted(files)],ignore_index=True)
    assert (archive.known<archive.date).all() and (archive.score_date<archive.date).all()
    if area=='EU':
        local=pd.read_csv(root/'results/calendar_eu.csv.gz')
        assert (local.last_local_session<local.date).all()
        archive=pd.concat([local,archive[~archive.date.isin(local.date)]],ignore_index=True)
    valid=archive[archive.eligible & archive['rank'].notna() & archive.ticker.isin(names)]
    groups={pd.Timestamp(stamp):g.sort_values(['rank','ticker']).ticker for stamp,g in valid.groupby('date')}
    month=d.to_period('M').asi8
    starts=np.flatnonzero(~d.to_period('M').duplicated())
    assert sorted(groups)==list(d[starts])
    opened=q['O'];seen=q['observed']
    mat=np.full((len(starts),len(names)),np.nan)
    for t,k in enumerate(starts):
        if k+20>=len(d):break
        codes=names.get_indexer(groups[d[k]])
        assert min(codes)>=0 and len(codes)==len(np.unique(codes))
        v=seen[k,codes].astype(bool)&seen[k+20,codes].astype(bool)
        j=codes[v]
        # Graduatoria ex ante intera. Il rendimento richiede due aperture osservate.
        if len(j):
            perf=pd.Series(opened[k+20,j]/opened[k,j]-1)
            assert np.isfinite(perf).all() and (perf>-1).all()
            r=perf.rank(method='average').to_numpy()
            y=(2*r-1-len(j))/len(j)
            x=(len(codes)-1-2*np.flatnonzero(v))/len(codes)
            mat[t,j]=x*y
    def estimate(k):
        m=np.flatnonzero(starts+20<k)
        assert np.all(d[starts[m]+20]<d[k])
        a=mat[m]
        wt=np.exp2((month[starts[m]]-month[k])/12)[:,None]
        score=np.nansum(a*wt,axis=0)/(12+(np.isfinite(a)*wt).sum(axis=0))
        return score,np.isfinite(a).sum(axis=0)
    return estimate


def masks(area):
    q=np.load(f'tmp/prices_{area}.npz')
    d=pd.DatetimeIndex(q['dates'])
    saved=np.load(T/f'lista_{area}.npz')
    prior=np.load(f'tmp202/lista_{area}.npz')
    np.testing.assert_array_equal(saved['dates'],d.values)
    np.testing.assert_array_equal(saved['tickers'],q['tickers'][:-2])
    np.testing.assert_array_equal(q['calendar'][-len(d):],d.values)
    names=pd.Index(saved['tickers']);n=len(names)
    estimate=history(area,names,d,q)
    close=pd.DataFrame(q['close'][-len(d):],index=d)
    close=close.where((close>0)&q['low_observed'][:,:n]&np.isfinite(close))
    # Una data anomala è identificabile alla sua chiusura, con riferimento alle 20 sedute precedenti.
    count=close.count(axis=1)
    pause=(count*2<count.shift(1).rolling(20).median()).to_numpy()
    monday=d-pd.to_timedelta(d.weekday,unit='D')
    ix=np.flatnonzero((d>='2023')&~monday.duplicated()&(d<d[-1]))
    checks=ix[d[ix]>='2024']
    np.testing.assert_array_equal(checks,saved['ks'])
    np.testing.assert_array_equal(checks,prior['ks'])
    mask=saved['mask'];choose=saved['scelta'];old=prior['stato'][:,1]
    assert mask[0].all() and mask[:,:checks[0]].all() and choose[0].all() and choose[:,:checks[0]].all()
    np.testing.assert_array_equal(mask[1],prior['mask'][2])
    j=0
    active=np.zeros(n,bool);anon=0
    counts=saved['n'];scores=saved['score'];ref=saved['riferimenti'];qualities=saved['Q']
    starts=np.flatnonzero(~d.to_period('M').duplicated())
    for j,k in enumerate(checks):
        keep=np.flatnonzero(~pause[:k])[-64:]
        np.testing.assert_array_equal(keep,ref[j])
        score,number=estimate(k)
        assert saved['ultimo_esito'][j]==max(starts[starts+20<k])+20
        np.testing.assert_array_equal(number,counts[j])
        np.testing.assert_allclose(score,scores[j],atol=2.e-14,rtol=0.)
        if not pause[k-1]:
            assert len(keep)==64 and keep[-1]==k-1
            if keep[0]!=k-64:anon+=1
            w=close.iloc[keep]
            assert w.index[-1]<d[k]
            delta=np.log(w).diff()
            std=delta.std(ddof=1)
            good=(w.count()>=60)&(delta.count()>=55)&(std>0)&(w.iloc[[-1,-6,-22,-64]].count()==4)
            active=good.to_numpy()&(number>=12)&(score>0)
        else:
            assert j>0
        np.testing.assert_array_equal(good.values,qualities[j])
        assert prior['sospesa'][j]==pause[k-1]
        end=checks[j+1] if j+1<len(checks) else len(d)
        proposed=np.stack([old[j],active])
        permit=proposed if not pause[k-1] else np.zeros((2,n),bool)
        assert np.all(choose[1:,k:end]==proposed[:,None,:]),(area,d[k],'titolarità',np.where(choose[2,k]!=active)[0][:5])
        assert np.all(mask[1:,k:end]==permit[:,None,:]),(area,d[k],'acquisto')
    print(area,len(checks),'letture verificate',flush=True)
    return [area,n,len(checks),int(pause[checks-1].sum()),anon,n*len(checks),len(d)-1-checks[0],int(mask[1,checks].sum()),int(mask[2,checks].sum())]


def plans_audit(area):
    p=np.load(T/f'piani_{area}.npz')
    ref=np.load(f'tmp201/piani_{area}.npz')
    w=p['w'];ids=p['ids']
    for key in ['w','ids','mode','alert']:
        np.testing.assert_array_equal(p[key][:91],ref[key][:91])
    data=np.load(T/f'lista_{area}.npz')
    allow=data['scelta']
    n=allow.shape[-1]
    static=original(area)
    d=pd.DatetimeIndex(data['dates'])
    assert np.isfinite(w).all() and w.min()>=-1.e-10 and w.sum(-1).max()<=1+1e-10
    assert ids.min()>=0 and ids.max()<=n
    events=p['ix']
    np.testing.assert_array_equal(events,np.flatnonzero(np.load(f'tmp/prices_{area}.npz')['events'][:-1]))
    pair=np.load(T/f'coppie_{area}_0.npz')
    labels=np.r_[pd.read_csv(f'tmp/families_{area}.csv').family.values,np.nan]
    assert np.array_equal(pair['ix'],events)
    post=d[events]>='2024'
    events=events[post]
    slots=np.searchsorted(events,np.arange(events[0],len(d)-1),side='right')-1
    assert np.array_equal(ids[:,:,:events[0]],np.tile(ids[:91,:,:events[0]],(3,1,1,1)))
    result=[]
    for i,name in enumerate('ARB'):
        gg=slice(91*i,91*i+91)
        for k,mode in [(0,'UNICA/UO'),(4,'X')]:
            sel=ids[gg,k][:,events,:]
            raw=pair['D' if k==0 else 'N'][gg][:,post,:2].astype(int)
            assert np.all(labels[raw[...,0]]!=labels[raw[...,1]])
            np.testing.assert_array_equal(np.sort(sel,axis=-1),np.sort(raw,axis=-1))
            np.testing.assert_array_equal(ids[gg,k,events[0]:-1],sel[:,slots])
            on=sel<n
            b,t,j=np.where(on)
            stock=sel[b,t,j]
            assert static[b,stock].all()
            assert allow[i,events[t],stock].all(),(area,name,mode)
            diff=(np.sort(ids[:91,k][:,events,:],axis=2)!=np.sort(sel,axis=2)).any(axis=2)
            result.append([area,name,mode,len(events),len(diff),int(diff[-1].sum()),int(diff.sum()),int((~on).all(axis=2).sum())])
    return result

def top_raw():
    # Verifica di sensibilità sui 10 ETF originali e ammessi. Nessun recupero di prezzi futuri.
    import zipfile
    cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[src['tickers'][:-2]]
    cache=np.load(T/'olc.npz')
    existing=pd.Index(cache['ids'])
    raw=cache['raw']
    assert np.array_equal(cache['cols'],['open','low','high','close','volume','dividend','split_ratio','observed'])
    ref=np.load('tmp201/riduzione_TR.npz')
    np.testing.assert_array_equal(day[months[:-1]].values,ref['dates'])
    perm=np.load(T/'lista_TR.npz')['mask']
    chosen=np.empty((3,34,10),int)
    for i,k in enumerate(months[:-1]):
        ranks=ref['rankings'][i]
        order=np.flatnonzero(ranks>=0)
        order=order[np.argsort(ranks[order])]
        for j in range(3):
            selected=order[perm[j,k,order]][:10]
            assert len(selected)==10
            chosen[j,i]=selected
    sample=np.unique(chosen)
    plans=np.load(T/'piani_TR.npz')['ids'][:,[0,4],months[0]:]
    ids=np.unique(plans[plans<len(cat)])
    assert np.isin(ids,existing).all()
    univ=np.union1d(sample,ids)
    op=np.full((len(day),len(cat)),np.nan)
    dist=np.zeros_like(op)
    split=np.zeros_like(op,dtype=bool)
    is_seen=src['observed']
    with zipfile.ZipFile('../input/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as archive:
        for i in univ:
            path='OLC108/data/prices/'+cat.symbol.iloc[i]+'.csv.gz'
            frame=pd.read_csv(archive.open(path),compression='gzip',parse_dates=['date']).set_index('date')
            assert frame.index.is_unique and frame.index.is_monotonic_increasing
            x=frame.reindex(day)
            if i in ids:
                np.testing.assert_array_equal(x[cache['cols']].to_numpy(float),raw[:,existing.get_loc(i)])
            use=(x.observed==1)&(x.volume>0)&(x.open>0)&(x.low>0)&(x.high>=x.low)&(x.close>0)&(x.open.between(x.low-1.e-6,x.high+1.e-6))&is_seen[:,i]
            op[:,i]=x.open.where(use).values
            dist[:,i]=x.dividend.fillna(0.).values
            split[:,i]=x.split_ratio.fillna(1.).ne(1.).values
    adj=src['O'];result=np.full(chosen.shape,np.nan);basis=np.full_like(result,np.nan)
    for j in range(3):
        for i,k in enumerate(months[:-1]):
            a=chosen[j,i]
            valid=~split[k+1:k+21,a].any(axis=0)&np.isfinite(op[k,a])&np.isfinite(op[k+20,a])
            b=a[valid]
            result[j,i,valid]=(op[k+20,b]+dist[k+1:k+21,b].sum(0))/op[k,b]-1
            basis[j,i,valid]=adj[k+20,b]/adj[k,b]-1
    rows=[]
    for j in (1,2):
        ok=np.isfinite(result[[0,j]]).all(axis=(0,2))
        a=result[0,ok].mean(1);b=result[j,ok].mean(1)
        delta=b-a
        d2=basis[j,ok].mean(1)-basis[0,ok].mean(1)
        rows.append(['RB'[j-1],len(ids),len(sample),int(np.isfinite(result[0]).sum()),int(np.isfinite(result[j]).sum()),int(ok.sum()),a.mean(),b.mean(),delta.mean(),d2.mean(),int((delta>1.e-12).sum()),int((delta< -1.e-12).sum())])
    pd.DataFrame(rows,columns='variante titolariVerificati tickersGraduatorie esitiA esitiVariante mesiCompleti prezzoA prezzoVariante deltaNominale deltaRettificato migliori peggiori'.split()).to_csv(O/'audit_primi10.csv',index=False,float_format='%.12g')
    print('TR prezzi nominali',len(ids),'primi dieci',len(sample),flush=True)

def prices():
    # Ultimo prezzo osservato, senza retropropagazione di una quotazione successiva.
    raw=np.load(T/'olc.npz')
    op,lo,pc,obs,dist=[src[k] for k in ['O','L','PC','observed','dist']]
    div,cap,vol=np.zeros_like(op),np.zeros_like(op),np.zeros_like(op)
    ids=raw['ids']
    series=raw['raw']
    p=np.load(T/'piani_TR.npz');chosen=p['ids'][:,[0,4],months[0]:]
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
    assert np.array_equal(z['models'][:3],M) and n.shape==(273,3,4) and n.sum()==len(tr)
    mask=np.load(T/'lista_TR.npz')['mask']
    ref=np.load('tmp201/'+case+'.npz')
    for key in ['sizes','nav','azioni','credit']:
        np.testing.assert_array_equal(z[key][:91],ref[key][:91])
    count=n[:91].sum()
    np.testing.assert_array_equal(tr[:count],ref['fills'][:count])
    buys=np.zeros(3,int);sells=np.zeros(3,int);lost=np.zeros(3,int);kept=np.zeros(3,int)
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
        chosen=plans[j,4 if b==2 else 0,k-lag]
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
    for num,name in [(1,'R'),(2,'B')]:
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
        for j,name in enumerate('ARB'):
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
    plans=np.load(T/f'piani_{area}.npz')['ids']
    for j,b in np.ndindex(ptr.shape):
        i=ptr[j,b]
        for s in range(4):
            k=start[i,s];f=tr[k:k+size[i,s]]
            buy=f[f['qty']>0]
            ix=buy['day'].astype(int);v=buy['id'].astype(int)
            assert orig[j%91,v].all() and mask[j//91,ix,v].all()
            assert (plans[j,4 if b==2 else 0,ix-s//2]==v[:,None]).any(axis=1).all()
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
        for a,b in np.ndindex(3,3):
            block=np.arange(91*a,91*(a+1))
            for lab,ix in [('panieri',block[:90]),('catalogo',block[-1:])]:
                result=[np.median(v[ix,b]) for v in [g[...,0],d[...,0],sharpe,sortino]]
                exposure.append([case,'ARB'[a],M[b],lab,*result])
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

if __name__=='__main__':
    if '--conti' not in sys.argv:
        rows=[masks(m) for m in AREAS]
        pd.DataFrame(rows,columns='area etf letture sospese settimaneConFiltroDate tickerSettimane sedute R B'.split()).to_csv(O/'audit_maschere.csv',index=False)
    if '--liste' not in sys.argv:
        rows=[x for area in AREAS for x in plans_audit(area)]
        pd.DataFrame(rows,columns='area variante modello eventi percorsi cambiCatalogo cambiTotali senzaTitoli'.split()).to_csv(O/'audit_piani.csv',index=False)
        stats=[];tests=[];results={}
        top_raw()
        data=prices()
        for case in ['L','P']:
            results[case]=audit(case,data)
            compare(case)
        pd.DataFrame(stats,columns='conto conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100 venditePenalizzate stopPenalizzati costoExtra eseguitiAIdentici acquistiA acquistiR acquistiB venditeFuoriA venditeFuoriR venditeFuoriB esclusioniDetenutiR esclusioniDetenutiB ancoraInPortafoglioR ancoraInPortafoglioB'.split()).to_csv(O/'audit.csv',index=False,float_format='%.12g')
        cuts(data)
        rs=[fractions(m) for m in AREAS]
        pd.DataFrame(tests,columns='conto variante modello riferimento CAGR_A CAGR delta deltaCosto deltaRitardo deltaCongiunto rischioAggiuntoMax senza3 superiori medianaDelta passaSingoli passaEconomico'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
        pd.DataFrame(rs,columns='area contiDistinti eseguiti contiCampione eseguitiCampione maxErroreNAV'.split()).to_csv(O/'audit_D2.csv',index=False,float_format='%.12g')
        crosscheck()

