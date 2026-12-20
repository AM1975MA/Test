from estendi import *
def tutte():
    a=pd.concat([leggi(n) for n in ('conti.csv.gz','estesi_base.csv.gz','estesi_stress.csv.gz')],ignore_index=True)
    b=pd.concat([leggi(n) for n in ('mesi.csv.gz','mesi_base.csv.gz','mesi_stress.csv.gz')],ignore_index=True)
    assert not a.duplicated(['rule','market','period','scenario']).any()
    assert not b.duplicated(['rule','market','month','scenario']).any()
    assert len(a)*58==len(b)*8
    return a,b
def bande(b):
    ans=[]
    for n,rules in [(58,GRID+NEW+W+[WW]),(34,W+[WW])]:
        x=b[b.scenario=='base'].pivot(index='month',columns=['rule','market'],values='log').iloc[-n:]
        assert x.shape==(n,1312*3) and np.isfinite(x.values).all()
        lookup={k:h for h,k in enumerate(x.columns)}
        keys=[(r,m,f) for r in rules for m in MARK for f in [U,E] if r!=f]
        diff=x.values[:,[lookup[r,m] for r,m,f in keys]]-x.values[:,[lookup[f,m] for r,m,f in keys]]
        q=diff.mean(0)*12;trim=np.sort(diff,axis=0)[:-3].sum(0)
        idx=np.argsort(diff,axis=0)[-3:][::-1]
        for block in (6,3,12):
            rng=np.random.default_rng(20261212)
            ix=((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
            w=np.zeros((12000,n))
            np.add.at(w,(np.arange(12000)[:,None],ix),1.)
            mx=np.zeros(12000);sigma=np.zeros(len(q))
            for i in range(0,len(q),192):
                s=slice(i,i+192)
                draw=w@(diff[:,s]*(12/n))
                sd=draw.std(0,ddof=1);sigma[s]=sd
                ok=sd>1e-12
                if ok.any():mx=np.maximum(mx,np.abs((draw[:,ok]-q[s][ok])/sd[ok]).max(1))
            crit=np.quantile(mx,.95);valid=sigma>1.e-12
            low=q-sigma*crit;high=q+sigma*crit;count=valid.sum()
            for j,(r,m,f) in enumerate(keys):
                ans.append(dict(rule=r,market=m,ref=f,n=n,block=block,columns=count,crit=crit,annual=q[j],
                    lo=low[j] if valid[j] else np.nan,hi=high[j] if valid[j] else np.nan,sd=sigma[j],trim=trim[j],
                    top='|'.join(x.index[idx[:,j]])))
    return save(ans,'simultanee.csv.gz')
def path(m,r):
    if r in NEW or r==WW:return np.load(TEMP/(m+'_'+r+'_ext.npy'))
    return np.load(TEMP/(m+'_'+r+'.npy'))[0]
def massimo():
    a,b=tutte()
    v=leggi('griglia.csv')
    stat=rank(a)
    for col in ['score','USA','EU','TR']:np.testing.assert_allclose(v[col].values,stat[col].values,atol=1.e-12,rtol=0.)
    h=bande(b)
    print('Bande',h.groupby(['n','block']).columns.first().to_dict(),flush=True)
    g=a[a.period=='tot'].set_index(['rule','market','scenario']).sort_index()[['cagr','mdd']]
    y=h[(h.n==58)&(h.block==6)].set_index(['rule','market','ref'])
    long=[];summary=[]
    sel=v[v.stress].rule.tolist()+W+[WW]
    for r in sel:
        for f in [U,E]:
            rows=[]
            for m in MARK:
                change=g.loc[(r,m)]-g.loc[(f,m)]
                D=change.loc['base','cagr'];q=change.loc[SC[1:],'cagr'].min();dd=change.mdd.min()
                t=g.loc[(r,m,'base'),'cagr']-g.loc[('F7',m,'base'),'cagr']
                l=y.loc[(r,m,f)] if r!=f else NS(trim=0.,lo=np.nan,hi=np.nan)
                rows.append(dict(rule=r,ref=f,market=m,base=D,stress=q,dd=dd,vsF7=t,trim=l.trim,lo=l.lo,hi=l.hi,
                      point=D>=.005-1e-12 and q>=-1.e-12 and dd>=-.010000000001 and t>=-1.e-12 and l.trim>1.e-12))
            long+=rows
            df=pd.DataFrame(rows)
            summary.append(dict(rule=r,ref=f,static=r not in W+[WW],risk=df.dd.min()>=-.010000000001,point=df.point.all(),
                   band=((df.lo>0).any() and (df.hi>=0).all()),minDD=df.dd.min(),minStress=df.stress.min()))
    save(long,'esami.csv')
    res=save(summary,'criteri.csv')
    ru=res[(res.ref==U)&res.static]
    win=[('MAX',v.iloc[0].rule),('DD',ru[ru.risk].iloc[0].rule),('PUNTI',ru[ru.point].iloc[0].rule)]
    win+=[(m,v.sort_values([m,'rule'],ascending=[False,True]).iloc[0].rule) for m in MARK]
    tab=save([dict(test=i,rule=r) for i,r in win],'esito.csv')
    print(tab.to_string(index=False),ru.sum(numeric_only=True),flush=True)
    for n in [58,34]:
        z=h[(h.n==n)&(h.block==6)]
        print('Bande positive',n,(z.lo>0).sum(),'negative',(z.hi<0).sum(),flush=True)
    winners=list(dict.fromkeys(tab.rule[:3]))
    codes=list(dict.fromkeys([U,E,S,'F7']+pick()+winners+W+[WW]))
    ls=[];rows=[]
    for m in MARK:
        z=dati(m)
        w=pd.DataFrame({r:path(m,r) for r in codes})
        w.insert(0,'market',m);w.insert(1,'date',z.days[z.u.c.start:]);ls.append(w)
        for r in winners:rows+=piano(m,r)
    save(rows,'decisioni.csv');save(pd.concat(ls),'nav.csv.gz','%.15g')
    e=a[a.rule.isin(codes)];save(e,'sintesi.csv')
    return winners
def ometti(job):
    m,r,i=job
    z=dati(m);p=piano(m,r);row=p[i]
    p[i]=piano(m,E)[i];k=z.ix[i];old=path(m,r)
    years=(z.days[-1]-z.days[z.u.c.start]).days/365.2425
    def cg(x):return (x[-1]/x[0])**(1/years)-1
    t,d=nastro(m,r,p);x=sim(m,r,'base',t,d)
    assert abs(x.nav[z.u.c.start:k+1]-old[:k-z.u.c.start+1]).max()<1.e-7
    a=x.nav[z.u.c.start:]
    return dict(market=m,rule=r,date=z.days[k],fav=row['fav'],other=row['other'],original=cg(old),omit=cg(a),
        vsU=cg(a)-cg(path(m,U)),vsE=cg(a)-cg(path(m,E)),effect=cg(old)-cg(a),mdd=(a/np.maximum.accumulate(a)-1).min(),error=x.err)
def contro(job):
    m,r,sc,p=job
    z=dati(m);t,d=nastro(m,r,phase=p)
    x=sim(m,r,sc,t,d)
    v=segment(x,z.u.c.start,z.u.n-1)
    if sc=='base' and p==0:assert abs(path(m,r)-x.nav[z.u.c.start:]).max()<1.e-7
    f=C.fills(x).drop(columns='price')
    f=f[f.date>=z.days[z.u.c.start]].copy()
    f['date']=f.date.dt.strftime('%Y%m%d')
    f.to_csv(TEMP/(m+'_'+r+'_'+sc+str(p)+'.tr'),index=False,float_format='%.17g',header=False)
    return dict(market=m,rule=r,scenario=sc,phase=p,**v)
def verifica(winners):
    codes=list(dict.fromkeys([U,E,S]+winners))
    jobs=[(m,r,sc,p) for m in MARK for r in codes for sc,p in [('base',i) for i in range(5)]+[('intere',0),('no_primo_stop',0)]]
    drop=[(m,r,i) for m in MARK for r in winners if r not in pick() for i,(current,base) in enumerate(zip(piano(m,r),piano(m,E))) if abs(current['weight']-base['weight'])>1e-9 or current['scale']!=1]
    om=leggi('omissioni.csv');om=om[om.rule.isin(winners)]
    with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS',5)),mp_context=mp.get_context('fork')) as ex:
        if drop:om=pd.concat([om,pd.DataFrame(list(ex.map(ometti,drop)))],ignore_index=True)
        save(om,'omissioni_finali.csv')
        save(list(ex.map(contro,jobs)),'verifiche.csv')
    compact([(m,r,[sc+str(p)],None) for m,r,sc,p in jobs],'eseguiti_verifiche.csv.gz')
    print(om.groupby(['rule','market'])[['vsU','vsE']].min().round(5),flush=True)
if __name__=='__main__':verifica(massimo())
