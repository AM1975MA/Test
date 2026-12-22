"""ET202B · Stato settimanale distinto da permesso d'acquisto. Da eseguire dalla cartella lab."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
from scipy.stats import rankdata
sys.path.insert(0,'et182')
from select182 import ranks
T,O=Path('tmp202b'),Path('et202b/out')
AREE=('TR','EU','USA')
ORIZZONTI=np.array([5,21,63])

def qualita(p):
    assert len(p)==64
    ok=np.isfinite(p)&(p>0)
    v=np.diff(np.log(np.where(ok,p,np.nan)),axis=0)
    n=np.isfinite(v).sum(0)
    avg=np.nansum(v,0)/np.maximum(1,n)
    sd=np.sqrt(np.nansum((v-avg)**2,0)/np.maximum(1,n-1))
    return ok[-1]&(ok.sum(0)>=60)&(n>=55)&ok[-1-ORIZZONTI].all(0)&(sd>0)

def accordo(op,obs,t,j):
    # La classifica iniziale rimane intera anche in assenza di alcuni esiti.
    assert t+20<len(op) and len(j)==len(np.unique(j))
    valid=obs[t,j]&obs[t+20,j]
    ids=j[valid]
    y=op[t+20,ids]/op[t,ids]-1
    assert np.isfinite(y).all()
    sig=1.-2.*(np.arange(len(j))+.5)/len(j)
    return ids,sig[valid]*(2.*(rankdata(y)-.5)/len(y)-1.)

def sequenza(c,op,obs,d,letture,ordini):
    # Ultimo dato utilizzabile alla lettura k nelle righe 0 … k−1. d comprende l'apertura k.
    assert len(d)==len(op)+1 and len(c)==len(obs)==len(op)
    mese=d.to_period('M')
    origini=np.flatnonzero(~mese.duplicated())
    cop=(np.isfinite(c)&(c>0)).sum(1)
    anom=cop<.5*pd.Series(cop).shift(1).rolling(20).median().to_numpy()
    n=c.shape[1];stato=np.zeros((2,n),bool)
    matrice=np.full((len(origini),n),np.nan)
    records=[];j=0
    for k in letture:
        assert k<=len(op)
        while j<len(origini) and origini[j]+20<k:
            t=origini[j]
            ids,x=accordo(op[:k],obs[:k],t,ordini[str(mese[t])])
            matrice[j,ids]=x
            j+=1
        assert j>0 and origini[j-1]+20<k and (j==len(origini) or origini[j]+20>=k)
        pesi=2.**(-(mese.asi8[k]-mese.asi8[origini[:j]])/12.)
        ok=np.isfinite(matrice[:j])
        conta=ok.sum(0)
        score=(pesi@np.nan_to_num(matrice[:j]))/(12+pesi@ok)
        riferimento=np.flatnonzero(~anom[:k])[-64:]
        if not anom[k-1]:
            q=qualita(c[riferimento])
            stato=np.stack((q,q&(conta>=12)&(score>0)))
        records.append((stato,conta,score,anom[k-1],riferimento,origini[j-1]+20,j))
    return tuple(np.stack(x) for x in zip(*records))

def crea(m):
    p=np.load('tmp/prices_'+m+'.npz');r=np.load('tmp202/lista_'+m+'.npz')
    d=pd.DatetimeIndex(p['dates']);nomi=p['tickers'][:-2];n=len(nomi)
    assert d.is_unique and d.is_monotonic_increasing and d[0].year==2020
    np.testing.assert_array_equal(r['dates'],d.to_numpy())
    np.testing.assert_array_equal(r['tickers'],nomi)
    op=p['O'][:,:n];obs=p['observed'][:,:n]
    cl=p['close'][-len(d):]
    c=np.where(p['low_observed'][:,:n]&(cl>0),cl,np.nan)
    tt=np.flatnonzero(~d.to_period('W-SUN').duplicated()&(d>='2023')&(d<d[-1]))
    att=d[tt]>='2024';ks=tt[att]
    np.testing.assert_array_equal(ks,r['ks'])
    ordini=ranks(m,None,pd.Index(nomi))
    assert set(ordini)==set(d.to_period('M').astype(str))
    k=tt[-1]
    result=sequenza(c[:k],op[:k],obs[:k],d[:k+1],tt,ordini)
    states,conta,score,sosp,dates,ultima,maturi=result
    np.testing.assert_array_equal(sosp[att],r['sospesa'])
    prev=np.concatenate((np.zeros((1,2,n),bool),states[:-1]))
    primo_ieri=np.concatenate((np.zeros((1,2,n),bool),np.maximum.accumulate(states[:-1],axis=0)))
    entra=states&~prev;esce=~states&prev;rientra=entra&primo_ieri
    assert not (entra[sosp]|esce[sosp]).any()
    assert np.array_equal(states[~sosp,1],states[~sosp,0]&(conta[~sosp]>=12)&(score[~sosp]>0))
    def unisci(a,key):
        return np.stack((r[key][:,1],a[att,1]),axis=1)
    stato=unisci(states,'stato')
    scelta=np.ones((3,len(d),n),bool)
    ix=np.searchsorted(ks,np.arange(ks[0],len(d)),side='right')-1
    scelta[1:,ks[0]:]=stato[ix].transpose(1,0,2)
    mask=scelta.copy()
    mask[1:,ks[0]:]&=~sosp[att][ix][None,:,None]
    np.testing.assert_array_equal(mask[:2],r['mask'][[0,2]])
    np.savez_compressed(T/f'lista_{m}.npz',mask=mask,scelta=scelta,ks=ks,tickers=nomi,dates=d.to_numpy(),
      stato=stato,sospesa=sosp[att],entra=unisci(entra,'entra'),esce=unisci(esce,'esce'),
      rientra=unisci(rientra,'rientra'),Q=states[att,0],n=conta[att],score=score[att],
      riferimenti=dates[att],ultimo_esito=ultima[att],mesi_maturi=maturi[att])
    print(m,mask.shape,'minimi di stato',stato.sum(-1).min(0),'medie attive',mask[:,ks].sum(-1).mean(1),flush=True)
    for i in [0,len(ks)//2,len(ks)-1,*np.flatnonzero(sosp[att])]:
        k=ks[i]
        subset={key:a for key,a in ordini.items() if key<str(d[k].to_period('M'))}
        test=sequenza(c[:k].copy(),op[:k].copy(),obs[:k].copy(),d[:k+1],tt[tt<=k],subset)
        for a,b in zip(test,result):np.testing.assert_array_equal(a,b[:len(a)])
    print(m,'prefissi verificati',flush=True)

def dettaglio(m,giorno):
    l=np.load(T/f'lista_{m}.npz');ks=l['ks'];d=pd.DatetimeIndex(l['dates'])
    w=d[ks].get_loc(giorno);k=ks[w]
    a=pd.DataFrame(dict(ticker=l['tickers'],lettura=d[k],vigilia=d[k-1],sospesa=l['sospesa'][w],
        Q=l['Q'][w],n=l['n'][w],score=l['score'][w]))
    for j,key in enumerate('RB'):
        a[key+'_acquisto']=l['mask'][j+1,k]
        for col in ['stato','entra','esce','rientra']:
            a[key+'_'+col]=l[col][w,j]
    a['motivo_B']=np.select([a.sospesa,~a.Q,a.n<12,a.score<=0,a.B_rientra,a.B_entra],
       ['sospensione','Q assente','storico breve','punteggio non positivo','rientro','ingresso'],default='conferma')
    return a

def flussi(m):
    l=np.load(T/f'lista_{m}.npz')
    ks=l['ks'];d=pd.DatetimeIndex(l['dates'])
    p=np.load('tmp/prices_'+m+'.npz')
    cop=(p['low_observed'][:,:-2]&(p['close'][-len(d):]>0)).sum(1)
    q=l['Q'];n=l['n'];score=l['score'];ref=l['riferimenti']
    f=pd.DataFrame(dict(area=m,data=d[ks],vigilia=d[ks-1],copertura=cop[ks-1],
                        mediana20=[np.median(cop[k-21:k-1]) for k in ks],
                        sospesa=l['sospesa'],catalogo=len(l['tickers']),
                        ultimo_esito=d[l['ultimo_esito']],mesi_maturi=l['mesi_maturi'],
                        Q_stato=q.sum(1),maturi=(n>=12).sum(1),Q_maturi=(q&(n>=12)).sum(1)))
    assert (f.ultimo_esito<f.data).all()
    for h in ORIZZONTI:
        f[f'data_{h}']=d[ref[:,-1-h]]
        f[f'cop_{h}']=cop[ref[:,-1-h]]
    f['Q_acquistabili']=f.Q_stato.where(~f.sospesa,0)
    for i,v in enumerate('RB'):
        for j in ('stato','entra','esce','rientra'):
            f[v+'_'+j]=l[j][:,i].sum(1)
        f[v+'_acquistabili']=f[v+'_stato'].where(~f.sospesa,0)
        np.testing.assert_array_equal(f[v+'_stato'].diff()[1:],(f[v+'_entra']-f[v+'_esce'])[1:])
    f['B_perdita_Q']=(l['esce'][:,1]&~q).sum(1)
    f['B_perdita_score']=(l['esce'][:,1]&q&(score<=0)).sum(1)
    assert (f.B_perdita_Q+f.B_perdita_score==f.B_esce).all()
    return f

def misura(m):
    l=np.load(T/f'lista_{m}.npz')
    mask=l['mask'];q=l['Q'];ks=l['ks']
    p=np.load('tmp/prices_'+m+'.npz')
    d=pd.DatetimeIndex(p['dates'])
    op=p['O'][:,:-2];obs=p['observed'][:,:-2].astype(bool)
    r=np.load(f'tmp201/riduzione_{m}.npz')
    rows=[]
    def media(x):return np.mean(x) if len(x) else np.nan
    for day,raw in zip(pd.DatetimeIndex(r['dates']),r['rankings']):
        k=d.get_loc(day);w=np.searchsorted(ks,k,side='right')-1
        a=np.flatnonzero(raw>=0)
        j=a[np.argsort(raw[a])]
        assert np.array_equal(raw[j],np.arange(len(j)))
        vis=obs[k,j]&obs[k+20,j]
        y=np.full(len(j),np.nan)
        y[vis]=op[k+20,j[vis]]/op[k,j[vis]]-1
        assert np.isfinite(y[vis]).all()
        a,rr,b=mask[:,k][:,j];q0=q[w,j]&~l['sospesa'][w]
        assert (b<=q0).all()
        for label,base,keep in [('A',a,a),('R',a,rr),('B',a,b),('Q',a,q0),('B_su_Q',q0,b)]:
            ex=base&~keep
            valid=keep&vis
            inside=y[valid];outside=y[ex&vis]
            ic=np.corrcoef(-np.arange(len(inside)),rankdata(inside))[0,1] if len(inside)>2 and np.ptp(inside)>0 else np.nan
            idx=np.flatnonzero(keep)[:10];known=idx[vis[idx]]
            rows.append(dict(area=m,data=day.date(),esito=d[k+20].date(),filtro=label,base=sum(base),
                ammessi=sum(keep),esclusi=sum(ex),valutabili_si=len(inside),valutabili_no=len(outside),
                cop_si=len(inside)/sum(keep) if keep.any() else np.nan,cop_no=len(outside)/sum(ex) if ex.any() else np.nan,
                r_si=media(inside),r_no=media(outside),delta=media(inside)-media(outside),IC=ic,
                primi10_A_ammessi=sum(keep[:10]),primi10_A_validi=sum(valid[:10]),
                scelti=len(idx),valutabili=len(known),sostituzioni=sum(idx>=10),rendimento20=media(y[known])))
    f=pd.DataFrame(rows)
    assert len(f)==34*5
    old=pd.read_csv('et202/out/graduatoria.csv').query("area==@m")
    for a,b in [('A','A'),('R','D')]:
        for col in ('scelti','valutabili','sostituzioni','rendimento20'):
            np.testing.assert_allclose(f.loc[f.filtro==a,col],old.loc[old.variante==b,col],atol=1e-10,rtol=0.)
    return f

def rapporto():
    f=pd.concat([flussi(m) for m in AREE],ignore_index=True)
    stats=[]
    for m,g in f.groupby('area',sort=False):
        for v in 'QRB':
            qty=g[v+'_acquistabili']
            stats.append(dict(area=m,filtro=v,catalogo=g.catalogo.iloc[0],settimane=len(g),sospese=sum(g.sospesa),
                       media=qty.mean(),mediana=qty.median(),minimo=qty.min(),massimo=qty.max(),
                       media_valida=qty[~g.sospesa].mean(),minimo_valido=qty[~g.sospesa].min(),
                       ingressi=g[v+'_entra'].sum() if v!='Q' else np.nan,
                       uscite=g[v+'_esce'].sum() if v!='Q' else np.nan,
                       rientri=g[v+'_rientra'].sum() if v!='Q' else np.nan))
    s=pd.DataFrame(stats)
    t=pd.concat([misura(m) for m in AREE],ignore_index=True)
    stats=[]
    for (m,v),g in t.groupby(['area','filtro'],sort=False):
        h=g.dropna(subset=['delta'])
        z=g.dropna(subset=['IC'])
        stats.append(dict(area=m,filtro=v,mesi=len(g),ammessi=g.ammessi.mean(),esclusi=g.esclusi.mean(),
              cop_si=g.cop_si.mean(),cop_no=g.cop_no.mean(),r_si=g.r_si.mean(),r_no=g.r_no.mean(),
              mesi_appaiati=len(h),r_si_pari=h.r_si.mean(),r_no_pari=h.r_no.mean(),delta=h.delta.mean(),
              mesi_delta_pos=sum(h.delta>0),mesi_IC=len(z),IC=z.IC.mean(),sd_IC=z.IC.std(),
              quota10_A=g.primi10_A_ammessi.mean()/10))
    u=pd.DataFrame(stats)
    rows=[]
    for area,g in t.groupby('area',sort=False):
        v=g.pivot(index='data',columns='filtro',values='rendimento20')
        count=g.pivot(index='data',columns='filtro',values='valutabili')
        for a,b in [('R','A'),('B','A'),('Q','A'),('B','Q')]:
            delta=v[a]-v[b]
            for lab,ok in [('disponibili',delta.notna()),('completi',(count[b]==10)&(count[a]==10))]:
                z=delta[ok]
                rows.append([area,a,b,lab,len(z),v[b][ok].mean(),v[a][ok].mean(),z.mean(),sum(z>1.e-10),sum(abs(z)<=1.e-10),sum(z< -1.e-10),
                  z.median(),z.idxmax(),z.max(),z.sort_values().iloc[:-1].mean(),z.sort_values().iloc[:-3].mean()])
    top=pd.DataFrame(rows,columns='area variante controllo confronto mesi riferimento filtrata delta migliori pari peggiori mediana data_migliore migliore senza_migliore senza_tre'.split())
    for name,obj in [('settimane',f),('consistenza',s),('mesi',t),('qualita',u),('primi10',top)]:
        obj.to_csv(O/f'lista_{name}.csv',index=False,float_format='%.12g')
    print(s.to_string(index=False),u.to_string(index=False),top.to_string(index=False),sep='\n')

if __name__=='__main__':
    T.mkdir(exist_ok=True);O.mkdir(exist_ok=True,parents=True)
    if '--solo-report' not in sys.argv:
        for m in AREE:crea(m)
    if '--solo-maschere' not in sys.argv:rapporto()

