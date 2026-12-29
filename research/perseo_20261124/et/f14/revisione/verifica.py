"""F14. Controprova a flusso temporale dei quattro compiti e delle sette probabilità."""
from pathlib import Path
from collections import deque
import csv
import math
import os
import sys
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np

assert __debug__
GRUPPI=['FULL']+[f'{k:02d}{l}' for k in range(1,16) for l in 'AB']
ORIZZONTI=(5,21,63)

def settimane(days):
    annosettimana=None
    for i,day in enumerate(days.astype('datetime64[D]').tolist()):
        corrente=day.isocalendar()[:2]
        if corrente!=annosettimana and 64<=i<len(days)-1:
            yield i
        annosettimana=corrente

def segno(prezzi,fascia):
    r=math.log(prezzi[-1]/prezzi[-22])
    if r>fascia:return 3
    if r>=-fascia:return 1
    return 2 if prezzi[-1]>prezzi[-6] else 0

def osserva(Z,I,H):
    # Le tre serie finiscono all'apertura precedente, estremi inclusi.
    def rendimento(y,b):
        return math.log(y[-1]/y[-1-b])
    def rel(b):
        return rendimento(Z,b)-rendimento(I,b)
    def fermo(y):
        return y[-63:].max()<y[:-63].max()
    vol=np.std(np.log(I[-63:]/I[-64:-1]),ddof=1)*math.sqrt(21)/2
    stato=segno(I,vol)
    x=([rendimento(z,k)>0 for z in (Z,I) for k in ORIZZONTI]
       +[rel(k)>0 for k in ORIZZONTI]
       +[rendimento(H,k)>rendimento(I,k) for k in (5,21)]
       +[2*rel(5)>rel(10),fermo(Z),fermo(H)]
       +[stato==k for k in range(4)])
    return x,vol,stato

def esito(Z,I,H,fascia):
    # Riceve esattamente il tratto da h+1 a h+22, estremi inclusi.
    assert len(Z)==len(I)==len(H)==22
    c=segno(I,fascia)
    return [c==k for k in range(4)]+[Z[-1]<Z[0],H[-1]/H[0]>=1.1,I[-1]<=I[0]]

def replica(days,Z,I,H):
    h=np.array(list(settimane(days)))
    n=len(h)
    x=np.zeros((n,18),int)
    s=np.empty(n)
    stato=np.empty(n,int)
    y=np.full((n,7),np.nan)
    p=np.full((n,4,7),np.nan)
    scelta=np.full((n,4),-1,int)
    mse=np.full((n,4,4),np.nan)
    pred=np.full((n,7),np.nan)
    campioni=np.zeros(n,int)
    ultimo=np.full(n,-1)
    nval=np.zeros(n,int)
    attesa=deque()
    errori=deque(maxlen=52)
    j=0
    for i,oggi in enumerate(h):
        x[i],s[i],stato[i]=osserva(Z[:oggi],I[:oggi],H[:oggi])
        while attesa and attesa[0][0]<=oggi:
            rilascio,idx=attesa.popleft()
            assert idx==j and idx<i
            finestra=slice(h[j]+1,rilascio-4)
            y[j]=esito(Z[finestra],I[finestra],H[finestra],s[j])
            if scelta[j,0]>=0:
                e=(y[j]-p[j])**2
                errori.append(np.c_[e[:,:4].sum(axis=1),e[:,4:]])
            j+=1
        attesa.append((oggi+22+5,i))
        campioni[i]=j
        if j:ultimo[i]=h[j-1]+22
        assert j<=i and (j==i or h[j]+27>oggi)
        nval[i]=len(errori)
        if j<26:continue
        pos=np.arange(j)
        w=2.**((pos-i)/26)
        k=.5**(.5*np.abs(x[:j]-x[i]).sum(axis=1))
        p[i,0]=y[:j].sum(axis=0)/j
        p[i,1]=(y[:j]*w[:,None]).sum(axis=0)/sum(w)
        # Quattro osservazioni aggiuntive per avvicinare la stima alla frequenza complessiva.
        melange=np.vstack([y[:j],np.tile(p[i,0],(4,1))])
        for a,u in enumerate((k,w*k),start=2):
            p[i,a]=np.average(melange,axis=0,weights=np.r_[u,np.ones(4)])
        if errori:mse[i]=np.mean(errori,axis=0)
        for t,intervallo in enumerate((slice(4),4,5,6)):
            mem=0
            if len(errori)>=13:
                brier=mse[i,:,t]
                mem=next(k for k in range(4) if brier[k]<=min(brier)+1e-12)
            scelta[i,t]=mem
            pred[i,intervallo]=p[i,mem,intervallo]
    return dict(h=h,x=x,s=s,state=stato,n=campioni,p=p,scelta=scelta,pred=pred,
                base=p[:,0],ultimo=ultimo,nval=nval,mse=mse)

