"""Riscontro F15 mediante code di rilascio, senza importare lo stimatore del progetto."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
import sys,math,csv
from pathlib import Path
from collections import deque
import numpy as np
assert __debug__
GR=['FULL']+[f'{k:02d}{s}' for k in range(1,16) for s in 'AB']
OB='zgiu igiu durata rimbalzo forte zper zgain iper igain'.split()
LAG=[5,21,63]

def calendario(giorni):
    d=giorni.astype('datetime64[D]').tolist()
    assert all(x<y for x,y in zip(d,d[1:]))
    return np.array([i for i in range(64,len(d)-1) if d[i].isocalendar()[:2]!=d[i-1].isocalendar()[:2]])

def partecipazione(fonti,barre,area):
    with open(fonti/'W17/privato/universo.csv',newline='') as fh:
        matrice=[r for r in csv.DictReader(fh) if r['market']==area]
    with np.load(fonti/f'Perseo_F29/frozen/corrette/{area}.npz') as raw:
        np.testing.assert_array_equal(raw['names'],[r['ticker'] for r in matrice])
    assert set(r[g] for r in matrice for g in GR[1:])=={'True','False'}
    appart=np.asarray([[True]+[r[g]=='True' for g in GR[1:]] for r in matrice])
    assert np.all(appart[:,1::2]!=appart[:,2::2])
    with np.load(barre/f'{area}_mercato.npz') as e:
        days=e['days']
        h=calendario(days)
        prezzo=e['op']
        assert prezzo.shape==(len(days),len(matrice))
        negoziato=(e['vol']>0)&e['ok']&(prezzo>0)
    counts=np.zeros((len(h),len(GR),len(LAG)),int)
    amp=np.zeros_like(counts,dtype=float)
    for k,j in enumerate(h):
        recenti=prezzo[j-1]
        for c,d in enumerate(LAG):
            scambi=negoziato[j-1]&negoziato[j-1-d]
            positivi=scambi&(recenti>prezzo[j-1-d])
            totale=counts[k,:,c]=appart[scambi].sum(axis=0)
            a=appart[positivi].sum(axis=0)
            use=totale>0
            amp[k,use,c]=4*a[use]/totale[use]-2
    return days,h,counts,amp

def osserva(serie,amp):
    feat=[];lim=[]
    for y in serie:
        coda=y[-64:]
        r=np.log(coda[1:]/coda[:-1])
        sigma=max(.001,math.sqrt(np.square(r-r.mean()).sum()/62))
        lim.append(math.sqrt(21)*sigma/2)
        for t in LAG:
            z=math.log(y[-1]/y[-1-t])/(sigma*math.sqrt(t))
            feat.append(min(3.,max(-3.,z)))
        vol=math.log(100*sigma)
        ultimo_picco=np.argmax(y[::-1])
        feat.extend([min(2.,max(-2.,vol)),min(2.,ultimo_picco/63)])
    return feat+list(amp),lim

def esito(serie,lim):
    # Finestra di 38 aperture da h−15 a h+22, usata soltanto alla maturazione.
    Z,I,H=serie
    assert len(Z)==len(I)==len(H)==38
    a=len(I)-22
    def basso(y,indice,t):
        return y[t]<math.exp(-lim[indice])*y[t-21]
    durata=0
    for t in (a+5,a+10,a+15,a+21):
        if not basso(I,1,t):break
        durata+=1
    lungo=H[-1]/H[a]>=1.1
    info=[basso(Z,0,a+21),basso(I,1,a+21),durata,Z[a+5]>Z[a] and Z[a+10]>Z[a],lungo]
    for v in (Z,I):
        delta=v[a+5]/v[a]-1
        info.extend([-min(delta,0),max(0,delta)*(2 if lungo else 1)])
    return info

def ripeti(h,serie,amp):
    n=len(h);t=len(OB)
    x=np.zeros((n,18));s=np.zeros((n,3))
    y=np.full((n,t),np.nan);media=y.copy();scelta=np.full((n,t),-1)
    p=np.full((n,4,t),np.nan);mse=p.copy()
    pred=y.copy();rid=y.copy();sr=scelta.copy()
    cron=np.zeros((n,3),int)
    attesa=deque();err=deque(maxlen=52)
    ammessi=0
    for k,j in enumerate(h):
        x[k],s[k]=osserva([v[:j] for v in serie],amp[k])
        while attesa and attesa[0][0]<=j:
            scadenza,i=attesa.popleft()
            assert i==ammessi and i<k and scadenza-5<=j-5
            tratto=[v[h[i]-15:scadenza-4] for v in serie]
            y[i]=esito(tratto,s[i])
            if np.isfinite(p[i]).all():err.append(np.square(y[i]-p[i]))
            ammessi+=1
        attesa.append((j+27,k))
        l=ammessi
        cron[k]=l,len(err),(h[l-1]+22 if l else -1)
        if l<26:continue
        media[k]=y[:l].sum(axis=0)/l
        campione=np.vstack((y[:l],np.tile(media[k],(4,1))))
        tempi=0.5**((k-np.arange(l))/26.)
        ds=np.square(x[:l]-x[k])
        titoli=ds[:,15:].sum(1)/3
        conti=ds[:,:15].sum(1)/15
        for z,esponente in enumerate((2*conti,conti+titoli)):
            coeff=0.5**esponente
            for u,wt in enumerate((coeff,coeff*tempi)):
                p[k,2*z+u]=np.average(campione,axis=0,weights=np.r_[wt,np.ones(4)])
        if err:mse[k]=np.sum(err,axis=0)/len(err)
        if len(err)<13:
            pred[k]=p[k].mean(axis=0);rid[k]=p[k,:2].mean(axis=0)
        else:
            for a in range(t):
                for b,mem,stima in ((2,sr,rid),(4,scelta,pred)):
                    cost=mse[k,:b,a]
                    win=next(i for i,v in enumerate(cost) if v<=min(cost)+1e-12)
                    mem[k,a]=win;stima[k,a]=p[k,win,a]
    return dict(h=h,x=x,s=s,p=p,pred=pred,base=media,rid=rid,scelta=scelta,scelta_rid=sr,
                mse=mse,n=cron[:,0],nval=cron[:,1],ultimo=cron[:,2])

def controlla_diario(area,g,r,serie,days,righe):
    Z,I,H=serie
    cont=[];rif=[]
    for i,b in enumerate(r['h']):
        ultimo=b+22
        d=next(righe)
        assert d['area']==area and d['gruppo']==g and d['giorno']==str(days[b])[:10]
        assert int(d['t'])==int((days[b].astype('datetime64[M]')-days[0].astype('datetime64[M]')).astype(int))
        assert [int(d[u]) for u in ['h','ultimo','n','fino']]==[b,r['ultimo'][i],r['n'][i],ultimo]
        assert [int(d['scelta_'+o]) for o in OB]==r['scelta'][i].tolist()
        p=r['pred'][i];q=r['base'][i]
        debole=I[b-1]<I[b-22]*math.exp(-r['s'][i,1])
        assert int(d['debole'])==debole
        A=p[0]>.5
        D=p[0]>q[0]+1e-12
        G=p[1]>q[1]+1e-12
        V=debole and p[2]>=1
        E=D and p[5]>p[6]+.003
        W=G and p[7]>p[8]+.003
        torna=(Z[b-1]>Z[b-6] and p[3]>=q[3]-1e-12) or (H[b-1]>H[b-6] and p[4]>q[4]+1e-12)
        sc=[A,D,D and V,D and G,E,E and not torna,V,W,D and V and not torna,W and not torna]
        assert [int(d[c]) for c in 'ADLCERVWMX']==sc,(area,g,b)
        post=[np.nan]*len(OB)
        r5=[np.nan]*3
        if ultimo<len(days):
            post=esito([v[b-15:ultimo+1] for v in serie],r['s'][i])
            r5=[v[b+6]/v[b+1]-1 for v in serie]
        rif.append([*post,*p,*q,*r['rid'][i],*r5])
        cont.append([float(d[k+'_'+o] or 'nan') for k in ('esito','p','base','rid') for o in OB]
                    +[float(d['r5_'+u] or 'nan') for u in 'ZIH'])
    np.testing.assert_allclose(cont,rif,atol=2e-12,rtol=0,equal_nan=True)

def esegui(X,T,L,B,U,O,m):
    tab=[]
    days,h,cnt,amp=partecipazione(X,T,m)
    out=[]
    for j,g in enumerate(GR):
        for i,k in enumerate(LAG):
            count=cnt[:,j,i]
            out.append(dict(area=m,gruppo=g,orizzonte=k,minimo=count.min(),mediana=np.median(count),
                avvio_minimo=str(days[h[count.argmin()]])[:10],avvii_sotto_20=int((count<20).sum())))
    with (O/f'platea_{m}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
        writer.writeheader();writer.writerows(out)
    with np.load(U/f'{m}_ampiezza.npz') as a:
        np.testing.assert_array_equal(a['h'],h)
        np.testing.assert_array_equal(a['cnt'],cnt)
        np.testing.assert_allclose(a['amp'],amp,atol=1.e-15,rtol=0)
    with (U/f'{m}_previsioni.csv').open(newline='') as f:righe=iter(list(csv.DictReader(f)))
    with np.load(L/f'{m}_nav.npz') as l, np.load(B/f'{m}_nav.npz') as b:
        np.testing.assert_array_equal(days,l['days'])
        np.testing.assert_array_equal(days,b['days'])
        for j,g in enumerate(GR):
            pref='lungo_'+g+'_c1_'
            v=(b[pref+'Z'],l[pref+'I'],l[pref+'H'])
            assert all((u>0).all() and np.isfinite(u).all() and len(u)==len(days) for u in v)
            r=ripeti(h,v,amp[:,j])
            with np.load(U/f'{m}_{g}_fit.npz') as ref:
                assert set(r)==set(ref.files)
                scarti={}
                for k,calc in r.items():
                    val=ref[k];tag=f'{m} {g} {k}'
                    if calc.dtype.kind in 'biu':np.testing.assert_array_equal(calc,val,err_msg=tag)
                    else:
                        np.testing.assert_allclose(calc,val,atol=2e-12,rtol=0,equal_nan=True,err_msg=tag)
                        scarti['scarto_'+k]=float(np.nanmax(np.abs(calc-val)))
            controlla_diario(m,g,r,v,days,righe)
            emesse=r['n']>=26;sel=r['nval']>=13
            margine=(h-r['ultimo'])[r['ultimo']>=0].min()
            assert margine>=5 and np.all(r['nval']<=52)
            assert np.array_equal(emesse,np.isfinite(r['pred']).all(axis=1))
            assert np.array_equal(sel,(r['scelta']>=0).all(axis=1))
            tab.append(dict(area=m,gruppo=g,revisioni=len(h),emesse=emesse.sum(),
                  valutabili=(emesse&(h+22<len(days))).sum(),confronti=sel.sum(),
                  selezioni=sel.sum()*len(OB),memorie_con_partecipazione=(r['scelta']>=2).sum(),
                  minimo_platea=cnt[:,j].min(),margine=margine,
                  prima_stima=str(days[h[emesse][0]])[:10],prima_selezione=str(days[h[sel][0]])[:10],
                  **scarti,difformita=0))
    assert next(righe,None) is None
    with (O/f'cronologia_{m}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tab[0],lineterminator='\n')
        writer.writeheader();writer.writerows(tab)
    print(m,len(tab),'OK',flush=True)

if __name__=='__main__':
    X,T,L,B,U,O=map(Path,sys.argv[1:7]);O.mkdir(parents=True,exist_ok=True)
    for m in ['TR','USA','EU']:esegui(X,T,L,B,U,O,m)
