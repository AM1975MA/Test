"""F22, ricostruzione indipendente delle scelte storiche, senza importare la strategia."""
import sys
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from stallo import AREE,GRUPPI,REGOLE,SCENARI,distanza,save

assert __debug__
EPS=1e-12
def scarto(x,y,tol=4e-12):
    x,y=np.asarray(x),np.asarray(y)
    assert x.shape==y.shape
    assert (np.isnan(x)==np.isnan(y)).all()
    assert not (np.isinf(x)|np.isinf(y)).any()
    delta=np.max(np.abs(x-y),where=np.isfinite(x),initial=0.)
    assert delta<=tol,delta
    return float(delta)

def osserva(e,z,age,lag,stress):
    """Indicatori ricavati in blocco dai prezzi dei tre strumenti osservati."""
    h,k,a,b=z[:,:4].T.astype(int)
    assert (np.diff(k)>0).all() and (k==h+lag).all()
    assert (h>=0).all() and (k<e['mo'][-1]).all()
    assert (a!=b).all() and (a!=e['bm']).all() and (b!=e['bm']).all()
    assert (z[:,4:7]>0).all() and (z[:,7]>=-1e-6).all()
    which=np.c_[a,b,np.full(len(a),int(e['bm']))]
    prev=z[:,4]
    dyn=np.ones((len(z),26))
    dyn[:,1:4]=z[:,5:8]/prev[:,None]
    dyn[:,4]=z[:,8]/.15
    quotes=(k[:,None],which[:,:2])
    volume=np.fmax(0.,e['pc'][quotes]*e['med'][quotes])
    dyn[:,5:7]=np.log10(1+volume/prev[:,None])-2.
    valid=h>21
    returns={}
    end=(h[:,None]-1,which)
    for j,(d,s) in enumerate(zip((1,5,21,63),(.02,.04,.08,.15))):
        start=(h[:,None]-1-d,which)
        seen=e['ok'][start]&e['ok'][end]&(h[:,None]>d)
        if d in (5,21):
            valid&=(seen&(e['op'][start]>0)&(e['op'][end]>0)).all(axis=1)
        rate=np.divide(e['op'][end],e['op'][start],out=np.ones(which.shape),where=seen)-1.
        returns[d]=rate
        dyn[:,7+4*j:11+4*j]=np.c_[rate[:,:2],rate[:,0]-rate[:,1],rate[:,2]]/s
    cost=(.006 if stress else .003)+2/np.min(z[:,5:7],axis=1)
    spread=np.where(valid,np.diff(returns[5][:,:2],axis=1).ravel(),0.)
    calm_market=valid&(abs(returns[21][:,2])<=.03)
    calm_pair=valid&(abs(spread)<=.02)
    calm=calm_market|calm_pair
    stalled=(h>0)&(age[h-1]>=63)
    fast,slow=returns[5][:,1],returns[21][:,1]
    hot=valid&(((slow>=.10)&(fast>slow*5/21))|((fast>=.05)&(spread>=.03)))
    dyn[:,23:]=np.c_[cost/.01,calm,stalled]
    hints=np.c_[calm,stalled,hot,valid,cost,spread,calm_market,calm_pair]
    return np.clip(dyn,-3.,3.),hints

