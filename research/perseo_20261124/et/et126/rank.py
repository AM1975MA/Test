from measure import *
def write(t,name):
    return pd.DataFrame(t).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def other():
    d=rd('et122/out/local.csv')
    for t in d[d.scope=='all'].itertuples():
        def emit(k,x,unit='Brier',better='min',n=t.n):
            add(k,t.market,t.date,x,unit,better,n)
        emit('Segno catalogo',{'ET90':t.bO,'ET122':t.bN,'Volatilità':t.bV,'Neutro':.25},n=t.ext)
        emit('AUC catalogo',{'ET90':t.rkO,'ET122':t.rkN,'Volatilità':t.rkV},'AUC','max')
        for i,k,num in [(0,'rialzi',t.w),(1,'ribassi',t.l),(2,'centro',t.n-t.ext)]:
            emit('Importo '+k,{'Media storica':1e4*getattr(t,'fixed'+str(i)),'Scalato per vol.':1e4*getattr(t,'scale'+str(i))},'MSE (pp²)',n=num)
        emit('Intervallo catalogo',{'Quantili storici':100*t.is0,'Quantili scalati':100*t.is1},'IS (pp)')
        emit('Copertura catalogo',{'Quantili storici':100*t.cover0,'Quantili scalati':100*t.cover1},'% dentro','target')
    for r in rd('et122/out/paired.csv').query("scope=='all' and case=='main'").itertuples():
        add('Segno a pari rischio',r.market,r.date,{'ET90':r.O,'ET122':r.N,'Volatilità':r.V,'Neutro':.5},'AUC appaiata','max',r.pairs)
    for r in rd('et122/out/swaps.csv').itertuples():
        add('Tutti gli scambi',r.market,r.date,{'Zero':1e4*r.null,'ET90':1e4*r.O,'ET122':1e4*r.N},'MSE (pp²)','min',r.n)
    for (m,t),g in rd('et122/out/top.csv').query("rule in ['OT','NT','VOT']").groupby(key):
        h=g.set_index('rule').loc[['OT','NT','VOT']]
        if h.full.all():
            for task,k,better in [('Rosa ET124','precision','max'),('Ribassi ET124','down','min')]:
                add(task,m,t,dict(zip(['ET90','ET122','Volatilità'],100*h[k])),'% posti',better,10)

def blocks(A):
    n=len(A)
    if n<24:return
    ij=np.array(list(itertools.combinations(range(A.shape[2]),2))).T
    for b in [6,3,12]:
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,-(-n//b),1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        w=np.vstack([np.bincount(j,minlength=n) for j in i])/n
        err=(w@A.reshape(n,-1)).reshape(12000,*A.shape[1:])-A.mean(0)
        dif=err[:,:,ij[0]]-err[:,:,ij[1]]
        sd=dif.std(0,ddof=1);ok=sd>1e-13
        q=np.quantile((abs(dif)/np.where(ok,sd,np.inf)).max((1,2)),.95)
        for j,m in enumerate(M):
            v=A[:,j].mean(0)
            for pos,(ia,ib) in enumerate(ij.T):
                delta=v[ia]-v[ib];h=q*sd[j,pos] if ok[j,pos] else np.nan
                yield m,b,ia,ib,delta,delta-h,delta+h
def rank():
    meta.update(json.load(open(out/'metrics.json')))
    other()
    df=rd(out/'monthly.csv')
    allrows=pd.concat([df,pd.DataFrame(monthly,columns=df.columns)],ignore_index=True)
    stats=[];interval=[];support=[]
    for task,g in allrows.groupby('task',sort=False):
        unit,better,names=meta[task]
        p=g.pivot(index='month',columns=['market','model'],values='value').reindex(columns=pd.MultiIndex.from_product([M,names]))
        shared=p.dropna()
        for m in M:
            support.append([task,m,len(p[m].dropna()),len(shared),int(g[(g.market==m)&(g.model==names[0])&g.month.isin(shared.index)].n.sum())])
        if better!='target' and len(shared)>=24:
            for m,b,i,j,v,lo,hi in blocks(shared.values.reshape(len(shared),3,len(names))):
                interval.append([task,m,b,names[i],names[j],v,lo,hi])
        for sub,w in [('comune',shared),('dal2024',shared[shared.index>='2024']),('locale',p)]:
            for m in M:
                a=w[m].dropna()
                if not len(a):continue
                for name,val in a.mean().items():stats.append([task,m,name,unit,better,sub,len(a),val])
    bands=pd.DataFrame(interval,columns='task market block first second diff lo hi'.split())
    write(bands,'bands');write(pd.DataFrame(support,columns='task market available common observations'.split()),'support')
    extra=pd.concat([rd('et126/'+folder+'/compact.csv') for folder in ['exit','costi']])
    for r in extra.itertuples():
        for i,m in enumerate(M):
            n={'uscita':[55,10,36],'rientro':[55,10,34],'Costi apertura':[51]*3,'Costi rinnovo':[50]*3,'Esecuzione':[51]*3}[r.layer][i]
            stats.append([r.layer,m,r.model,r.unit,r.better,'comune',n,getattr(r,m)])
    h=rd('../hf_affidabilita/results/B_fasce.csv')
    for r in h.query("group=='pair' and sample=='common' and support=='base'").itertuples():
        stats.append(['Intervallo HF03B',r.market,dict(multi='Volatilità multi',mix='Toto + vol.',toto='Toto')[r.arm],'IS (pp)','min','comune',r.n,r.score*100])
    st=pd.DataFrame(stats,columns='task market model unit better sample n value'.split())
    st['criterion']=np.where(st.better=='target',abs(st.value-80),np.where(st.better=='min',st.value,-st.value))
    st['rank']=st.criterion.round(10).groupby([st.task,st.market,st['sample']]).rank()
    write(st,'results')
    rows=[]
    for (task,sub),g in st.groupby(['task','sample'],sort=False):
        if g.market.nunique()!=3:continue
        means=g.groupby('model')['rank'].mean()
        gr=means.round(9).rank(method='min')
        for k,r in means.sort_values().items():
            h=g[g.model==k].set_index('market').loc[M]
            a=h.iloc[0];rows.append([task,sub,k,a.unit,a.better,*h.value,*h['rank'],r,gr[k],*h.n])
    z=pd.DataFrame(rows,columns='task sample model unit better USA EU TR rank_USA rank_EU rank_TR avg position n_USA n_EU n_TR'.split())
    write(z,'table')
    print(z.query("sample=='comune' and position==1")[['task','model','USA','EU','TR','avg','n_USA']].round(5).to_string(index=False))
if __name__=='__main__':rank()
