"""ET202A. Funzione leggi su un prefisso di prezzi fino alla vigilia.
Dati di portafoglio, graduatorie e rendimenti futuri sono esclusi da leggi e sequenza."""
from pathlib import Path
import numpy as np
import pandas as pd
T,O=Path('tmp202'),Path('et202/out')
AREE=('TR','EU','USA')
ORIZZONTI=np.array([5,21,63])
def leggi(prima,stato,debole):
    """prima è un array 2D di chiusure osservate, con NaN per le assenti. Stato [Q,D] e debole in ingresso."""
    p=prima[-64:]
    assert len(p)==64 and p.shape[1]==len(debole)
    ok=np.isfinite(p)&(p>0)
    cop=ok.sum(1)
    stop=cop[-1]<.5*np.median(cop[-21:-1])
    v=np.diff(np.log(np.where(ok,p,np.nan)),axis=0)
    n=np.isfinite(v).sum(0)
    avg=np.nansum(v,0)/np.maximum(1,n)
    sd=np.sqrt(np.nansum((v-avg)**2,0)/np.maximum(1,n-1))
    q=ok[-1]&(ok.sum(0)>=60)&(n>=55)&ok[-1-ORIZZONTI].all(0)&(sd>0)
    z=np.full((3,len(q)),np.nan)
    z[:,q]=np.log(p[-1,q]/p[-1-ORIZZONTI][:,q])/(sd[q]*np.sqrt(ORIZZONTI[:,None]))
    attiva=(z[0]>=1.5)|(z[1]>=1)|(z[2]>=1)
    basso=q&(z<.5).all(0)
    d=q&(attiva|(stato[1]&~(basso&debole)))
    if stop:return stato.copy(),debole.copy(),z,True
    assert (d<=q).all()
    return np.stack((q,d)),basso&d,z,False

def sequenza(prima,letture):
    """Gli indici in letture sono posizioni delle aperture. Il prefisso può terminare la sera precedente."""
    n=prima.shape[1]
    stato=np.zeros((2,n),bool)
    debole=np.zeros(n,bool)
    storia=[]
    for k in letture:
        assert k<=len(prima)
        stato,debole,z,sospesa=leggi(prima[:k],stato,debole)
        storia.append((stato,debole,z,sospesa))
    return tuple(np.stack(x) for x in zip(*storia))