def riscontri(e,z,fit,age,g,ordg,r,appendice=False):
    """Il riferimento è il percorso di g, compresi gli eventuali giorni di stallo precedenti."""
    k=z[:,1].astype(int)
    complete=k+10<len(g)
    r['episodi']=len(k);r['maturi']=int(complete.sum())
    r['senza_esito']=int((~complete).sum())
    k=k[complete]
    paths=fit['rami'][complete]
    assert paths.shape==(len(k),3,11)
    assert (paths>0).all()
    np.testing.assert_array_equal(paths[:,0,:],g[k[:,None]+np.arange(11)])
    np.testing.assert_array_equal(paths[:,0,0],paths[:,1,0])
    np.testing.assert_array_equal(paths[:,0,0],paths[:,2,0])
    idx=np.searchsorted(ordg['day'],np.c_[k,k+10])
    paid=np.r_[0.,ordg['fee'].cumsum()]
    fees=paid[idx[:,1]]-paid[idx[:,0]]
    r['scarto_spesa_g']=scarto(fees,fit['fees'][complete,0],tol=1.e-7)
    assert np.isfinite(fit['fees'][complete]).all() and (fit['fees'][complete]>=0).all()
    # I tre rami partono con la stessa età al saldo iniziale. Si percorrono
    # gli undici punti senza riutilizzare i contatori del simulatore.
    highest=np.repeat(g[k-age[k],None],3,axis=1)
    since=np.repeat(age[k,None],3,axis=1)
    stall=np.zeros_like(since)
    gap=np.zeros_like(highest,dtype=float)
    for date in range(1,11):
        now=paths[:,:,date]
        since=np.where(now>=highest,0,since+1)
        stall+=since>=63
        highest=np.maximum(now,highest)
        gap+=(highest-now)/highest/10.
    assert np.array_equal(stall[:,0],(age[k[:,None]+np.arange(1,11)]>=63).sum(axis=1))
    ref=paths[:,0:1]
    disadvantage=ref-paths[:,1:]
    amount=z[complete,4:5]
    delta=-disadvantage[:,:,-1]/amount
    loss=np.maximum(0.,disadvantage[:,:,[1,3,5]].max(axis=2))/amount
    asym=delta-.5*loss
    days=stall[:,1:]-stall[:,:1]
    utility=asym-days/1000.
    if appendice:
        utility=asym+gap[:,:1]-gap[:,1:]
        r["episodi_profondita_diversa"]=int((np.ptp(gap,axis=1)>EPS).sum())
    results=np.full((len(z),6),np.nan)
    results[complete]=np.c_[delta,asym,utility]
    r['scarto_esiti']=scarto(fit['y'],results)
    r['episodi_stallo_diverso']=int(np.any(days!=0,axis=1).sum())
    r['episodi_rinuncia']=int(np.any(loss>0,axis=1).sum())
    return results

def regressioni(x,y,elapsed):
    """SVD della matrice centrata e ponderata, con intercetta libera."""
    b=np.zeros((4,x.shape[1],y.shape[1]))
    b[0,0]=y.mean(axis=0)
    for choice,lam in enumerate((10.,100.,30.),1):
        wt=np.ones(len(x)) if choice<3 else np.power(.5,elapsed/126.)
        a=x[:,1:]
        xm=np.average(a,axis=0,weights=wt)
        ym=np.average(y,axis=0,weights=wt)
        w=np.sqrt(wt)[:,None]
        u,d,v=np.linalg.svd((a-xm)*w,full_matrices=False)
        mat=(v.T*(d/(d*d+lam)))@u.T@((y-ym)*w)
        b[choice,1:]=mat
        b[choice,0]=ym-xm@mat
    return b

def storico(mo,z,x,y,fit,r):
    h,k=z[:,:2].T.astype(int)
    months=np.digitize(h,mo)-1
    forecasts=np.full((len(z),4,6),np.nan)
    net=np.full((len(z),6),np.nan)
    counts=np.zeros((82,3),int);counts[:,2]=-1
    choices=np.zeros((82,6),int)
    coef=np.zeros((82,x.shape[1],6))
    delay=np.iinfo(np.int32).max
    for t,beg in enumerate(mo[:-1]):
        done=np.arange(np.searchsorted(k+10,beg-5,side='right'))
        assert np.isfinite(y[done]).all() and np.all(months[done]<t)
        measured=done[np.isfinite(forecasts[done,0,0])]
        counts[t,:2]=len(done),len(measured)
        if len(done):
            counts[t,2]=k[done[-1]]+10
            delay=min(delay,int(beg-counts[t,2]))
        if len(done)<12:
            continue
        if len(measured)>=8:
            online=measured[-48:]
            deviation=forecasts[online]-y[online,None,:]
            error=np.einsum('icp,icp->cp',deviation,deviation)
            choices[t]=error.argmin(axis=0)
        beta=regressioni(x[done],y[done],beg-k[done])
        here=np.flatnonzero(months==t)
        forecasts[here]=np.einsum('np,mpy->nmy',x[here],beta)
        jj=np.arange(6)
        coef[t]=beta[choices[t],:,jj].T
        net[here]=forecasts[here][:,choices[t],jj]
    np.testing.assert_array_equal(counts,fit['count'])
    np.testing.assert_array_equal(choices,fit['choice'])
    r['scarto_beta']=scarto(coef,fit['coef'])
    r['scarto_stime']=scarto(net,fit['pred'])
    r['scarto_metodi']=scarto(forecasts,fit['test'])
    r['intervallo_min']=delay
    assert delay>=5
    r['mesi_attivi']=int((counts[:,0]>=12).sum())
    r['mesi_selezione']=int((counts[:,1]>=8).sum())
    r['stime_interne']=int(np.isfinite(net[:,0]).sum())
    for i,name in enumerate(('media','ridge10','ridge100','ridge30')):
        r['obiettivi_'+name]=int((choices[counts[:,0]>=12]==i).sum())
    return counts,coef,net

