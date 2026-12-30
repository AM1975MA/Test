"""Verifica dei rami e della cronologia. Non importa il simulatore o gli stimatori."""
from pathlib import Path
import numpy as np
import sys
from stallo import AREE, GRUPPI, save

assert __debug__
ORIZ=(5,10,21,42,63)
SORGENTE=Path('sim23')

def archivio(nome):
    with np.load(nome) as data:return dict(data)

def massimo(a,b,tol=1.e-9):
    a,b=np.asarray(a),np.asarray(b)
    assert a.shape==b.shape and np.array_equal(np.isnan(a),np.isnan(b))
    assert not np.isinf(a).any() and not np.isinf(b).any()
    gap=float(np.max(abs(a-b),where=np.isfinite(a),initial=0.))
    assert gap<=tol,(a.shape,gap)
    return gap

def sorgente(tag,mo,v):
    """Controllo saldi dei rami a tutte le durate e ricostruzione delle etichette."""
    x=archivio(SORGENTE/(tag+'_rami.npz'))
    z,path,y=x['z'],x['path'],x['y']
    with np.load('sim22/'+tag+'_fit.npz') as prev:
        np.testing.assert_array_equal(prev['z'],z)
        old=prev['rami']
    n=len(z);h,k=z[:,:2].astype(int).T
    assert path.shape==(n,5,64) and y.shape==(n,5,5)
    assert (h>=0).all() and (k<mo[-1]).all()
    assert np.all(np.diff(h)>0) and np.all(k-h==int(tag[-1]))
    assert np.all(z[:,4]>0.)
    # Nei calendari troncati la coda eccedente è mancante per tutte le quote.
    pos=k[:,None]+np.arange(64)
    obs=pos<=mo[-1]
    assert np.array_equal(np.isnan(path),np.broadcast_to(~obs[:,None],path.shape))
    assert np.all(path[np.isfinite(path)]>0.)
    np.testing.assert_array_equal(path[:,4][obs],v[pos[obs]])
    assert np.all(path[:,:,0]==v[k,None])
    fin=k+10<=mo[-1]
    np.testing.assert_array_equal(path[fin][:,[4,0,2],:11],old[fin])
    valid=k[:,None]+np.asarray(ORIZ)<=mo[-1]
    assert np.array_equal(np.isnan(y),np.broadcast_to(~valid[:,:,None],y.shape))
    diff=np.zeros_like(y)
    for j,d in enumerate(ORIZ):
        for a in range(5):diff[:,j,a]=(path[:,a,d]-path[:,0,d])*(1.e4/z[:,4])
    delta=massimo(diff,y)
    assert (y[valid][:,0]==0.).all()
    # La data di piano determina il mese della stima, l'asta la maturità.
    t=np.searchsorted(mo,h,'right')-1
    assert np.all((t>=0)&(t<82))
    counts=np.zeros((82,len(ORIZ)),int)
    checks=dict(panieri=1,episodi=n,saldi_rami=int(obs.sum()*5),confronti_100=int(obs.sum()),
                confronti_F22=int(fin.sum()*3*11),scarto_pb=delta)
    for j,d in enumerate(ORIZ):
        stop=k+d
        # Il primo mese utilizzabile è il primo con apertura >= fine + 5.
        first=np.searchsorted(mo[:-1],stop+5,side='left')
        counts[:,j]=np.bincount(first,minlength=83)[:82].cumsum()
        by_origin=np.searchsorted(stop,mo[:-1]-5,side='right')
        assert np.array_equal(counts[:,j],by_origin)
        used=np.flatnonzero(by_origin>=12)
        assert len(used)
        mins=mo[used]-stop[by_origin[used]-1]
        assert mins.min()>=5
        checks.update({f'esiti{d}':int(valid[:,j].sum()),f'margine{d}':int(mins.min())})
    assert np.all(np.diff(counts,axis=1)<=0)
    warm=counts[t,2]>=12
    checks.update(previsioni=int(warm.sum()),valutabili=int((warm&valid[:,2]).sum()))
    return z,y,t,counts,checks

def voto(cand,target,nt,default=0):
    """Ogni previsione candidata è quella del mese di proposta, prima dell'esito."""
    assert cand.shape==(len(target),3,5)
    usable=np.flatnonzero(np.isfinite(cand[:,0,-1]))
    winner=np.full(82,-1,int)
    for t in np.flatnonzero(nt>=12):
        idx=usable[usable<nt[t]][-48:]
        if len(idx)<8:
            winner[t]=default
        else:
            err=cand[idx,:,1:]-target[idx,None,1:]
            winner[t]=np.einsum('ijk,ijk->j',err,err).argmin()
    return winner