def confronta(m,g,days,r,ref):
    assert set(r)==set(ref.files)
    for k,v in r.items():
        if v.dtype.kind in 'biu':
            np.testing.assert_array_equal(v,ref[k],err_msg=f'{m} {g} {k}')
        else:
            np.testing.assert_allclose(v,ref[k],rtol=0,atol=2e-13,equal_nan=True,err_msg=f'{m} {g} {k}')
    ammesse=r['ultimo']>=0
    ritardo=(r['h']-r['ultimo'])[ammesse].min()
    assert ritardo>=5
    ok=r['n']>=26
    confronto=r['nval']>=13
    assert (r['scelta'][~ok]==-1).all() and (r['scelta'][ok&~confronto]==0).all()
    assert np.isnan(r['pred'][~ok]).all()
    assert (r['nval']<=52).all()
    p=ref['pred'][ok]
    assert p.min()>=-1.e-12 and p.max()<=1+1.e-12
    np.testing.assert_allclose(p[:,:4].sum(axis=1),1.,atol=2e-13,rtol=0)
    return dict(area=m,gruppo=g,revisioni=len(ok),settimane_stimate=ok.sum(),settimane_confronto=confronto.sum(),
            decisioni_memoria=4*ok.sum(),scelte_non_uniformi=(r['scelta']>0).sum(),margine=ritardo,
            prima_stima=str(days[r['h'][ok][0]])[:10],primo_confronto=str(days[r['h'][confronto][0]])[:10],
            scarto_fascia=np.max(abs(r['s']-ref['s'])),scarto_quattro_memorie=np.nanmax(abs(r['p']-ref['p'])),
            scarto_stime=np.nanmax(abs(r['pred']-ref['pred'])),scarto_brier=np.nanmax(abs(r['mse']-ref['mse'])),
            difformita=0)

def diario(r,ref,v,days,righe,m,g):
    # Verifica successiva alla stima, esclusa da ogni decisione.
    Z,I,H=v
    proba=ref['pred']
    prova=[]
    for i,b in enumerate(r['h']):
        ultimo=b+22
        d=next(righe)
        assert d['area']==m and d['gruppo']==g and d['giorno']==str(days[b])[:10]
        assert int(d['t'])==int((days[b].astype('datetime64[M]')-days[0].astype('datetime64[M]')).astype(int))
        assert [int(d[u]) for u in ['h','ultimo','n','fino','stato']]==[b,r['ultimo'][i],r['n'][i],ultimo,r['state'][i]]
        assert [int(d['scelta'+str(k)]) for k in range(4)]==r['scelta'][i].tolist()
        s=slice(b+1,ultimo+1)
        post=esito(Z[s],I[s],H[s],r['s'][i]) if ultimo<len(days) else [np.nan]*7
        p=proba[i]
        ricomincia=I[b-1]>I[b-6] and I[b-1]<=I[b-22]
        laterale=bool(np.isfinite(p[0]) and list(p[:4]).index(max(p[:4]))==1)
        veto=H[b-1]>H[b-6] or p[5]>r['base'][i,5]+1.e-12
        flags=[int(d[u]) for u in ('lat','risk','veto','bounce','fragile')]
        assert flags==[laterale,p[4]>.5,veto,ricomincia,ricomincia and p[6]>.5],(m,g,b)
        assert [float(d['esito'+str(k)]) for k in range(7)]==post if ultimo<len(days) else all(d['esito'+str(k)]=='' for k in range(7))
        prova.append([float(d[k+str(a)] or 'nan') for k in ('p','base') for a in range(7)])
    np.testing.assert_allclose(prova,np.column_stack([r['pred'],r['base']]),rtol=0,atol=2.e-13,equal_nan=True)

def esegui(L,B,Z,O,m):
    tab=[]
    with (Z/f'{m}_previsioni.csv').open(newline='') as f:righe=iter(list(csv.DictReader(f)))
    with np.load(L/f'{m}_nav.npz') as l, np.load(B/f'{m}_nav.npz') as b:
        days=l['days']
        np.testing.assert_array_equal(days,b['days'])
        assert (days[1:]>days[:-1]).all()
        for g in GRUPPI:
            pref='lungo_'+g+'_c1_'
            v=(b[pref+'Z'],l[pref+'I'],l[pref+'H'])
            assert all((u>0).all() and np.isfinite(u).all() and len(u)==len(days) for u in v)
            r=replica(days,*v)
            with np.load(Z/f'{m}_{g}_fit.npz') as ref:
                tab.append(confronta(m,g,days,r,ref))
                diario(r,ref,v,days,righe,m,g)
    assert next(righe,None) is None
    with (O/f'cronologia_{m}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tab[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(tab)
    print(m,len(tab),'OK',flush=True)

if __name__=='__main__':
    L,B,Z,O=map(Path,sys.argv[1:5]);O.mkdir(parents=True,exist_ok=True)
    for m in ['TR','USA','EU']:esegui(L,B,Z,O,m)
