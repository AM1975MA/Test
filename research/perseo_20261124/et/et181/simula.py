from base import *
@lru_cache(None)
def picks(m):
    return inp('previsioni.csv').query('market==@m').sort_values('i').reset_index(drop=True)
def active(m,pol):
    p=picks(m)
    return list(p.loc[p[pol],'i']) if pol!='REF' else []
def table(job):
    m,r,pol=job;z=S.dati(m)
    acts=active(m,pol);k=T.rangeidx(z)
    t,d=make(m,r,acts,pol=='H')
    ref=make(m,r)[0]
    assert np.array_equal(t[:k[2]],ref[:k[2]])
    records=[];monthly=[];orders=[];plans=[];nav=[]
    for sc in SC:
        x=S.sim(m,r,sc,t,d)
        v=np.load(navfile(m,r,sc))
        assert np.max(abs(x.nav[:k[2]+1]-v[:k[2]+1]))<1.e-7
        if not acts:assert np.max(abs(x.nav-v))<1.e-7
        if pol!='REF':np.save(navfile(m,r,sc,pol),x.nav)
        tag=dict(market=m,ref=r,policy=pol,scenario=sc)
        for i,j,seg in [(0,5,'tot'),(2,5,'test'),(2,3,'2024'),(3,4,'2025'),(4,5,'2026')]:
            records.append(dict(**tag,period=seg,**T.segment(x,k[i],k[j])))
        for mo,l in zip(T.MONTH,C.monthly(x),strict=True):
            monthly.append(dict(**tag,month=str(mo),log=l))
        orders.append(trades(x).assign(**tag))
        if sc=='base':
            nav.append(pd.DataFrame(dict(date=x.days[k[2]:],nav=x.nav[k[2]:],**tag)))
            if r=='F7':continue
            pp=S.piano(m,r)
            for i,(a,b) in enumerate(periods(m)):
                if a<k[2]:continue
                h=pp[i];w=h['weight']
                target=np.max(abs(t[a:b]-ref[a:b]),axis=1)>1.e-10
                action=(i in acts)
                plans.append(dict(**tag,date=z.days[a],i=i,fav=h['fav'],other=h['other'],original=w,
                   weight=(.5 if pol=='H' else 1-w) if action else w,proposal=action,changed=target.any(),days_changed=target.sum(),
                   orders=((x.i>=a)&(x.i<b)).sum(),fee=x.fee[(x.i>=a)&(x.i<b)].sum(),days=b-a))
    return records,monthly,pd.concat(orders),plans,pd.concat(nav)
def omission(job):
    m,r,pol,i=job;z=S.dati(m);k=T.rangeidx(z)
    acts=active(m,pol);acts.remove(i)
    t,d=make(m,r,acts,pol=='H')
    x=S.sim(m,r,'base',t,d)
    orig=np.load(navfile(m,r,'base',pol))
    before=z.ix[i]
    assert abs(x.nav[:before+1]-orig[:before+1]).max()<1.e-7
    years=(z.days[-1]-z.days[k[2]]).days/365.2425
    def cg(x):return (x[-1]/x[k[2]])**(1/years)-1
    old=cg(orig);new=cg(x.nav);base=cg(np.load(navfile(m,r,'base')))
    return dict(market=m,ref=r,policy=pol,date=z.days[before],i=i,base=base,original=old,omit=new,effect=old-new,remaining=new-base,err=x.err)
def run():
    check();check('congelato.sha256')
    jobs=[(m,r,p) for m in MARK for r in ALL for p in (['REF'] if r=='F7' else ['REF']+POL)]
    results=pool(table,jobs)
    for i,name in enumerate(['conti.csv','mesi.csv.gz','ordini.csv.gz','azioni.csv.gz','nav.csv.gz']):
        col=[x[i] for x in results]
        save(pd.concat(col,ignore_index=True) if i in (2,4) else sum(col,[]),name)
    om=[(m,E,p,i) for m in MARK for p in POL for i in active(m,p)]
    save(pool(omission,om),'omissioni.csv')
    print(len(jobs)*4,'conti e',len(om),'omissioni')
if __name__=='__main__':run()
