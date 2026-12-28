"""Esiti appaiati per universo, regola e convenzione. Dalla radice di replica."""
from potenziale import *
from titoli import extra
from pathlib import Path
import os, multiprocessing as mp
p=Path('W31');q=p/'privato'
metodi=nomi+extra
aree=['TR','USA','EU']
gruppi=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
parents={**padri,**{k:'STOP' for k in extra}}
# Ogni confronto di liquidità è effettuato anche sulla procedura di partenza.
confronti=[(k,'BP') for k in metodi[1:]]+[(k,r) for k,r in parents.items() if r!='BP']
def save(n,d):d.to_csv(p/(n+'.csv'),index=False,float_format='%.10g')
def dati(g,m):
    return np.load(q/f'test_{g}_{m}.npz'),np.load(q/f'b_{g}_{m}.npz')
def get(a,b,k):return np.concatenate([a[k],b[k]],axis=0)
def numeri(v,dates):
    ret=v[...,1:]/v[...,:-1]-1
    dd=v/np.maximum.accumulate(v,axis=-1)-1
    year=(dates[-1]-dates[0]).days/365.2425
    tm=np.arange(len(dates))
    duration=(tm-np.maximum.accumulate(np.where(dd==0,tm,0),axis=-1)).max(-1)
    return dict(CAGR=100*((v[...,-1]/v[...,0])**(1/year)-1),maxDD=100*dd.min(-1),
                rendimento=100*(v[...,-1]/v[...,0]-1),saldo=v[...,-1],Sharpe=np.sqrt(252)*ret.mean(-1)/ret.std(-1,ddof=1),
                Sortino=np.sqrt(252)*ret.mean(-1)/np.sqrt(np.mean(np.minimum(ret,0)**2,axis=-1)),
                volatilita=100*np.sqrt(252)*ret.std(-1,ddof=1),sottopicco=duration,
                ulcer=100*np.sqrt((dd**2).mean(-1)))
