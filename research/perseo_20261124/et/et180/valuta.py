from conti import *
def leggi(f):return pd.read_csv(HOME/f,float_precision='round_trip')
def boot(mesi,period,rules):
    n=58 if period=='tot' else 34
    x=mesi[mesi.scenario=='base'].pivot(index='month',columns=['rule','market'],values='log').iloc[-n:]
    assert x.shape==(n,321) and not x.isna().any().any()
    keys=[(r,m,f) for r in rules for m in MARK for f in [U,E] if r!=f]
    D=np.column_stack([(x[r,m]-x[f,m]).values for r,m,f in keys])
    a=D.mean(0)*12.;idx=np.argsort(D,axis=0)[-3:][::-1]
    trim=np.sort(D,axis=0)[:-3].sum(0)
    out=[]
    for block in [6,3,12]:
        rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n
        ix=i.reshape(12000,-1)[:,:n]
        count=np.zeros((12000,n))
        np.add.at(count,(np.arange(12000)[:,None],ix),1)
        draws=count@(D*(12./n))
        sd=draws.std(axis=0,ddof=1);valid=sd>1.e-12
        crit=np.quantile(np.max(np.abs((draws[:,valid]-a[valid])/sd[valid]),axis=1),.95)
        low=a-crit*sd;high=a+crit*sd
        for j,(r,m,f) in enumerate(keys):
            out.append(dict(rule=r,market=m,ref=f,period=period,block=block,columns=valid.sum(),crit=crit,annual=a[j],
                lo=low[j] if valid[j] else np.nan,hi=high[j] if valid[j] else np.nan,sd=sd[j],
                trim=trim[j],wins=(D[:,j]>1e-10).sum(),top='|'.join(x.index[idx[:,j]])))
    return out
def valuta():
    a=leggi('conti.csv.gz');mo=leggi('mesi.csv.gz')
    assert len(a)==107*12*8 and len(mo)==107*12*58
    ri=GRID+W
    b=save(boot(mo,'tot',ri)+boot(mo,'ultimi34',W),'bande.csv')
    ba=b.query("period=='tot' and block==6").set_index(['rule','market','ref'])
    z=a.query("period=='tot'").set_index(['rule','market','scenario'])
    out=[];tests=[]
    for r in ri:
        row={'rule':r,'fixed':r in GRID}
        for m in MARK:
            v=z.loc[r,m,'base']
            row[m]=v.cagr;row['dd_'+m]=v.mdd
        row['score']=np.mean([np.log1p(row[m]) for m in MARK])
        for f,tag in [(U,'U'),(E,'E')]:
            data=[]
            for m in MARK:
                h=z.loc[r,m,'base']
                gain=h.cagr-z.loc[f,m,'base'].cagr
                stress=min(z.loc[r,m,s].cagr-z.loc[f,m,s].cagr for s in SC[1:])
                dd=min(z.loc[r,m,s].mdd-z.loc[f,m,s].mdd for s in SC)
                f7=h.cagr-z.loc['F7',m,'base'].cagr
                l=ba.loc[r,m,f] if r!=f else NS(trim=0.,lo=np.nan,hi=np.nan)
                data.append(dict(rule=r,ref=f,market=m,base=gain,stress=stress,deltaDD=dd,f7=f7,
                      trim=l.trim,lo=l.lo,hi=l.hi,point=gain>=.005-1e-12 and stress>=-1.e-12 and dd>=-.010000000001 and f7>=-1.e-12 and l.trim>1.e-12))
            tests+=data
            v=pd.DataFrame(data)
            row.update({tag+'_'+col:v[col].min() for col in ['base','stress','deltaDD','f7','trim']})
            row[tag+'_risk']=v.deltaDD.min()>=-.010000000001
            row[tag+'_point']=v.point.all()
            row[tag+'_band']=((v.lo>0).any() and (v.hi>=0).all())
            row[tag+'_pre']=row[tag+'_point'] and row[tag+'_band']
        out.append(row)
    save(tests,'filtri.csv')
    df=pd.DataFrame(out).sort_values(['score','rule'],ascending=[False,True])
    save(df,'classifica.csv')
    v=df[df.fixed]
    targets=[]
    for code,f in [('MAX',v),('DD',v[v.U_risk]),('F36punti',v[v.U_point]),('USA',v.sort_values(['USA','rule'],ascending=[False,True])),('EU',v.sort_values(['EU','rule'],ascending=[False,True])),('TR',v.sort_values(['TR','rule'],ascending=[False,True]))]:
        if not f.empty:targets.append(dict(test=code,n=len(f),rule=f.iloc[0].rule))
    sel=save(targets,'massimi.csv')
    print(sel.to_string(index=False),flush=True)
    print(df[['rule']+MARK+['U_deltaDD','U_stress','U_trim']].head(6).round(5).to_string(index=False),flush=True)
    print(df[['U_risk','U_point','U_band','U_pre','E_point','E_band']].sum(),flush=True)
    print(df[~df.fixed][['rule']+MARK+['U_deltaDD','U_stress','U_trim']].round(5).to_string(index=False),flush=True)
def pick():
    return list(leggi('massimi.csv').query("test in ['MAX','DD','F36punti']").rule.drop_duplicates())
def omission(job):
    m,r,i=job
    z=dati(m)
    p=piano(m,r);row=p[i];p[i]=piano(m,E)[i]
    k=z.ix[i]
    path=lambda a:np.load(TEMP/(m+'_'+a+'.npy'))[0]
    old=path(r);first=old[0];years=(z.days[-1]-z.days[z.u.c.start]).days/365.2425
    def cg(x):return (x[-1]/x[0])**(1/years)-1
    t,d=nastro(m,r,p)
    x=sim(m,r,'base',t,d)
    assert abs(x.nav[z.u.c.start:k+1]-old[:k-z.u.c.start+1]).max()<1.e-7
    a=x.nav[z.u.c.start:]
    return dict(market=m,rule=r,date=z.days[k],fav=row['fav'],other=row['other'],original=cg(old),omit=cg(a),
        vsU=cg(a)-cg(path(U)),vsE=cg(a)-cg(path(E)),effect=cg(old)-cg(a),mdd=(a/np.maximum.accumulate(a)-1).min(),error=x.err)
def details():
    jobs=[];act=[];long=[]
    for m in MARK:
        z=dati(m)
        for r in pick()+[S]:
            p=piano(m,r)
            for i,(current,base) in enumerate(zip(p,piano(m,E))):
                ch=abs(current['weight']-base['weight'])>1.e-9 or current['scale']!=1
                act.append(dict(**current,changed=ch))
                if ch and r in pick():jobs.append((m,r,i))
        codes=list(dict.fromkeys([U,E,S,'F7']+pick()+W))
        col={r:np.load(TEMP/(m+'_'+r+'.npy'))[0] for r in codes}
        z0=pd.DataFrame(col);z0.insert(0,'market',m);z0.insert(1,'date',z.days[z.u.c.start:]);long.append(z0)
    save(act,'azioni.csv')
    save(pd.concat(long),'patrimoni.csv.gz','%.15g')
    if jobs:
        with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS',5)),mp_context=mp.get_context('fork')) as ex:
            df=save(list(ex.map(omission,jobs)),'omissioni.csv')
        print(df.groupby(['rule','market']).agg(n=('rule','size'),vsU=('vsU','min'),vsE=('vsE','min'),delta=('effect','max')).round(5))
if __name__=='__main__':valuta();details()
