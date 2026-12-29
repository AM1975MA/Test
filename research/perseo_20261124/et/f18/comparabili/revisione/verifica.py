"""Verifica indipendente di calendario, previsioni emesse, scelta L/B, fiducia e trasmissione al piano."""
import csv
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+[f'{k:02d}{s}' for k in range(1,16) for s in 'AB']
NOMI='LBMSEP'
TOL=2e-11

def pari(x,y,k):
    if not np.array_equal(x,y):
        raise AssertionError((k,np.shape(x),np.shape(y),np.count_nonzero(np.asarray(x)!=np.asarray(y))))

def vicino(x,y,k):
    if not np.allclose(x,y,atol=TOL,rtol=0,equal_nan=True):
        j=np.flatnonzero(~np.isclose(x,y,atol=TOL,rtol=0,equal_nan=True))[0]
        raise AssertionError((k,j,np.asarray(x).flat[j],np.asarray(y).flat[j]))

def carica(old,mercato,area):
    with np.load(old/'run'/f'{area}_piani.npz') as ref,np.load(mercato/f'{area}_mercato.npz') as p:
        giorni=p['days'].astype('datetime64[D]')
        pari(giorni,ref['days'].astype('datetime64[D]'),'giorni')
        assert (np.diff(giorni.astype(int))>0).all()
        mesi=giorni.astype('datetime64[M]')
        attesi=np.arange('2020-01','2026-12',dtype='datetime64[M]')
        pari(np.unique(mesi),attesi,'mesi')
        b=mesi.searchsorted(attesi)
        pari(b,p['mo'],'inizio');pari(b,ref['mo'],'inizio F06')
        assert b[-1]==len(giorni)-1 and str(giorni[-1])=='2026-11-02'
        assert (np.diff(b)>2).all()
        bm=int(p['bm'])
        assert bm==ref['ix'][int(ref['bm'])]
        op,div,ok=[p[k] for k in ('op','div','ok')]
        pari(op[:,bm],ref['op'][:,int(ref['bm'])],'indice')
        n=op.shape[1]
        assert ok.shape==op.shape==div.shape
        discesa=np.zeros(len(b)-1,bool)
        h=b[:-1]+1
        for t,i in enumerate(h):
            if i>=64:
                discesa[t]=op[i-1,bm]<op[i-64,bm]
        # I dividendi spettano solo a chi possedeva la quota prima dell'apertura.
        dist=np.cumsum(div,axis=0)
        rendimento=(op[b[1:]]+dist[b[1:]]-dist[h+1])/op[h+1]-1
        rendimento[~(ok[h+1]&ok[b[1:]])]=np.nan
        # Ammissibilità F14 fissata prima della prima apertura mensile.
        med,vol=p['med'],p['vol']
        filtro=np.zeros_like(rendimento,dtype=bool)
        for t,k in enumerate(b[:-1]):
            if k<64:continue
            u,v=op[k-63:k],vol[k-63:k]
            usable=(u>0)&(v>0)&np.isfinite(u)&np.isfinite(v)&ok[k-63:k]
            media=np.where(usable,u*v,0.)[-21:].mean(axis=0)
            filtro[t]=usable[-1]&(usable.sum(axis=0)>=50)&(med[k]>=100)&(u[-1]<=9500)&(media>=1e6)
        return b,h,bm,discesa,rendimento,n,filtro

def ranghi(x):
    valori,inv,n=np.unique(x,return_inverse=True,return_counts=True)
    return (np.cumsum(n)-.5*(n+1))[inv]

