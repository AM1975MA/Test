from apprendi import *
def risk(c,ks,mode):
    t,details=tape(c,ks)
    rows=[];hist=[]
    for b in c.blocks:
        def vol(n):
            w=weights(n,b.w)
            return np.sqrt(w@b.cov[:n,:n]@w)
        ref=vol(2);actual=vol(min(ks[b.mi],len(b.li)))
        if len(hist)==b.mi:hist.append(ref)
        cap=ref
        if mode=='mediana' and b.mi>=24:cap=np.median(hist[b.mi-24:b.mi])
        s=min(1.,cap/actual) if b.mi>=24 else 1.
        t[b.k:b.end,:-2]*=s
        t[b.k:b.end,c.cash]=1.-t[b.k:b.end,:-2].sum(1)
        if b.mi>=24:
            assert s*actual<=cap+1.e-10
            rows.append(dict(date=c.days[b.k],ref=ref,cap=cap,before=actual,scale=s))
    t[-1]=c.original[-1]
    return t,rows
def paired(m):
    c=setup(m);rows=[]
    for b in c.blocks:
        if len(rows)!=b.mi:continue
        end=next((v.k for v in c.blocks if v.mi>b.mi),len(c.days)-1)
        i,j=b.li[:2]
        q=c.q;obs=q['observed'][np.ix_([b.k,end],[i,j])].all()
        ret=q['O'][end,[i,j]]/q['O'][b.k,[i,j]]-1 if obs else np.array([np.nan]*2)
        rows.append(dict(market=m,month=dates[b.mi],start=c.days[b.k],end=c.days[end],fav=q['tickers'][i],other=q['tickers'][j],weight=b.w,observed=obs,a=ret[0],b=ret[1],delta=ret[0]-ret[1]))
    return rows
def tasks(job):
    m,r,ks,mode=job
    c=setup(m)
    t,rows=risk(c,ks,mode)
    a=[];b=[]
    for sc in SC:
        x=simulate(c,t,c.dist,sc)
        a.append(dict(market=m,method=r,limit=mode,scenario=sc,**stats(x,2024),mean_scale=np.mean([v['scale'] for v in rows])))
        if sc=='base':b.extend(dict(market=m,method=r,limit=mode,month=mo,logret=y) for mo,y in zip(dates[24:],monthly(x)[24:]))
    return a,b,[dict(market=m,method=r,limit=mode,**v) for v in rows]
def quantify():
    a=pd.read_csv(O/'fissi_log.csv')
    z=pd.read_csv(O/'mesi.csv').query("not cluster and shift==0 and scenario=='base'").pivot(index='month',columns=['market','rule'],values='logret')
    h=pd.read_csv(O/'rischio_mesi.csv').pivot(index='month',columns=['market','method','limit'],values='logret')
    x=[]
    for m in M:
        raw=a.loc[(a.market==m)&(~a.flat),dates].values
        x.append(raw[0]-raw[1])
    tab=[]
    for j in [0,24]:
        y=np.stack(x,axis=1)[j:]
        for m,v,g in zip(M,boot(12*y,6),y.T):
            tab.append(dict(market=m,period=dates[j],contrast='Uno-E14',annual_log=v[0],lo=v[1],hi=v[2],wins=sum(g>1e-8),trim3=np.sort(g)[:-3].sum()))
    cols=[]
    for m in M:
        cols.extend([(m,'Ridge-Uno',z[m,'Ridge']-z[m,'Uno']),(m,'RidgeCap-E14',h[m,'Ridge','coppia']-z[m,'E14']),
                     (m,'UnoCap-E14',h[m,'Uno','coppia']-z[m,'E14']),(m,'RidgeCap-UnoCap',h[m,'Ridge','coppia']-h[m,'Uno','coppia'])])
    y=np.stack([a[2].values for a in cols],axis=1)
    for (m,r,_),v,g in zip(cols,boot(y*12,6),y.T):
        tab.append(dict(market=m,period=dates[24],contrast=r,annual_log=v[0],lo=v[1],hi=v[2],wins=sum(g>1e-8),trim3=np.sort(g)[:-3].sum()))
    write(tab,'concentrazione')
if __name__=='__main__':
    mt=learn()
    write(sum([paired(m) for m in M],[]),'favorito')
    jobs=[(m,r,mt[r][i],mode) for i,m in enumerate(M) for r in ['Uno','Ridge','E14'] for mode in ['coppia','mediana']]
    with ProcessPoolExecutor(6) as pool:
        a=list(pool.map(tasks,jobs))
    for j,name in enumerate(['rischio','rischio_mesi','rischio_piani']):write(sum([v[j] for v in a],[]),name)
    quantify()
