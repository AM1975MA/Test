from strategie import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
TEMP=HOME/'_temp';TEMP.mkdir(exist_ok=True)
def pool(jobs,fn):
    with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS',5)),mp_context=mp.get_context('fork')) as ex:
        for i,k in enumerate(ex.map(fn,jobs),1):
            if i%20==0:print(i,k,flush=True)
def segment(x,i,end):
    v=x.nav[i:end+1];days=x.days[i:end+1]
    y=(days[-1]-days[0]).days/365.2425
    rr=v[1:]/v[:-1]-1;mx=np.maximum.accumulate(v)
    tr=(x.i>=i)&(x.i<end);l=x.l[i:end]
    w=x.nav[x.i[tr]]
    return dict(cagr=(v[-1]/v[0])**(1/y)-1,mdd=(v/mx-1).min(),vol=rr.std(ddof=1)*np.sqrt(252),
        worst=rr.min(),es5=np.sort(rr)[:int(np.ceil(len(rr)*.05))].mean(),orders=tr.sum(),stops=l[:,8].sum(),
        exposure=l[:,12].mean(),held=x.held[i:end].mean(),days_one=(x.held[i:end]==1).sum(),days_cash=(x.held[i:end]==0).sum(),
        underwater=np.max(np.arange(len(v))-np.maximum.accumulate(np.where(v==mx,np.arange(len(v)),0))),
        turnover=(abs(x.v[tr])/w).sum()/y,fees=x.fee[tr].sum(),cost_pa=((x.fee[tr]/w).sum()+(l[:,7]*1e4/v[:-1]).sum())/y,
        rebased=10000*v[-1]/v[0],nav0=v[0],nav1=v[-1],error=x.err)
def rangeidx(z):
    return [int(z.days.searchsorted(str(y)+'-01-01')) for y in range(2022,2027)]+[z.u.n-1]
def run(job):
    m,rule,seq=job
    z=dati(m);k=rangeidx(z)
    p=None if rule=='F7' else piano(m,rule,seq)
    t,d=nastro(m,rule,p)
    if rule in GRID:
        h=LOCK.loc[(m,rule)]
        for field,v in [('weights',t),('stop',d)]:
            assert h[field]==hashlib.sha256(v.tobytes()).hexdigest()
    a=[];b=[];nav=[];orders=[]
    for sc in SC:
        x=sim(m,rule,sc,t,d)
        tag=dict(market=m,rule=rule,scenario=sc)
        nav.append(x.nav[k[0]:])
        for i,j,seg in [(0,5,'tot'),(0,2,'primi24'),(2,5,'ultimi34')]+[(i,i+1,str(i+2022)) for i in range(5)]:
            a.append(dict(**tag,period=seg,**segment(x,k[i],k[j])))
        b.extend([dict(**tag,month=str(mo),log=l) for mo,l in zip(MONTH,C.monthly(x),strict=True)])
        f=C.fills(x).drop(columns='price')
        orders.append(f[f.date>=z.days[k[0]]].assign(**tag))
    path=TEMP/(m+'_'+rule)
    np.save(str(path)+'.npy',np.stack(nav))
    for name,obj in [('metrics',pd.DataFrame(a)),('monthly',pd.DataFrame(b)),('orders',pd.concat(orders))]:
        obj.to_csv(str(path)+'_'+name+'.csv',index=False,float_format='%.17g')
    return m,rule
def join(rules,name):
    return pd.concat([pd.read_csv(TEMP/(m+'_'+r+'_'+name+'.csv'),float_precision='round_trip') for m in MARK for r in rules],ignore_index=True)
def walk():
    choices=[];seq={};p=[]
    for yr in [2024,2025,2026]:
        scores=[];train=[]
        for m in MARK:
            z=dati(m);days=z.days[z.u.c.start:]
            k=days.searchsorted(str(yr-1)+'-12-01')
            assert days[k]<pd.Timestamp(yr,1,1) and days[k]<z.days[z.ix[z.days[z.ix].year==yr][0]]
            y=(days[k]-days[0]).days/365.2425
            for r in [U]+['E'+s for s in PESI]:
                v=np.load(TEMP/(m+'_'+r+'.npy'),mmap_mode='r')[:,:k+1]
                dd=(v/np.maximum.accumulate(v,axis=1)-1).min(1)
                if r==U:ref=dd;continue
                train.append(dict(year=yr,market=m,end=days[k],rule=r,score=np.log(v[0,-1]/v[0,0])/y,worst=(dd-ref).min()))
        a=pd.DataFrame(train);p.extend(train)
        g=a.groupby('rule').agg(score=('score','mean'),worst=('worst','min')).reset_index().sort_values(['score','rule'],ascending=[False,True])
        for r in W:
            f=g if r=='WF' else g[g.worst>=-.010000000001]
            res=E if f.empty else f.iloc[0].rule
            seq[r,yr]=res[1:]
            choices.append(dict(year=yr,rule=r,chosen=res,fallback=f.empty,eligible=len(f),last=a.end.max(),score=g.set_index('rule').loc[res,'score']))
    save(p,'stima_annua.csv');save(choices,'scelte.csv')
    jobs=[];rows=[]
    for m in MARK:
        z=dati(m)
        for r in W:
            ss=[seq.get((r,z.days[k].year),'0000') for k in z.ix]
            jobs.append((m,r,ss));rows+=piano(m,r,ss)
    save(rows,'piani_annui.csv')
    pool(jobs,run)
    for m in MARK:
        z=dati(m);end=rangeidx(z)[2]-z.u.c.start+1
        for r in W:
            assert np.array_equal(np.load(TEMP/(m+'_'+r+'.npy'))[:,:end],np.load(TEMP/(m+'_'+E+'.npy'))[:,:end])
MONTH=pd.period_range('2022-01','2026-10',freq='M')
LOCK=pd.read_csv(HOME/'matrici.csv').set_index(['market','rule'])
if __name__=='__main__':
    check();check('congelato.sha256')
    assert len(pd.read_csv(HOME/'parita.csv'))==60
    for m in MARK:stati(m)
    fixed=[U,E,S,'F7']+[a for a in GRID if a not in [U,E,S]]
    pool([(m,r,None) for r in fixed for m in MARK],run)
    walk()
    for name,file in [('metrics','conti.csv.gz'),('monthly','mesi.csv.gz')]:
        save(join(fixed+W,name),file,'%.17g')
    for m in MARK:
        o=pd.concat([pd.read_csv(TEMP/(m+'_'+r+'_orders.csv'),float_precision='round_trip') for r in fixed+W],ignore_index=True)
        save(o,'ordini_'+m+'.csv.gz','%.17g')
    print('OK',flush=True)