def frazioni(state,net):
    """Ordine di spareggio per quota decrescente. L'intero ha vantaggio nullo."""
    calm,stall,hot,ok=state[:,:4].astype(bool).T
    cost,spread=state[:,4:6].T
    answer=np.ones((len(net),len(REGOLE)))
    answer[calm,0]=.5
    answer[calm&(spread<=2*cost),1]=.5
    answer[calm&(spread<=cost),1]=0.
    ready=ok&np.isfinite(net).all(axis=1)
    for col,name in enumerate(REGOLE[2:],2):
        take=ready.copy()
        if name in 'TQP':take&=~hot
        if name=='Q':take&=calm
        if name=='P':take&=calm|stall
        j={'N':0,'F':0,'R':2,'T':2,'Q':2,'P':4}[name]
        scores=np.zeros((len(net),3))
        scores[:,1:]=net[:,[j+1,j]]
        if name=='N':scores[:,1]=-np.inf
        if j>0:scores[:,1:][net[:,[1,0]]<=0]=-np.inf
        which=np.argmax(scores[take]>=scores[take].max(axis=1,keepdims=True)-EPS,axis=1)
        answer[take,col]=1.-.5*which
    return answer

def valuta_previsioni(mo,z,raw,lag,age,values,counts,beta,name,scenario,r):
    assert raw.ndim==2 and raw.shape==(len(z),24)
    assert np.isfinite(raw[:,:16]).all() and np.isfinite(raw[:,22:]).all()
    code=REGOLE.index(name)
    x,live=osserva(values,z,age,lag,scenario.startswith('s'))
    t=np.digitize(z[:,0],mo)-1
    assert (t>=0).all() and (t<82).all()
    predicted=np.einsum('np,npy->ny',x,beta[t])
    predicted[counts[t,0]<12]=np.nan
    compare=np.c_[raw[:,10:16],raw[:,22:24]]
    r['scarto_stato_esterno']=max(r['scarto_stato_esterno'],scarto(compare,live))
    r['scarto_stima_esterna']=max(r['scarto_stima_esterna'],scarto(raw[:,16:22],predicted))
    intended=frazioni(live,predicted)[:,code]
    np.testing.assert_array_equal(intended,raw[:,9])
    r['decisioni_esterne']+=len(raw)
    r['previsioni_esterne']+=int(np.isfinite(predicted[:,0]).sum())
    r['non_validi']+=int((live[:,3]==0).sum())
    assert np.isin(raw[:,9],[0.,.5,1.]).all()
    return live,predicted

def controlla_scelte_p(acts,rami,fees,nav,ordini):
    k=acts[:,1].astype(int)
    completo=k+10<len(nav)
    pos=np.flatnonzero(completo)
    assert rami.shape==(len(k),3,11)
    assert np.isfinite(rami[pos]).all() and np.isnan(rami[~completo]).all()
    assert np.isfinite(fees[pos]).all() and (fees[pos]>=0.).all() and np.isnan(fees[~completo]).all()
    origini=np.r_[k[1:],len(nav)-1]
    branch=np.where(acts[:,9]==1.,0,np.where(acts[:,9]==0.,1,2))
    fino=np.minimum(origini[pos],k[pos]+10)
    esiti=rami[pos,branch[pos],:]
    stop_before=np.arange(11)[None,:]<=fino[:,None]-k[pos,None]
    np.testing.assert_array_equal(esiti[stop_before],nav[k[pos,None]+np.arange(11)][stop_before])
    np.testing.assert_array_equal(rami[pos,:,0],np.repeat(nav[k[pos],None],3,axis=1))
    interi=pos[fino==k[pos]+10]
    ix=np.searchsorted(ordini['day'],np.c_[k[interi],k[interi]+10])
    paid=np.r_[0.,ordini['fee'].cumsum()]
    err=scarto(paid[ix[:,1]]-paid[ix[:,0]],fees[interi,branch[interi]],tol=1.e-7)
    return dict(P_episodi=len(k),P_completi=int(completo.sum()),P_non_interrotti=len(interi),
                P_saldi_comuni=int(stop_before.sum()),scarto_spesa_P=err)

