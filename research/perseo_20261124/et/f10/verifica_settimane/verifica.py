"""Verifica temporale e aritmetica indipendente dei segnali F10.
Uso: python3 -B verifica.py sim3 sim10 CARTELLA_ESITI TR USA EU
"""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[v]='1'
import hashlib,sys
from pathlib import Path
import numpy as np
import pandas as pd
assert __debug__
AREE = ['TR','USA','EU']
SERIE = {
 'TR':'b795ef2c9eff77626bd9e4abb6a9ae533e1e25f23f8ccb02b7be452e6d810275',
 'USA':'2539f59e13e4de0f48b1856c024a538895181f101f6a4e387f1dcc021a93129b',
 'EU':'48f9e3faaaa2078e4f290a966b4405eb086055c5f3a5c93f2f60b4b21860fd8a'}
GRUPPI = ['FULL']+[f'{i:02}{a}' for i in range(1,16) for a in 'AB']
# Celle del kernel riscalate per 256. Tutte le somme e soglie sono esatte.
PESI = np.array([[1<<(8-(x^y).bit_count()) for y in range(256)]
                 for x in range(256)],dtype=np.int64)
CAMPI_X = [f'x{i}' for i in range(8)]
CAMPI_P = ['pa','pb','pc','fa','fb','fc']
CAMPI_Y = list('abc')

def calendario(days):
    d=days.astype('datetime64[D]').tolist()
    assert all(x < y for x,y in zip(d,d[1:]))
    assert str(d[0])=='2020-01-02' and str(d[-1])=='2026-11-02'
    w=[x.isocalendar()[:2] for x in d]
    # Ultima apertura di valorizzazione esclusa dalle decisioni.
    h=[k for k in range(64,len(d)-1) if w[k-1]!=w[k]]
    return d,h

def stato(H,I):
    # L'ultimo record passato alla funzione è l'apertura della vigilia.
    def crescita(v,n):return v[-1]/v[-1-n]
    def vantaggio(n):return crescita(H,n)>crescita(I,n)
    # Confronto di rapporti equivalente al confronto delle differenze di log.
    v0=(H[-1]/H[-6])/(I[-1]/I[-6])
    v1=(H[-6]/H[-11])/(I[-6]/I[-11])
    return tuple(map(int,[H[-1]>H[-6],H[-1]>H[-22],vantaggio(5),
              vantaggio(21),vantaggio(63),v0>v1,I[-1]>I[-64],H[::-1].argmax()>=63]))

def esito(H,I):
    # Solo 22 aperture, dall'ordine h+1 alla valutazione h+22.
    assert len(H)==len(I)==22
    def sopra(i):return H[i]>H[0] and H[i]/H[0]>I[i]/I[0]
    return np.array([sopra(5),sopra(5) and sopra(10),H[-1]/H[0]>=1.1],dtype=np.int64)

def replay(H,I,ore):
    # Elaborazione per data con un contatore di classi e una coda di esiti non ancora leggibili.
    celle=np.zeros((256,4),dtype=np.int64)
    n=0
    prev=[]
    base=np.zeros(3,dtype=np.int64)
    dati=[]
    for h in ore:
        s=stato(H[:h],I[:h])
        codice=sum(1<<j for j,z in enumerate(s) if z)
        while n<len(prev) and prev[n][0]+27<=h:
            i,j=prev[n]
            assert i+22<=h-5
            out=esito(H[i+1:i+23],I[i+1:i+23])
            celle[j,0]+=1
            celle[j,1:]+=out
            base+=out
            n+=1
        last=prev[n-1][0]+22 if n else -1
        assert last<0 or h-last>=5
        if n<len(prev):assert prev[n][0]+22>h-5
        a=b=c=d=e=f=np.nan
        scelta=extra=0
        if n>=26:
            tot,*fav=map(int,PESI[codice]@celle)
            numer=[n*w+1024*int(v) for w,v in zip(fav,base)]
            den=n*(tot+1024)
            assert den>0 and 0<=numer[1]<=numer[0]<=den and 0<=numer[2]<=den
            a,b,c=(z/den for z in numer)
            d,e,f=base/n
            scelta=int(s[0] and s[2] and numer[0]*n>den*base[0] and 2*numer[1]>=numer[0])
            extra=int(s[0] and s[2] and base[2]>0 and 2*numer[2]*n>3*den*base[2])
        dati.append([h,n,last,*s,a,b,c,d,e,f,scelta,extra])
        prev.append((h,codice))
    return pd.DataFrame(dati,columns=['h','n','ultimo']+CAMPI_X+CAMPI_P+['segnale','extra'])