def score(m):
    results=[];anni=[];curve=[];regimi=[];timing=[];reality=[];episode=[];forecast=[];effetti=[]
    with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        cal=pd.DatetimeIndex(raw['dates']);op=raw['open']
    for g in gruppi:
        a,b=dati(g,m);d=pd.DatetimeIndex(a['dates']);mo=a['mo'];end=mo[-1]
        op0=op[cal.get_loc(d[0]):][:len(d)]
        with np.load(q/f'seg_{g}_{m}.npz') as z:ids=z['BP_ids'];wt=z['BP_w'];first=int(z['first'])
        def stackstats(ar,n):
            x=ar['stats']
            return np.concatenate([x[:n*5].reshape(n,5,-1),x[5*n:6*n].reshape(n,1,-1),x[6*n:].reshape(n,2,-1)],axis=1)
        data=np.concatenate([stackstats(a,len(nomi)),stackstats(b,len(extra))])
        allv=get(a,b,'intero')
        def check(v,ti,tf,pr,sc,stat=None):
            num=numeri(v,d[ti:tf+1]);cols=['ordini','stop','commissioni','scambi']
            for i,k in enumerate(metodi):
                j=metodi.index(parents.get(k,'BP'))
                vals={f:x[i] for f,x in num.items()}
                for name in ['CAGR','maxDD']:
                    vals['d'+name]=num[name][i]-num[name][0]
                    vals['effetto_'+name]=num[name][i]-num[name][j]
                if stat is not None:vals.update(dict(zip(cols,stat[i,:4])))
                results.append(dict(area=m,gruppo=g,periodo=pr,scenario=sc,metodo=k,base=metodi[j],**vals))
        for j,sc in enumerate(scenari):check(allv[:,j],0,end,'intero',sc,data[:,j])
        check(get(a,b,'base22')[:,0],mo[24],end,'base22','vigilia',data[:,5])
        for j in range(2):check(get(a,b,'base24')[:,j],mo[48],end,'base24',scenari[j],data[:,6+j])
        v=allv[:,0]
        for tag,i,j in [('2020-21',0,24),('2022-23',24,48),('2020-23',0,48),('2024-26',48,82),('senza26',0,72),('dal22',24,82)]:
            check(v[:,mo[i]:mo[j]+1],mo[i],mo[j],tag,'vigilia')
        check(v[:,first:],first,end,'daRidge','vigilia')
        for yr in range(7):
            i,j=mo[12*yr],mo[min(12*(yr+1),82)]
            x=numeri(v[:,i:j+1],d[i:j+1])
            for ix,k in enumerate(metodi):anni.append([m,g,k,2020+yr,x['rendimento'][ix],x['maxDD'][ix]])
        if g=='FULL':
            for i,k in enumerate(metodi):
                u=v[i];dd=u/np.maximum.accumulate(u)-1;lo=int(dd.argmin());hi=int(u[:lo+1].argmax());rec=np.flatnonzero(u[lo:]>=u[hi])
                episode.append([m,k,d[hi].date(),d[lo].date(),d[lo+rec[0]].date() if rec.size else '',100*dd[lo]])
                if k in ['BP','DIRETTA','STOP','REGOLA','CASSA','FUORI']:
                    for j in range(83):curve.append([m,k,d[mo[j]].date(),u[mo[j]],100*dd[mo[j]]])
        # Tassi futuri come diagnostica, mai reimmessi nelle scelte.
        wk=a['weekly'];pred=a['pred'];allp=a['allp'];valid=(wk+21<=end)&np.isfinite(pred)
        fact=a['factor'];idx=wk.searchsorted(np.arange(end),'right')-1
        for label,flag in [('tutte',valid),('non_positive',valid&(pred<=0)),('positive',valid&(pred>0))]:
            h=wk[flag];real=np.log(v[0,h+21]/v[0,h]);r=np.expm1(real)*100
            err=100*np.sqrt(np.mean((pred[flag]-real)**2));ref=100*np.sqrt(np.mean((allp[flag,3]-real)**2))
            forecast.append([m,g,label,len(r),np.sum(r>0),np.sum(r<0),r.mean(),np.median(r),100*np.expm1(pred[flag]).mean(),err,ref,(fact==0).sum(),(fact==.5).sum()])
        ix=a['stato_data'];state=a['livelli']
        for k,txt in enumerate(['altro','ritracciamento','inversione','capitolazione']):
            for length in [5,21]:
                t,l=np.nonzero((state==k)&(wt[ix]>0)&(ix[:,None]+length<=end));t=ix[t];j=ids[t,l]
                rr=100*(op0[t+length,j]/op0[t,j]-1);rr=rr[np.isfinite(rr)]
                regimi.append([m,g,txt,length,len(rr),np.mean(rr),np.median(rr),np.mean(rr>0)*100])
        # Costi e opportunità del capitale ritirato. Contributi log additivi sullo stesso calendario.
        for k,ref in parents.items():
            i,j=metodi.index(k),metodi.index(ref)
            r=np.diff(np.log(v[j]));s=np.diff(np.log(v[i]));diff=100*(s-r)
            gain=diff[r<0].sum();cost=-diff[r>0].sum();flat=diff[r==0].sum()
            assert abs(gain-cost+flat-100*np.log(v[i,-1]/v[j,-1]))<1e-8
            effetti.append([m,g,k,ref,gain,cost,flat,diff.sum(),data[i,0,2]-data[j,0,2],(diff>1.e-7).sum(),(diff< -1.e-7).sum()])
        for k in ['FERMO','TEMPI','STOP','REGOLA','CASSA']:
            tx=a[k+'_vigilia'];sell=tx[tx['stop']==1]
            for f in sell:
                t=int(f['day']);j=int(f['id']);pos=np.flatnonzero(ids[t]==j)
                st=int(a['st'][t,pos[0]]) if pos.size else 0
                buys=tx['day'][(tx['qty']>0)&(tx['id']==j)&(tx['day']>t)]
                ret=100*(op0[t+5,j]/op0[t+1,j]-1) if t+5<=end else np.nan
                timing.append([m,g,k,t,st,int(buys.min()-t) if len(buys) else np.nan,ret])
        # Investimento effettivo dopo operazioni del giorno, valorizzato all'apertura successiva.
        for k in metodi:
            src=a if k in nomi else b
            tx=src[k+'_vigilia'];u=tx['day'].astype(int)
            pos=np.bincount(u,weights=tx['qty'],minlength=end).cumsum()
            flat=(pos<.5)
            net=10000.-np.bincount(u,weights=tx['qty']*tx['price']+tx['fee'],minlength=end).cumsum()
            div=0.
            if m=='TR':
                old=holdings(tx,end,dividendi)
                div=old
            fraction=100*(net+div)/v[metodi.index(k),1:]
            assert np.max(fraction)<=100.0001 and np.min(fraction)>=-1.e-7
            reality.append([m,g,k,flat.sum(),fraction.mean(),(fraction>=50.).sum(),(fraction>99.99).sum()])
        a.close();b.close()
    return results,anni,curve,regimi,timing,reality,episode,forecast,effetti