def separa(mo,z,nav,rami,st,pred,area,sc,origine):
    # La sostituzione del punteggio P con quello di R conserva i filtri di P.
    # Questo conta i casi di decisione diversa nello stesso stato, senza
    # concatenare interventi né modificare i saldi del conto esterno.
    k=z[:,1].astype(int)
    full=k+10<len(nav)
    choice=frazioni(st,pred)
    same=pred.copy()
    same[:,4:]=same[:,2:4]
    no_stall=frazioni(st,same)[:,-1]
    dif=no_stall!=choice[:,-1]
    alt_filter=no_stall!=choice[:,REGOLE.index('T')]
    valid=st[:,3].astype(bool)
    early=(st[:,0]>0)|(st[:,1]>0)
    allow=early & valid & (st[:,2]==0)&np.isfinite(pred[:,0])
    assert not dif[~allow].any()
    # I tre rami sono misurati rispetto al massimo passato del proprio conto.
    eta=distanza(nav)
    d=np.zeros((len(k),3),int)
    p=k[full]
    peak=np.repeat(nav[p-eta[p],None],3,axis=1)
    elapsed=np.repeat(eta[p,None],3,axis=1)
    for i in range(1,11):
        endpoint=rami[full,:,i]
        elapsed=np.where(endpoint>=peak,0,elapsed+1)
        peak=np.maximum(peak,endpoint)
        d[full]+=elapsed>=63
    mask=(np.ptp(d,axis=1)>0)
    ret=[]
    for label,a,b in [('82',0,82),('36',24,60)]:
        use=(k>=mo[a])&(k<mo[b])
        def n(expr):return int(np.sum(expr&use))
        usable=use&(k+10<=mo[b])
        chosen=choice[:,-1]
        ret.append(dict(area=area,scenario=sc,origine=origine,mesi=label,episodi=int(use.sum()),
                dieci_aperture=int(usable.sum()),stallo_diverso=int((mask&usable).sum()),
                ammissibili=n(allow),ammissibili_con_esito=n(allow&usable),ammissibili_stallo_diverso=n(allow&usable&mask),
                solo_penalita=n(dif),solo_filtro=n(alt_filter),P_vs_T=n(choice[:,REGOLE.index('T')]!=chosen),
                zero=n(chosen==0.),meta=n(chosen==.5),intero=n(chosen==1.)))
    return ret

