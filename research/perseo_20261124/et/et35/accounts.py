from itertools import product
from common import *
FIX={'Solo':0.,'90_10':.1,'80_20':.2,'75_25':.25,'50_50':.5,'90cash':.1}
BASIC=['UNICA','E14',*FIX]
LEARN=['pooled','history','return','abs','cash','fixed_mean','local','others','omit']
STRESS=SC+['intere','no_primo_stop']
@lru_cache(maxsize=3)
def pred(m):
    return get('pred').query('market==@m').sort_values('month')
def policy(m,name,start=2022,shift=0):
    w=np.full(82,np.nan);j=(start-2020)*12
    if name in FIX:w[j:]=FIX[name]
    if name=='Margine':
        assert start==2024
        a=prior('scelte').query("model=='Margine' and market==@m").sort_values('month')
        assert len(a)==34 and (a.extra==0).all()
        w[j:]=np.where(a.e14>0,np.nan,a.second)
    if name in LEARN:
        assert j>=24
        z=pred(m)['w_'+('pooled' if name in ['cash','fixed_mean'] else name)].values[j-24:]
        w[j:]=z.mean() if name=='fixed_mean' else np.roll(z,shift)
    return w
def path(m,name,start,shift=0,style='full'):
    c=load(m);w=policy(m,name,start,shift)
    if name=='UNICA':return c.unica.copy(),np.full_like(c.dist,.055)
    t=target(c,w,name in ['90cash','cash'],style)
    if style=='full':np.testing.assert_allclose(t[:c.bound[(start-2020)*12]],c.original[:c.bound[(start-2020)*12]],rtol=0,atol=1e-12)
    return t,c.dist
def task(key):
    m,name,start=key;c=load(m);t,d=path(m,name,start)
    records=[];monthly_rows=[];annual=[]
    for sc in (STRESS if (start==2022 or name=='Margine' or (start==2020 and name in ['E14','UNICA'])) else ['base']):
        x=simulate(c,t,d,sc)
        tag=dict(market=m,rule=name,start=start,scenario=sc)
        for year in [2020,2022,2024]:
            z=stats(x,year)
            records.append(dict(**tag,year=year,capital=x.nav[-1],**z))
        if sc!='base':continue
        if name not in ['UNICA','E14']:
            a=c.bound[(start-2020)*12]
            assert abs(c.unit.nav[:a+1]-x.nav[:a+1]).max()<1.e-6
        logs=np.diff(np.log(x.nav[c.cal]))
        assert abs(np.sum(logs)-np.log(x.nav[-1]/1.e4))<1e-10
        for i,k in enumerate(MONTH):
            st,en=c.cal[i:i+2];u=x.nav[st:en+1]
            monthly_rows.append(dict(**tag,month=k,logret=logs[i],floor=np.log(u.min()/u[0]),stops=x.l[st:en,8].sum(),blocked=x.l[st:en,11].sum(),stale=x.l[st:en,20].sum()))
        for y in range(2020,2027):
            a=c.cal[(y-2020)*12];b=c.cal[min(82,(y-2019)*12)]
            v=x.nav[a:b+1]
            annual.append(dict(**tag,year=y,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
    return records,monthly_rows,annual
def rotation(key):
    m,k=key;c=load(m);t,d=path(m,'pooled',2022,k);x=simulate(c,t,d)
    return dict(market=m,k=k,**stats(x))
def jobs():
    return [(m,r,y) for m in M for y in [2022,2020,2024] for r in (list(FIX)+(['UNICA','E14'] if y==2020 else LEARN+(['Margine'] if y==2024 else [])))]
def validate(df):
    chk=prior('comune').query("mode=='memoria50' and scenario=='base'")
    rows=[]
    for v in chk.itertuples():
        s=2020 if v.rule=='E14' else v.start
        z=df.query("market==@v.market and rule==@v.rule and year==@v.start and start==@s and scenario=='base'").iloc[0]
        rows.append(dict(market=v.market,rule=v.rule,year=v.start,dc=z.cagr-v.cagr,dd=z.mdd-v.mdd))
    save(rows,'replica32')
    print(get('replica32').round(7))
    assert get('replica32')[['dc','dd']].abs().max().max()<1.e-8
def main():
    for m in M:load(m)
    with ProcessPoolExecutor(7) as pool:
        a=list(pool.map(task,jobs()))
        for j,f in enumerate(['accounts','monthly','yearly']):save(sum([x[j] for x in a],[]),f)
        df=get('accounts');validate(df)
        print(df.query("year==2022 and scenario=='base' and ((start==2020 and rule in ['UNICA','E14']) or start==2022)")[['market','rule','cagr','mdd']].to_string(index=False),flush=True)
        a=list(pool.map(rotation,product(M,range(58))))
        save(a,'rotations')
        for m,g in get('rotations').groupby('market'):
            print(m,(g.cagr<g.cagr.iloc[0]).sum(),g.cagr.iloc[0],flush=True)
if __name__=='__main__':main()
