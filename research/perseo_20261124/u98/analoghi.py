"""Match the detrended price path only against fully mature episodes of the same ETF."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd
from dati import H,History
from traiettorie import metrics,SQRT,STEPS

def knots(log_prices,t,length,vol):
    pos=length*np.arange(1,8)/8
    integer=np.floor(pos).astype(int); frac=(pos-integer)[:,None]
    observed=log_prices[t-length+integer]*(1-frac)+log_prices[t-length+integer+1]*frac
    chord=log_prices[t-length]+(log_prices[t]-log_prices[t-length])*(pos[:,None]/length)
    return ((observed-chord)/(vol*np.sqrt(length))).T

def compare(market,cache,out,stage,end,choice):
    hist=History(market,cache,end);dates=hist.dates;times=hist.weeks[hist.weeks>=63]
    n=len(hist.tickers);T=len(times)
    if stage=='conferma':
        lengths=[choice['finestra']];ks=[choice['vicini']]
    else:lengths=[21,63];ks=[12,36]
    feats={length:np.empty((T,n,7),dtype=np.float32) for length in lengths}
    labels=np.full((T,n,H),np.nan);observed=np.zeros((T,n),bool)
    known=np.zeros(n,int);hist_sum=np.zeros((n,H));pos=0
    rows=[];hashes=[];examples=[];scores={};neighbors=[]
    for i,t in enumerate(times):
        day=dates[t];ok,vol,_,ids=hist.observe(t)
        for length in lengths:feats[length][i]=knots(hist.log,t,length,vol)
        # Preallocate historical labels; the selector below excludes labels from the current input span.
        if t+H<len(dates):
            y=hist.future(t,vol)
            observed[i]=ok&np.isfinite(y).all(1)
            labels[i,observed[i]]=y[observed[i]].clip(-4,4)
        while pos<i and times[pos]+H<t:
            good=observed[pos];known[good]+=1;hist_sum[good]+=labels[pos,good]
            pos+=1
        if day<pd.Timestamp('2024-01-01' if stage=='conferma' else '2020-01-01') or not len(ids):continue
        cut=times.searchsorted(t-63-H,side='left')
        if cut:assert times[cut-1]+H<t-63
        archive_ok=observed[:cut,ids]
        counts=archive_ok.sum(0)
        base=np.where(known[ids,None]>=24,hist_sum[ids]/(known[ids,None]+24),0.)
        predictions={'storico_totale':base}
        hist_y=labels[:cut,ids]
        unconditional=np.nansum(hist_y,axis=0)/np.maximum(1,counts[:,None])
        jgrid=np.arange(len(ids))
        for length in lengths:
            past=feats[length][:cut,ids]
            for reverse in ([False,True] if stage=='conferma' else [False]):
                current=feats[length][i,ids]
                if reverse:current=current[:,::-1]
                dist=np.sum((past-current[None,:,:])**2,axis=-1)
                dist[~archive_ok]=np.inf
                order=np.argsort(dist,axis=0,kind='stable')[:max(ks)]
                for k in ks:
                    ix=order[:k]
                    valid=np.isfinite(dist[ix,jgrid])
                    count=valid.sum(0)
                    sums=np.where(valid[:,:,None],hist_y[ix,jgrid],0.).sum(0)
                    effect=(sums-count[:,None]*unconditional)/(count[:,None]+24)
                    name='inversa' if reverse else f'curva{length}_k{k}'
                    predictions[name]=base+np.where(counts[:,None]>=24,effect,0.)
                    if market=='EU' and stage=='conferma' and not reverse and 'EXSA.DE' in hist.tickers[ids]:
                        j=hist.tickers[ids].get_loc('EXSA.DE')
                        if counts[j]>=24:
                            for rank,idx in enumerate(ix[valid[:,j],j],1):
                                neighbors.append((day,rank,dates[times[idx]],dates[times[idx]+H],float(dist[idx,j]/7)))
        if stage=='conferma':
            sha=hashlib.sha256(ids.astype('<i4').tobytes()+b''.join(p.astype('<f8').tobytes() for p in predictions.values())).hexdigest()
            hashes.append((day,len(ids),sha))
        if t+H>=len(dates):continue
        valid=observed[i,ids]
        if not valid.any():continue
        js=ids[valid];actual=hist.future(t,vol)[js]
        for rule,p in predictions.items():
            f=p[valid];e,raw,shape,sign=metrics(f,actual,vol[js])
            rows.append((day,dates[t+H],rule,len(js),int((counts[valid]>=24).sum()),e.mean(),raw.mean(),shape.mean(),np.mean((1+sign[:,-1])/2)))
            if stage=='conferma':
                if rule not in scores:scores[rule]=np.zeros((n,3))
                scores[rule][js]+=np.column_stack([np.ones(len(js)),e.mean(1),shape])
                if market=='EU' and 'EXSA.DE' in hist.tickers[js]:
                    j=hist.tickers[js].get_loc('EXSA.DE')
                    examples.append(pd.DataFrame({'origine':day,'metodo':rule,'h':STEPS,
                          'previsto':np.expm1(f[j]*vol[js[j]]*SQRT),'realizzato':np.expm1(actual[j]*vol[js[j]]*SQRT)}))
    dest=out/market;dest.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(rows,columns='origine fine metodo famiglie con_archivio errore errore_rendimento errore_forma direzione21'.split()).to_csv(dest/'analoghi_origini.csv.gz',index=False,float_format='%.12g')
    if stage=='conferma':
        pd.DataFrame(hashes,columns=['origine','famiglie','sha256']).to_csv(dest/'analoghi_impronte.csv',index=False)
        tables=[]
        for rule,a in scores.items():
            js=np.flatnonzero(a[:,0])
            tables.append(pd.DataFrame({'metodo':rule,'ticker':hist.tickers[js],'famiglia':hist.family[js],'origini':a[js,0],
                                 'errore':a[js,1]/a[js,0],'errore_forma':a[js,2]/a[js,0]}))
        pd.concat(tables).to_csv(dest/'analoghi_ticker.csv.gz',index=False,float_format='%.12g')
        if examples:
            pd.concat(examples,ignore_index=True).to_csv(dest/'analoghi_EXSA.csv.gz',index=False,float_format='%.12g')
            pd.DataFrame(neighbors,columns='origine rango precedente esito_noto distanza'.split()).to_csv(dest/'precedenti_EXSA.csv.gz',index=False,float_format='%.10g')

def select(root,dest):
    boards=[]
    for m in ['EU','USA','TR']:
        t=pd.read_csv(root/m/'analoghi_origini.csv.gz');assert t.fine.max()<'2024-01-01'
        w=t.pivot(index='origine',columns='metodo',values='errore');assert w.notna().all().all()
        s=w.mean()/w.storico_totale.mean();boards.append(s.rename(m))
    df=pd.concat(boards,axis=1);df['media']=df.mean(axis=1)
    win=df.drop(index='storico_totale').media.idxmin();period,k=win.split('_')
    (dest/'scelta_analoghi.json').write_text(json.dumps({'finestra':int(period[5:]),'vicini':int(k[1:])},indent=2)+'\n')
    df.sort_values('media').to_csv(dest/'sviluppo_analoghi.csv',index_label='metodo')
    print(df.round(6))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage');a.add_argument('input',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--market');a.add_argument('--end');a.add_argument('--lock',type=Path)
    p=a.parse_args()
    if p.stage=='scegli':select(p.input,p.out)
    else:compare(p.market,p.input,p.out,p.stage,p.end,json.loads(p.lock.read_text()) if p.lock else {})
