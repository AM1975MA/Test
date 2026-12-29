"""F03. Replica esatta con denominatori variabili e propagazione della scelta sequenziale."""
from alberi import read,verify,panel,GROUPS,save,OUT
import numpy as np, math, sys
SOLO_R="--solo-r" in sys.argv
roles=('PRIMO','SECONDO','DUE_secondo')
labels=('R','RA','L','LA')
def master(p,seg,days,log,off,g,m):
    t=seg['ix']
    assert np.array_equal(t,p['audit'][:,1])
    assert np.array_equal(p['top'],seg['pairs'][:,:4]) and np.array_equal(p['days'],days)
    assert np.array_equal(seg['days'],days) and np.array_equal(seg['log'][:,0],t)
    result=[];parts=[];alt=[];pending=[];hist=[]
    tested=[0,0];ties=[0,0];mismatches=0
    def candidates(top,one):
        a,b=top[0].T
        def veto(avoid):return np.where(top[:,:,0]==avoid,top[:,:,1],top[:,:,0])
        left=veto(b);right=veto(a);seq=veto(left[one,np.arange(3)])
        return np.stack([left,right,seq])
    def choose(history,exact):
        use=history[-36:]
        if not use:return np.zeros((3,3),int),np.zeros((3,3),int),np.zeros((3,4,3),bool)
        den=[v[1] for v in use];vals=np.stack([v[exact+2] for v in use])
        joint=(vals>0).all(2);count=joint.sum(0)
        mult=math.lcm(*den)
        # Doppi ranghi medi su n+1. Intercetta e fattore radice di tre
        # si elidono tra candidati valutati sugli stessi mesi.
        scale=np.asarray([mult//d for d in den],dtype=object)
        agg=(np.where(joint[:,:,None,:],vals,0)*scale[:,None,None,None]).sum(0)
        best=(agg==agg.max(1,keepdims=True))&(count[:,None,:]>=12)
        winner=best.argmax(1)
        if SOLO_R:
            # Riproduce l'aritmetica originaria, cambiando solo le decisioni
            # per le quali R è a pari merito sul massimo esatto.
            f=(vals/np.array(den)[:,None,None,None]-1)*np.sqrt(3)
            avg=np.where(joint[:,:,None,:],f,0.).sum(0)/np.maximum(count[:,None,:],1)
            floating=np.where(count>=12,avg.argmax(1),0)
            if not exact:np.testing.assert_array_equal(floating,aa)
            winner=np.where(best[:,0],0,floating)
        return winner,count,best
    for i,dt in enumerate(t):
        while pending and pending[0][0]+26<=dt:
            h,ix,c0,c1=pending.pop(0)
            end=h+21
            assert end<=dt-5
            v=log[off+end,ix]-log[off+h,ix];ok=np.isfinite(v)
            arr=np.sort(v[ok]);rank=np.zeros(log.shape[1],int)
            rank[ix[ok]]=arr.searchsorted(v[ok])+arr.searchsorted(v[ok],'right')+1
            hist.append((end,len(arr)+1,rank[c0],rank[c1]))
        info=seg['log'][i];aa=info[2:11].reshape(3,3)
        assert info[1]==(hist[-1][0] if hist else -1)
        old,cnt,bb=choose(hist,0)
        new,corr,cc=choose(hist,1)
        assert np.array_equal(info[11:],cnt.ravel())
        assert not ((cnt>=12)&~np.take_along_axis(bb,aa[:,None,:],axis=1)[:,0]).any()
        assert np.all(aa[cnt<12]==0)
        for k,(b,n) in enumerate([(bb,cnt),(cc,corr)]):
            tested[k]+=int((n>=12).sum());ties[k]+=int((b.sum(1)>1).sum())
        top=p['top'][i]
        c0=candidates(top,aa[0]);c1=candidates(top,new[0])
        s0=np.take_along_axis(c0,aa[:,None,:],axis=1)[:,0]
        s1=np.take_along_axis(c1,new[:,None,:],axis=1)[:,0]
        s2=np.take_along_axis(c0,old[:,None,:],axis=1)[:,0]
        left,right=top[0].T
        def resolve(s):
            a,b,c=s
            return np.stack([np.c_[a,right],np.c_[left,b],np.c_[a,c]])
        assert np.array_equal(resolve(s0),seg['pairs'][i,4:])
        adjusted=resolve(s1); alt.append(adjusted)
        assert (adjusted[:,:,0]!=adjusted[:,:,1]).all() and p['keep'][adjusted].all()
        when=str(days[dt])[:10]
        for j,k in np.argwhere(bb.sum(1)>1):
            result.append(dict(area=m,gruppo=g,data=when,ruolo=roles[j],voto=k+1,validi=cnt[j,k],
                archivio=labels[aa[j,k]],regola=labels[old[j,k]],metodo_diverso=int(old[j,k]!=aa[j,k]),
                R_saltato=int(old[j,k]==0 and aa[j,k]!=0),nome_diverso=int(s0[j,k]!=s2[j,k])))
        for j,k in np.argwhere((adjusted!=seg['pairs'][i,4:]).any(2)):
            parts.append(dict(area=m,gruppo=g,data=when,ramo=['PRIMO','SECONDO','DUE'][j],voto=int(k)+1,
             diverso_primo=int(adjusted[j,k,0]!=seg['pairs'][i,j+4,k,0]),
             diverso_secondo=int(adjusted[j,k,1]!=seg['pairs'][i,j+4,k,1])))
        mismatches+=int((old!=new).sum())
        ix=p['ids'][slice(*p['ends'][i:i+2])]
        pending.append((dt,ix,c0,c1))
    alt=np.stack(alt)
    changed=(alt!=seg['pairs'][:,4:]).any(3)
    if changed.any():np.save(OUT/f'corrette_{g}_{m}.npy',alt)
    s=dict(area=m,gruppo=g,revisioni=len(t),testati=tested[0],massimi_pari=ties[0],
           metodi_diversi=sum(r['metodo_diverso'] for r in result),R_saltato=sum(r['R_saltato'] for r in result),
           nomi_diversi=sum(r['nome_diverso'] for r in result),testati_ricorsivi=tested[1],pari_ricorsivi=ties[1],
           differenze_metodo_indirette=mismatches,revisioni_toccate=changed.any((1,2)).sum(),
           PRIMO=changed[:,0].sum(),SECONDO=changed[:,1].sum(),DUE=changed[:,2].sum())
    return s,result,parts
if __name__=='__main__':
    verify()
    totals=[];cases=[];changes=[]
    for m in ['TR','USA','EU']:
        days,log,off,mo=panel(m)
        for g in GROUPS:
            p=read('pred',g,m);seg=read('seg',g,m)
            s,r,d=master(p,seg,days,log,off,g,m)
            totals.append(s);cases.extend(r);changes.extend(d)
        print(m,{k:sum(v[k] for v in totals[-31:]) for k in list(s)[2:]},flush=True)
    save('spareggi.csv',totals);save('massimi.csv',cases);save('effetti.csv',changes)
