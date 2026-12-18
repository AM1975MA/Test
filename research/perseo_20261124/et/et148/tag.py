import os,hashlib,zipfile,io,glob
from pathlib import Path
import numpy as np,pandas as pd
O=Path('et148')
markets=['USA','EU','TR']
tags='R1 R2 R3 R4 R5 S1 S2 S3 D1 D2 D3 D4 D5'.split()
bits=1<<np.arange(13)
def save(x,k):x.to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
def prior(a,k,fill=0):
    b=np.full_like(a,fill);b[k:]=a[:-k];return b
def classify(z,b,r,u,e,w,pos,neg):
    return [ (b<=-1)&(z>=.75),(b<=-1)&(z>=1)&(r+u>=0),(z>=.6)&(z<2)&(e>=.6)&(pos>=4),
    (z>=2)&(np.expm1(r)>=.04),(b>=.5)&(z>=1)&(r>=.75*u),
    (abs(z)<=.25)&(w<=.55),(abs(b)>=1)&(abs(z)<=.35)&(w<=.85),(abs(z)<=.35)&(w>=1),
    (b>=1)&(z<=-.75),(b>=1)&(z<=-1)&(r+u<=0),(z<=-.6)&(z> -2)&(e>=.6)&(neg>=4),
    (z<=-2)&(np.expm1(r)<=-.04),(b<=-.5)&(z<=-1)&(r<=.75*u)]
