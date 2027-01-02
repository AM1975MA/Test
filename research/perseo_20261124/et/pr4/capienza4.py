from storia import *
e=area('TR');mo=e['mo']
ids=e['pp']['FULL_Z_ids'];B=plans(e['pp']['FULL_Z_q'])['G6B']
a=load(U/'TR_full.npz');u=a['W']
dates=['2023-02-09','2024-09-04']
oms=load(U/'omissioni.npz');log=[];mat={};pairs=[]
for ix,r in enumerate(a['events']):
    start,j,d=map(int,r[[0,1,6]]);date=str(e['days'][start])[:10]
    if date not in dates or d<0:continue
    mask=(ids==j)&(u==d);stop=np.flatnonzero(~mask[start:].any(1));t=start+stop[0] if len(stop) else len(u)
    mask[:start]=False;mask[t:]=False
    window=np.arange(start+2,t+2);endpoints=[]
    for rec,don,label in [(j,j,'oo'),(j,d,'os'),(d,j,'so'),(d,d,'ss')]:
        plan=u if rec==d else np.where(mask,ids,u)
        saved={h:e[h][window,rec].copy() for h in ('med','vol')}
        if rec!=don:
            ratio=e['pc'][window,don]/e['pc'][window,rec]
            assert np.isfinite(ratio).all() and (ratio>0).all()
            for h in saved:e[h][window,rec]=ratio*e[h][window,don]
        e.pop('cmp',None)
        fn=sim(e,'FULL')[0]
        y,o=fn('v2',B,plan,audit=True,python=True)
        for h,x in saved.items():e[h][window,rec]=x
        if label=='ss':verify(y,o,a['v2WB'],a['v2WBo'])
        if label=='oo':verify(y,o,oms[str(ix)],oms[str(ix)+'o'])
        mat[date+label]=y;mat[date+label+'o']=o
        endpoints.append(y[-1])
    oo,os_,so,ss=endpoints
    volume=((os_-oo)+(ss-so))/2
    nome=((so-oo)+(ss-os_))/2
    assert abs(volume+nome-(ss-oo))<1e-8
    log.append(dict(piano=date,originale=oo,originale_cap_nuova=os_,nuovo_cap_originale=so,nuovo=ss,capienza=volume,strumento=nome,effetto=ss-oo))
    src,alt=e['meta'].iloc[j],e['meta'].iloc[d]
    pairs.append(dict(piano=date,origine=src['family'],sostituto=alt['family'],correlazione=r[8]))
assert len(log)==2
save4(log,'capienza');save4(pairs,'esposizioni',True);np.savez_compressed(U/'capienza.npz',**mat)
