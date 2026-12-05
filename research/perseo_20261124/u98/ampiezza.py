"""Simultaneous 80% path envelope. All candidates share the same flat centre."""
from collections import deque
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd
from dati import H,History

PERIODS=(10,21,63)

def quantile(values,count):
    panel=np.sort(values,axis=0)
    rank=np.maximum(0,(count-1)*.8)
    base=np.floor(rank).astype(int); frac=rank-base
    j=np.arange(len(count))
    lower=panel[base,j];upper=panel[np.ceil(rank).astype(int),j]
    return lower*(1-frac)+upper*frac

def run(market,cache,out,stage,end,lock):
    hist=History(market,cache,end);dates=hist.dates
    names=['storica',*['vol'+str(l) for l in PERIODS]]
    if stage=='conferma':names=['storica',lock['ampiezza']]
    horizons=[None if name=='storica' else int(name[3:]) for name in names]
    pending=deque();archive=[];month=None
    rows=[];ticks=[];digest=[];detail=[]
    per_ticker={rule:np.zeros((len(hist.tickers),4)) for rule in names}
    for t in hist.weeks:
        if t<63:continue
        day=dates[t];key=(day.year,day.month)
        ok,vol,_,ids=hist.observe(t)
        returns=np.diff(hist.log[t-63:t+1],axis=0)
        scales=np.stack([np.ones(len(vol)) if l is None else np.maximum(.002,np.std(returns[-l:],axis=0,ddof=1)) for l in horizons])
        while pending and pending[0][0]+H<t:
            j,sig,good=pending.popleft()
            magnitude=np.max(np.abs(hist.log[j+1:j+H+1]-hist.log[j])/np.sqrt(np.arange(1,H+1))[:,None],axis=0)
            archive.append(np.where(good[None,:],magnitude[None,:]/sig,np.nan))
        if key!=month:
            month=key
            if archive:
                a=np.stack(archive);count=np.isfinite(a[:,0]).sum(0)
                quants=np.stack([quantile(a[:,m,:],count) for m in range(len(names))])
            else:count=np.zeros(len(vol));quants=np.full_like(scales,np.nan)
        pending.append((t,scales,ok))
        first='2024-01-01' if stage=='conferma' else '2020-01-01'
        if day<pd.Timestamp(first):continue
        ids=ids[count[ids]>=24]
        if not len(ids):continue
        q=quants[:,ids]*scales[:,ids]
        assert np.isfinite(q).all()
        if stage=='conferma':
            sha=hashlib.sha256(ids.astype('<i4').tobytes()+q.astype('<f8').tobytes()).hexdigest()
            digest.append((day,len(ids),sha))
        if t+H>=len(dates):continue
        realised=np.max(np.abs(hist.log[t+1:t+H+1,ids]-hist.log[t,ids])/np.sqrt(np.arange(1,H+1))[:,None],axis=0)
        keep=np.isfinite(realised)
        if not keep.any():continue
        js=ids[keep];obs=realised[keep]
        for m,name in enumerate(names):
            forecast=q[m,keep];res=obs-forecast;loss=np.maximum(.8*res,-.2*res)
            score=loss/vol[js];inside=obs<=forecast
            rows.append((day,dates[t+H],name,len(js),score.mean(),loss.mean(),inside.mean(),np.expm1(forecast*np.sqrt(H)).mean()))
            a=per_ticker[name]
            a[js,0]+=1;a[js,1]+=score;a[js,2]+=inside;a[js,3]+=loss
            if market=='EU' and stage=='conferma' and 'EXSA.DE' in hist.tickers[js]:
                ix=hist.tickers[js].get_loc('EXSA.DE')
                detail.append((day,dates[t+H],name,forecast[ix],obs[ix],inside[ix]))
    dest=out/market;dest.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(rows,columns='origine fine metodo famiglie pinball pinball_grezza copertura semiampiezza21'.split()).to_csv(dest/'ampiezza_origini.csv.gz',index=False,float_format='%.12g')
    if stage=='conferma':
        pd.DataFrame(digest,columns=['origine','famiglie','sha256']).to_csv(dest/'ampiezza_impronte.csv',index=False)
        for name,a in per_ticker.items():
            js=np.flatnonzero(a[:,0]);u=a[js,1:]/a[js,:1]
            ticks.append(pd.DataFrame({'ticker':hist.tickers[js],'famiglia':hist.family[js],'origini':a[js,0].astype(int),
                                       'metodo':name,'pinball':u[:,0],'copertura':u[:,1],'pinball_grezza':u[:,2]}))
        pd.concat(ticks).to_csv(dest/'ampiezza_ticker.csv.gz',index=False,float_format='%.12g')
        if detail:pd.DataFrame(detail,columns='origine fine metodo q escursione dentro'.split()).to_csv(dest/'ampiezza_EXSA.csv.gz',index=False,float_format='%.12g')

def select(root,dest):
    boards=[]
    for m in ['EU','USA','TR']:
        t=pd.read_csv(root/m/'ampiezza_origini.csv.gz');assert t.fine.max()<'2024-01-01'
        s=t.pivot(index='origine',columns='metodo',values='pinball');assert s.notna().all().all()
        scores=s.mean()/s.storica.mean();boards.append(scores.rename(m))
    df=pd.concat(boards,axis=1);df['media']=df.mean(axis=1)
    name=df.drop(index='storica').media.idxmin()
    (dest/'scelta_ampiezza.json').write_text(json.dumps({'ampiezza':name},indent=2)+'\n')
    df.sort_values('media').to_csv(dest/'sviluppo_ampiezza.csv',index_label='metodo')
    print(df.round(5).to_string(),name)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage');a.add_argument('input',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--market');a.add_argument('--end');a.add_argument('--lock',type=Path)
    p=a.parse_args()
    if p.stage=='scegli':select(p.input,p.out)
    else:run(p.market,p.input,p.out,p.stage,p.end,json.loads(p.lock.read_text()) if p.lock else {})