def raw(m):
    q=Path(os.environ['PERSEO_Q'])
    assert hashlib.sha256(q.read_bytes()).hexdigest()=='471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424'
    with zipfile.ZipFile(q) as f:
        d=np.load(io.BytesIO(f.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
        day=pd.DatetimeIndex(d['dates']);names=pd.Index(d['names']);c=d['close'].astype(float);v=d['volume'].astype(float)
        if m!='USA':
            t,u=[pd.read_csv(f.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
            a=pd.concat([t,u[u.market.eq('TR')]]).query('market==@m')
            i=day.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
            assert min(i)>=0 and min(j)>=0
            c[i,j]=a.close.values;ok=a.uso.values=='scambi';v[i[ok],j[ok]]=a.volume.values[ok]
    return day,names,c,v
def build(m,f):
    days,names,c,v=raw(m)
    f=f[f.market==m];tick=names[names.isin(f.ticker)]
    assert len(tick)==f.ticker.nunique()
    sub=names.get_indexer(tick);a=days.get_loc(f.date.min())-90
    days=days[a:];c=c[a:,sub];v=v[a:,sub];T,N=c.shape
    fam=np.full((T,N),-1,np.int32)
    plans=sorted(f.date.unique())
    for d,end in zip(plans,plans[1:]+['2026-11-01']):
        h=f[f.date==d]
        assert h.family_id.is_unique and h.ticker.is_unique
        fam[days.get_loc(d):days.searchsorted(end),tick.get_indexer(h.ticker)]=h.family_id.values
    elig=fam>=0
    x=pd.DataFrame(np.log(np.where(c>0,c,np.nan)))
    y=x.diff();r=x.diff(5).values;u=x.diff(10).shift(5).values
    sig=np.maximum(.005,y.rolling(63,min_periods=45).std().shift(5).values)
    z=r/(sig*np.sqrt(5));b=u/(sig*np.sqrt(10));mom=y.values/sig
    path=y.abs().rolling(5).sum().values
    e=abs(r)/np.maximum(path,1e-12);w=(x.rolling(6).max()-x.rolling(6).min()).values/(sig*np.sqrt(5))
    valid=(x.rolling(16).count().values==16)&np.isfinite(sig)&(v>0)&np.isfinite(v)
    pos=(y>0).rolling(5).sum().values;neg=(y<0).rolling(5).sum().values
    mask=np.zeros((T,N),'uint16')
    for k,j in enumerate(classify(z,b,r,u,e,w,pos,neg)):mask[valid&j]|=1<<k
    good=valid&elig
    ctx=np.stack([np.digitize(t,edges) for t,edges in [(z,[-1.5,-.5,.5,1.5]),(b,[-1.5,-.5,.5,1.5]),(mom,[-.75,.75]),(e,[.6]),(w,[.55,1]),(sig,[.01,.02])]],axis=-1).astype('uint8')
    sl=slice(90,None)
    np.savez_compressed(O/(m+'_daily.npz'),day=days[sl].strftime('%Y-%m-%d').to_numpy(dtype='U10'),tick=np.array(tick,dtype='U40'),fam=fam[sl],valid=valid[sl],mask=mask[sl],ctx=ctx[sl])
    cov=[];sens=[];over=[]
    for yr in range(2022,2027):
        idx=(days.year==yr)[:,None]&good
        cov.append([m,yr,int((elig&(days.year==yr)[:,None]).sum()),idx.sum(),idx.any(1).sum(),idx.any(0).sum(),len(np.unique(fam[idx])),(idx&(mask==0)).sum(),(idx&((mask&(mask-1))!=0)).sum()])
        if yr<2024:continue
        for sign,t in [(1,'R4'),(-1,'D4')]:
            for q in [.8,1,1.2]:
                hit=(sign*z>=2*q)&(sign*np.expm1(r)>=.04*q)
                sens.append([m,yr,t,q,(idx&hit).sum()])
    marks=((mask[good] [:,None]&bits)>0).astype(np.int64)
    mat=marks.T@marks
    for i,tag in enumerate(tags):over.append([m,tag,*mat[i]])
    print(m,T,N,good.sum(),flush=True)
    return cov,sens,over
def registry(m):
    d=np.load(O/(m+'_daily.npz'));day=d['day'];tick=d['tick'];mask=d['mask'];fam=d['fam'];good=(fam>=0)&d['valid'];T=len(day)
    parts=[]
    for k,tag in enumerate(tags):
        h=good&((mask&(1<<k))>0)
        link=prior(h,1)|(prior(h,2)&prior(good,1))
        start=h&~link
        confirmed=start&prior(good,1)&prior(good,2)
        last=(h[::-1]&~(prior(h[::-1],1)|(prior(h[::-1],2)&prior(good[::-1],1))))[::-1]
        j,i=np.nonzero(start.T);jj,l=np.nonzero(last.T)
        assert np.array_equal(j,jj) and (i<=l).all()
        def future(s):
            return np.r_[good,np.zeros((2,len(tick)),bool)][l+s,j]
        closed=future(1)&future(2)
        status=np.where(closed,'closed',np.where((l+1>=T)|((l+2>=T)&future(1)),'pending','censored'))
        known=np.minimum(T-1,l+1+future(1).astype(int))
        count=np.vstack([np.zeros((1,len(tick)),int),np.cumsum(h,axis=0)])
        parts.append(pd.DataFrame(dict(ticker=tick[j],family=fam[i,j],tag=tag,first=day[i],verified=confirmed[i,j],last_hit=day[l],observed_until=day[known],status=status,span=l-i+1,hit_days=count[l+1,j]-count[i,j])))
    reg=pd.concat(parts,ignore_index=True)
    reg.to_csv(O/(m+'_episodes.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
    return reg.groupby(['tag',reg['first'].str[:4].rename('year'),'verified','status']).size().reset_index(name='episodes').assign(m=m)
if __name__=='__main__':
    f=pd.concat([pd.read_csv(p) for p in sorted(glob.glob('et119/out/forecast*.gz'))])
    f=f[f.ok&f.rep];assert len(f)==58030
    c=[];s=[];o=[];events=[]
    for m in markets:
        u,v,w=build(m,f);c+=u;s+=v;o+=w;events.append(registry(m))
    save(pd.DataFrame(c,columns='m year eligible valid sessions tickers families none multiple'.split()),'coverage')
    save(pd.DataFrame(s,columns='m year tag factor days'.split()),'thresholds')
    save(pd.DataFrame(o,columns=['m','tag']+tags),'overlap')
    save(pd.concat(events),'events')
