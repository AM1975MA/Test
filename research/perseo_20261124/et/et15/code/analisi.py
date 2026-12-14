from residui import *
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
        rng=np.random.default_rng(np.random.SeedSequence([20261215,length]))
        ix=(rng.integers(len(mat),size=(12000,int(np.ceil(len(mat)/length)),1))+np.arange(length)).reshape(12000,-1)[:,:len(mat)]%len(mat)
        v=np.vstack([mat[z].mean(1)*12 for z in np.array_split(ix,12)]);sd=v.std(0,ddof=1);ok=sd>1.e-12
        q=np.quantile(np.max(abs(v[:,ok]-t[ok])/sd[ok],1),.95)
        for k,(m,r,c) in enumerate(labels):
            res.append(dict(market=m,rule=r,reference=c,block=length,annual_log=t[k],std=sd[k],critical=q,lo=t[k]-q*sd[k] if ok[k] else np.nan,hi=t[k]+q*sd[k] if ok[k] else np.nan))
    save(pd.DataFrame(res),tag+'intervalli.csv')
def merge(n,e):
    return pd.concat([pd.read_csv(R/(n+tag+e),float_precision='round_trip') for tag in ('','_R')],ignore_index=True)
def main():
    df=merge('conti','.csv')
    df=df.set_index(keys).sort_index()
    s=merge('serie','.csv.gz');s['date']=pd.to_datetime(s.date)
    a=series_info(s,keys,'')
    assert np.max(abs(np.expm1(a.groupby(keys).lr.sum()/((END-BEGIN).days/365.2425))-df.cagr))<1.e-9
    sub=a[(a.version=='D2')&(a.scenario=='base')]
    bands(sub,[(r,k) for r in MAIN+AUX for k in ['E14','UNICA']],'')
    bands(sub,[(r,'E14') for r in RULER]+[(r,'Coda') for r in RULER if r.endswith('Coda')],'R_')
    z=[]
    for (v,m,r,sc),line in df.iterrows():
        for ref in dict.fromkeys(['E14','UNICA','F8','F7',cref(r)]):
            b=df.loc[(v,m,ref,sc)]
            z.append(dict(version=v,market=m,rule=r,scenario=sc,reference=ref,
                    **{'delta_'+col:line[col]-b[col] for col in ['cagr','mdd','worst1','worst5','es5','orders','stops','exposure','annual_cost','turnover']}))
    deltas=pd.DataFrame(z)
    save(deltas,'scarti.csv')
    crit=[]
    for (v,m,r),g in deltas.groupby(['version','market','rule']):
        w=g[g.reference=='UNICA'].set_index('scenario')
        base=w.at['base','delta_cagr'];stress=w.drop('base').delta_cagr.min();dd=w.delta_mdd.min()
        f7=g[(g.reference=='F7')&(g.scenario=='base')].delta_cagr.item()
        ctrl=g[g.reference=='E14'].set_index('scenario')
        crit.append(dict(version=v,market=m,rule=r,base=base,worst_stress=stress,worst_dd=dd,base_vs_f7=f7,
                      screen=base>=.005 and stress>=0 and dd>=-.01 and f7>=0,
                      add_base=ctrl.at['base','delta_cagr'],add_min=ctrl.delta_cagr.min(),add_dd=ctrl.delta_mdd.min(),
                      add_tail=ctrl.at['base','delta_es5']))
    save(pd.DataFrame(crit),'criteri.csv')
    pos=pd.read_csv(R/'posizioni.csv.gz')
    active=pos[pos.active]
    m=active.groupby('market').agg(n=('k','size'),floor=('d_E14',lambda x:(x<=.055).sum()),cap=('d_E14',lambda x:(x>=.12).sum()),
            low_learned=('economic_floor',lambda x:(x<.055-1e-10).sum()),high_learned=('economic_ceiling',lambda x:(x>.12+1e-10).sum()),
            q_available=('q99','count'),changed_Moto=('change_Moto','sum')).reset_index()
    save(m,'copertura.csv')
    events=merge('stop','.csv.gz')
    e=events.query("version=='D2' and scenario=='base' and rule=='E14'").copy()
    e['immediate']=e['buy_i']==e['release'];e['origin']=np.select([e.decision-e.k<e.due,e.weak==True,e.confirmed==True],['precoce','scadenza_debole','scadenza_confermata'],'scadenza_altra')
    save(e,'rientri.csv')
    save(e.groupby(['market','origin']).agg(stops=('k','size'),bought=('buy_i','count'),immediate=('immediate','sum'),recidive_observed=('recidive_5','count'),recidive=('recidive_5','sum'),nav5=('nav5','mean'),low5=('low5','mean')).reset_index(),'sintesi_rientri.csv')
    print(len(df),'percorsi',len(a),'mesi')
if __name__=='__main__':main()
