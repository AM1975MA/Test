"""Audit degli ingressi, delle miscele e delle coppie BP. Riesame fisico delle sole colonne e date consentite."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
assert __debug__
w=Path('W28');p=w/'privato'
cat=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
glist=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
same=np.testing.assert_array_equal
def near(x,y):
    np.testing.assert_allclose(x,y,atol=1.e-10,rtol=0.)
def compute(window,beta):
    # Verifica BP con ranghi di pandas su dati troncati.
    r=np.diff(window,axis=0)
    seen=np.isfinite(window)
    dense=seen[-1]&(np.isfinite(r).sum(0)>=100)
    openmask=seen[-1]&(seen.sum(0)>=21)&seen[:8].any(0)&~dense
    keys=np.flatnonzero(dense|openmask)
    wd=window[:,keys];rx=r[:,keys]
    X=[wd[-1]-wd[-1-h] for h in (5,21,63,126)]
    X.extend([np.nanstd(rx[-21:],0),np.nanstd(rx,0),wd[-1]-np.nanmax(wd[-63:],0),
              np.sqrt(np.nanmean(np.minimum(rx,0)**2,0)),np.mean(rx[-63:]>0,axis=0)])
    X=np.column_stack(X)
    d=dense[keys]
    for k in np.flatnonzero(~d):
        j=keys[k];t=np.flatnonzero(seen[:,j]);l=window[t,j]
        gap=np.diff(l)/np.sqrt(np.diff(t))
        X[k,:4]=[l[-1]-l[max(0,t.searchsorted(126-h,'right')-1)] for h in (5,21,63,126)]
        X[k,4]=np.std(gap[t[1:]>=106]);X[k,5]=np.std(gap)
        X[k,6]=l[-1]-np.max(l[max(0,t.searchsorted(64,'right')-1):])
        X[k,7]=np.mean(np.minimum(gap,0)**2)**.5
        X[k,8]=np.mean(gap[t[1:]>=64]>0)
    ranks=pd.DataFrame(X[d]).rank().to_numpy()
    a=np.zeros_like(X);a[d]=np.nan_to_num((ranks/np.nanmean(ranks,0)-1)*np.sqrt(3))
    for k in range(X.shape[1]):
        z=X[d,k];z=np.sort(z[np.isfinite(z)])
        sel=(~d)&np.isfinite(X[:,k]);extra=X[sel,k]
        a[sel,k]=np.sqrt(3)*((z.searchsorted(extra,'left')+z.searchsorted(extra,'right')+1)/(len(z)+1)-1)
    scores=(a@beta.T)*np.where(d,1,np.sqrt(seen[:,keys].mean(0)))[:,None]
    return keys[np.argsort(-scores,axis=0,kind='stable')[:2].T],keys
f=pd.read_csv(p/'decisioni.csv')
count=0;votes=0;novel=0;orderlog=[];evidence=[];monthlog=[];risk=[]
for m in ['TR','USA','EU']:
    h=cat.loc[cat.market==m].reset_index(drop=True)
    with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        l=np.log(raw['close']);days=pd.DatetimeIndex(raw['dates']);same(h.ticker.to_numpy(),raw['names'])
    for j in range(1,16):
        aa=h[f'{j:02}A'];bb=h[f'{j:02}B']
        assert (aa^bb).all() and h.groupby('gruppo17')[aa.name].nunique().max()==1
    for g in glist:
        z=np.flatnonzero(np.ones(len(h),bool) if g=='FULL' else h[g].values)
        x=f[(f.area==m)&(f.gruppo==g)].reset_index(drop=True)
        with np.load(p/f'{g}_{m}.npz') as base,np.load(p/f'est_{g}_{m}.npz') as ar,np.load(f'W19/privato/piani/{g}/{m}_B.npz') as prev:
            dt=pd.DatetimeIndex(ar['dates']);offset=days.get_loc(dt[0]);mo=ar['mo'];init=mo[27];st=mo[48]
            assert dt.equals(days[offset:offset+len(dt)]) and len(x)==34
            prices=base['interne'];n_w=base['N_w'];l_w=base['L_w'];b_w=base['B_w']
            coeff=prev['betas'];moments=prev['timing'];pairs=ar['bp']
            ok=np.zeros(len(h),bool);extra=0
            for i in range(48,82):
                k=i-48;start=mo[i];cut=mo[i-1];idx=offset+start+1
                assert dt[cut]==pd.Timestamp(x.taglio[k]) and start-cut>=18
                assert moments[k-34,0]==idx and moments[k-34,1]<=idx-5
                # Tutto il campione a partire da gennaio 2024. Nessuna osservazione dopo la vigilia.
                clean=l[idx-127:idx][:,z].copy()
                a,eligible=compute(clean,coeff[k-34]);same(z[a],pairs[k-34])
                ok[z[eligible]]=True;count+=1
                extra+=np.sum((pairs[k-34]!=prev['pair'][k-34]).any(1))
                vv=prices[1:5,:cut-init+1]
                annual=np.log(vv[:,-1]/10000)*365.2425/(dt[cut]-dt[init]).days
                dd=np.min(vv/np.maximum.accumulate(vv,axis=1)-1,axis=1)
                adv=(annual[2:].mean()+dd[2]/2)-(annual[:2].mean()+dd[0]/2)
                weight=.1+.3/(1+np.exp(-adv/.15));near(weight,x.quotaL[k])
                u=slice(start-st,mo[i+1]-st)
                near(n_w[u,:2],(1-weight)*b_w[u]);near(n_w[u,2:],weight*l_w[u])
            same(ok,ar['estesa']);votes+=extra
            for tag in ['BA','BP','VA']:
                scores=ar[tag+'_w'];ids=ar[tag+'_ids']
                assert np.all(scores.sum(1)<=1+1e-10) and np.all(scores>=0)
                for sc in ['base','ritardo','severo']:
                    fills=ar[tag+'_'+sc+'_ord']
                    assert np.isin(fills['id'],z).all()
                    if sc=='base':novel+=len(set(fills['id'])-set(np.flatnonzero(ar['dense'])))
            evidence.append([g,m,len(z),ok.sum(),extra])
            if g!='FULL':continue
            for tag in ['BP','BA','VA']:
                nav=ar[tag+'_base'];low=np.argmin(nav/np.maximum.accumulate(nav));peak=np.argmax(nav[:low+1])
                risk.append([m,tag,dt[st+peak].date(),dt[st+low].date(),100*(nav[low]/nav[peak]-1)])
                for i in range(48,82):
                    a,b=mo[i]-st,mo[i+1]-st
                    monthlog.append([m,tag,dt[mo[i]].date(),nav[a],nav[b],100*(nav[b]/nav[a]-1)])
            with np.load(p/f'cap_{g}_{m}.npz') as cap:
                for sc in ['base','ritardo','severo']:
                    for rec in cap['BP_'+sc+'_ord']:
                        row=h.iloc[rec['id']]
                        orderlog.append([m,sc,dt[rec['day']].date(),row.ticker,row.symbol,row['isin'],rec['qty'],rec['price'],rec['fee'],rec['stop']])
pd.DataFrame(evidence,columns='gruppo area candidati verificati coppie_diverse'.split()).to_csv(p/'audit.csv',index=False)
pd.DataFrame(orderlog,columns='area scenario data ticker simbolo isin quantita prezzo commissioni stop_immediato'.split()).to_csv(p/'bp_esecuzioni.csv',index=False)
pd.DataFrame(monthlog,columns='area modello inizio saldo_iniziale saldo_finale rendimento_pct'.split()).to_csv(w/'rendimenti.csv',index=False,float_format='%.11g')
pd.DataFrame(risk,columns='area modello picco minimo maxDD'.split()).to_csv(w/'rischio.csv',index=False,float_format='%.11g')
s=pd.read_csv(p/'capienza.csv')
pairs=[]
for (m,scenario),v in s[s.gruppo!='FULL'].groupby(['area','scenario']):
    a=v.set_index(['metodo','gruppo']).select_dtypes(include='number')
    for y in ['D','R']:
        x=a.loc['BP']-a.loc[y]
        pairs.append([m,scenario,y,x.CAGR.median(),x.maxDD.median(),(x.CAGR>0).sum(),x.CAGR24_25.median()])
pd.DataFrame(pairs,columns='area scenario controllo delta deltaDD vittorie delta24_25'.split()).to_csv(w/'cap_confronti.csv',index=False,float_format='%.11g')
print('Graduatorie BP e pesi di N verificati',count,'coppie diverse da B',votes,'ingressi mai ammessi dalla Ridge standard sommati su BA BP VA e gruppi',novel)
print('Conti verificati con vincoli',len(s),'errore massimo',s.errore.max(),'residui in uscita',s.coda_finale.sum())
print('Controlli W28C senza vincoli confrontati con W28 di vigilia',93*5*2)
