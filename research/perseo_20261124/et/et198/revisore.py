"""Verifica indipendente ET198–199. Eseguire da lab con python et198/revisore.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
T,O=Path('tmp198'),Path('et198/out')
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
    q=np.load('tmp196/volumi.npz');h=q['valori']>0;g=h.sum(1)
    good=np.array([v>0 and (t<5 or v>=.5*np.median(g[max(0,t-20):t])) for t,v in enumerate(g)])
    quality=np.zeros_like(obs);quality_d=np.zeros_like(obs)
    for k in range(months[0],months[-1]+1):
        t=q['dates'].searchsorted(dates[k]);ix=np.flatnonzero(good[:t])[-60:];assert len(ix)==60
        quality_d[k,:-2]=h[ix[-1]]&(h[ix].sum(0)>=54)&(h[ix[-20:]].sum(0)>=18)
        quality[k]=quality_d[k]&good[t-1]
    np.testing.assert_array_equal(quality_d,np.load(T/'limiti_diag.npz')['quality'])
    return op,lo,pc,obs,dist,div,cap,vol,quality,ids

def history(area):
    """Controprova del filtro con ORIG, dati sulle aperture e maturità verificati per prefisso."""
    from select182 import ranks
    family=pd.read_csv(f'tmp/families_{area}.csv')
    sec=pd.read_csv(f'tmp195/mappa_{area}.csv').settore.to_numpy()
    names=pd.Index(family.ticker);fam=family.family.to_numpy()
    z=np.load(T/f'adattivo_{area}.npz');mask=z['mask'];score=z['score'];count=z['count']
    assert fam.min()==0 and len(np.unique(fam))==max(fam)+1
    ranked=ranks(area,fam,names)
    q=np.load(f'tmp/prices_{area}.npz');d=pd.DatetimeIndex(q['dates']);op=q['O'];obs=q['observed']
    assert np.array_equal(names,q['tickers'][:-2])
    ix=np.flatnonzero(d.month!=np.roll(d.month,1))
    assert np.array_equal(d[ix[-35:-1]].to_numpy(),z['dates'])
    assert mask.shape==(92,34,len(fam)) and mask[0].all()
    # I dati per stimare il peso sono registrati alla data di maturazione. Per ogni
    # prefisso li si ricombina da zero, senza usare gli esiti contemporanei.
    prod=np.full((len(ix)-1,max(fam)+1),np.nan)
    revisits=[];occ=[];ever=set();prev=set()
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
            actual=~mask[1,h]
            assert np.array_equal(actual,np.isin(fam,list(cut)))
            assert np.all(mask[2:,h][:,~np.isin(fam,pool)])
            rep=np.array([np.flatnonzero(fam==v)[0] for v in range(max(fam)+1)])
            assert np.array_equal(mask[:,h],mask[:,h][:,rep][:,fam])
            for group in np.unique(sec[j]):
                subset=j[sec[j]==group]
                assert np.all(mask[2:,h][:,subset].sum(1)==mask[1,h,subset].sum())
            occ.append(len(cut));revisits.append(len(prev-cut));prev=cut;ever|=cut
        assert k+20<len(op)
        valid=obs[k,j]&obs[k+20,j]
        y=op[k+20,j[valid]]/op[k,j[valid]]-1
        ranked_y=pd.Series(y).rank(method='average').to_numpy()
        left=1-(2*np.arange(len(j))+1)/len(j)
        right=(2*ranked_y-1)/len(y)-1
        prod[t,f[valid]]=left[valid]*right
    print('Maschere',area,len(occ),sum(occ),len(ever),sum(revisits),flush=True)
    return [area,len(occ),sum(occ),len(ever),sum(revisits)]
def audit(case,data):
    op,lo,pc,obs,dist,div,cap,vol,quality,ids=data
    z=np.load(T/(case+'.npz'))
    n=z['sizes'];tr=z['fills'];v=z['nav'];p=z['info'];credit=z['credit']
    late=case.endswith('199')
    if case.endswith('d'):quality=np.load(T/'limiti_diag.npz')['quality']
    if late:
        am=np.load(T/'adattivo_TR.npz')['mask']
        target=np.concatenate((np.repeat(am[[1]],91,axis=0),am[2:],am[[0]]),axis=0)
        assert len(target)==182
    assert np.array_equal(dates,z['dates']) and np.array_equal(z['mesi'][24:],months)
    assert np.array_equal(z['models'][:3],M) and n.shape==(182 if late else 91,3,4) and n.sum()==len(tr)
    if case[0] in ('A','L'):
        ref=np.load('tmp196/'+('grezzo' if case[0]=='A' else 'capienza')+'.npz')
        sl=slice(-1,None) if late else slice(None)
        assert np.array_equal(n[sl],ref['sizes'][sl,:3]) and np.array_equal(v[sl],ref['nav'][sl,:3])
        if 'azioni' in z.files:assert np.array_equal(z['azioni'][sl],ref['azioni'][sl,:3])
        b0=ref['sizes'];f0=ref['fills'];ends=b0.sum((1,2)).cumsum();start0=ends-b0.sum((1,2))
        reftr=np.concatenate([f0[start0[j]:start0[j]+b0[j,:3].sum()] for j in np.arange(91)[sl]])
        assert np.array_equal(tr[-len(reftr):],reftr)
    fi=months[0];L=len(dates)-fi
    starts=0;bad=0;maxerr=0.;above10=above100=slots=0
    for j,b,s in np.ndindex(n.shape):
        f=tr[starts:starts+n[j,b,s]];starts+=len(f)
        k=f['day'].astype(int);a=f['id'].astype(int);q=np.rint(f['qty']);stop=f['stop']==1;lag=s//2
        assert np.all(np.abs(q-f['qty'])<1.e-8) and np.all(q!=0) and np.all(q[stop]<0) and np.all(obs[k,a]) and np.isin(a,ids).all()
        assert k.min()>=fi and k.max()<len(dates)-1 and np.all(np.diff(k*3+np.where(stop,2,(q>0).astype(int)))>=0)
        assert base[min(j,90),a].all()
        if case[0]!='A': assert np.all(q<=cap[k,a])
        if case[0] in ('Q','S'):assert ((q<0)|quality[k,a]).all(),(case,j,b,s,k[(q>0)&~quality[k,a]])
        if late:
            m=active.searchsorted(k-lag,'right')-1
            assert np.all(target[j,m,a]|(m<0)|(q<0)),(case,j,b,s)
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
        if s==0 and j==90:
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

def compare(left,right,placebo=False):
    for group,i,j in ([('placebo',[90],slice(91,181))] if placebo else [('catalogo',[90],[90]),('panieri',slice(90),slice(90))]):
        g,d,r=[a[i] for a in results[left]];h,e,s=[a[j] for a in results[right]]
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
            tests.append([left,right,M[b],group,len(arr),np.median(g[:,b,0]),np.median(d[:,b,0]),*med,ok(med),np.sum(excess[:,0]>1e-12),sum(ok(arr)),np.median(reverse)])
def limits_and_switches(data,late):
    op,lo,pc,obs,dist,div,cap,vol,quality,ids=data
    L=np.load(T/'limiti.npz')
    qcap=np.where(quality,cap,0.)
    assert np.array_equal(L['quality'],quality)
    old=L['cap'];oldcols=(old>0).any(0)
    assert np.array_equal(old[:,oldcols],cap[:,oldcols])
    logs=pd.read_csv(T/'tagli198.csv',float_precision='round_trip')
    logs=pd.concat([logs,pd.read_csv(T/'tagli_diag.csv',float_precision='round_trip')])
    if late:logs=pd.concat([logs,pd.read_csv(T/'tagli199.csv',float_precision='round_trip')])
    rows=[]
    for case,y in logs.groupby('caso'):
        z=np.load(T/(case+'.npz'))
        lim=cap if case.startswith('L') else qcap
        if case.endswith('d'):lim=cap*np.load(T/'limiti_diag.npz')['quality']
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
    exchange(data,'S','cambi.csv',quality)
    exchange(data,'Sd','cambi_diag.csv',np.load(T/'limiti_diag.npz')['quality'])
    print('Tagli verificati',len(logs),flush=True)

def exchange(data,case,filename,quality):
    op,lo,pc,obs,dist,div,cap,vol,_,ids=data
    qcap=np.where(quality,cap,0.)
    swaps=pd.read_csv(T/filename,float_precision='round_trip')
    cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[family.ticker]
    hedge=cat.hedge.to_numpy()
    f=family.family.to_numpy()
    s=np.load(T/f'{case}.npz');tr=s['fills'];sizes=s['sizes']
    end=sizes.ravel().cumsum().reshape(sizes.shape)
    starts=end-sizes
    plan=orig['ids']
    rows=[]
    changes=np.zeros_like(sizes)
    for (j,b,t),batch in swaps.groupby(['j','b','s']):
        act=tr[starts[j,b,t]:end[j,b,t]]
        current=plan[j,[0,0,4][b]].copy()
        for r in batch.itertuples():
            changes[j,b,t]+=1
            k=r.seduta;x=r.origine;y=r.alternativa;h=k-t//2
            assert x!=y and x in current[h] and y not in current[h] and base[j,x] and base[j,y]
            assert f[x]==f[y] and hedge[x]==hedge[y]
            assert abs(qcap[k,x]*op[k,x]-r.capPrima)<1.e-7 and r.capPrima<r.richiesta<=r.capDopo
            assert abs(qcap[k,y]*op[k,y]-r.capDopo)<1.e-7
            assert abs(r.richiesta/op[k,x]-np.rint(r.richiesta/op[k,x]))<1.e-7
            past=act[act['day']<k];blocked=past['id'][(past['stop']==1)&(past['day']>=k-7)]
            owned=np.bincount(past['id'],np.rint(past['qty']),minlength=len(f))
            assert owned[x]==owned[y]==0 and x not in blocked and y not in blocked
            options=np.flatnonzero((f==f[x])&(hedge==hedge[x])&base[j]&(owned==0))
            allowed=[a for a in options if a not in current[h] and a not in blocked and obs[k,a] and op[k,a]<=r.richiesta<=qcap[k,a]*op[k,a]]
            assert min(allowed,key=lambda a:(-qcap[k,a]*op[k,a],family.ticker.iloc[a]))==y
            candidates=act[(act['day']==k)&(act['id']==y)&(act['qty']>0)]
            assert len(candidates)==1
            block=current[h:r.fine]
            assert np.all((block==x).any(1)) and not (block==y).any()
            assert r.fine==len(current) or x not in current[r.fine] or y in current[r.fine]
            block[block==x]=y
            paid=candidates['qty'][0]*candidates['price'][0]
            rows.append(['catalogo' if j==90 else 'panieri',M[b],t,k,r.richiesta,paid,paid/r.richiesta])
        buys=act[act['qty']>0];assert np.all((current[buys['day'].astype(int)-t//2]==buys['id'][:,None]).any(1))
    np.testing.assert_array_equal(changes,s['info'][...,12])
    df=pd.DataFrame(rows,columns='gruppo modello scenario seduta richiesto eseguito rapporto'.split())
    df.groupby(['gruppo','modello','scenario']).agg(cambi=('seduta','size'),giorni=('seduta','nunique'),richiesto=('richiesto','sum'),eseguito=('eseguito','sum'),minRapporto=('rapporto','min'),medianaRapporto=('rapporto','median'),maxRapporto=('rapporto','max')).to_csv(O/('audit_'+filename),float_format='%.12g')
    print('Sostituzioni',case,len(rows),flush=True)

def signal_test(area):
    from select182 import ranks
    family=pd.read_csv(f'tmp/families_{area}.csv')
    names=pd.Index(family.ticker);fam=family.family.to_numpy()
    z=np.load(T/f'adattivo_{area}.npz');mask=z['mask']
    ranked=ranks(area,fam,names)
    q=np.load(f'tmp/prices_{area}.npz');d=pd.DatetimeIndex(q['dates']);op=q['O'];obs=q['observed']
    df=pd.read_csv(T/'segnale_mesi.csv').query('area==@area').set_index(['data','filtro'])
    for h,stamp in enumerate(pd.DatetimeIndex(z['dates'])):
        key=stamp.strftime('%Y-%m-%d')
        k=d.get_loc(stamp)
        ordered=ranked[key[:7]]
        a=ordered[~pd.Index(fam[ordered]).duplicated()]
        y=op[k+20,a]/op[k,a]-1
        y[~(obs[k+20,a]&obs[k,a])]=np.nan
        full=pd.Series(y)
        leaders=full.nlargest(int(np.ceil(full.count()/10))).index
        for g in [0,1,2,45,91]:
            kept=mask[g,h,a]
            seq=full.loc[kept]
            row=df.loc[key,z['labels'][g]]
            ic=-seq.dropna().rank().corr(pd.Series(seq.dropna().index,index=seq.dropna().index).rank())
            assert abs(ic-row.IC)<1.e-10 and seq.count()==row.mature
            assert abs(seq.iloc[:10].mean()-seq.median()-row.extra10)<1.e-10
            assert (~kept[leaders]).sum()==row.perse_decile
    print('IC e primi dieci verificati',area,len(z['dates'])*5,flush=True)

def paired_audit():
    d=np.load(T/'coppie_TR_0.npz')
    stages=np.load(T/'eventi.npy')
    m=np.load(T/'adattivo_TR.npz')
    mask=m['mask'];index=m['dates'].searchsorted(dates[d['ix']],side='right')-1
    assert (index>=0).sum()==43
    allowed=np.concatenate([base,np.ones((91,len(family)),bool)])
    for e,k in enumerate(index):
        if k<0:assert np.array_equal(stages[:,e],allowed)
        else:
            assert np.array_equal(stages[:91,e],base&mask[1,k])
            assert np.array_equal(stages[91:181,e],mask[2:,k])
            assert stages[181,e].all()
            for a in ('D','N'):
                pairs=d[a][:,e,:2].astype(int)
                assert np.take_along_axis(stages[:,e],pairs,axis=1).all()
    print('Piani TR verificati',43*2*len(stages),flush=True)

if __name__=='__main__':
    sys.path.insert(0,'et182')
    stats=[];tests=[];results={}
    late='--198' not in sys.argv
    p=prices()
    limits_and_switches(p,late)
    for case in ['A','L','Q','S','Qd','Sd']+(['A199','L199'] if late else []):results[case]=audit(case,p)
    for left,right in [('L','A'),('Q','L'),('S','L'),('S','Q'),('Qd','L'),('Sd','L'),('Sd','Qd')]:compare(left,right)
    if late:
        for x in ('A','L'):
            compare(x+'199',x)
            compare(x+'199',x+'199',True)
        paired_audit()
        for area in ['TR','EU','USA']:signal_test(area)
        rows=[history(m) for m in ['TR','EU','USA']]
        pd.DataFrame(rows,columns='area mesi esclusioni famiglieDistinte rientri'.split()).to_csv(O/'audit_storia.csv',index=False)
    pd.DataFrame(stats,columns='caso conti eseguiti stop maxErroreNAV casiCatalogoBase oltre10 oltre100'.split()).to_csv(O/'audit.csv',index=False,float_format='%.12g')
    pd.DataFrame(tests,columns='caso controllo modello gruppo n CAGR DD delta stressPeggiore rischioAggiunto senza3 passaMediane superiori passaSingoli senzaTrePeggiori'.split()).to_csv(O/'audit_soglie.csv',index=False,float_format='%.12g')