def misura(y,scores):
    validi=np.isfinite(y)
    n=validi.sum()
    ic=np.full(2,np.nan);qual=ic.copy();top=np.full(2,-1)
    if np.isfinite(scores).all() and len(scores)>=2:
        for i,col in enumerate(scores.T):
            primi=sorted(range(len(y)),key=lambda j:-col[j])[:2]
            top[i]=primi[0]
            if n<10:continue
            u=ranghi(y[validi]);v=ranghi(col[validi])
            u-=u.mean();v-=v.mean()
            den=np.linalg.norm(u)*np.linalg.norm(v)
            if den>0:ic[i]=np.dot(u,v)/den
            pos=np.full(len(y),np.nan);pos[validi]=2*u/(n-1)
            qual[i]=pos[primi].mean()
    return top,ic,qual

def verifica(area,g,p,f,z,cal):
    b,h,bm,discesa,rend,n,filtro=cal
    vicino(f['benchmark'],rend[:,bm],'esiti indice')
    T=len(h)
    pari(f['t'],np.arange(T),'t')
    pari(f['h'],h,'seduta')
    pari(f['calo'],discesa,'calo indice')
    ids,ends,sc,esiti=(f[k] for k in ['ids','ends','scores','y'])
    assert len(ends)==T+1 and ends[0]==0 and ends[-1]==len(ids)==len(sc)==len(esiti)
    assert sc.shape==(len(ids),2)
    assert (np.diff(ends)>=0).all() and np.all((ids!=bm)&(ids>=0)&(ids<n))
    base,pp,quota=[z[g+'_Z_'+k] for k in ['ids','w','q']]
    attesi={k:(base.copy(),pp,quota.copy()) for k in NOMI}
    int_val=[];train=[];minimo=10000;ritardo=10000
    effettive=brevi=fiducia=riduzioni=0
    complete=0;prima=-1;comuni=0;parita=0;quasi=0
    for t,day in enumerate(h):
        r=slice(ends[t],ends[t+1])
        ix=ids[r]
        assert len(np.unique(ix))==len(ix) and filtro[t,ix].all()
        # Scadenze determinate dalla fine del mese bersaglio, mai dai flag salvati.
        m=[a for a in train if b[a+1]<=day-5]
        ultimo=b[m[-1]+1] if m else -1
        assert f['ntrain'][t]==len(m) and f['last'][t]==ultimo,(t,'coda',f['ntrain'][t],len(m),f['last'][t],ultimo)
        if m:minimo=min(minimo,day-ultimo)
        v=[x for x in int_val if b[x[0]+1]<=day-5][-12:]
        if v:ritardo=min(ritardo,day-b[v[-1][0]+1])
        scelta=0;sicuro=False
        if len(v):
            q=np.stack([x[1] for x in v])
            medio=q.mean(axis=1)
            merit=medio.mean(axis=0)-np.sqrt(((medio-medio.mean(axis=0))**2).mean(axis=0))
            vicino(merit,f['voti'][t],(t,'voti'))
            if len(v)>=6:
                comuni+=1
                scelta=int(merit[1]>merit[0]+1.e-12)
                icmedio,qualmedia=q[:,:,scelta].mean(axis=0)
                # Prova esatta della soglia. Se n è il numero di esiti validi,
                # la media dei ranghi dei primi due è un multiplo di 1/[2(n-1)].
                if abs(qualmedia)<=1e-12:
                    somma=Fraction(0)
                    for a,vec,nok in v:
                        den=2*(nok-1)
                        num=vec[1,scelta]*den
                        assert abs(num-round(num))<1e-8
                        somma+=Fraction(round(num),den)
                    assert somma==0
                    parita+=1
                    quasi+=int(icmedio>1e-12)
                    qualmedia=0.
                sicuro=bool(icmedio>1e-12 and qualmedia>0)
        assert f['nval'][t]==len(v),(t,'validi',f['nval'][t],len(v))
        assert f['scelta'][t]==scelta and f['fiducia'][t]==sicuro,(t,'selezione',scelta,sicuro)
        brevi+=scelta;fiducia+=sicuro
        if len(m)>=12 and len(ix)>=10:
            assert np.isfinite(sc[r]).all(),(t,'previsioni mancanti')
            assert np.isfinite(f['beta'][t]).all()
            effettive+=1
            if prima<0:prima=t
        elif len(ix):assert np.isnan(sc[r]).all(),(t,'previsioni anticipate')
        # I consuntivi servono a verificare le misure e si accodano dopo la decisione.
        y=rend[t,ix]
        vicino(esiti[r],y,(t,'esiti'))
        top,ic,qual=misura(y,sc[r])
        vicino(ic,f['ic'][t],(t,'IC'));vicino(qual,f['qualita'][t],(t,'qualita'))
        leader=np.array([ix[i] if i>=0 else -1 for i in top],int)
        pari(leader,f['top'][t],(t,'primo'))
        sl=slice(day,b[t+1])
        for nome,(coppia,peso,q0) in attesi.items():
            if nome in 'EP' and not sicuro and len(v)>=6 and discesa[t]:
                q0[sl,0]=quota[sl,0]/2
                if nome=='P':riduzioni+=1
            if nome=='E' or (nome in 'SP' and not sicuro):continue
            j={'L':0,'B':1}.get(nome,scelta)
            primo=leader[j]
            if primo<0:continue
            punteggi=dict(zip(ix,sc[r,j]))
            for k in range(day,b[t+1]):
                if peso[k,0]>=peso[k,1]>0 and primo not in base[k]:
                    if nome!='L' and base[k,1] not in punteggi:continue
                    if punteggi[primo]>punteggi.get(base[k,1],-np.inf):
                        coppia[k,1]=primo
        if np.isfinite(y).sum()>=10:train.append(t)
        if np.isfinite(ic).all() and np.isfinite(qual).all():
            complete+=1;int_val.append((t,np.stack([ic,qual]),int(np.isfinite(y).sum())))
    changed={}
    for nome,campi in attesi.items():
        for valore,k in zip(campi,('ids','w','q')):
            pari(valore,p[g+'_'+nome+'_'+k],(nome,k,'piano'))
        changed['giorni_'+nome]=int(((campi[0]!=base).any(1)|(campi[2]!=quota).any(1)).sum())
    return dict(area=area,gruppo=g,decisioni=T,prime_stime_t=prima,mesi_stimati=effettive,
                mesi_validi=complete,mesi_con_storico=comuni,min_embargo_train=minimo,min_embargo_val=ritardo,
                breve=brevi,fiducia=fiducia,parita_qualita=parita,parita_con_ic_positivo=quasi,riduzioni=riduzioni,
                rendimenti=len(ids),mancanti=int(np.isnan(esiti).sum()),piani=len(NOMI),
                giorni_piano=len(base)*len(NOMI),**changed,errori=0)

