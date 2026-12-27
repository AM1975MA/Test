"""Diagnosi abbinata W12. Le etichette descrivono i mesi senza influenzare la selezione."""
from pathlib import Path
import numpy as np,pandas as pd
B=Path(__file__).resolve().parent
c=pd.read_csv(B/'conti.csv').query("scenario=='base'").set_index(['area','modello'])
m=pd.read_csv(B/'mesi.csv').query("scenario=='base'")
s=pd.read_csv(B/'scelte.csv')
rng=np.random.default_rng(12026)
ix=((rng.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
rows=[];rep=[];groups=[];match=[];allphase=[]
names='noE noS noES noFamE noFamES'.split()
for a in ['TR','USA','EU']:
    r=m[m.area==a].pivot(index='mese',columns='modello',values='logret')
    assert list(r.index)==list(pd.period_range('2024-01','2026-10',freq='M').astype(str))
    year=c.loc[(a,'R10_UNICA'),'anni']
    def rate(x):return 100*np.expm1(x.sum(axis=-1)/year)
    p=s[s.area==a].pivot(index='mese',columns='modello',values='scelta')
    p.index=p.index.str[:7]
    assert p.index.equals(r.index)
    for k in r:
        if k not in p:p[k]=k
        assert abs(rate(r[k].values)-c.loc[(a,k),'CAGR'])<1e-8
    phase=pd.read_csv(B/f'{a}_fasi.csv').set_index('mese')
    assert phase.index.equals(r.index) and (phase.vigilia.str[:7]<phase.index).all()
    allphase.append(phase.reset_index())
    inside=(r.index>='2025-06')&(r.index<='2026-07')
    tests={'campione':np.ones(34,bool),'14mesi':inside,'fuori':~inside,'indice+':phase.ret63.values>0,
       'indice-':phase.ret63.values<=0,'diffuso':phase.ampiezza.values>=.5,'ristretto':phase.ampiezza.values<.5}
    for y in ('2024','2025','2026'):
        tests[y]=r.index.str.startswith(y);tests['senza'+y]=~tests[y]
    for left,right in [('tutti_graduale',k+'_graduale') for k in names]+[(x,y) for x in ('H_E0414','H_S11') for y in ('H_E0013','H_UNICA','R10_UNICA')]+[('H_S11','H_E0414'),('tutti_graduale','R10_UNICA'),('noES_graduale','R10_UNICA')]:
        x=r[left].to_numpy();y=r[right].to_numpy()
        delta=x-y;div=(p[left]!=p[right]).values
        top=np.argsort(-delta,kind='stable')[:3];mask=~np.isin(np.arange(34),top)
        if left=='tutti_graduale' and right!='R10_UNICA':
            rows.append([a,left,right,div.sum(),rate(x)-rate(y),c.loc[(a,left),'DD']-c.loc[(a,right),'DD'],' '.join(r.index[top]),rate(x[mask])-rate(y[mask])])
            rep.append(rate(x[ix])-rate(y[ix]))
        for tag,z in dict(tests,senza3=mask).items():
            counts=[z.sum(),div[z].sum(),(delta[z]>1.e-10).sum(),(delta[z]<-1.e-10).sum()]
            metrics=[100*np.expm1(x[z].sum()),100*np.expm1(y[z].sum()),100*delta[z].mean(),100*delta[z].sum()] if z.any() else [np.nan]*4
            groups.append([a,left,right,tag,*counts,*metrics])
    q=pd.read_csv(B/f'{a}_concordanza.csv')
    co=pd.read_csv(B.parent/f'W10/{a}_coppie.csv')
    co=co[(co.data>='2024-01')&(co.data<'2026-11')&co.modello.str.startswith('H_')]
    u=co.pivot(index='data',columns='modello',values=['primo','secondo'])
    for k in ['H_E0013','H_S11','H_UNICA']:
        same=(u.xs('H_E0414',level=1,axis=1)==u.xs(k,level=1,axis=1)).all(axis=1)
        match.append([a,k,len(same),same.sum(),len(q),q.pesi_id.sum(),q.completi.sum()])
out=pd.DataFrame(rows,columns='area modello contro diverse deltaCAGR deltaPerdita migliori3 deltaSenza3'.split())
rep=np.stack(rep)
sigma=rep.std(axis=1,ddof=1);ok=sigma>1.e-10
q=np.quantile(np.max(np.abs(rep[ok]-out.deltaCAGR.values[ok,None])/sigma[ok,None],axis=0),.95)
out['inf']=out.deltaCAGR-sigma*q;out['sup']=out.deltaCAGR+sigma*q
out.to_csv(B/'bande.csv',index=False)
pd.DataFrame(groups,columns='area primo secondo gruppo mesi scelte_diverse vinti persi cumulato1 cumulato2 deltaLogMedio deltaLogTot'.split()).to_csv(B/'periodi.csv',index=False)
pd.DataFrame(match,columns='area contro piani coppie_uguali giorni ES_pesi_uguali ES_obiettivi_uguali'.split()).to_csv(B/'concordanza.csv',index=False)
pd.concat(allphase).to_csv(B/'fasi.csv',index=False)
s.groupby(['area','modello','scelta']).size().rename('mesi').reset_index().to_csv(B/'frequenze.csv',index=False)
print(q,out.round(3).to_string(index=False),sep='\n')