def misure(rows):
    # Esiti letti esclusivamente per valutare le previsioni già emesse.
    ob=rows[rows.a.notna() & rows.pa.notna()]
    y=ob.b.to_numpy(int).astype(bool)
    rise=ob.a.to_numpy(int).astype(bool)
    sig=ob.segnale.to_numpy(int).astype(bool)
    ext=ob.extra.to_numpy(int).astype(bool)
    exc=ob.c.to_numpy(int).astype(bool)
    result={'valutabili':len(ob),'iniziali':sum(rise),'conferme':sum(y),'eccezionali':sum(exc),
      'segnali':sum(sig),'veri':sum(sig&y),'falsi':sum(sig&~y),
      'falsi_rimbalzo':sum(sig&rise&~y),'senza_rialzo':sum(sig&~rise),
      'mancate':sum(~sig&y),'extra':sum(ext),'extra_esclusivi':sum(ext&~sig),
      'extra_esclusivi_forti':sum(ext&~sig&exc),'forti_anticipati':sum((sig|ext)&exc)}
    for k in CAMPI_Y:
        for j in ('p','f'):
            result['brier_'+j+k]=np.mean((ob[j+k]-ob[k])**2)
        result['delta_'+k]=result['brier_p'+k]-result['brier_f'+k]
    for j in ('p','f'):
        mask=rise & (ob[j+'a']>0)
        cond=ob.loc[mask,j+'b']/ob.loc[mask,j+'a']
        result['brier_cond_'+j]=np.mean((cond-ob.b[mask])**2)
    return result

def area(inp,uscita,m):
    path=inp/f'{m}_nav.npz'
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==SERIE[m]
    dati=pd.read_csv(uscita/f'{m}_settimane.csv')
    assert set(dati.area)=={m} and set(dati.gruppo)==set(GRUPPI)
    risultati=[]
    with np.load(path) as old:
        dates,ore=calendario(old['days'])
        month=np.array([(d.year-2020)*12+d.month-1 for d in dates])
        for g in GRUPPI:
            v=dati[dati.gruppo==g].reset_index(drop=True)
            assert v.h.tolist()==ore, (m,g,len(v),len(ore),set(v.h)^set(ore))
            assert v.giorno.str[:10].tolist()==[str(dates[h]) for h in ore]
            H,I=[old[f'lungo_{g}_c1_{k}'] for k in 'HI']
            for x in (H,I):assert len(x)==len(dates) and np.isfinite(x).all() and (x>0).all() and x[0]==10000
            out=replay(H,I,ore)
            # Ripetere i segnali sui prefissi senza accesso alle aperture del mese successivo.
            for end in (36,48,72):
                cut=np.flatnonzero(month==end)[0]
                z=replay(H[:cut],I[:cut],[h for h in ore if h<cut])
                assert z.equals(out.iloc[:len(z)]), (m,g,end)
            observed=np.array([esito(H[h+1:h+23],I[h+1:h+23]) if h+22<len(H)
                               else [np.nan]*3 for h in ore])
            out[CAMPI_Y]=observed
            for key in out:
                a=v[key].to_numpy(dtype=float)
                b=out[key].to_numpy(dtype=float)
                bad=np.flatnonzero(~np.isclose(a,b,rtol=0,atol=1.e-11 if key in CAMPI_P else 0,equal_nan=True))
                if len(bad):
                    j=bad[0]
                    raise AssertionError((m,g,key,ore[j],str(dates[ore[j]]),len(bad),a[j],b[j],out.iloc[j].to_dict()))
            errore=np.nanmax(abs(v[CAMPI_P].to_numpy()-out[CAMPI_P].to_numpy()))
            valid=out[out.n>=26]
            # Finestre chiuse. Escludere gli esiti oltre il confine del periodo.
            dic=np.flatnonzero(month==47)[0]
            gen=np.flatnonzero(month==48)[0]
            finestre={'nov23':out[out.h+22<=dic],'dic23':out[out.h+22<=gen],
                      'dal24':out[out.h>=gen]}
            parti={}
            for periodo,tab in finestre.items():
                zz=misure(tab)
                for k in ('valutabili','conferme','segnali','veri','falsi','mancate',
                          'extra_esclusivi','extra_esclusivi_forti','delta_b','delta_c',
                          'brier_cond_p','brier_cond_f'):
                    parti[periodo+'_'+k]=zz[k]
            risultati.append({'area':m,'gruppo':g,'settimane':len(v),'previsioni':len(valid),
                 'prima_previsione':str(dates[int(valid.h.iloc[0])]),'attesa_min':int((valid.h-valid.ultimo).min()),
                 'tagli':3,'errore_massimo':errore,**misure(out),**parti})
    return pd.DataFrame(risultati)

if __name__=='__main__':
    inp,uscita,dest=map(Path,sys.argv[1:4])
    dest.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[4:] or AREE:
        assert m in AREE
        z=area(inp,uscita,m)
        z.to_csv(dest/f'verifica_settimane_{m}.csv',index=False,float_format='%.12g')
        print(m,z.settimane.sum(),z.previsioni.sum(),z.errore_massimo.max(),flush=True)
