from valuta import *
FULL=[''.join(t) for t in itertools.product('01234',repeat=4)]
NEW=[a+t for a in 'EF' for t in FULL if t not in MAP]
WW='WF625'
assert len(NEW)==1204
def stats180(m,r,sc,x):
    z=dati(m);k=rangeidx(z)
    tag=dict(market=m,rule=r,scenario=sc)
    s=[dict(**tag,period=period,**segment(x,k[i],k[j])) for i,j,period in [(0,5,'tot'),(0,2,'primi24'),(2,5,'ultimi34')]+[(i,i+1,str(i+2022)) for i in range(5)]]
    f=C.fills(x).drop(columns='price')
    f=f[f.date>=z.days[k[0]]].copy()
    f['date']=f.date.dt.strftime('%Y%m%d')
    f.to_csv(TEMP/(m+'_'+r+'_'+sc+'.tr'),index=False,float_format='%.17g',header=False)
    return s,C.monthly(x)
def jobext(job):
    m,r,sc_list,ss=job
    z=dati(m)
    code='E0001' if r==WW else r
    p=piano(m,code,ss)
    t,d=nastro(m,code,p)
    rows=[];months=[];trn=[]
    for sc in sc_list:
        x=sim(m,code,sc,t,d)
        v,w=stats180(m,r,sc,x);rows+=v
        months.extend([dict(market=m,rule=r,scenario=sc,month=str(mo),log=l) for mo,l in zip(MONTH,w,strict=True)])
        if sc=='base':
            np.save(TEMP/(m+'_'+r+'_ext.npy'),x.nav[z.u.c.start:])
            if r==WW:assert np.array_equal(x.nav[z.u.c.start:rangeidx(z)[2]+1],np.load(TEMP/(m+'_'+E+'.npy'))[0][:rangeidx(z)[2]+1-z.u.c.start])
            for yr in [2024,2025,2026]:
                end=z.days.searchsorted(str(yr-1)+'-12-01')
                assert z.days[end]<pd.Timestamp(yr,1,1)
                y=(z.days[end]-z.days[z.u.c.start]).days/365.2425
                trn.append(dict(market=m,rule=r,year=yr,end=z.days[end],score=np.log(x.nav[end]/x.nav[z.u.c.start])/y))
    return rows,months,trn
def calc(jobs):
    a=[];b=[];c=[]
    with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS',5)),mp_context=mp.get_context('fork')) as ex:
        for i,(v,w,l) in enumerate(ex.map(jobext,jobs,chunksize=4)):
            if (i+1)%300==0:print(i+1,flush=True)
            a.extend(v);b.extend(w);c.extend(l)
    return pd.DataFrame(a),pd.DataFrame(b),pd.DataFrame(c)
def compact(jobs,name):
    with open(HOME/name,'wb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=5) as z:
        z.write(b'market,rule,scenario,date,ticker,kind,notional,fee\n')
        for m,r,scs,_ in jobs:
            for sc in scs:
                prefix=(m+','+r+','+sc+',').encode()
                raw=(TEMP/(m+'_'+r+'_'+sc+'.tr')).read_bytes()
                z.write(prefix+raw.rstrip().replace(b'\n',b'\n'+prefix)+b'\n')
def rank(a):
    f=a[(a.scenario=='base')&(a.period=='tot')&~a.rule.isin(W+[WW,'F7'])]
    v=f.pivot(index='rule',columns='market',values='cagr')[MARK]
    v['score']=np.log1p(v[MARK]).mean(axis=1)
    dd=f.pivot(index='rule',columns='market',values='mdd')[MARK]
    v['min_deltaDD']=(dd-dd.loc[U]).min(axis=1)
    assert len(v)==1308
    return v.reset_index().sort_values(['score','rule'],ascending=[False,True])
def base_ext():
    check();check('congelato.sha256')
    for m in MARK:stati(m)
    jobs=[(m,r,['base'],None) for r in NEW for m in MARK]
    a,b,c=calc(jobs)
    save(a,'estesi_base.csv.gz','%.17g');save(b,'mesi_base.csv.gz','%.17g');save(c,'stima_625.csv.gz','%.17g')
    for i in range(0,len(jobs),300):compact(jobs[i:i+300],'eseguiti_%02d.csv.gz'%(i//300))
def stress_ext():
    a=leggi('estesi_base.csv.gz')
    v=rank(pd.concat([a,leggi('conti.csv.gz')]))
    lim=float(v.loc[v.rule=='E0022','score'].iloc[0])
    v['stress']=~v.rule.isin(NEW)|((v.min_deltaDD>=-.010000000001)&(v.score>=lim-1.e-12))|(v.rule==v.iloc[0].rule)
    save(v,'griglia.csv')
    sel=v.loc[v.stress&v.rule.isin(NEW),'rule'].tolist()
    print(v.head(5).round(5).to_string(index=False),len(sel),flush=True)
    jobs=[(m,r,SC[1:],None) for r in sel for m in MARK]
    c=leggi('stima_625.csv.gz')
    tr=pd.concat([leggi('stima_annua.csv'),c[c.rule.str.startswith('E')]])
    seq={};p=[]
    for y,h in tr.groupby('year'):
        z=h.groupby('rule').score.mean().reset_index().sort_values(['score','rule'],ascending=[False,True])
        assert len(z)==628 and h.end.max()<str(y)+'-01-01' and len(h)==628*3
        seq[y]=z.iloc[0].rule[1:]
        p.append(dict(year=y,rule=WW,chosen=z.iloc[0].rule,last=h.end.max(),score=z.iloc[0].score))
    save(p,'scelte_625.csv')
    rows=[]
    for m in MARK:
        z=dati(m);s=[seq.get(z.days[k].year,'0000') for k in z.ix]
        jobs.append((m,WW,SC,s))
        rows+=piano(m,WW,s)
    save(rows,'piani_625.csv')
    a,b,_=calc(jobs);compact(jobs,'eseguiti_stress.csv.gz')
    save(a,'estesi_stress.csv.gz','%.17g');save(b,'mesi_stress.csv.gz','%.17g')
if __name__=='__main__':base_ext();stress_ext()
