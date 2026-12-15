from base import *
from prevedi import POL,W
def policy(m,s,name,shift=0):
    c=load_m(m)
    if name in POL:
        a=static(name)
        if s==2024:a[:24]=W[0]
        return a
    z=get('scelte')
    r='Margine' if name in ('Cash','Statico') else name
    x=z.loc[(z.market==m)&(z.model==r),['e14','primary','second','extra']].values
    assert len(x)==34
    a=static('E14')
    if name=='Statico':
        actual=np.array([resolve(w,g[0]) for w,g in zip(x,c.monthblocks[24:])])
        a[24:]=np.r_[0.,actual.mean(axis=0)]
    else:a[24:]=np.roll(x,shift,axis=0)
    return a
def task(key):
    m,s,name,shift,scenarios=key
    c=load_m(m);p=policy(m,s,name,shift);t=target(c,p)
    start=(s-2022)*12
    if name=='Cash':
        z=target(c,p,cash=True)
        t[c.bound[24]:]=z[c.bound[24]:]
    assert np.max(abs(t[:c.bound[start]]-c.original[:c.bound[start]]))<1e-10
    statsall=[];mos=[];orders=[];dec=[];nav=[]
    for b in c.blocks:
        if b.mi<start:continue
        w=resolve(p[b.mi],b)
        if name=='Cash':w[1:]=0
        if not shift:
            dec.append(dict(market=m,start=s,rule=name,month=MOS[b.mi],date=c.days[b.k],first=b.k==c.bound[b.mi],fav=c.q['tickers'][b.li[0]],
                other=c.q['tickers'][b.li[1]],third=c.q['tickers'][b.li[2]],a=w[0],b=w[1],c=w[2],reserve=c.factor[b.k],
                target_a=t[b.k,b.li[0]],target_b=t[b.k,b.li[1]],target_c=t[b.k,b.li[2]]))
    for sc in scenarios:
        x=simulate(c,t,c.dist,sc);summary=stats(x,s)
        tag=dict(market=m,start=s,rule=name,rotation=shift,scenario=sc)
        statsall.append(dict(**tag,**summary))
        if shift:continue
        r=monthly(x)
        for i in range(start,58):
            st,en=c.bound[i:i+2]
            v=x.nav[st:en+1]/x.nav[st]
            month=c.days.to_period('M')==MOS[i]; kk=np.flatnonzero(month)[0]
            nxt=c.days.searchsorted(pd.Period(MOS[i],'M').end_time)
            mos.append(dict(**tag,month=MOS[i],logret=r[i],minimum=np.log(x.nav[kk:nxt+1].min()/x.nav[kk]),
                    planret=np.log(v[-1]),planmin=np.log(v.min()),orders=((x.i>=st)&(x.i<en)).sum(),stops=x.l[st:en,8].sum()))
        if sc=='base' and s==2024 and name in ['Margine','Solo','E14','Storico','Cash','Statico','MediaPesi','Diretto','Crescita','Protezione']:
            f=fills(x)
            orders+=f.loc[f.date.dt.year>=s].assign(market=m,rule=name).to_dict('records')
            k=c.days.searchsorted('2024-01-01')
            nav+=[dict(market=m,rule=name,date=dt,value=y/x.nav[k]) for dt,y in zip(c.days[k:],x.nav[k:])]
    return statsall,mos,orders,dec,nav
def run():
    models=POL+['Storico','Margine','Diretto','Due','Crescita','Protezione','MediaPesi','Cash','Statico']
    for m in M:load_m(m)
    with ProcessPoolExecutor(7) as pool:
        jobs=[(m,2022,n,0,['base']) for m in M for n in POL]+[(m,2024,n,0,SC) for m in M for n in models]
        a=list(pool.map(task,jobs))
        for i,f in enumerate(['conti','mensili','ordini','piani','curve']):
            save(sum([r[i] for r in a],[]),f)
        print('conti',sum(len(r[0]) for r in a),flush=True)
        b=list(pool.map(task,[(m,2024,'Margine',j,['base']) for m in M for j in range(1,34)]))
        save([r[0][0] for r in b],'rotazioni')
if __name__=='__main__':run()