def main(old,mercato,rif,src,dest):
    risultati=[]
    for area in AREE:
        cal=carica(old,mercato,area)
        with np.load(rif/f'{area}_piani.npz') as z,np.load(src/f'{area}_piani.npz') as p:
            for g in GRUPPI:
                try:
                    with np.load(Path('sim18')/f'{area}_{g}_fit.npz') as f:
                        dati=dict(f)
                        risultati.append(verifica(area,g,p,dati,z,cal))
                        t=np.repeat(dati['t'],np.diff(dati['ends']))
                        u=np.sort(t*cal[5]+dati['ids'])
                        if g=='FULL':tutti=u
                        elif g.endswith('A'):primi=u
                        else:pari(np.sort(np.r_[primi,u]),tutti,'unione disgiunta delle metà')
                except Exception:
                    print('Scostamento da verificare',area,g,flush=True)
                    raise
        print(area,'OK',flush=True)
    assert len(risultati)==93
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/'verifica.csv').open('w',newline='',encoding='utf-8') as fh:
        writer=csv.DictWriter(fh,fieldnames=risultati[0].keys(),lineterminator='\n')
        writer.writeheader();writer.writerows(risultati)
    print({k:sum(r[k] for r in risultati) for k in ('decisioni','mesi_stimati','rendimenti','piani','giorni_piano')})

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
