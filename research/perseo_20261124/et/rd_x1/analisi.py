from pathlib import Path
import numpy as np,pandas as pd,itertools
from criteri import S,G
assert __debug__
P=Path('out');Q=Path('privati')
assert (P/'base.ok').exists() and (P/'prova.ok').exists()
def save(df,name):pd.DataFrame(df).to_csv(P/(name+'.csv'),index=False,float_format='%.11g')
def dati(m):
    with np.load(Q/f'{m}_base.npz') as z:d=dict(z)
    with np.load(Q/f'{m}_prova.npz') as z:
        np.testing.assert_array_equal(d['days'],z['days']);d.update(dict(z))
    with np.load(Q/f'{m}_y.npz') as z:d.update(dict(z))
    return d
def varia(a):return 100*np.expm1(a.sum())
df=pd.concat([pd.read_csv(P/f'{f}.csv') for f in ['base','prova','y']])
assert not df.duplicated(['area','gruppo','regola','scenario']).any()
allsc=df[df.gruppo=='FULL']
tab=allsc[allsc.scenario.isin(S)].copy()
meta=df[df.gruppo!='FULL']
res=[];mens=[];anni=[];stress=[];gates=[];ver=[];scale=[];rob=[]
rng=np.random.default_rng(31122026)
B=9999
starts=rng.integers(0,82,(B,14))
ix=((starts[:,:,None]+np.arange(6))%82).reshape(B,-1)[:,:82]
with np.load('sim3/TR_nav.npz') as z:H=z['lungo_FULL_c1_H']
for m in ('TR','USA','EU'):
    d=dati(m);mo=d['mo'];dates=pd.DatetimeIndex(d['days'][mo[:-1]])
    assert len(dates)==82
    keys=['Z','X','C','I','D','ETF','Y']
    periods={'pre24':dates.year<2024,'dal24':dates.year>=2024,'2022_24':(dates.year>=2022)&(dates.year<=2024)}
    if m=='TR':
        strong=H[mo[1:]]/H[mo[:-1]]>=1.1-1.e-12
        ord22=(np.arange(82)>=24)&(np.arange(82)<47)&~strong
        assert strong.sum()==13 and ord22.sum()==22
        periods.update(forti13=strong,altri69=~strong,ordinari22=ord22)
    def lr(tag):return np.diff(np.log(d[tag][mo]))
    def annual(y):return 100*np.expm1(np.log(y[-1]/y[0])*365.2425/((d['days'][-1]-d['days'][0])/np.timedelta64(1,'D')))
    # Confronti descrittivi a rischio o esposizione ridotti ex post, niente leva.
    for s in S:
        for a,b in [('X','Z'),('Z','ETF'),('X','ETF'),('D','Z'),('Y','Z'),('X','C'),('X','I')]:
            ka=a+'_'+s;kb=b+'_'+s
            ra=np.diff(d[ka])/d[ka][:-1];rb=np.diff(d[kb])/d[kb][:-1]
            for tipo,va,vb in [('vol',ra.std(),rb.std()),('expo',d[ka+'_e'].mean(),d[kb+'_e'].mean())]:
                aa=min(va,vb)/va;bb=min(va,vb)/vb
                ca=annual(np.r_[1,np.cumprod(1+ra*aa)]);cb=annual(np.r_[1,np.cumprod(1+rb*bb)])
                scale.append(dict(area=m,scenario=s,primo=a,secondo=b,metodo=tipo,frazione1=aa,frazione2=bb,cagr1=ca,cagr2=cb,delta=ca-cb))
    for nome in keys:
        changes=np.stack([lr(nome+'_'+s)-lr('Z_'+s) for s in S],axis=1)
        if nome!='Z':
            boot=changes[ix].mean(1)
            se=boot.std(0,ddof=1)
            mult=np.quantile(np.max(abs((boot-changes.mean(0))/np.maximum(se,1e-14)),axis=1),.95)
        for t,s in enumerate(S):
            tag=nome+'_'+s
            r=lr(tag);delta=changes[:,t]
            extra=0 if nome=='Z' else mult*se[t]
            rec=dict(area=m,regola=nome,scenario=s,media_pb=delta.mean()*1e4,basso_pb=(delta.mean()-extra)*1e4,
             alto_pb=(delta.mean()+extra)*1e4,relativo=varia(delta),senza3=varia(np.sort(delta)[:-3]),
             positivi=int((delta>1e-12).sum()),**{k:varia(r[v]) for k,v in periods.items()})
            if nome in ('X','Y'):
                sub=meta[(meta.area==m)&(meta.scenario==s)].pivot(index='gruppo',columns='regola',values='finale')
                diff=100*(sub[nome]/sub.Z-1);assert len(diff)==30
                rec.update(meta_positive=(diff>1e-8).sum(),meta_mediana=diff.median(),meta_uguali=(abs(diff)<=1e-8).sum(),
                    coppie_positive=(np.log1p(diff.to_numpy().reshape(-1,2)/100).mean(1)>1.e-10).sum())
            res.append(rec)
            for date,a,b in zip(dates,r,delta):
                mens.append((m,nome,s,date.strftime('%Y-%m'),100*np.expm1(a),b*1e4))
            for year in np.unique(dates.year):
                mask=dates.year==year
                anni.append((m,nome,s,year,int(mask.sum()),varia(r[mask]),varia(delta[mask])))
    for nome in ['Z','X']:
        # Contributi Shapley esatti su log capitale. 24 ordini, incluse tutte le interazioni.
        labels=['ritardo','capienza','onere','slittamento']
        a=np.array([1,10,15,10]);b=np.array([2,1,30,50])
        def val(u):
            lag,v,bp,slip=u
            k=next((k for k,t in S.items() if t==(lag,v/100,bp,slip)),f'f{lag}_{v}_{bp}_{slip}')
            return np.log(d[nome+'_'+k][-1]/10000)
        deltas=np.zeros(4)
        for perm in itertools.permutations(range(4)):
            u=a.copy()
            for j in perm:
                first=val(u);u[j]=b[j]
                deltas[j]+=(val(u)-first)/24
        np.testing.assert_allclose(deltas.sum(),val(b)-val(a),atol=1.e-12)
        stress.append(dict(area=m,regola=nome,totale_log=100*(val(b)-val(a)),**dict(zip(labels,100*deltas))))
        for s in S:
            for label in ('med','post','triplo'):
                k=nome+'_'+label+'_'+s
                rob.append(dict(area=m,regola=nome,scenario=s,test=label,finale=d[k][-1],cagr=annual(d[k]),
                  dd=100*np.min(d[k]/np.maximum.accumulate(d[k])-1),relativo=100*(d[k][-1]/d[nome+'_'+s][-1]-1)))
    for fase in ('base','prova'):
        pre=pd.read_csv(P/f'prefissi_{m}_{fase}.csv');assert len(pre)==(12 if fase=='base' else 48)
        sel=df[(df.area==m)&(df.regola!='Y')&((df.regola=='Z')&df.scenario.isin(S) if fase=='base' else ~((df.regola=='Z')&df.scenario.isin(S)))]
        ver.append(dict(area=m,fase=fase,percorsi=len(sel),saldi=len(sel)*len(d['days']),ordini=sel.ordini.sum(),
          errore_max=sel.errore.max(),cassa_min=sel.cassa_min.min(),assenze=sel.senza_apertura.sum(),
          prefissi=len(pre),mancanze_vigilia=sel.attese.sum(),code_finali=sel.fine_coda.sum()))