def ridge(x,yy,t,nt):
    p=np.full((len(x),3,5),np.nan)
    for u in np.unique(t[nt[t]>=12]):
        n=nt[u];iv=t==u
        xx=x[:n,1:];xc=xx.mean(0);yc=yy[:n].mean(0)
        a,d,bt=np.linalg.svd(xx-xc,full_matrices=False)
        z=(x[iv,1:]-xc)@bt.T
        v=a.T@(yy[:n]-yc)
        p[iv,0]=yc
        for j,r in enumerate([10.,100.],1):
            p[iv,j]=yc+(z*(d/(d*d+r)))@v
    return p

def kernel(x):
    dot=x@x.T
    d=(np.diag(dot)[None]+np.diag(dot)[:,None]-2*dot)/x.shape[1]
    return np.exp(-np.outer([0.,1.,4.],d).reshape(3,len(x),len(x)))

def simili(ker,yy,t,nt):
    n=len(yy)
    ready=np.arange(n)[None,:]<nt[t,None]
    w=ker*ready
    w/=np.where(nt[t]>=12,w.sum(2),np.nan)[:,:,None]
    p=(w@np.nan_to_num(yy)).transpose(1,0,2)
    pick=voto(p,yy,nt)
    return pick,w[pick[t],np.arange(n)],p[np.arange(n),pick[t]]

def quantili(qs,w,y,warm):
    # A parità di massa ammette gli estremi contigui della funzione a gradini.
    levels=np.array([.05,.25,.5,.75,.95])
    assert np.isnan(qs[~warm]).all()
    for j in range(5):
        cut=qs[warm,j,:,None]
        lo=(w[warm,None,:]*(y[:,j]<cut)).sum(2)
        hi=(w[warm,None,:]*(y[:,j]<=cut)).sum(2)
        assert np.all(lo<=levels+1.e-10) and np.all(hi>=levels-1.e-10)
        assert np.all(hi>lo) and np.all(np.diff(cut,axis=1)>=0.)