def holdings(tx,n,div):
    j,r=np.unique(tx['id'],return_inverse=True)
    mat=np.zeros((n,len(j)))
    np.add.at(mat,(tx['day'],r),tx['qty'])
    return (mat.cumsum(0)*div[1:n+1,j]).sum(1).cumsum()
def aggregate(x):
    keys=['area','periodo','scenario','metodo','base']
    both=(x.dCAGR>1e-8)&(x.dmaxDD>1e-8)
    y=x.assign(cresce=x.dCAGR>1e-8,protegge=x.dmaxDD>1e-8,entrambi=both,
        entrambiBase=(x.effetto_CAGR>1e-8)&(x.effetto_maxDD>1e-8))
    return y.groupby(keys,sort=False).agg(CAGR=('CAGR','median'),maxDD=('maxDD','median'),dCAGR=('dCAGR','median'),dmaxDD=('dmaxDD','median'),p10=('CAGR',lambda a:a.quantile(.10)),dd10=('maxDD',lambda a:a.quantile(.10)),cresce=('cresce','sum'),protegge=('protegge','sum'),entrambi=('entrambi','sum'),effetto_CAGR=('effetto_CAGR','median'),effetto_maxDD=('effetto_maxDD','median'),entrambiBase=('entrambiBase','sum')).reset_index()
if __name__=='__main__':
    with np.load('conto_TR/barre.npz') as z:dividendi=np.nan_to_num(z['raw'][:,:,5])
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(score,aree)))
    ds=pd.DataFrame(sum(tabs[0],[]));save('cataloghi',ds.query("gruppo=='FULL'"));save('panieri',aggregate(ds.query("gruppo!='FULL'")))
    ds.to_csv(q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    for parts,n,key in zip(tabs[1:],['anni','percorsi','regimi','rientri','investimento','episodi','previsioni','cassa'],[
        'area gruppo metodo anno rendimento maxDD','area metodo data valore calo','area gruppo stato sedute casi media mediana quota_positivi','area gruppo metodo giorno stato attesa rendimento_1_5','area gruppo metodo liquido cassa_media oltre_meta totale',
        'area metodo picco minimo recupero maxDD','area gruppo classe settimane positive negative media mediana previsione rmse media_rmse zero_giorni meta_giorni','area gruppo metodo base beneficio_cali costo_rialzi piatti totale differenza_costi meglio peggio']):
        a=pd.DataFrame(sum(parts,[]),columns=key.split())
        if n=='rientri':
            save(n,a.groupby(['area','gruppo','metodo','stato']).agg(stop=('giorno','size'),rientri=('attesa','count'),attesa=('attesa','median'),rendimento=('rendimento_1_5','median'),rimbalzi=('rendimento_1_5',lambda s:(s>0).sum()),ricadute=('rendimento_1_5',lambda s:(s<0).sum())).reset_index())
        else:save(n,a)
    print(ds.shape)
