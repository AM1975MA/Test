"""Verifica supplementare W12, definita dopo la prima simulazione."""
from prova import B,W,conto,scen,draw
import pandas as pd,numpy as np
scores=pd.read_csv(B/'interni.csv',float_precision='round_trip')
rows=[];choices=[];stats=[]
for m in ['TR','USA','EU']:
    q=conto.carica(m);d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
    start,end=mo[48],mo[82];yr=(d[end]-d[start]).days/365.2425
    with np.load(W/f'{m}_obiettivi.npz') as z:
        keys=[k[:-4] for k in z.files if k.endswith('_ids')]
        lib=[np.stack([z[k+'_'+field] for k in keys]) for field in ('ids','weights','mode','brake','cap','shock')]
    navs={};fills={}
    for tag,pool in [('soloUNICA',[0,3,6,9]),('RidgeUNICA',[0,3,6]),('locale9',list(range(9)))]:
        plan=[]
        for j in range(48,82):
            t=str(d[mo[j]].date());cut=str(d[mo[j-1]].date())
            f=scores[(scores.area==m)&(scores.mese==t)&(scores.fino==cut)]
            assert f.scelta.tolist()==keys
            p=f.iloc[pool]
            assert tag=='locale9' or p.scelta.str.endswith('_UNICA').all()
            v=p.saldo*np.minimum(1,(1-p.DD)/(1-p.DD.iloc[0]))
            k=np.flatnonzero(v>=v.max()*np.exp(-1.e-12))[0]
            plan.append(pool[k]);choices.append([m,tag,t,cut,keys[pool[k]]])
        idx=np.array(plan)[np.clip(mo[48:].searchsorted(np.arange(len(d)),'right')-1,0,33)]
        ids,w,mode,br,cap,shock=[x[idx,np.arange(len(d))] for x in lib]
        dist=np.where(br[:,None],q['dist'],.055) if br.any() else .055
        for sc,kw in scen.items():
            nav,o,lim=conto.simula(m,ids,w,mode,dist,cap,start,end,shock=shock,**dict(dict(intere=1,slip=10),**kw))
            lab=tag+'_'+sc
            navs[lab]=nav;fills[lab]=o
            if tag=='locale9':
                for kind,data in [('nav',nav),('ordini',o)]:
                    with np.load(B.parent/f'W11/{m}_{kind}.npz') as prev:np.testing.assert_array_equal(data,prev['Locale_graduale_'+sc])
            rows.append([m,tag,sc,100*((nav[-1]/10000)**(1/yr)-1),100*draw(nav),nav[-1],len(o),int(o['stop'].sum()),plan.count(9)])
    for kind,data in [('nav',navs),('ordini',fills)]:np.savez_compressed(B/f'{m}_supp_{kind}.npz',**data)
    a=pd.read_csv(B/'periodi.csv')
    for l,r in [('H_E0414','H_E0013'),('H_S11','H_E0013'),('tutti_graduale','noFamES_graduale')]:
        v=a[(a.area==m)&(a.primo==l)&(a.secondo==r)].set_index('gruppo').deltaLogTot
        annual=v.loc[['2024','2025','2026']]
        assert abs(annual.sum()-v.campione)<1e-8
        stats.append([m,l,r,*annual,(annual>0).sum(),v.campione,v.senza3,v.senza2025])
pd.DataFrame(choices,columns='area schema mese fino scelta'.split()).to_csv(B/'supp_scelte.csv',index=False)
out=pd.DataFrame(rows,columns='area schema scenario CAGR DD saldo ordini stop mesi_H_UNICA'.split())
out.to_csv(B/'supp_conti.csv',index=False)
print(out.query('scenario=="base"').round(3).to_string(index=False))
pd.DataFrame(stats,columns='area primo secondo anno24 anno25 ott26 anni_vinti totale senza3 senza2025'.split()).to_csv(B/'contributi.csv',index=False)
