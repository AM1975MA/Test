"""Esame a esiti congelati. I file prodotti qui non sono letti dai selettori."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G
assert __debug__
A,B,O=map(Path,sys.argv[1:4]);O.mkdir(parents=True,exist_ok=True)
def write(name,d):
    pd.DataFrame(d).to_csv(O/(name+'.csv'),index=False,float_format='%.10g')
def comp(x):return 100*(np.prod(1+x/100)-1)
def bs(p,y):return np.square(p-y).mean(0)
def delta(p,y):return 100*np.log((1+p/100)/(1+y/100))
moves=[];fl=[];summary=[];rischio=[]
m1=pd.read_csv(A/'mensili.csv');m2=pd.read_csv(B/'mensili.csv')
for col in set(m1)&set(m2):assert m1[col].equals(m2[col])
months=m1.merge(m2[['area','t']+list('abcdefghijkp')],on=['area','t'],validate='one_to_one')
for m in ('TR','USA','EU'):
    mr=months.query('area==@m').reset_index(drop=True)
    mt=mr.merge(pd.read_csv(A/f'decisioni_{m}.csv')[['t','P']].rename(columns={'P':'scelta_P'}),on='t').merge(pd.read_csv(B/f'decisioni_{m}.csv')[['t','p']].rename(columns={'p':'scelta_p'}),on='t')
    for rule in 'Pp':
        mt['delta_log_'+rule]=delta(mt[rule],mt.Z)
        for seg,incl in [('22',mt.t.between(24,46)&(mt.forte==0)),('44',(mt.t<47)&(mt.forte==0)),('forti',mt.forte==1),('intero',mt.t>=0)]:
            for choice,v in mt[incl].groupby('scelta_'+rule):
                moves.append(dict(area=m,regola=rule,segmento=seg,scelta=choice,n=len(v),delta_log=v['delta_log_'+rule].sum()))
    fl.append(mt)
    for k in list('HITQFJKZBUADLCERVWMXPGNabcdefghijkp'):
        f=mt[mt.forte==1];v=mt[(mt.forte==0)&mt.t.between(24,46)]
        u=v[mt.loc[v.index,'t']<36];r=v[mt.loc[v.index,'t']>=36]
        gap=v[k]-v.Z
        summary.append(dict(area=m,regola=k,n=len(v),ord44=comp(mt[(mt.forte==0)&(mt.t<47)][k]),ord2022=comp(u[k]),ord2023=comp(r[k]),ord22=comp(v[k]),positivi=(v[k]>0).sum(),
              n_forti=len(f),forti=comp(f[k]),rapporto_Z=100*(1+comp(f[k])/100)/(1+comp(f.Z)/100),
              forti_sotto_Z=(f[k]<f.Z-1.e-7).sum(),soglia=(f[k]>=10-1e-8).sum(),peggiore_forte=f.mese.loc[(f[k]-f.Z).idxmin()],delta_peggiore=(f[k]-f.Z).min(),
              meglio=v.mese.loc[gap.idxmax()],peggio=v.mese.loc[gap.idxmin()],delta_min=gap.min(),delta_max=gap.max()))
    pa=pd.read_csv(A/f'catalogo_{m}.csv');pb=pd.read_csv(B/f'catalogo_{m}.csv')
    for sc in pa.scenario.unique():
        t=pd.concat([pa[pa.scenario==sc],pb[pb.scenario==sc]]).drop_duplicates('regola').set_index('regola')
        for k,r in t.iterrows():
            rischio.append(dict(area=m,scenario=sc,regola=k,ord22=r.ord22,ord47=r.ord47,forti=r.forti,rapporto_Z=100*(100+r.forti)/(100+t.loc['Z','forti']),soglia=r.sopra10,
                  CAGR=r.CAGR,MaxDD=r.MaxDD,pausa=r.pausa_giorni,stallo=r.stall_pre,rec21=r.rec21,finale=r.finale,costi=r.costi,ordini=r.ordini,nuovo24=r.nuovo24,dal2024=r.dal2024))
write('contributi',moves)
write('mensili',pd.concat(fl,ignore_index=True));write('episodi',summary);write('confronto',rischio)
for rig in ['criteri','confronti']:
    df=pd.concat([pd.read_csv(x/f'{rig}_{sc}.csv') for x in (A,B) for sc in ['c1','c2','s1','s2']])
    if rig=='criteri':
        v=df.query("gruppo!='FULL'").copy()
        v['cresce_e_preserva']=v.ord22_Z*v.ord47_Z*v.forti_Z*v.soglia_Z
        write('conteggi',v.groupby(['scenario','area','regola'])[['ord22_Z','ord47_Z','ord_pos','forti_Z','soglia_Z','cagr_Z','calo_Z','cresce_e_preserva','tutti']].sum().reset_index())
        write('vincoli',df.query("gruppo=='FULL'"))
    else:write('robustezza',df.query("base=='Z'")[['scenario','area','prova','med_ord22','migliora_ord22','ord22_forti','ord22_47_forti','med_ord47','med_CAGR','vittorie','med_MaxDD','forti_salvi']])
