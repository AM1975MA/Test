"""Sintesi W28B, file di verifica degli ordini e dei ranghi, ampiezza della graduatoria."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W28');p=w/'privato'
read=lambda s:pd.read_csv(p/(s+'.csv'),float_precision='round_trip')
def save(rows,name,cols=None,priv=False):
    if cols:rows=pd.DataFrame(rows,columns=cols.split())
    rows.to_csv((p if priv else w)/(name+'.csv'),index=False,float_format='%.12g')
    return rows
gs=['FULL']+[f'{i:02}{a}' for i in range(1,16) for a in 'AB']
names=['BA','BP','VA','B','D','R']
area=['TR','USA','EU']
n=read('est_conti');f=read('conti');ac=read('est_copertura');r=read('est_mesi')
assert len(n)==837 and len(ac)==279 and len(r)==3162 and r.embargo.min()>=5
assert max(n.erroreNAV)<1e-6 and min(n.cassaMin)>0
assert (r.ammessi_estesi>=r.ammessi_base).all()
q=r.groupby(['gruppo','area'])[['coppie_BA','coppie_BP','extra_BA','extra_BP']].sum().reset_index()
save(q[q.gruppo=='FULL'].merge(ac[ac.gruppo=='FULL'],on=['gruppo','area']).drop(columns='gruppo'),'est_copertura')
f=pd.concat([n,f[n.columns]],ignore_index=True)
f['ambito']=np.where(f.gruppo=='FULL','catalogo','panieri')
s=f[f.metodo.isin(names)].groupby(['area','ambito','scenario','metodo'])
a=s.median(numeric_only=True);a['p10']=s.CAGR.quantile(.1);a['minimo']=s.CAGR.min();a['calo_peggiore']=s.maxDD.min()
save(a.reset_index().drop(columns=['erroreNAV','cassaMin']),'est_risultati')
pairs=[(x,y) for x in names[:3] for y in names[3:]]
out=[]
for (m,scope,sc),z in f.groupby(['area','ambito','scenario']):
    z=z.set_index(['metodo','gruppo']).select_dtypes(include='number')
    for x,y in pairs+[('BA','BP'),('VA','BA')]:
        v=z.loc[x]-z.loc[y]
        out.append([m,scope,sc,x,y,v.CAGR.median(),v.maxDD.median(),v.CAGR24_25.median(),(v.CAGR>1e-9).sum(),(v.CAGR< -1e-9).sum(),(v.maxDD>1e-9).sum(),v.ordini.median(),v.costi.median(),v.Sharpe.median()])
con=save(out,'est_confronti','area ambito scenario modello riferimento delta deltaDD delta24_25 vince perde difende ordini costi sharpe')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.stack([np.bincount(v,minlength=34) for v in idx])
cat=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
trace=[];ci=[];boot=[];account=[];elig=[];actions=[]
for m in area:
    h=cat.loc[cat.market==m].reset_index(drop=True)
    series=[]
    for g in gs:
        with np.load(p/f'est_{g}_{m}.npz') as u,np.load(p/f'{g}_{m}.npz') as v:
            mo=u['mo'][48:];days=pd.DatetimeIndex(u['dates'][mo]);tt=mo-mo[0]
            series.append(np.stack([np.diff(np.log((u if k in names[:3] else v)[k+'_base'][tt])) for k in names]))
            if g=='FULL':
                for k in names[:3]:
                    orders=u[k+'_base_ord']
                    targets=u[k+'_ids'];weights=u[k+'_w'];dt=pd.DatetimeIndex(u['dates'])
                    for date,value in zip(days,u[k+'_base'][tt]):trace.append([m,k,str(date.date()),value])
                    for rec in orders:
                        ticker=h.iloc[rec['id']]
                        account.append([m,k,str(dt[rec['day']].date()),ticker.ticker,ticker.symbol,ticker.isin,rec['qty'],rec['price'],rec['fee'],rec['stop']])
                    for j,day in enumerate(dt[mo[0]:mo[-1]]):
                        if j>0 and (targets[j]==targets[j-1]).all() and (weights[j]==weights[j-1]).all():continue
                        xx=[h.iloc[n].ticker if n<len(h) else 'CASH' for n in targets[j]]
                        actions.append([m,k,str(day.date()),*xx,*weights[j]])
                for i,row in h.iterrows():
                    elig.append([m,row.ticker,row.symbol,row['isin'],int(u['dense'][i]),int(u['estesa'][i]),*[int(i in u[k+'_base_ord']['id']) for k in names[:3]]])
    logs=np.stack(series,axis=1);years=(days[-1]-days[0]).days/365.2425
    orig=np.expm1(logs.sum(2)/years)*100;bs=np.expm1((logs@C.T)/years)*100
    for x,y in pairs:
        i,j=names.index(x),names.index(y)
        diff=orig[i]-orig[j];rel=logs[i]-logs[j]
        trim=np.sort(rel,axis=1)[:,:-3].sum(1)
        for k,sub in [('catalogo',slice(0,1)),('panieri',slice(1,None))]:
            delta=np.median(diff[sub])
            u=con.query("area==@m and scenario=='base' and ambito==@k and modello==@x and riferimento==@y")
            assert len(u)==1 and abs(u.delta.iloc[0]-delta)<1.e-8
            boot.append(np.median((bs[i]-bs[j])[sub],axis=0))
            ci.append([m,k,x,y,delta,100*np.median(trim[sub]),np.median((rel[sub]>0).sum(1))])
save(trace,'est_curve','area metodo data saldo')
save(account,'ordini_cataloghi','area metodo data ticker simbolo isin quantita prezzo commissioni stop',True)
save(actions,'variazioni_obiettivi','area metodo data ticker1 ticker2 peso1 peso2',True)
coverage=save(elig,'titoli','area ticker simbolo isin standard esteso BA BP VA',True)
boot=np.array(boot);obs=np.array([v[4] for v in ci]);se=boot.std(1,ddof=1);ok=se>1.e-10
assert len(obs)==54 and coverage.esteso.sum()==2079
crit=np.quantile((abs(boot[ok]-obs[ok,None])/se[ok,None]).max(0),.95)
bounds=save([c+[s,c[4]-crit*s if s>1.e-10 else np.nan,c[4]+crit*s if s>1.e-10 else np.nan] for c,s in zip(ci,se)],'est_intervalli','area ambito modello riferimento delta log_senza_top3 mesi_migliori dev inf sup')
print('Conti aggiuntivi',len(n),'ordini',n.ordini.sum(),'errore NAV',n.erroreNAV.max(),'minimo cassa',n.cassaMin.min())
print('Intervalli',len(obs),ok.sum(),'soglia',crit,'positivi',(bounds.inf>0).sum(),'negativi',(bounds.sup<0).sum())
print('Finestre',len(r),'embargo minimo',r.embargo.min(),'minimo gruppi',r.gruppi.min())
print(coverage.groupby('area').sum(numeric_only=True).to_string())
