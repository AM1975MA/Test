"""Riscontro incrociato sulle repliche ed esame della concentrazione."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path('g5priv')
def validate():
    groups=['FULL']+[f'{i:02}'+x for i in range(1,16) for x in 'AB']
    refs={k:pd.read_csv(p/('tutti'+k+'.csv')) for k in ('','B','C','E','F')}
    reports=[]
    for m in ['TR','USA','EU']:
        with np.load('sim8/'+m+'_mercato.npz') as e:
            mo=e['mo'];n=len(e['days'])
        with np.load('sim3/TR_nav.npz') as h,np.load('sim8/TR_mercato.npz') as t:
            y=h['lungo_FULL_c1_H'][t['mo']];strong=y[1:]/y[:-1]>=1.1-1.e-12
        ord22=np.array([24<=i<47 and i!=30 for i in range(82)])
        assert np.all(~strong[ord22]) and strong.sum()==13
        for g in groups:
            with np.load(p/f'{m}_{g}_G5E.npz') as u,np.load(p/f'{m}_{g}_G5F.npz') as v:
                for sc in ('c1','c2','s1','s2'):
                    for orig,idx in [('Z','0'),('I150','7')]:
                        k=sc+orig;r=u[k];o=u[k+'o'];assert r[0]==10000 and len(r)==n and r.min()>0
                        np.testing.assert_array_equal(o,v[sc+idx+'o'])
                        np.testing.assert_array_equal(r,v[sc+idx])
                        a=r[mo][1:]/r[mo][:-1]
                        diff=r/np.maximum.accumulate(r)-1
                        c=0;stall=0
                        for j,z in enumerate(diff):
                            c=c+1 if z<0 else 0
                            if c>=63 and mo[24]<j<=mo[60]:stall+=1
                        reports.append(dict(area=m,gruppo=g,scenario=sc,regola=orig,finale=r[-1],calo=diff.min()*100,stallo=stall,
                             forti=100*(a[strong].prod()-1),altri69=100*(a[~strong].prod()-1),ord22=100*(a[ord22].prod()-1),triennio=100*(r[mo[60]]/r[mo[24]]-1),ordini=len(o),spese=o['fee'].sum()))
        print(m,flush=True)
    t=pd.DataFrame(reports);keys=['area','gruppo','scenario','regola']
    for k,frame in refs.items():
        b=frame.copy();b.regola=b.regola.astype(str)
        if k=='F':b.regola=b.regola.replace({'0':'Z','7':'I150'})
        c=t.merge(b,on=keys,validate='1:1');assert len(c)==(744 if k in ('E','F') else 372)
        for column in t.columns[4:]:np.testing.assert_allclose(c[column+'_x'],c[column+'_y'],atol=1.e-7,rtol=1.e-9)
    t1=pd.read_csv('g5/contributiF.csv')
    for key,g in t1.groupby(['area','scenario','periodo']):
        z=g[g.livello==0].iloc[0];b=g[g.livello!=0]
        np.testing.assert_allclose([b.log.sum(),b.var_ordini.sum(),z.strumenti+z.scarto+z.spese],[z.log,z.var_ordini,z.log],atol=1.e-8)
    exp=pd.read_csv('g5/esclusioni.csv');assert len(exp)==24
    for (m,sc),g in pd.read_csv(p/'episodi.csv').groupby(['area','scenario']):
        with np.load(p/f'{m}_FULL_G5F.npz') as v:
            for field in ['perso','perso22']:
                b=exp[(exp.area==m)&(exp.scenario==sc)&(exp.criterio==field)].iloc[0]
                assert b.intervalli==min(3,(g[field]>1.e-7).sum())
                np.testing.assert_allclose(b.finale,v[sc+'senza'+field][-1],atol=1.e-7)
    print('744 repliche Z/I150, 5 serie di aggregati e 24 ricalcoli con esclusioni verificati.')
if __name__=='__main__':validate()
