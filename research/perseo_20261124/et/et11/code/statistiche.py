from conto11 import *
DIMS=['version','market','rule','scenario']
def main():
    a=read(R/'serie.csv.gz');a=a[a.date>=BEGIN].copy()
    a['month']=a.date.dt.to_period('M')
    g=a.groupby(DIMS+['month'],sort=False).first().reset_index()
    g['lr']=np.log(g.groupby(DIMS).nav.shift(-1)/g.nav)
    h=g[g.lr.notna()].copy()
    assert h.groupby(DIMS).size().eq(58).all()
    save(h[DIMS+['month','date','nav','lr']],'mesi.csv.gz')
    h['year']=h.date.dt.year
    h['period']=np.where(h.year<=2024,'2022-24','2025-26')
    yr=h.groupby(DIMS+['year']).lr.agg(['sum','size']).reset_index()
    yr['return']=np.expm1(yr['sum']);save(yr,'annuali.csv')
    p=h.groupby(DIMS+['period']).lr.agg(['sum','size']).reset_index()
    p['return']=np.expm1(p['sum']);p['rate12']=np.expm1(p['sum']*12/p['size']);save(p,'periodi.csv')
    pred=h[(h.version=='D2')&(h.scenario=='base')]
    r=pred.pivot(index='month',columns=['market','rule'],values='lr')
    pairs=[('F8','UNICA'),('F8','F7'),('Budget','UNICA'),('Budget','F7'),('Budget','F8')]
    samples={};summ=[]
    for m in MARKETS:
        for alt,ctrl in pairs+[('F8','ET07'),('ET07','UNICA')]:
            z=r[m,alt]-r[m,ctrl]
            if (alt,ctrl) in pairs:samples[m,alt,ctrl]=z.to_numpy()
            ix=z.sort_values(ascending=False)
            summ.append(dict(market=m,rule=alt,reference=ctrl,months=len(z),annual_log=z.mean()*12,up=(z>1.e-6).sum(),down=(z< -1.e-6).sum(),top3=' '.join(map(str,ix.index[:3])),trim_log=ix.iloc[3:].sum(),worst_month=str(ix.index[-1]),worst=ix.iloc[-1],early_log=z.iloc[:36].sum(),late_log=z.iloc[36:].sum()))
    save(pd.DataFrame(summ),'concentrazione.csv')
    mat=np.array(list(samples.values())).T
    t=mat.mean(0)*12
    res=[]
    for L in [6,3,12]:
        rng=np.random.default_rng(np.random.SeedSequence([20261212,L]))
        ix=(rng.integers(len(mat),size=(12000,int(np.ceil(len(mat)/L)),1))+np.arange(L)).reshape(12000,-1)[:,:len(mat)]%len(mat)
        v=mat[ix].mean(1)*12;sd=v.std(0,ddof=1);ok=sd>1.e-12
        q=np.quantile(np.max(abs(v[:,ok]-t[ok])/sd[ok],1),.95)
        for k,(m,r,c) in enumerate(samples):
            res.append(dict(market=m,rule=r,reference=c,block=L,annual_log=t[k],std=sd[k],critical=q,lo=t[k]-q*sd[k] if ok[k] else np.nan,hi=t[k]+q*sd[k] if ok[k] else np.nan))
    save(pd.DataFrame(res),'intervalli.csv')
    table=pd.read_csv(R/'conti.csv')
    z=table.merge(table[table.rule=='UNICA'][['version','market','scenario','cagr','mdd','orders','es5','worst1','annual_cost']],on=['version','market','scenario'],suffixes=['','_U'],validate='m:1')
    for k in ['cagr','mdd','orders','es5','worst1','annual_cost']:z[k+'_diff']=z[k]-z[k+'_U']
    save(z,'scarti.csv')
    data=read(R/'ordini.csv.gz');data=data[(data.date>=BEGIN)&data.rule.isin(MAIN)].copy()
    data['flag']=~(data.volume>0)|(~data.has_low)
    save(data[data.flag],'anomalie.csv')
    orig=read(R/'storico_tocchi.csv.gz')
    now=read(R/'D2_tocchi.csv.gz')
    key=['market','ticker','date']
    zz=orig[key+['score']].merge(now[key+['score']],on=key,suffixes=['_old','_new'])
    zz=zz[(zz.score_old>=.10)!=(zz.score_new>=.10)]
    stops=data[data.rule.eq('F8')&data.scenario.eq('base')&data.kind.eq('STOP')]
    old=stops[stops.version.eq('storico')];new=stops[stops.version.eq('D2')]
    a=old[key+['price']].merge(new[key+['price']],on=key,how='outer',suffixes=['_old','_new'])
    save(a[a.price_old.isna()|a.price_new.isna()|(abs(a.price_old-a.price_new)>1.e-8)].merge(zz,on=key,how='left'),'cambi_stop.csv')
    save(zz,'cambi_score.csv')
    print('mesi',len(h),'test',len(res),'controlli',len(z))
if __name__=='__main__':main()
