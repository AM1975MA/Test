"""Calcolo di metriche e incertezza della famiglia congelata prima dei confronti."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W28');p=w/'privato'
read=lambda s:pd.read_csv(p/(s+'.csv'),float_precision='round_trip')
def save(rows,name,cols=None):
    if cols:rows=pd.DataFrame(rows,columns=cols.split())
    rows.to_csv(w/(name+'.csv'),index=False,float_format='%.11g')
    return rows
gs=['FULL']+[f'{i:02}{a}' for i in range(1,16) for a in 'AB']
names='R R010 D X F B C V G M Q T L A J N'.split()
novel=names[4:]
area=['TR','USA','EU']
df=read('conti');r=read('repliche');a=read('graduatoria');b=read('decisioni');cov=read('copertura')
assert len(df)==93*3*len(names) and not df.duplicated(['gruppo','area','scenario','metodo']).any()
assert len(a)==len(b)==3162 and len(r)==1116
assert (a.dati<a.decisione).all() and (b.taglio<b.mese).all() and b.gap.min()>=18
assert np.max(abs(a.wM+a.wQ+a.wT-1))<1e-12
assert b.quotaL.between(.1,.4).all() and b.fattoreV.between(0,1).all()
assert df.cassaMin.min()>-1e-6 and df.erroreNAV.max()<1.e-6
whole=df[df.gruppo=='FULL'].copy()
parts=df[df.gruppo!='FULL']
save(whole.drop(columns=['gruppo','erroreNAV','cassaMin']),'cataloghi')
keys=['area','scenario','metodo']
med=parts.groupby(keys).median(numeric_only=True).reset_index()
med['p10']=parts.groupby(keys).CAGR.quantile(.1).values
med['peggiore']=parts.groupby(keys).CAGR.min().values
med['peggiorDD']=parts.groupby(keys).maxDD.min().values
save(med.drop(columns=['erroreNAV','cassaMin']),'panieri')
save(cov.query("gruppo=='FULL'").drop(columns='gruppo'),'copertura')
save(b.query("gruppo=='FULL'").drop(columns=['gruppo','percorso']),'pesi')
def wide(stat,scenario):
    return whole[whole.scenario==scenario].pivot(index='metodo',columns='area',values=stat).loc[names,area]
cg=wide('CAGR','base');dd=wide('maxDD','base')
ranking=cg.copy()
ranking['minimo']=cg.min(axis=1)
ranking['peggiorDD']=dd.min(axis=1)
ranking['minRitardo']=wide('CAGR','ritardo').min(axis=1)
ranking['minSevero']=wide('CAGR','severo').min(axis=1)
ranking['minFino25']=wide('CAGR24_25','base').min(axis=1)
ranking['ordini']=wide('ordini','base').sum(axis=1)
ranking['supera']=(ranking.peggiorDD>=-25)&(ranking[['minRitardo','minSevero','minFino25']].min(axis=1)>0)
ranking['ordine']=ranking.minimo if ranking.supera.any() else ranking.minimo+np.minimum(0,25+ranking.peggiorDD)
ranking=ranking.sort_values(['supera','ordine','ordini'],ascending=[False,False,True])
save(ranking.reset_index(),'classifica')
winner=ranking.index[0]
print(ranking.round(2).to_string())
out=[];trace=[];cells=[];boot=[];pr=[];mand=[]
pairs=[(x,y) for x in novel for y in ('D','R')]
extra=[(x,y) for x in novel for y in ('X','R010')]+[('B','F'),('V','B'),('G','B'),('J','B'),('N','J'),('N','B'),('J','A'),('B','C'),('N','L'),('D','R'),('D','R010'),('D','X')]
for sc in ['base','ritardo','severo']:
    for m in area:
        f=df[(df.area==m)&(df.scenario==sc)].set_index(['metodo','gruppo']).select_dtypes(include='number')
        for x,y in pairs+extra:
            t=f.loc[x].loc[gs]-f.loc[y].loc[gs]
            for k,sub in [('catalogo',t.iloc[:1]),('panieri',t.iloc[1:])]:
                out.append([m,sc,k,x,y,sub.CAGR.median(),sub.maxDD.median(),sub.CAGR24_25.median(),
                    sum(sub.CAGR>1e-9),sum(sub.maxDD>1e-9),sub.CAGR.quantile(.1),sub.Sharpe.median(),sub.ordini.median(),sub.costi.median(),sub.stop.median()])
con=save(out,'confronti','area scenario ambito modello riferimento delta deltaDD delta24_25 vince difende p10 deltaSharpe ordini costi stop')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.stack([np.bincount(v,minlength=34) for v in idx])
for m in area:
    series=[]
    for g in gs:
        with np.load(p/f'{g}_{m}.npz') as ar:
            mo=ar['mo'][48:];days=pd.DatetimeIndex(ar['dates'][mo]);tt=mo-mo[0]
            series.append(np.stack([np.diff(np.log(ar[k+'_base'][tt])) for k in names]))
            if g=='FULL':
                for k in names:
                    for date,value in zip(days,ar[k+'_base'][tt]):trace.append([m,k,str(date.date()),value])
    logs=np.stack(series,axis=1)
    assert logs.shape==(16,31,34)
    years=(days[-1]-days[0]).days/365.2425
    orig=np.expm1(logs.sum(2)/years)*100
    bs=np.expm1((logs@C.T)/years)*100
    for x,y in pairs+[('D','R')]:
        i,j=names.index(x),names.index(y)
        diff=orig[i]-orig[j];rel=logs[i]-logs[j]
        trim=np.sort(rel,axis=1)[:,:-3].sum(1)
        for k,sub in [('catalogo',slice(0,1)),('panieri',slice(1,None))]:
            delta=np.median(diff[sub])
            u=con.query("area==@m and scenario=='base' and ambito==@k and modello==@x and riferimento==@y")
            assert len(u)==1 and abs(u.delta.iloc[0]-delta)<1.e-8
            if (x,y) in pairs:
                boot.append(np.median((bs[i]-bs[j])[sub],axis=0))
                cells.append([m,k,x,y,delta])
            pr.append([m,k,x,y,np.median(trim[sub])*100,(trim[sub]>0).sum(),np.median((rel[sub]>0).sum(1)),np.median(rel[sub].sum(1))*100])
save(trace,'curve','area metodo data saldo')
periodi=save(pr,'mesi','area ambito modello riferimento log_senza_top3 positivi_senza_top3 mesi_migliori log_totale')
boot=np.array(boot);obs=np.array([v[-1] for v in cells]);se=boot.std(1,ddof=1);ok=se>1.e-10
assert len(obs)==144
crit=np.quantile((abs(boot[ok]-obs[ok,None])/se[ok,None]).max(0),.95)
bounds=save([c+[s,c[-1]-crit*s if s>1.e-10 else np.nan,c[-1]+crit*s if s>1.e-10 else np.nan] for c,s in zip(cells,se)],'intervalli','area ambito modello riferimento delta dev inf sup')
for y in ['D','R']:
    for x in novel:
        t=con.query('modello==@x and riferimento==@y')
        h=t[t.ambito=='catalogo'];u=t[t.ambito=='panieri']
        ci=bounds.query('modello==@x and riferimento==@y')
        trim=periodi.query("modello==@x and riferimento==@y and ambito=='catalogo'")
        checks=[h.query("scenario=='base'").delta.min()>=.5,u.query("scenario=='base'").delta.min()>0,
            h.deltaDD.min()>=-1,h.query("scenario!='base'").delta.min()>=0,h.query("scenario=='base'").delta24_25.min()>=0,
            trim.log_senza_top3.min()>0,(ci.inf>0).any() and not (ci.sup<0).any()]
        mand.append([x,y,*checks,all(checks)])
screen=save(mand,'criteri','modello riferimento vantaggio mediane cali stress senza2026 senza3 intervalli tutti')
print('Vincitore descrittivo',winner,'criteri robusti',screen.tutti.sum())
print('Intervalli',len(obs),ok.sum(),'soglia',crit,'positivi',(bounds.inf>0).sum(),'negativi',(bounds.sup<0).sum())
print('Conti',len(df),'ordini',df.ordini.sum(),'errore NAV',df.erroreNAV.max(),'minimo cassa',df.cassaMin.min())
print('Repliche',len(r),'ordini',r.ordini.sum(),'finestre',len(b),'gap',b.gap.min())
print('Totali osservabili e graduati',cov.query("gruppo=='FULL'")[['osservabili','graduati']].sum().to_list())
