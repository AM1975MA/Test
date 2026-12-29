"""F13. Ricostruzione delle stime a etichette ritardate senza importare lo stimatore."""
from pathlib import Path
import math
import csv
import sys
import os
for nome in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[nome]='1'
import numpy as np

assert __debug__
GRUPPI=['FULL']+[f'{k:02d}{l}' for k in range(1,16) for l in 'AB']

def calendario(days,week):
    prev=None
    starts=[]
    for i,d in enumerate(days.astype('datetime64[D]').tolist()):
        per=d.isocalendar()[:2] if week else (d.year,d.month)
        if prev!=per:
            starts.append(i)
        prev=per
    assert starts[-1]==len(days)-1
    return [h for h in starts if h>=64]

def stato(T,I,H):
    # Le tre serie si fermano sempre all'apertura precedente.
    def gain(x,n):
        return math.log(x[-1]/x[-1-n])
    def stallo(x):
        return max(x[-63:])<max(x[:-63])
    def rel(n):
        return gain(T,n)-gain(I,n)
    return ([gain(T,n)>0 for n in (5,21,63)]
           +[gain(I,n)>0 for n in (5,21,63)]
           +[rel(n)>0 for n in (5,21,63)]
           +[gain(H,n)>gain(I,n) for n in (5,21)]
           +[2*rel(5)>rel(10),stallo(T),stallo(H)])

def etichetta(T,I,H,a,b,week):
    assert len(T)==len(I)==len(H)==b+1
    if week:
        assert b-a==11
        return [float(all(H[i]/H[a+1]>max(1.,I[i]/I[a+1]) for i in [a+6,b]))]
    def r(x):return max(-.15,min(.15,math.log(x[b]/x[a])))
    normale=H[b]/H[a]<1.1
    ix,tx=r(I),r(T)
    return [float(normale),ix-tx]+([ix-tx,ix,tx] if normale else [np.nan]*3)

def replica(days,T,I,H,week):
    g=calendario(days,week)
    h=np.array(g[:-1]);n=len(h)
    end=h+11 if week else np.array(g[1:])
    d,mem,minimo,finestra,minval=(1,26,26,52,13) if week else (5,12,9,24,6)
    x=np.zeros((n,14),bool)
    y=np.full((n,d),np.nan)
    p=np.full((n,4,d),np.nan)
    sc=np.full((n,d),-1,int)
    mse=np.full_like(p,np.nan);ultimo=sc.copy()
    base=np.full((n,d),np.nan)
    campioni=np.zeros((n,d),int)
    validi=np.zeros_like(campioni)
    margine=[]
    j=0
    for i,oggi in enumerate(h):
        x[i]=stato(T[:oggi],I[:oggi],H[:oggi])
        while j<i and end[j]+5<=oggi:
            b=end[j]
            y[j]=etichetta(T[:b+1],I[:b+1],H[:b+1],h[j],b,week)
            j+=1
        assert j<=i and (j>=i or end[j]+5>oggi)
        if j: margine.append(oggi-end[j-1])
        campioni[i]=np.isfinite(y[:j]).sum(0)
        if not j:continue
        tempo=2.**((np.arange(j)-i)/mem)
        sim=.5**(np.count_nonzero(x[:j]!=x[i],axis=1)*.5)
        for k in range(d):
            ix=np.flatnonzero(np.isfinite(y[:j,k]))
            if len(ix):ultimo[i,k]=end[ix[-1]]
            if len(ix)<(6 if k>=2 else minimo):continue
            sc[i,k]=0
            val=y[ix,k]
            base[i,k]=val.mean()
            p[i,:2,k]=[base[i,k],np.average(val,weights=tempo[ix])]
            for a,w in enumerate((sim,sim*tempo),start=2):
                p[i,a,k]=np.average(np.r_[val,base[i,k]],weights=np.r_[w[ix],4.])
            # Selezione a ogni data sui pronostici precedenti che hanno già un esito.
            eligible=ix[np.isfinite(p[ix,0,k])][-finestra:]
            validi[i,k]=len(eligible)
            if len(eligible):
                err=((p[eligible,:,k]-y[eligible,k,None])**2).mean(axis=0)
                mse[i,:,k]=err
            if len(eligible)>=minval:
                sc[i,k]=next(b for b,e in enumerate(err) if e<=min(err)+1e-12)
    pred=p[np.arange(n)[:,None],sc,np.arange(d)]
    assert min(margine)>=5
    return dict(h=h,x=x,n=campioni,p=p,scelta=sc,base=base,pred=pred,nval=validi,margine=min(margine),mse=mse,ultimo=ultimo)

def riscontro(m,g,tag,days,r,ref):
    for nome in ('h','x','n','scelta','nval','ultimo','p','base','pred','mse'):
        dato=r[nome]
        confronto=ref[tag+'_'+nome]
        if dato.dtype.kind in 'biu':
            np.testing.assert_array_equal(dato,confronto,err_msg=f'{m} {g} {tag} {nome}')
        else:
            np.testing.assert_allclose(dato,confronto,rtol=0,atol=2e-13,equal_nan=True,err_msg=f'{m} {g} {tag} {nome}')
    marg=r['h'][:,None]-r['ultimo']
    assert np.min(marg[r['ultimo']>=0])==r['margine']
    attive=(r['scelta']>=0)
    assert np.array_equal(attive,np.isfinite(r['pred']))
    prima=int(np.flatnonzero(attive[:,0])[0])
    anticipo=int((attive&~attive[:,0,None]).any(1).sum())
    nsel=attive&(r['nval']>=(6 if tag=='m' else 13))
    return dict(area=m,gruppo=g,frequenza=tag,revisioni=len(r['h']),previsioni=attive.sum(),
            validate=nsel.sum(),diverse_dalla_media=(r['scelta']>0).sum(),margine=r['margine'],
            data_iniziale=str(days[r['h'][prima]])[:10],solo_condizionato=anticipo,
            scarto_stime=np.nanmax(abs(r['p']-ref[tag+'_p'])),
            scarto_errore=np.nanmax(abs(r['mse']-ref[tag+'_mse'])),difformita=0)

def esegui(L,B,Z,O,m):
    tab=[]
    with np.load(L/f'{m}_nav.npz') as l, np.load(B/f'{m}_nav.npz') as b:
        days=l['days']
        np.testing.assert_array_equal(days,b['days'])
        for g in GRUPPI:
            pref='lungo_'+g+'_c1_'
            T,I,H=b[pref+'T'],l[pref+'I'],l[pref+'H']
            assert all((v>0).all() and np.isfinite(v).all() and len(v)==len(days) for v in (T,I,H))
            stime={tag:replica(days,T,I,H,tag=='w') for tag in ('m','w')}
            with np.load(Z/f'{m}_{g}_fit.npz') as ref:
                for tag,r in stime.items():
                    tab.append(riscontro(m,g,tag,days,r,ref))
            if g=='FULL' or g.endswith('B'):print(m,g,'ok',flush=True)
    with (O/f'cronologia_{m}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tab[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(tab)

if __name__=='__main__':
    L,B,Z,O=map(Path,sys.argv[1:5]);O.mkdir(parents=True,exist_ok=True)
    for m in ['TR','USA','EU']:esegui(L,B,Z,O,m)
