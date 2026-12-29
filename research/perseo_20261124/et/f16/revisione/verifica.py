"""Verifica separata F16. Nessun import dai moduli della simulazione."""
import csv
import sys
from collections import deque
from contextlib import ExitStack
from pathlib import Path
import numpy as np

assert __debug__
EPS=1e-12
CAND='Zhabodervx'
GRUPPI=['FULL']+[f'{n:02d}{l}' for n in range(1,16) for l in 'AB']

def confronta(coppie):
    delta=0.
    for key,a,b in coppie:
        if np.issubdtype(a.dtype,np.integer) or a.dtype==bool:
            np.testing.assert_array_equal(a,b,err_msg=key)
        else:
            np.testing.assert_allclose(a,b,atol=2e-12,rtol=0,equal_nan=True,err_msg=key)
            delta=max(delta,float(np.max(np.abs(a-b),where=np.isfinite(a),initial=0.)))
    return delta

def calendario(days):
    di=days.astype('datetime64[D]').astype(int)
    assert np.all(np.diff(di)>0)
    # Il giorno zero NumPy è un giovedì.
    def primi(a):return np.r_[0,np.flatnonzero(a[1:]!=a[:-1])+1]
    h=primi((di+3)//7)
    t=primi(days.astype('datetime64[M]'))
    assert t.size==83 and t[-1]==len(days)-1
    return h[(h>=64)&(h+1<len(days))],t

def settimane(days,nav,prima,prova):
    h,_=calendario(days)
    np.testing.assert_array_equal(h,prima['h'])
    np.testing.assert_array_equal(h,prova['h'])
    x=prima['x']
    assert np.isfinite(x).all() and x.shape==(len(h),18)
    np.testing.assert_array_equal(x,prova['x'])
    n=len(h);inizio=0;gap=len(days)
    val=[deque(maxlen=52),deque(maxlen=52)]
    memo=np.full((n,4,2),np.nan)
    ob=np.full((n,2),np.nan)
    base=ob.copy();sc=ob.copy()
    sel=np.full((n,2),-1)
    nv=np.zeros_like(sel)
    num=np.zeros(len(h),int)
    for i,oggi in enumerate(h):
        while inizio<i and h[inizio]+27<=oggi:
            j=inizio
            entrata=h[j]+1
            dati=nav[entrata:entrata+22]
            assert len(dati)==22 and entrata+21<=oggi-5
            gap=min(gap,oggi-entrata-21)
            perdita=max(1.-u/dati[0] for u in dati[1:])
            ob[j,0]=float(perdita>=0.03)
            if ob[j,0]:ob[j,1]=perdita
            for k in (0,1):
                if np.isfinite(ob[j,k]) and np.isfinite(memo[j,0,k]):
                    val[k].append((ob[j,k]-memo[j,:,k])**2)
            inizio+=1
        num[i]=inizio
        if inizio<26:continue
        sq=np.square(x[i]-x[:inizio])
        a=sq[:,:15].sum(1)/15.
        b=sq[:,15:].sum(1)/3.
        breve=.5**((i-np.arange(inizio))/26.)
        w0=.5**(2*a);w2=.5**(a+b)
        pesi=np.column_stack([w0,w0*breve,w2,w2*breve])
        for k in (0,1):
            target=ob[:inizio,k]
            use=np.isfinite(target)
            if not use.any():
                assert k==1 and not val[k]
                memo[i,:,k]=.03
                base[i,k]=sc[i,k]=.03
                continue
            avg=base[i,k]=target[use].mean()
            ww=pesi[use]
            memo[i,:,k]=avg+((target[use]-avg)[:,None]*ww).sum(0)/(4+ww.sum(0))
            nv[i,k]=len(val[k])
            if len(val[k])<13:
                sc[i,k]=np.mean(memo[i,:,k])
            else:
                costo=np.array(val[k]).sum(0)/len(val[k])
                sel[i,k]=next(j for j,e in enumerate(costo) if e<=min(costo)+EPS)
                sc[i,k]=memo[i,sel[i,k],k]
    delta=confronta((key,v,prova[key]) for key,v in {
        'p':memo,'pred':sc,'nval':nv,'sel':sel,'base':base,'n':num}.items())
    assert gap>=5
    rr=sc[:,0]-base[:,0]>EPS
    vv=rr & (sc[:,0]*sc[:,1]-base[:,0]*base[:,1]>EPS)
    riprende=(x[:,0]>0)&(prima['pred'][:,3]>=prima['base'][:,3]-EPS)
    riprende|=(x[:,10]>0)&(prima['pred'][:,4]>prima['base'][:,4]+EPS)
    flag=np.zeros((len(days),3),bool)
    for j,d in enumerate(h):
        stop=h[j+1] if j+1<n else len(days)
        flag[d:stop]=(rr[j],vv[j],vv[j] and not riprende[j])
    return dict(settimane=n,previsioni=int(np.isfinite(sc[:,0]).sum()),
                etichette_maturate=inizio,eventi_maturati=int(np.nansum(ob[:,0])),
                selezioni_rischio=int(sum(sel[:,0]>=0)),selezioni_gravita=int(sum(sel[:,1]>=0)),
                embargo_sett=int(gap),errore_sett=delta),flag

def mesi(days,nav,ctrl,misure,g):
    _,m=calendario(days)
    n=len(m)-1;d=len(CAND)
    assert nav.shape==(2,d,len(days)) and np.all(nav>0) and np.all(ctrl>0)
    mm=np.full((n,d,2),np.nan)
    pron=np.full((n,d),np.nan)
    osservato=pron.copy()
    stato=np.full((n,d),-1)
    storico=np.zeros((n,d))
    voti=np.zeros((n,3+4*d))
    pesi=np.zeros((n,n))
    scelte=np.zeros((n,4),int)
    forti=[];ero=deque(maxlen=24);guadagni=np.ones((2,d))
    c=0;gap=len(days);veto=0
    def esito(j):
        return np.log(nav[:,:,m[j+1]]/nav[:,:,m[j]])
    for t,oggi in enumerate(m[:-1]):
        while c<t and m[c+1]<=oggi-5:
            a=m[c];b=m[c+1];gap=min(gap,oggi-b)
            ln=esito(c)
            osservato[c]=(ln[1]-ln[0])-(ln[1,0]-ln[0,0])
            if np.isfinite(mm[c]).all():
                ero.append((mm[c]-osservato[c,:,None])**2)
            if ctrl[b]/ctrl[a]>=1.1:
                forti.append(c)
                base=max(ln[0,0],np.log(ctrl[b]/ctrl[a]))
                storico[c]=-2*np.clip(base-ln[0],0,None)
                guadagni*=np.exp(ln-ln[:,:1])
            else:
                picco=np.max(nav[0,:,:b+1],axis=1)
                ultimo=np.max(nav[0,:,max(0,b-62):b+1],axis=1)
                storico[c]=ln[0]+np.minimum(ln[0],0)/2-.01*(ultimo<picco)
            c+=1
        if c:
            rec=.5**(np.arange(c-1,-1,-1)/6.)
            mm[t,:,0]=osservato[:c].mean(0)
            mm[t,:,1]=np.average(osservato[:c],axis=0,weights=rec)
            if len(ero)<6:
                pron[t]=mm[t].mean(1)
            else:
                e=np.asarray(ero).mean(0)
                stato[t]=(e[:,0]-e[:,1]>EPS).astype(int)
                pron[t]=np.choose(stato[t],mm[t].T)
            lung=np.sqrt(rec)
            pesi[t,:c]=.5*(1/c+lung/lung.sum())
        malus=np.nan_to_num(pron[t])
        base=(storico*pesi[t,:,None]).sum(0)
        corretto=base-np.where(malus<0,-1.5*malus,.5*malus)
        ok=guadagni>=(.99*np.exp(-EPS))
        doppio=ok[0]&ok[1]
        voti[t]=np.r_[c,m[c] if c else -1,len(forti),base,corretto,ok[0],doppio]
        if c>=12 and len(forti)>=2:
            tutti=np.ones(d,bool)
            for s,(u,mask) in enumerate([(base,tutti),(corretto,tutti),(base,ok[0]),(corretto,doppio)]):
                scelte[t,s]=next(j for j in np.flatnonzero(mask) if u[j]>=max(u[mask])-EPS)
            veto+=int(scelte[t,1]!=scelte[t,3])
    assert gap>=5
    # Soltanto per riconciliare il consuntivo del file pesi.
    for j in range(c,n):
        ln=esito(j)
        osservato[j]=(ln[1]-ln[0])-(ln[1,0]-ln[0,0])
    delta=confronta((k,v,misure[g+'_'+k]) for k,v in {
        'scelte':scelte,'voti':voti,'pesi':pesi,'ritardo':pron,
        'modelli':mm,'memoria':stato,'esito':osservato}.items())
    return dict(mesi=n,scelte=n*4,ritardi_finiti=int(np.isfinite(pron[:,1:]).sum()),
                veti_L_P=veto,embargo_mesi=int(gap),errore_mesi=delta)

def run(L,Z,F,U,D):
    D.mkdir(parents=True,exist_ok=True)
    dati=[]
    for area in ('TR','USA','EU'):
        with ExitStack() as stack:
            def file(folder,tag):
                return stack.enter_context(np.load(folder/f'{area}_{tag}.npz'))
            l,z,h,u=[file(folder,'nav') for folder in (L,Z,F.parent/'sim15b',U)]
            days=l['days']
            for f in z,h,u:np.testing.assert_array_equal(days,f['days'])
            mis=file(U,'pesi')
            qz=file(Z,'piani');qu=file(U,'piani')
            for g in GRUPPI:
                def curva(d,k,s):return d[f'lungo_{g}_c{s}_{k}']
                nav=np.array([[curva(z if k=='Z' else h if k=='h' else u,k,s)
                               for k in CAND] for s in (1,2)])
                with np.load(F/f'{area}_{g}_fit.npz') as old,np.load(U/f'{area}_{g}_fit.npz') as new:
                    tab,flags=settimane(days,nav[0,0],dict(old),dict(new))
                q=qz[g+'_Z_q']
                for i,k in enumerate('rvx'):
                    use=flags[:,i]&(q[:,0]+q[:,1]==1.)&(q[:,1]>=.25)
                    pred=q.copy()
                    pred[use,1]-=.25
                    np.testing.assert_array_equal(pred,qu[g+'_'+k+'_q'])
                m=mesi(days,nav,curva(l,'H',1),mis,g)
                dati.append(dict(area=area,gruppo=g,**tab,**m,discrepanze=0))
        print(area,'OK',flush=True)
    assert len(dati)==93
    with open(D/'verifica.csv','w',encoding='utf-8',newline='') as f:
        csvout=csv.DictWriter(f,fieldnames=dati[0].keys(),lineterminator='\n')
        csvout.writeheader()
        csvout.writerows(dati)
    print('Totali', {k:sum(r[k] for r in dati) for k in ('settimane','previsioni','mesi','scelte','ritardi_finiti','discrepanze')})
    print('Scarti massimi', {k:max(r[k] for r in dati) for k in ('errore_sett','errore_mesi')})

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
