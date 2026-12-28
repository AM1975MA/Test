"""Solo diagnosi. Non importato dai moduli che simulano gli ordini."""
from regole34 import *
def leggi(m):
    _,ap=prev.loadmarket(m)
    diag=[];rischio=[];costi=[];check=[];reg=[]
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as u:
            mo=u['mo'];end=mo[-1];ids=u['ids'];pos=u['pesi'];w=pos[1]
            val=u['v0'];late=u['v1'][u['r1']];dates=pd.DatetimeIndex(u['dates'])
            main=u['main'];slow=u['slow'];rel=u['rel'];mask=u['finestra'];dec=u['choice'];tmax=u['last']
        with np.load(q/f'stime_{g}_{m}.npz') as a:
            tr=a['tr'];ix=a['ix'];f=a['f'];null=a['null']
        assert np.all(tr[:,3]+5<=tr[:,0]) and np.all(tr[:,4]<=52) and np.all(tr[:,2]>=26)
        assert np.all(tr[tr[:,4]<13,5]==1) and np.all(tr[tr[:,4]>=13,5]==tr[tr[:,4]>=13,6:].argmin(1))
        assert np.all((mo[:-1]-tmax)[tmax>=0]>=18)
        for j,i in enumerate(tmax):
            if i<0:assert (dec[j]==1).all();continue
            assert i==mo[j-1]
            first=mo[max(j-37,0)]
            idx=[nomi.index(k) for k in rosa];c=[]
            for y in [val,late]:
                s=y[idx,first:i+1]
                rets=np.diff(s,axis=1)/s[:,:-1]
                ann=(s[:,-1]/s[:,0])**(365.2425/(dates[i]-dates[first]).days)-1
                dd=(1-s/np.maximum.accumulate(s,axis=1)).max(1)
                sr=rets.mean(1)/np.sqrt((np.minimum(0.,rets)**2).mean(1))
                c.append(pd.DataFrame(dict(C=ann/dd,S=sr,G=ann)))
            for l,n in enumerate([5,len(idx),len(idx)]):
                z=sum(v.iloc[:n].rank(ascending=False) for v in c)
                pick=idx[(z.G if l==2 else 2*z.C+z.S).idxmin()]
                assert dec[j,l]==pick
                sl=slice(mo[j],mo[j+1]);np.testing.assert_array_equal(pos[nomi.index(selezione[l]),sl],pos[pick,sl])
        # Generatore per intervalli disgiunti dello stesso posto. Le nuove date dipendono solo dai segnali già noti.
        h=ix.searchsorted(np.arange(end),'right')-1;raw=main[h]&(w>0)
        changed=np.vstack([np.ones(2,bool),ids[1:]!=ids[:-1]])
        start=np.zeros_like(raw);ref=np.zeros_like(raw)
        for col in range(2):
            last=-1
            for r in np.flatnonzero(raw[:,col]&(changed[:,col]|~np.r_[False,raw[:-1,col]])):
                if r<last:continue
                last=r
                for j in range(r,min(end,r+5)):
                    if ids[j,col]!=ids[r,col] or w[j,col]<=0:break
                    ref[j,col]=True;last+=1
                start[r,col]=True
        np.testing.assert_array_equal(ref,mask)
        np.testing.assert_array_equal(pos[nomi.index('DURATA')],w*np.where(mask,.5,1.))
        # Diagnosi tra aperture con la stessa partenza per le tre durate.
        for horizon in [2,5,10]:
            r,c=np.nonzero(start);l=ids[r,c];ok=(r+10<=end)
            r=r[ok];l=l[ok]
            act=np.stack([ap[r+h,l]/ap[r,l]-1 for h in [2,5,10]])
            valid=np.isfinite(act).all(0);gross=act[[2,5,10].index(horizon),valid]
            for amount in [4750,1000]:
                fee=(2+amount*.0015*(2+gross))/amount
                gain=-gross-fee
                costi.append([m,g,horizon,amount,len(gross),sum(gross>0),sum(gain>0),100*np.mean(gross),100*np.mean(fee),100*np.mean(gain),100*np.median(gain),100*np.mean(np.maximum(-gross,0)),100*np.mean(np.maximum(gross,0))])
        if g=='FULL':
            for r,c in zip(*np.nonzero(start)):
                i=ids[r,c];a=h[r]
                vals=[100*(ap[r+s,i]/ap[r,i]-1) if r+s<=end else np.nan for s in [2,5,10]]
                reg.append([m,dates[r].date(),int(c+1),f[a,c,6]*100,f[a,c,5]*100,f[a,c,8]*100,*vals])
        row,col=np.nonzero((ix[:,None]+10<=end)&(w[ix]>0)&np.isfinite(f[:,:,0]))
        t=ix[row];l=ids[t,col]
        path=ap[t[:,None]+np.arange(11),l[:,None]]
        ok=np.isfinite(path).all(1)&(path>0).all(1)
        pre=f[row,col];bench=null[row,col]
        y=outcomes(path.T)
        assert (abs(pre[:,5]+pre[:,6])<=1+1.e-12).all()
        for j in np.flatnonzero(ok):
            v=path[j];t0=next((k for k in range(1,6) if v[k]/v[0]-1<=-.04),None)
            assert y[j,0]==int(t0 is not None) and y[j,7]==sum(u<v[0] for u in v[1:])
            if t0 is not None:
                dur=next((k for k in range(1,6) if v[t0+k]>=v[0]),6)
                assert y[j,2]==(dur<=5) and y[j,3]==dur and y[j,5]==(dur<=5) and y[j,6]==(dur>5)
                assert abs(y[j,8]-(v[t0+5]/v[t0]-1))<1.e-12
            else:assert y[j,5]==y[j,6]==0
        check.append([m,g,len(tr),int((tmax>=0).sum()*3),int((mo[:-1]-tmax)[tmax>=0].min()),ok.sum(),start.sum()])
        for a,label in enumerate(labels+['temporanea_prodotto','persistente_prodotto']):
            z=a if a<9 else a-4
            v=y[:,z];pr=pre[:,z] if a<9 else pre[:,0]*(pre[:,2] if a==9 else 1-pre[:,2])
            b=bench[:,z];valid=np.isfinite(v+pr+b)
            if z in (5,6):valid&=np.isfinite(pre[:,2])
            e=pr[valid]-v[valid];h=b[valid]-v[valid]
            scale=100 if z in (1,4,8) else 1
            err=lambda x:np.mean(x**2) if z in (0,2,5,6) else np.sqrt(np.mean(x**2))*scale
            diag.append([m,g,label,len(e),np.mean(pr[valid])*scale,np.mean(v[valid])*scale,err(e),err(h),int(err(e)<err(h)),(np.sign(pr[valid])==np.sign(v[valid])).mean() if z in (4,8) else np.nan])
        prob=pre[:,6];returns=100*np.expm1(y[:,4])
        long=np.where(t+21<=end,100*(ap[np.minimum(t+21,end),l]/ap[t,l]-1),np.nan)
        for label,flag in [('tutte',ok),('basso',prob<.05),('medio',(prob>=.05)&(prob<.15)),('alto',prob>=.15),('persistenza',(prob>=.15)&(prob>pre[:,5])),('senza_r',slow[row,col]),('durata',main[row,col]),('mantieni',slow[row,col]&(pre[:,8]>.01)),('relativa',rel[row,col]),('temporanea_reale',y[:,5]==1),('persistente_reale',y[:,6]==1)]:
            j=ok&flag;observ=np.isfinite(long)&j
            rischio.append([m,g,label,j.sum(),100*np.mean(prob[j]),100*np.mean(y[j,6]),int(y[j,5].sum()),int(y[j,6].sum()),100*np.mean(y[j,1]),np.nanmean(y[j,3]),np.mean(y[j,7]),100*np.nanmean(y[j,8]),np.mean(returns[j]),np.median(returns[j]),np.sum(returns[j]>0),observ.sum(),np.mean(long[observ]),100*np.mean(long[observ]<0)])
    return diag,rischio,costi,check,reg
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(leggi,aree)))
    for parts,n,key in zip(tabs,['qualita','eventi','attesa','audit','segnali'],[
        'area gruppo modello casi previsto esito errore errore_media batte_media segno',
        'area gruppo fascia casi prob_attesa persistente_pct temporanei persistenti calo_reale tempo sotto rimbalzo_pct media10 mediana10 rialzi casi21 media21 negativi21',
        'area gruppo orizzonte controvalore segnali rialzi uscite_utili media_lorda costo beneficio_netto mediana_netto evitato perso',
        'area gruppo stime scelte distacco etichette episodi','area data posto persistente temporanea rimbalzo r2 r5 r10']):
        a=pd.DataFrame(sum(parts,[]),columns=key.split());save(n,a);print(n,a.shape)
