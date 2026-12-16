"""AD03: autonomous ledgers. Reconcile all fixed controls before evaluating any new path."""
from data import C,cash_path,save,OUT,HERE,np,pd,ProcessPoolExecutor,mp
from functools import lru_cache
import gzip
TABLES=HERE/'tables'
TABLES.mkdir(exist_ok=True)
SC=C.SC+['intere','no_primo_stop']
FIX={'E14':np.nan,'UNICA':np.nan,'Solo':0.,'50_50':.5,'90_10':.1}
POL=['Prudente','Base','Diretto','Momentum']
def packed(f,name):
    with (TABLES/(name+'.csv.gz')).open('wb') as h:
        with gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0,compresslevel=6) as z:
            f.to_csv(z,index=False,float_format='%.15g')
@lru_cache(maxsize=3)
def frozen(m):
    p=pd.read_csv(OUT/'forecasts.csv')
    a=p[p.market==m].sort_values('month')
    c=C.load(m)
    assert list(a.month)==list(C.MONTH[24:]) and list(a.date)==list(c.days[c.bound[24:-1]].strftime('%Y-%m-%d'))
    return a
def path(m,r,shift=0):
    c=C.load(m)
    if r=='UNICA':return c.unica.copy(),np.full_like(c.dist,.055)
    if r=='Cassa':
        t=cash_path(c);t[:c.bound[24]]=c.original[:c.bound[24]]
    else:
        w=np.full(82,np.nan)
        if r in FIX:w[24:]=FIX[r]
        else:
            assert r in POL
            w[24:]=np.where(np.roll(frozen(m)[r].to_numpy(bool),shift),0.,np.nan)
        t=C.target(c,w)
    assert abs(t[:c.bound[24]]-c.original[:c.bound[24]]).max()<1e-10
    return t,c.dist
ref35=pd.read_csv(HERE.parent/'et35/out/accounts.csv',float_precision='round_trip')
ref55=pd.read_csv(HERE.parent/'et55/out/accounts.csv',float_precision='round_trip')
def reconcile(m,r,sc,x):
    if r not in FIX:return
    start=2020 if r in ['UNICA','E14'] else 2022
    z=C.stats(x)
    a=ref35.query('market==@m and rule==@r and start==@start and year==2022 and scenario==@sc')
    y=[a]
    if start==2020:
        y.append(ref55.query('market==@m and model==@r and group=="BASE" and year==2022 and scenario==@sc'))
    for t in y:
        assert len(t)==1
        for k in ['cagr','mdd','worst','es5','vol','orders','stops','turnover','cost_pa']:
            assert abs(z[k]-t.iloc[0][k])<1e-9,(m,r,sc,k,z[k],t.iloc[0][k])
    if sc=='base' and start==2020:
        h=HERE.parent/'et55/out'
        nv=pd.read_csv(h/f'nav_{m}.csv',parse_dates=['date']).set_index('date')
        assert nv.index.equals(x.days)
        assert np.max(abs(x.nav-nv['BASE_'+r].values))<2e-6
        tr=pd.read_csv(h/f'trades_{m}.csv',parse_dates=['date'])
        q=C.fills(x).drop(columns='price')
        v=tr[(tr.group=='BASE')&(tr.model==r)][q.columns].reset_index(drop=True)
        pd.testing.assert_frame_equal(q,v,rtol=0.,atol=1e-7)
def run(key):
    m,r=key;c=C.load(m);t,d=path(m,r)
    stats=[];logs=[];annual=[];orders=[];paths={'date':c.days}
    for sc in SC:
        x=C.simulate(c,t,d,sc)
        reconcile(m,r,sc,x)
        if r!='UNICA' and sc=='base':
            k=c.bound[24]+1
            assert np.max(abs(x.nav[:k]-c.unit.nav[:k]))<2e-6
        for y in (2020,2022,2024):
            k=x.days.searchsorted(str(y)+'-01-01')
            stats.append(dict(market=m,rule=r,scenario=sc,year=y,
                fees=x.fee[x.i>=k].sum(),end_nav=x.nav[-1],**C.stats(x,y)))
        f=C.fills(x).drop(columns='price');f['scenario']=sc
        orders.append(f)
        paths[sc]=x.nav
        if sc=='base':
            for i,month in enumerate(C.MONTH):
                a,b=c.cal[i:i+2];u=x.nav[a:b+1]
                logs.append(dict(market=m,rule=r,month=month,logret=np.log(u[-1]/u[0]),low=u.min()/u[0]-1))
            for y in range(2020,2027):
                a,b=c.cal[(y-2020)*12],c.cal[min(82,(y-2019)*12)]
                v=x.nav[a:b+1]
                annual.append(dict(market=m,rule=r,year=y,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
    return stats,logs,annual,pd.DataFrame(paths),pd.concat(orders,ignore_index=True)
def rotate(key):
    m,k=key;c=C.load(m);t,d=path(m,'Prudente',k)
    return dict(market=m,rotation=k,**C.stats(C.simulate(c,t,d)))
def main():
    for m in C.M:C.load(m);frozen(m)
    res=[[],[],[]]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        for rules in [list(FIX),['Cassa']+POL]:
            jobs=[(m,r) for m in C.M for r in rules]
            nav={m:[] for m in C.M};order={m:[] for m in C.M}
            for (m,r),a in zip(jobs,pool.map(run,jobs)):
                for j in range(3):res[j]+=a[j]
                a[3]['rule']=r;a[4]['rule']=r
                nav[m].append(a[3]);order[m].append(a[4])
            tag='ref' if 'E14' in rules else 'new'
            for m in C.M:
                packed(pd.concat(nav[m]),'nav_'+tag+'_'+m)
                packed(pd.concat(order[m]),'orders_'+tag+'_'+m)
            print(tag,'checked',len(jobs)*len(SC),'accounts',flush=True)
        for a,f in zip(res,['accounts','months','yearly']):save(a,f)
        rot=list(pool.map(rotate,[(m,k) for k in range(58) for m in C.M]))
        save(rot,'rotations')
    print('174 calendars including original, 180 accounts, 58 evaluation months',flush=True)
if __name__=='__main__':main()
