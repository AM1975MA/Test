from models import *
STRESS=SC+['intere','no_primo_stop']
DROP={'USA':['XSD'],'EU':['IBCJ.DE'],'TR':['IE00BQQP9G91','IE00BMC38736']}
REFS=['E14','UNICA','Solo','90_10']
@lru_cache(maxsize=1)
def forecast():
    a=read40('forecasts')
    return {(r,m,bool(d)):g.sort_values('month').w.to_numpy() for (r,m,d),g in a.groupby(['rule','market','remove'])}
def rule_tape(c,r,removed=False):
    if r=='UNICA':return c.unica.copy(),np.full_like(c.dist,.055)
    if r=='E14':return c.original.copy(),c.dist
    w=np.full(82,np.nan)
    w[24:]={'Solo':0.,'90_10':.1}[r] if r in ['Solo','90_10'] else forecast()[r,c.m,removed]
    return target(c,w),c.dist
def book(job):
    m,r,sc=job;c=load(m)
    t,d=rule_tape(c,r,sc=='nojan')
    if sc=='exclude':
        j=pd.Index(c.names).get_indexer(DROP[m]);assert j.min()>=0
        t[c.start:,c.cash]+=t[c.start:,j].sum(1);t[c.start:,j]=0
    assert np.allclose(t.sum(1),1)
    x=simulate(c,t,d,sc if sc in STRESS else 'base')
    tag=dict(market=m,rule=r,scenario=sc)
    if r!='UNICA' and sc in ('base','nojan','exclude'):
        stop=c.start if sc=='exclude' else c.bound[24]
        assert abs(x.nav[:stop+1]-c.unit.nav[:stop+1]).max()<1.e-6
    logs=np.diff(np.log(x.nav[c.cal]));assert abs(logs.sum()-np.log(x.nav[-1]/1.e4))<1e-10
    records=[dict(**tag,year=y,capital=x.nav[-1],**stats(x,y)) for y in [2020,2022,2024]]
    ann=[];mo=[];daily=[];orders=[]
    if sc=='base':
        for y in range(2020,2027):
            a=c.cal[(y-2020)*12];b=c.cal[min(82,(y-2019)*12)];v=x.nav[a:b+1]
            ann.append(dict(**tag,year=y,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
        for i,k in enumerate(MONTH):
            st,en=c.cal[i:i+2];u=x.nav[st:en+1]
            mo.append(dict(**tag,month=k,logret=logs[i],floor=u.min()/u[0]-1,stops=x.l[st:en,8].sum(),blocked=x.l[st:en,11].sum(),stale=x.l[st:en,20].sum()))
        daily=pd.DataFrame(dict(**tag,date=c.days,nav=x.nav)).to_dict('records')
        orders=fills(x).assign(**tag).to_dict('records')
    return records,ann,mo,daily,orders
def validate():
    z=read40('accounts')
    prior=get('accounts')
    checks=[]
    for r,old,start in [('E14','E14',2020),('UNICA','UNICA',2020),('C','pooled',2022),('H','history',2022),('Solo','Solo',2022),('90_10','90_10',2022)]:
        key=['market','scenario','year']
        x=prior[(prior.rule==old)&(prior.start==start)].set_index(key)
        y=z[z.rule==r].set_index(key).loc[x.index]
        for col in ['cagr','mdd','capital','orders','stops']:
            err=(x[col]-y[col]).abs().max()
            assert err<(1e-6 if col=='capital' else 1e-10)
            checks.append(dict(rule=r,metric=col,n=len(x),error=err))
    for r,m in [('N','scale'),('C','pooled')]:
        u=get('influence_fit').query("mode==@m").set_index('market')
        a=z.query("rule==@r and year==2022 and scenario=='base'").set_index('market')
        assert abs(u.cagr-a.cagr).max()<1e-10
        checks.append(dict(rule=r,metric=m,n=3,error=abs(u.cagr-a.cagr).max()))
    write40(checks,'checks')
    print(z.query("year==2022 and scenario=='base'").pivot(index='rule',columns='market',values=['cagr','mdd']).round(5))
def run():
    for m in M:load(m)
    forecast()
    j=[(m,r,sc) for m in M for r in MODELS+REFS for sc in STRESS+['exclude']+(['nojan'] if r in MODELS else [])]
    with ProcessPoolExecutor(7) as pool:
        a=[]
        for i,z in enumerate(pool.map(book,j)):
            a.append(z)
            if (i+1)%75==0:print('accounts',i+1,flush=True)
    for k,f in enumerate(['accounts','yearly','monthly','nav','orders']):
        data=pd.DataFrame(sum([x[k] for x in a],[]))
        if f=='nav':data=data.pivot(index=['market','date'],columns='rule',values='nav').reset_index()
        write40(data,f)
    validate()
if __name__=='__main__':run()
