"""Revisione autonoma di F12. Nessuna importazione del motore di ricerca."""
import os
for key in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[key]='1'
import sys,warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
assert __debug__
P,S,U,O=map(Path,sys.argv[1:]);O.mkdir(exist_ok=True,parents=True)
G=['FULL']+[f'{i:02d}{c}' for i in range(1,16) for c in 'AB']
M=['R','K','X','C','CC','A','B','V','D','W']
blocchi=[np.r_[0:9]]+[np.r_[0:9,i:i+3] for i in (9,12,15,18)]+[np.arange(21)]
eq=np.testing.assert_array_equal
def div(num,den):
    return num/np.where(np.abs(den)>1e-14,den,np.nan)
def moments(x,y):
    mask=np.isfinite(x)&np.isfinite(y)
    a=np.where(mask,x,np.nan)
    b=np.where(mask,y,np.nan)
    da=a-np.nanmean(a,axis=0);db=b-np.nanmean(b,axis=0)
    return np.nansum(da**2,axis=0),np.nansum(db**2,axis=0),np.nansum(da*db,axis=0),mask.sum(axis=0)
def finestra(panel,activity,bm):
    assert panel.shape[0]==127
    seen=np.isfinite(panel)
    daily=panel[1:]-panel[:-1]
    dense=seen[-1]&(np.isfinite(daily).sum(0)>=100)
    sparse=seen[-1]&~dense&(seen.sum(0)>=21)&seen[:8].any(0)
    quality=np.ones(panel.shape[1])
    quality[sparse]=(seen[:,sparse].mean(0))**.5
    with warnings.catch_warnings(),np.errstate(invalid='ignore',divide='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        daily63=daily[-63:];daily21=daily[-21:]
        r5,r21,r63,r126=[panel[-1]-panel[t] for t in (121,105,63,0)]
        a=[r5,r21,r63,r126,np.nanstd(daily21,axis=0),np.nanstd(daily,axis=0),
           panel[-1]-np.nanmax(panel[64:],axis=0),np.sqrt(np.nanmean(np.minimum(daily,0)**2,axis=0)),(daily63>0).mean(0)]
        x=np.column_stack(a)
        # Allocazione degli intervalli irregolari solo quando esiste una chiusura osservata.
        if sparse.any():
            logs=panel[:,sparse]
            obs=np.isfinite(logs)
            first=np.argmax(obs,axis=0)
            last=np.maximum.accumulate(np.where(obs,np.arange(127)[:,None],first),axis=0)
            filled=np.take_along_axis(logs,last,axis=0)
            gaps=np.diff(last,axis=0)
            delta=np.diff(filled,axis=0)/np.sqrt(np.where(gaps>0,gaps,np.nan))
            x[sparse]=np.column_stack([filled[-1]-filled[t] for t in (121,105,63,0)]+[
                np.nanstd(delta[-21:],axis=0),np.nanstd(delta,axis=0),
                filled[-1]-np.max(filled[-63:],axis=0),np.sqrt(np.nanmean(np.minimum(delta,0)**2,axis=0)),
                (delta[-63:]>0).sum(0)/np.isfinite(delta[-63:]).sum(0)])
        benchmark=daily63[:,bm:bm+1]
        _,bb,c,n=moments(daily63,benchmark)
        beta=np.where(n>=42,div(c,bb),np.nan)
        vol=activity[-63:].copy().astype(float);vol[vol<=0]=np.nan
        change=div(np.nanmean(vol[-5:],axis=0),np.nanmean(vol,axis=0))-1
        change[(np.isfinite(vol).sum(0)<42)|(np.isfinite(vol[-5:]).sum(0)<3)]=np.nan
        aa,bb,c,n=moments(daily21,np.diff(np.log(vol[-22:]),axis=0))
        v=np.where(np.isfinite(daily21),vol[-21:],np.nan)
        down=(benchmark<0)&np.isfinite(daily63)
        skew=div(np.nanmean((daily63-np.nanmean(daily63,axis=0))**3,axis=0),np.nanstd(daily63,axis=0)**3)
        ext=np.column_stack((r5-r21*5/21,r21-r63/3,div(r21,np.abs(daily21).sum(0)),
           beta,r21-beta*r21[bm],np.nanstd(daily63-beta*benchmark,axis=0),change,
           np.where(n>=14,div(c,np.sqrt(aa*bb)),np.nan),
           np.where(np.isfinite(v).sum(0)>=14,div(np.nansum(np.where(daily21>0,v,0),0),np.nansum(v,0)),np.nan),
           np.where(np.isfinite(daily21).sum(0)>=14,np.nanmin(daily21,0),np.nan),
           np.where(np.isfinite(daily63).sum(0)>=42,skew,np.nan),
           np.where(down.sum(0)>=7,(down&(daily63>benchmark)).sum(0)/down.sum(0),np.nan)))
    return dense,dense|sparse,quality,np.c_[x,ext]

def section(panel,mask):
    dense,usable,q,raw=panel
    ii=np.flatnonzero(mask&usable)
    d=dense[ii];features=raw[ii]
    # Stessa formula di rango per la sezione densa e i percorsi discontinui.
    z=np.zeros_like(features)
    for k in range(features.shape[1]):
        arr=features[:,k]
        ok=np.isfinite(arr)
        refs=np.sort(arr[ok&d])
        if len(refs):
            lower=refs.searchsorted(arr[ok],side='left')
            upper=refs.searchsorted(arr[ok],side='right')
            z[ok,k]=(lower+upper-len(refs))*(np.sqrt(3)/(len(refs)+1))
    return ii,d,q[ii],z,np.isfinite(features[:,9:]).sum(0)
def statistic(x,y):
    # Le righe di confronto sono pesate separatamente per il primo e il secondo.
    n=len(y);x=x-x.mean(0)
    ranked=np.argsort(-y,kind='stable')
    factors=np.c_[(2*rankdata(y)/(n+1)-1)*np.sqrt(3),y>=np.log(1.1),y<=np.log(.9),np.where(y<0,2*y,y)]
    a=x.T@x/n;b=x.T@factors/n
    w=0;c=np.zeros_like(a);v=np.zeros(21)
    for p,wt in zip(ranked[:2],(2,1)):
        rest=ranked[2:][y[ranked[2:]]<y[p]]
        xx=x[p]-x[rest];c+=wt*(xx.T@xx);v+=wt*xx.sum(0);w+=len(rest)*wt
    return np.stack((a,c/max(1,w))),np.c_[b,v/max(1,w)]
def solve(a,b,n):
    # Si sommano i sistemi mensili e si scala la penalità per il numero dei mesi.
    out=np.zeros((6,5,21))
    for j,k in enumerate(blocchi):
        ridge=np.eye(len(k))*(.1*n)
        for obj,indices in ((0,np.arange(4)),(1,np.array([4]))):
            m=a[obj][np.ix_(k,k)]+ridge
            theta=np.linalg.lstsq(m,b[np.ix_(k,indices)],rcond=None)[0]
            out[j][np.ix_(indices,k)]=theta.T
    return out
def scores(theta,x,q):
    f=np.einsum('tij,kj->kti',theta,x)*q[:,None,None]
    k=f[:,:,4];tail=f[:,:,1]-f[:,:,2]
    pooled=.5*(rankdata(k,axis=0)+rankdata(tail,axis=0))
    left=np.c_[f[:,0,0],k[:,0],tail[:,0],pooled[:,0],pooled]
    right=np.c_[left[:,:3],f[:,0,3],pooled[:,0],f[:,1:,3]]
    best=np.argsort(-left,axis=0,kind='stable')[:2]
    ordered=np.argsort(-right,axis=0,kind='stable')[:3]
    second=np.where(best[0]==ordered[0],ordered[1],ordered[0])
    rows=np.arange(10)
    excluded=right.copy()
    excluded[best[0],rows]=-np.inf
    ties1=(left[best[0],rows]==left[best[1],rows])
    ties2=(np.sum(excluded==excluded.max(axis=0),axis=0)>1)
    return np.stack((left,right),axis=2),np.c_[best[0],second],ties1,ties2

def verify(m,g,mask,hh,dates,offset,price,log,panels,results):
    with np.load(U/f'{m}_{g}_fit.npz') as xx: fit=dict(xx)
    a=np.zeros((2,21,21));b=np.zeros((21,5))
    archive=[];train=[];used=0;z=0
    margins=[];theta_diff=score_diff=0.;ties=[];changed=0
    count_labels=high=low=ambig=missing=0
    for t,h in enumerate(hh):
        ii,d,q,x,cov=section(panels[t],mask)
        # Ritiro esclusivamente etichette già concluse entro la seduta h−5.
        while archive and archive[0][0]+21<=h-5:
            start,ids,features=archive.pop(0)
            end=start+21
            y=log[offset+end,ids]-log[offset+start,ids]
            valid=np.isfinite(y)
            if valid.sum()<=10:continue
            u=y[valid];ratio=price[offset+end,ids[valid]]/price[offset+start,ids[valid]]
            ambig+=int(((u>=np.log(1.1))!=(ratio>=1.1)).sum()+((u<=np.log(.9))!=(ratio<=.9)).sum())
            count_labels+=len(u);high+=int((u>=np.log(1.1)).sum());low+=int((u<=np.log(.9)).sum())
            missing+=len(valid)-len(u)
            aa,bb=statistic(features[valid],u)
            a+=aa;b+=bb;train.append(end)
        archive.append((h,ii[d],x[d]))
        if len(train)<12:continue
        eq(fit['t'][used],t);eq(fit['h'][used],h)
        eq(fit['audit'][used],[len(train),train[-1],h-train[-1],d.sum()])
        margins.append(h-train[-1])
        eq(fit['copertura'][used],cov)
        eq(fit['ends'][used:used+2],[z,z+len(ii)])
        eq(fit['ids'][z:z+len(ii)],ii)
        coef=solve(a,b,len(train))
        err=np.abs(coef-fit['coef'][used]).max()
        assert err<1.e-10,(m,g,t,'coef',err)
        theta_diff=max(theta_diff,err)
        pred,pair,t1,t2=scores(coef,x,q)
        error=np.abs(pred-fit['score'][z:z+len(ii)]).max()
        assert error<1.e-10,(m,g,t,'score',error)
        score_diff=max(score_diff,error)
        eq(ii[pair],fit['coppie'][used])
        assert pair[3,0]==pair[4,0] and (pair[:,0]!=pair[:,1]).all()
        changed+=int(pair[3,1]!=pair[4,1])
        ties.append((t1,t2));used+=1;z+=len(ii)
    eq([used,z],[len(fit['h']),len(fit['ids'])]);assert min(margins)>=5
    ties=np.asarray(ties)
    for i,mod in enumerate(M):
        results.append(dict(area=m,gruppo=g,modello=mod,date=used,pari_primo=ties[:,0,i].sum(),pari_secondo=ties[:,1,i].sum()))
    return dict(area=m,gruppo=g,prima=str(dates[fit['h'][0]])[:10],ultima=str(dates[fit['h'][-1]])[:10],
                revisioni=used,coppie=used*10,nomi_data=z,margine_min=min(margins),
                sezioni_train=len(train),esiti_train=count_labels,positivi10=high,negativi10=low,mancanti_train=missing,
                discrepanze_soglia=ambig,delta_coef=theta_diff,delta_score=score_diff,
                parita_primo=ties[:,0,:].sum(),parita_secondo=ties[:,1,:].sum(),
                secondi_distinti_C_CC=changed,errori_coppie=0)
def main(m):
    with np.load(S/f'{m}_mercato.npz') as v:
        dates=v['days'];bm=int(v['bm'])
    assert dates[0].astype('datetime64[M]')==np.datetime64('2020-01')
    grouped=pd.Series(dates).groupby(dates.astype('datetime64[M]')).cumcount()
    hh=np.flatnonzero(grouped==1);assert len(hh)==82
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        offset=raw['dates'].searchsorted(dates[0]);assert offset>=127
        eq(raw['dates'][offset:offset+len(dates)],dates)
        cut=offset+hh[-1]
        price=raw['close'][:cut];activity=raw['volume'][:cut];names=raw['names']
    log=np.log(price)
    groups=pd.read_csv(P/'W17/privato/universo.csv',keep_default_na=False)
    groups=groups[groups.market==m];eq(groups.ticker.to_numpy(),names)
    panels=[finestra(log[b-127:b],activity[b-127:b],bm) for b in hh+offset]
    output=[];ties=[]
    for g in G:
        mask=np.ones(len(names),bool) if g=='FULL' else groups[g].to_numpy(bool)
        row=verify(m,g,mask,hh,dates,offset,price,log,panels,ties)
        output.append(row)
        if g=='FULL' or g.endswith('B'):print(m,g,row['delta_coef'],row['delta_score'],flush=True)
    pd.DataFrame(output).to_csv(O/f'ranking_{m}.csv',index=False,float_format='%.8g')
    pd.DataFrame(ties).to_csv(O/f'parita_{m}.csv',index=False)

def esiti(m):
    # Separato dal ricalcolo delle stime. Ora si apre la finestra successiva.
    with np.load(S/f'{m}_mercato.npz') as v:
        dates=v['days']
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=raw['dates'].searchsorted(dates[0]);price=raw['close'][k:k+len(dates)]
    log=np.log(price)
    df=pd.read_csv(U/f'{m}_ranking.csv')
    fields=['primo','secondo','coppia','rialzi','ribassi','esatti','alto1','basso2']
    report=[]
    for g in G:
        rows=df[df.gruppo==g]
        with np.load(U/f'{m}_{g}_fit.npz') as x:
            t,h,pairs,ii,ends=(x[k] for k in ('t','h','coppie','ids','ends'))
        eq(rows.modello.values,np.tile(M,len(h)))
        eq(rows.t.values,np.repeat(t,len(M)))
        eq(rows.giorno.values,np.repeat(pd.DatetimeIndex(dates[h]).strftime('%Y-%m-%d'),len(M)))
        calc=np.full((len(h),len(M),len(fields)),np.nan)
        count=0;lost=0
        for r,v in enumerate(h):
            if v+21>=len(dates)-1:continue
            count+=len(M)
            eligible=ii[ends[r]:ends[r+1]]
            y=log[v+21,eligible]-log[v,eligible]
            idx=np.argsort(np.where(np.isfinite(y),-y,np.inf),kind='stable')
            top=eligible[idx[:2]]
            ratio=price[v+21,pairs[r]]/price[v,pairs[r]]
            ok=np.isfinite(ratio).all(1);lost+=(~ok).sum()
            both=ratio[ok]
            calc[r,ok]=np.c_[100*(both-1),100*(both.mean(1)-1),50*(both>=1.1).sum(1),
                              50*(both<=.9).sum(1),50*np.isin(pairs[r,ok],top).sum(1),
                              100*(both[:,0]>=1.1),100*(both[:,1]<=.9)]
        ref=rows[fields].to_numpy().reshape(calc.shape)
        np.testing.assert_allclose(calc,ref,rtol=0,atol=1.e-9,equal_nan=True)
        report.append(dict(area=m,gruppo=g,entro_periodo=count,mancanti=lost,valutati=count-lost,
                          delta_massimo_pp=np.nanmax(np.abs(calc-ref))))
    pd.DataFrame(report).to_csv(O/f'esiti_{m}.csv',index=False,float_format='%.8g')

if __name__=='__main__':
    for m in ['TR','USA','EU']:main(m)
    for m in ['TR','USA','EU']:esiti(m)