def crea(m):
    p=np.load('tmp/prices_'+m+'.npz')
    d=pd.DatetimeIndex(p['dates']);nomi=p['tickers'][:-2];n=len(nomi)
    assert d.is_unique and d.is_monotonic_increasing
    close=p['close'][-len(d):]
    assert close.shape==(len(d),n)
    c=np.where(p['low_observed'][:,:n]&(close>0),close,np.nan)
    tt=np.flatnonzero(~d.to_period('W-SUN').duplicated()&(d>='2023')&(d<d[-1]))
    att=d[tt]>='2024'
    ks=tt[att]
    assert d[ks[0]]==d[d>='2024'][0] and d[ks[-1]]<d[-1]
    states,bassi,z,sospesa=sequenza(c,tt)
    # Le tre repliche troncano anche il calendario delle decisioni.
    for ix in [0,len(ks)//2,len(ks)-1]:
        k=ks[ix]
        test=sequenza(c[:k].copy(),tt[tt<=k])
        for a,b in zip(test,[states,bassi,z,sospesa]):np.testing.assert_array_equal(a,b[:len(a)])
    prev=np.concatenate((np.zeros((1,2,n),bool),states[:-1]))
    primo_ieri=np.concatenate((np.zeros((1,2,n),bool),np.maximum.accumulate(states[:-1],axis=0)))
    entra=states&~prev;esce=~states&prev;rientra=entra&primo_ieri
    assert not (entra[sospesa]|esce[sospesa]).any()
    leg=states[att];sosp=sospesa[att];active=leg&~sosp[:,None,None]
    mask=np.ones((3,len(d),n),bool)
    giornaliero=np.searchsorted(ks,np.arange(ks[0],len(d)),side='right')-1
    mask[1:,ks[0]:]=active[giornaliero].transpose(1,0,2)
    assert np.array_equal(mask[1:,ks],active.transpose(1,0,2))
    assert np.all(mask[2]<=mask[1])
    np.savez_compressed(T/f'lista_{m}.npz',mask=mask,ks=ks,tickers=nomi,dates=d.to_numpy(),orizzonti=ORIZZONTI,
       stato=leg,debole=bassi[att],z=z[att],sospesa=sosp,entra=entra[att],esce=esce[att],rientra=rientra[att])
    print(m,mask.shape,len(ks),'sospese',d[ks[sosp]].strftime('%Y-%m-%d').tolist(),
          'medie',active.sum(-1).mean(0),flush=True)

def dettaglio(m,lettura):
    """Esempio dettaglio('TR','2024-01-02') per il registro dei ticker a quella lettura."""
    l=np.load(T/f'lista_{m}.npz')
    d=pd.DatetimeIndex(l['dates'])
    w=d[l['ks']].get_loc(lettura)
    q,a=l['stato'][w]
    z=l['z'][w]
    spento=l['sospesa'][w]
    forte=(z[0]>=1.5)|(z[1:]>=1).any(0)
    motivo=np.select([np.full(len(q),spento),~q,l['esce'][w,1],l['rientra'][w,1],l['entra'][w,1],l['debole'][w],a&forte,a],
        ['sospensione','Q assente','due deboli','rientro','ingresso','prima debole','forte','conferma'],default='attesa')
    f=pd.DataFrame(dict(ticker=l['tickers'],data=d[l['ks'][w]],chiusura=d[l['ks'][w]-1],sospesa=spento,
        Q=q,D=a,acquisto_Q=q&~spento,acquisto_D=a&~spento,z5=z[0],z21=z[1],z63=z[2],motivo_D=motivo))
    for j in ('entra','esce','rientra'):
        f[j+'_Q'],f[j+'_D']=l[j][w]
    return f

def flussi(m):
    l=np.load(T/f'lista_{m}.npz')
    ks=l['ks'];d=pd.DatetimeIndex(l['dates'])
    p=np.load('tmp/prices_'+m+'.npz')
    cop=(p['low_observed'][:,:-2]&(p['close'][-len(d):]>0)).sum(1)
    f=pd.DataFrame(dict(area=m,data=d[ks],vigilia=d[ks-1],copertura=cop[ks-1],
                        mediana20=[np.median(cop[k-21:k-1]) for k in ks],
                        sospesa=l['sospesa'],catalogo=len(l['tickers'])))
    for h in ORIZZONTI:
        f[f'data_{h}']=d[ks-1-h]
        f[f'cop_{h}']=cop[ks-1-h]
        f[f'mediana20_{h}']=[np.median(cop[k-21-h:k-1-h]) for k in ks]
    for i,v in enumerate('QD'):
        for j in ('stato','entra','esce','rientra'):
            f[v+'_'+j]=l[j][:,i].sum(1)
        f[v+'_acquistabili']=f[v+'_stato'].where(~f.sospesa,0)
        np.testing.assert_array_equal(f[v+'_stato'].diff()[1:],(f[v+'_entra']-f[v+'_esce'])[1:])
    f['D_perdita_Q']=(l['esce'][:,1]&~l['stato'][:,0]).sum(1)
    f['D_due_deboli']=f.D_esce-f.D_perdita_Q
    return f

def misura(m):
    from scipy.stats import rankdata
    l=np.load(T/f'lista_{m}.npz')
    mask=l['mask']
    p=np.load('tmp/prices_'+m+'.npz')
    d=pd.DatetimeIndex(p['dates'])
    op=p['O'][:,:-2];obs=p['observed'][:,:-2].astype(bool)
    r=np.load(f'tmp201/riduzione_{m}.npz')
    rows=[]
    def media(x):return np.mean(x) if len(x) else np.nan
    for day,raw in zip(pd.DatetimeIndex(r['dates']),r['rankings']):
        k=d.get_loc(day)
        a=np.flatnonzero(raw>=0)
        j=a[np.argsort(raw[a])]
        assert np.array_equal(raw[j],np.arange(len(j)))
        vis=obs[k,j]&obs[k+20,j]
        y=np.full(len(j),np.nan)
        y[vis]=op[k+20,j[vis]]/op[k,j[vis]]-1
        assert np.isfinite(y[vis]).all()
        a,q,b=mask[:,k][:,j]
        for label,base,keep in [('A',a,a),('Q',a,q),('D',a,b),('D_su_Q',q,b)]:
            ex=base&~keep
            valid=keep&vis
            inside=y[valid];outside=y[ex&vis]
            ic=np.corrcoef(-np.arange(len(inside)),rankdata(inside))[0,1] if len(inside)>2 and np.ptp(inside)>0 else np.nan
            rows.append(dict(area=m,data=day.date(),esito=d[k+20].date(),filtro=label,base=sum(base),
                ammessi=sum(keep),esclusi=sum(ex),valutabili_si=len(inside),valutabili_no=len(outside),
                cop_si=len(inside)/sum(keep) if keep.any() else np.nan,cop_no=len(outside)/sum(ex) if ex.any() else np.nan,
                r_si=media(inside),r_no=media(outside),delta=media(inside)-media(outside),IC=ic,
                primi10_A_ammessi=sum(keep[:10]),primi10_A_validi=sum(valid[:10]),
                r10_A_si=media(y[:10][valid[:10]]),r10_A_no=media(y[:10][(ex&vis)[:10]])))
    f=pd.DataFrame(rows)
    assert len(f)==34*4
    old=pd.read_csv('et201/out/rumore.csv').query("area==@m and filtro=='A'").iloc[0]
    for j,i in [('IC','IC'),('valutabili_si','valutabili'),('ammessi','classificati'),('r10_A_si','r10')]:
        np.testing.assert_allclose(f.loc[f.filtro=='A',j].mean(),old[i],atol=1e-10)
    return f

def rapporto():
    f=pd.concat([flussi(m) for m in AREE],ignore_index=True)
    stats=[]
    for m,g in f.groupby('area',sort=False):
        for v in 'QD':
            qty=g[v+'_acquistabili']
            stats.append(dict(area=m,filtro=v,catalogo=g.catalogo.iloc[0],settimane=len(g),sospese=sum(g.sospesa),
                       media=qty.mean(),mediana=qty.median(),minimo=qty.min(),massimo=qty.max(),
                       media_valida=qty[~g.sospesa].mean(),minimo_valido=qty[~g.sospesa].min(),
                       ingressi=g[v+'_entra'].sum(),uscite=g[v+'_esce'].sum(),rientri=g[v+'_rientra'].sum()))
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
    for name,obj in [('settimane',f),('consistenza',s),('mesi',t),('qualita',u)]:
        obj.to_csv(O/f'lista_{name}.csv',index=False,float_format='%.12g')
    print(s.to_string(index=False),u.to_string(index=False),sep='\n')

if __name__=='__main__':
    import sys
    T.mkdir(exist_ok=True);O.mkdir(exist_ok=True,parents=True)
    if '--solo-report' not in sys.argv:
        for m in AREE:crea(m)
    if '--solo-maschere' not in sys.argv:rapporto()