def area(m,appendice=False):
    data_dir='sim22d' if appendice else 'sim22'
    rules='P' if appendice else REGOLE
    records=[]; ablation=[]
    with ExitStack() as st:
        def load(source,tag):
            return st.enter_context(np.load(f'{source}/{m}_{tag}.npz'))
        raw=load('sim8','mercato')
        e={key:raw[key] for key in ('op','pc','ok','med','mo','bm')}
        mo=e['mo']
        days=raw['days']
        np.testing.assert_array_equal(mo,np.unique(days.astype('datetime64[M]'),return_index=True)[1])
        g0=load('sim17r','nav');og0=load('sim17r','ordini')
        actions=load(data_dir,'azioni');nav=load(data_dir,'nav');orders=load(data_dir,'ordini')
        branches=load(data_dir,'rami')
        assert len(actions.files)==128*len(rules)
        for group in GRUPPI:
            for lag in (1,2):
                prefix=f'lungo_{group}_c{lag}_g'
                age=distanza(g0[prefix])
                with np.load(f'{data_dir}/{m}_{group}_c{lag}_fit.npz') as data:
                    f=dict(data)
                z=f['z']
                r=dict(area=m,gruppo='catalogo' if group=='FULL' else 'metà',ritardo=lag,conti_interni=1)
                x,hints=osserva(e,z,age,lag,False)
                r['scarto_indicatori']=scarto(x,f['x'])
                r['scarto_stato']=scarto(hints,f['st'])
                y=riscontri(e,z,f,age,g0[prefix],og0[prefix],r,appendice)
                counts,beta,pred=storico(mo,z,x,y,f,r)
                expected=frazioni(hints,pred)
                if appendice:
                    expected=expected[:,[-1]]
                    with np.load(f'sim22/{m}_{group}_c{lag}_fit.npz') as before:
                        for name in ('z','x','st','fees','rami'):
                            np.testing.assert_array_equal(before[name],f[name])
                        for name in ('y','pred','choice'):
                            np.testing.assert_array_equal(before[name][:,:4],f[name][:,:4])
                        different=expected[:,0]!=before['azioni'][:,-1]
                        r['D_vs_P_82']=int(different.sum())
                        r['D_vs_P_36']=int((different&(z[:,1]>=mo[24])&(z[:,1]<mo[60])).sum())
                np.testing.assert_array_equal(expected,f['azioni'])
                r['decisioni_interne']=f['azioni'].size
                if group=='FULL':
                    ablation.extend(separa(mo,z,g0[prefix],f['rami'],hints,pred,m,'c'+str(lag),'g'))
                r.update(decisioni_esterne=0,previsioni_esterne=0,non_validi=0,scarto_stato_esterno=0.,scarto_stima_esterna=0.,
                         P_episodi=0,P_completi=0,P_non_interrotti=0,P_saldi_comuni=0,scarto_spesa_P=0.)
                for sc in ('c'+str(lag),'s'+str(lag)):
                    for start in (['lungo','breve'] if group=='FULL' else ['lungo']):
                        for name in rules:
                            key=f'{start}_{group}_{sc}_{name}'
                            raw=actions[key]
                            if start=='breve':assert (raw[:,0]>=mo[48]).all()
                            observed,forecast=valuta_previsioni(mo,raw[:,:9],raw,lag,age,e,counts,beta,name,sc,r)
                            if start=='lungo' and name=='P' and group=='FULL':
                                paths=branches[key]; cost=branches[key+'_spesa']
                                vals=controlla_scelte_p(raw,paths,cost,nav[key],orders[key])
                                for k,val in vals.items():
                                    r[k]=max(r[k],val) if k.startswith('scarto') else r[k]+val
                                ablation.extend(separa(mo,raw,nav[key],paths,observed,forecast,m,sc,'P'))
                records.append(r)
    out={}
    for rec in records:
        g=rec['gruppo'],rec['ritardo']
        if g not in out:
            out[g]=rec.copy()
            continue
        row=out[g]
        for k,v in rec.items():
            if k in ('area','gruppo','ritardo'):continue
            if k.startswith('scarto'):row[k]=max(row[k],v)
            elif k=='intervallo_min':row[k]=min(row[k],v)
            else:row[k]+=v
    return list(out.values()),ablation

def run(markets=AREE,before=lambda m:None,appendice=False):
    reports=[];targets=[]
    for m in markets:
        before(m)
        a,b=area(m,appendice)
        reports.extend(a);targets.extend(b)
        print(m,{k:(max if k.startswith('scarto') else min if k=='intervallo_min' else sum)(x[k] for x in a)
                 for k in a[0] if k not in ('area','gruppo','ritardo')},flush=True)
        print([x for x in b if x['scenario']=='c1'],flush=True)
    if tuple(markets)==AREE:
        assert len(reports)==12 and len(targets)==36
        if appendice:
            def cambia(r):
                return {k.replace('P_', 'D_').replace('_P', '_D') if k not in ('D_vs_P_36','D_vs_P_82') else k:
                        ('D' if v=='P' else v) for k,v in r.items()}
            save(list(map(cambia,reports)),'scelte_D.csv')
            save(list(map(cambia,targets)),'penalita_D.csv')
        else:
            save(reports,'scelte.csv')
            save(targets,'penalita.csv')

if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--distanza']
    assert all(x in AREE for x in args)
    run(args or AREE,appendice="--distanza" in sys.argv[1:])