def leggi_stima(tag,mo,z,y,t,counts,stat):
    data=archivio(SORGENTE/(tag+'_fit.npz'))
    pred,pick,x,st=(data[k] for k in ('pred','pick','x','st'))
    np.testing.assert_array_equal(data['count'],counts)
    with np.load('sim22/'+tag+'_fit.npz') as prev:
        np.testing.assert_array_equal(x[:,:26],prev['x'])
        np.testing.assert_array_equal(st,prev['st'])
    assert pred.shape==(len(z),6,5) and pick.shape==(82,6)
    assert x.shape==(len(z),38) and np.isfinite(x).all()
    np.testing.assert_array_equal(x[:,34],data['peer']>=6)
    nt=counts[:,2];warm=nt[t]>=12
    assert np.all(np.isfinite(pred[warm]))
    assert np.all(np.isnan(pred[~warm]))
    assert np.all(abs(pred[warm,:,0])<1.e-10)
    active=nt>=12
    assert np.isin(pick[active],[0,1,2]).all() and (pick[~active]==-1).all()
    idx=np.arange(len(t));err=np.searchsorted(z[warm,1]+26,mo[:-1],side='right')
    early=active&(err<8)
    assert np.all(pick[early,:5]==0)
    assert np.all(pick[early,5]==1)
    stat.update(mesi_attivi=int(active.sum()),mesi_aggiustati=int((active&~early).sum()))
    # Medie e scarto standard dei differenziali sul 100% a 21 sedute.
    p=y[:,2]
    se=np.full((82,5),np.nan)
    for a in np.flatnonzero(active):
        tmp=p[:nt[a]]
        dev=tmp-tmp[:,[4]]
        se[a]=np.sqrt(np.sum((dev-dev.mean(axis=0))**2,axis=0)/(len(tmp)*(len(tmp)-1)))
    stat.update(scarto_margine=massimo(se,data['se']))
    scores=np.full_like(pred,np.nan)
    for j,ncol in enumerate([26,35]):
        cand=ridge(x[:,:ncol],p,t,nt)
        np.testing.assert_array_equal(pick[:,j],voto(cand,p,nt))
        scores[:,j]=cand[idx,pick[t,j]]
    mean=cand[:,0]
    stat.update(scarto_media=massimo(data['mean'],mean))
    # Controllo dei tre spazi di somiglianza, probabilità e quantili.
    for j,mat in enumerate([x[:,:35],x,np.c_[x[:,:26],x[:,35:]]],2):
        ker=kernel(mat)
        chosen,w,s=simili(ker,p,t,nt)
        np.testing.assert_array_equal(pick[:,j],chosen)
        scores[:,j]=s
        gain,loss,g,l=data['stats'][:,j-2].transpose(2,0,1)
        massimo(gain,w@(p>0));massimo(loss,w@(p<0))
        massimo(g*gain,w@np.maximum(0,np.nan_to_num(p)))
        massimo(l*loss,w@np.maximum(0,-np.nan_to_num(p)))
        if j==3:
            common=ker
            quantili(data['bounds'],w,p,warm)
    phase=np.full_like(y,np.nan)
    for j in range(5):
        chosen,w,s=simili(common,y[:,j],t,counts[:,j])
        np.testing.assert_array_equal(data['km'][:,j],chosen)
        phase[:,j]=s
    stat.update(scarto_orizzonti=massimo(phase,data['phase']))
    weights=(counts[t]>=12)*np.array([1.,1.,2.,1.,1.])
    blend=(weights[:,:,None]*np.nan_to_num(phase)).sum(1)/np.where(warm,weights.sum(1),np.nan)[:,None]
    combined=np.stack((mean,(mean+blend)/2,blend),axis=1)
    np.testing.assert_array_equal(pick[:,5],voto(combined,p,nt,1))
    scores[:,5]=combined[idx,pick[t,5]]
    stat.update(scarto_stime=massimo(scores,pred,1.e-7))
    ok=warm & (st[:,3]==1) & (st[:,2]==0) & ((st[:,0]==1)|(st[:,1]==1))
    flags=np.ones((len(z),7))
    flags[ok,:6]=scores[ok,:,-1]>=-1.e-9
    utility=scores[ok,5]-se[t[ok]]
    flags[ok,-1]=(4-(utility[:,::-1]>=utility.max(1,keepdims=True)-1.e-9).argmax(1))/4
    np.testing.assert_array_equal(flags,data['scelte'])
    stat.update(ammissibili=int(ok.sum()),confronti_scelte=flags.size,
                cambia_D_E=int((flags[:,-1]!=flags[:,-2]).sum()),
                frazioni_E=int(((flags[:,-1]>0)&(flags[:,-1]<1)).sum()))

def sintesi(batch):
    keys=list(batch[0])
    assert all(list(a)==keys for a in batch)
    def agg(k):
        vals=[a[k] for a in batch]
        if k.startswith('scarto'):return max(vals)
        if k.startswith('margine'):return min(vals)
        return sum(vals)
    return {k:agg(k) for k in keys}

def verifica(m,rami,solo):
    rows=[]
    with np.load(f'sim8/{m}_mercato.npz') as x,np.load(f'sim17r/{m}_nav.npz') as gg:
        np.testing.assert_array_equal(x['days'],gg['days'])
        mo=x['mo']
        for sc in ('c1','c2'):
            for tag,groups in [('catalogo',GRUPPI[:1]),('metà',GRUPPI[1:])]:
                if solo and tag=='metà':continue
                batch=[]
                for g in groups:
                    key=m+'_'+g+'_'+sc
                    z,y,t,counts,stat=sorgente(key,mo,gg[f'lungo_{g}_{sc}_g'])
                    if not rami:leggi_stima(key,mo,z,y,t,counts,stat)
                    batch.append(stat)
                rows.append(dict(area=m,scenario=sc,gruppo=tag,**sintesi(batch)))
    print(m,sum(a['episodi'] for a in rows),'episodi,',sum(a['valutabili'] for a in rows),'con previsione ed esito a 21 sedute',flush=True)
    return rows

if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x not in ('--rami','--catalogo')]
    assert all(x in AREE for x in args)
    rami='--rami' in sys.argv;solo='--catalogo' in sys.argv
    rows=[]
    for m in args or AREE:rows.extend(verifica(m,rami,solo))
    if not args and not solo and not rami:
        assert len(rows)==12 and sum(a['panieri'] for a in rows)==186
        save(rows,'maturazione.csv')