tab=tab.merge(pd.DataFrame(res),on=['area','scenario','regola'],validate='one_to_one')
for choice in ['X','Y']:
    gates=[]
    for sc in S:
        t=tab[(tab.area=='TR')&(tab.scenario==sc)].set_index('regola')
        x,z=t.loc[choice],t.loc['Z']
        for descr,v,b,ok in [
            ('capitale_rel_pct',x.relativo,10 if sc[0]=='s' else 0,x.relativo>=10 if sc[0]=='s' else x.relativo>=0),
            ('dd_delta_pp',x.dd-z.dd,-2,x.dd-z.dd>=-2),('vol_delta_pp',x.vol-z.vol,2,x.vol-z.vol<=2),
            ('forti_fattore_pct',100*(100+x.forti13)/(100+z.forti13),95,(100+x.forti13)>=.95*(100+z.forti13)),
            ('altri69_delta_pp',x.altri69-z.altri69,0,x.altri69>z.altri69),('senza3_pct',x.senza3,0,x.senza3>0),
            ('meta_positive',x.meta_positive,15,x.meta_positive>15),('basso_pb',x.basso_pb,0,x.basso_pb>0)]:
            gates.append(dict(scenario=sc,criterio=descr,misura=v,soglia=b,superato=bool(ok)))
    save(gates,'soglie_y' if choice=='Y' else 'soglie')
save(tab.sort_values(['area','scenario','regola']),'confronti')
save(stress,'scomposizione');save(scale,'allineati');save(ver,'verifiche');save(rob,'stress')
save(pd.DataFrame(mens,columns=['area','regola','scenario','mese','netto_pct','log_vs_Z_pb']),'mensili')
save(pd.DataFrame(anni,columns=['area','regola','scenario','anno','mesi','netto_pct','relativo_pct']),'annuali')
print(pd.DataFrame(ver).to_string(index=False))
print(tab[tab.area=='TR'][['scenario','regola','finale','cagr','dd','sharpe','oltre5gg','meta_positive','basso_pb','alto_pb','forti13','altri69','ordinari22']].round(2).to_string(index=False))
print(pd.DataFrame(stress).round(2).to_string(index=False))
