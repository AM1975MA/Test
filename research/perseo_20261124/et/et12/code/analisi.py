from motore12 import *
keys=['version','market','rule','scenario']
def series_info(y,k,name):
    x=y[y.date.ge(BEGIN)].copy();x['month']=x.date.dt.to_period('M')
    z=x.groupby(k+['month'],sort=False).first().reset_index()
    z['lr']=np.log(z.groupby(k).nav.shift(-1)/z.nav)
    h=z[z.lr.notna()].copy()
    assert h.groupby(k).size().eq(58).all()
    save(h[k+['month','date','nav','lr']],name+'mesi.csv.gz')
    h['year']=h.date.dt.year
    yr=h.groupby(k+['year']).lr.agg(['sum','size']).reset_index()
    yr['return']=np.expm1(yr['sum']);save(yr,name+'annuali.csv')
    return h
def bands(h,refs,tag):
    x=h.pivot(index='month',columns=['market','rule'],values='lr')
    assert len(x)==58
    effects=[];res=[];labels=[];ss=[]
    for r,c in refs:
        for m in MARKETS:
            delta=x[m,r]-x[m,c]
            assert delta.notna().all()
            effects.append(delta.values);labels.append((m,r,c))
            z=delta.sort_values(ascending=False)
            ss.append(dict(market=m,rule=r,reference=c,earlier=delta.iloc[:36].sum(),later=delta.iloc[36:].sum(),
                top3=' '.join(map(str,z.index[:3])),trim_log=z.iloc[3:].sum(),worst_month=str(z.index[-1]),worst=z.iloc[-1],total=delta.sum()))
    save(pd.DataFrame(ss),tag+'concentrazione.csv')
    mat=np.array(effects).T;t=mat.mean(0)*12
    for length in (6,3,12):
        rng=np.random.default_rng(np.random.SeedSequence([20261212,length]))
        ix=(rng.integers(len(mat),size=(12000,int(np.ceil(len(mat)/length)),1))+np.arange(length)).reshape(12000,-1)[:,:len(mat)]%len(mat)
        v=np.vstack([mat[z].mean(1)*12 for z in np.array_split(ix,12)]);sd=v.std(0,ddof=1);ok=sd>1.e-12
        q=np.quantile(np.max(abs(v[:,ok]-t[ok])/sd[ok],1),.95)
        for k,(m,r,c) in enumerate(labels):
            res.append(dict(market=m,rule=r,reference=c,block=length,annual_log=t[k],std=sd[k],critical=q,lo=t[k]-q*sd[k] if ok[k] else np.nan,hi=t[k]+q*sd[k] if ok[k] else np.nan))
    save(pd.DataFrame(res),tag+'intervalli.csv')
def main():
    s=read(R/'serie.csv.gz');a=series_info(s,keys,'')
    sub=a[(a.version=='D2')&(a.scenario=='base')]
    refs=[(r,k) for r in PRIM[2:] for k in (['UNICA','F7','F8'] if r.endswith('F8') else ['UNICA','F7'])]
    bands(sub,refs,'')
    t=pd.read_csv(R/'conti.csv',float_precision='round_trip').set_index(keys)
    assert np.max(abs(np.expm1(a.groupby(keys).lr.sum()/((END-BEGIN).days/365.2425))-t.cagr))<1.e-9
    out=[]
    for (v,m,r,sc),row in t.iterrows():
        for b in (['UNICA','F8'] if r.endswith('_F8') else ['UNICA']):
            ctrl=t.loc[(v,m,b,sc)]
            out.append(dict(version=v,market=m,rule=r,scenario=sc,reference=b,
                       **{'delta_'+k:row[k]-ctrl[k] for k in ['cagr','mdd','worst1','worst5','es5','orders','turnover','annual_cost','stops','exposure','reentry']}))
    res=pd.DataFrame(out)
    save(res,'scarti.csv')
    checks=[]
    for m in MARKETS:
        for r in PRIM[2:]:
            p=res[(res.market==m)&(res.rule==r)&(res.version=='D2')&(res.reference=='UNICA')].set_index('scenario')
            checks.append(dict(market=m,rule=r,cagr=p.delta_cagr['base'],pass_base=p.delta_cagr['base']>=.005,
                         worst_stress=p.delta_cagr.drop('base').min(),pass_stress=p.delta_cagr.drop('base').min()>=-1.e-12,
                         maxdd=p.delta_mdd.min(),pass_dd=p.delta_mdd.min()>=-.01,
                         pass_F7=t.loc[('D2',m,r,'base'),'cagr']>=t.loc[('D2',m,'F7','base'),'cagr']))
    save(pd.DataFrame(checks),'criteri.csv')
    x=read(R/'stabilita.csv')
    assert (x.last_input<x.date).all()
    stats=[]
    for m in MARKETS:
        for label,flag in [('mensile',x.plan&x.first_in_month),('intermedio',x.plan&~x.first_in_month),('revisione',~x.plan),('piani',x.plan)]:
            for k in (False,True):
                tmp=x[(x.market==m)&flag&x.both&x.valid&(x.cut==k)]
                if not len(tmp):continue
                for horizon in ('5','plan'):
                    q=tmp['spread'+horizon].dropna()
                    stats.append(dict(market=m,clock=label,reduced=k,horizon=horizon,n=len(tmp),count=len(q),mean=q.mean(),median=q.median(),win=(q>0).mean(),
                        effect_if_cut=tmp['effect'+horizon].mean()))
    save(pd.DataFrame(stats),'esiti_stabilita.csv')
    ep=pd.read_csv(R/'episodi.csv')
    grp=[]
    for key,p in ep.groupby(['reference','scenario']):
        for m in MARKETS+['Totale']:
            z=p if m=='Totale' else p[p.market==m]
            x=z.trail_low_5;y=z.trail_nav_5
            grp.append(dict(reference=key[0],scenario=key[1],market=m,n=len(z),sold=z.sold.sum(),waited=(z.wait>0).sum(),no_longer_broken=(~z.confirmed).sum(),
                            protected=(x>1.e-9).sum(),hurt=(x< -1.e-9).sum(),same=(abs(x)<=1.e-9).sum(),
                            avg_saved=x.mean(),median_saved=x.median(),avg_5=y.mean(),median_5=y.median(),avg_plan=z.trail_nav_plan.mean(),avg_end=z.trail_nav_end.mean(),
                            own_5=z.suspension_nav_5.mean(),other_5=z.resize_nav_5.mean(),release_delayed=(z.release_wait>0).sum()))
    save(pd.DataFrame(grp),'sintesi_episodi.csv')
    s=read(R/'serie_fasi.csv.gz')
    k=['version','market','reference','scenario','phase','code']
    yrs=series_info(s,k,'extra_')
    u=yrs[(yrs.version=='D2')&(yrs.scenario=='base')&(yrs.phase==0)]
    add=u[u.code=='combinata'].copy()
    add['rule']=add.reference.map({'UNICA':'Extra','F8':'Extra_F8'})
    bands(pd.concat([sub,add]),[('Extra','UNICA'),('Extra_F8','UNICA'),('Extra_F8','F8')],'extra_')
    f=pd.read_csv(R/'fasi.csv')
    for row in f[f.phase==0].itertuples():
        assert abs(row.base_cagr-t.loc[(row.version,row.market,row.reference,row.scenario),'cagr'])<1.e-10
    print(len(a),'mesi',len(ep),'episodi con controlli')
if __name__=='__main__':main()
