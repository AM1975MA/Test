"""Qualità delle previsioni emesse, con e senza nuovi indicatori."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
from intervalli import bande
U,O=map(Path,sys.argv[1:3]);O.mkdir(exist_ok=True,parents=True)
def save(x,k):pd.DataFrame(x).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
def serie(d,area,contr,metrica,keys,cols,periodo):
    for i,sub in enumerate([d[d.gruppo=='FULL'],d[d.gruppo!='FULL']]):
        x=sub.groupby('t').diff0.mean().reindex(range(periodo)).to_numpy()
        keys.append(dict(area=area,gruppo='catalogo' if i==0 else 'media30',prova=contr[0],base=contr[1],metrica=metrica))
        cols.append(x)
rk=[];rc=[];wk=[];wc=[];weekly=[];ranked=[];gate=[];coverage=[];cuts=[];counts=[];choices=[];pairdata=[]
for m in ['TR','USA','EU']:
    def read(t):return pd.read_csv(U/f'{m}_{t}.csv')
    df=read('ranking')
    au=read('audit');coverage.append(au);cuts.append(read('prefissi'))
    dd=read('scelte')
    for col in ['Y','M','M0']:
        for g,sub in dd.groupby('gruppo'):
            counts.append(dict(area=m,gruppo=g,modello=col,revisioni=len(sub),attive=sub['attivo0' if col=='M0' else 'attivo'].sum() if col!='Y' else np.nan,
                  diverse_R=(sub[col].str[0]!='R').sum(),breve=sub[col].str.endswith('12').sum(),regime=sub[col].str.endswith('reg').sum()))
    choices.append(dd[dd.gruppo=='FULL'])
    for (g,k),sub in df.groupby(['gruppo','modello']):
        if g!='FULL' and '_' in k:continue
        row=dict(area=m,gruppo=g,modello=k,revisioni=len(sub),validi=sub.IC.count(),coppie_valide=sub.coppia.count(),diverse=sub.diversa.sum(),
                 alti=(sub.coppia>=10).sum(),bassi=(sub.coppia<=-10).sum(),**sub[['cambio','IC','qualita','coppia','primo','secondo']].mean().to_dict())
        ranked.append(row)
        if k=='M':
            for stato,q in sub.groupby('attivo'):
                gate.append(dict(area=m,gruppo=g,attivo=stato,n=q.IC.count(),**q[['IC','qualita','coppia']].mean().to_dict()))
    for metr in ('IC','coppia'):
        a=df.pivot(index=['gruppo','t'],columns='modello',values=metr)
        for i,j in [(i,'R') for i in 'ABVDXYM']+[('M','Y'),('M','M0')]:
            z=(a[i]-a[j]).rename('diff0').reset_index()
            serie(z,m,(i,j),metr,rk,rc,82)
            vals=z.query("gruppo!='FULL'").groupby('gruppo').diff0.mean()
            pairdata.append(dict(area=m,metrica=metr,prova=i,base=j,meta_migliori=(vals>1e-10).sum(),mediana=vals.median()))
    w=read('settimane').dropna(subset=['base_b','b']).copy()
    w['t']=(pd.to_datetime(w.giorno).dt.year-2020)*12+pd.to_datetime(w.giorno).dt.month-1
    for target in ['b','i']:
        models=['freq','base','amp','risk','unite','base26','amp26','risk26','unite26','lim','nuovo']
        for k in models:
            w['e_'+k]=(w[k+'_'+target]-w[target])**2
        for k,j in [(k,'base') for k in models if k not in ('base','freq')]+[('nuovo','lim'),('nuovo','freq')]:
            z=w[['gruppo','t']].copy();z['diff0']=w['e_'+k]-w['e_'+j]
            serie(z,m,(k,j),'Brier_'+target,wk,wc,82)
        for g,sub in w.groupby('gruppo'):
            for tag,x in [('intero',sub),('inizio',sub[sub.fine<='2023-12-01']),('dal24',sub[sub.t>=48])]:
                q=dict(area=m,gruppo=g,fase=tag,evento=target,n=len(x),eventi=int(x[target].sum()),**{k:x['e_'+k].mean() for k in models})
                for l in [0,1]:
                    y=x[x[('rientro' if target=='b' else 'indice')+str(l)]==1]
                    q['attivi'+str(l)]=len(y);q['giusti'+str(l)]=int(y[target].sum());q['nuove'+str(l)]=int((x['scelta_'+target+str(l)]%4!=0).sum())
                weekly.append(q)
    print(m,'ok',flush=True)
save(pd.concat(coverage),'copertura');save(pd.concat(choices),'scelte_ranking')
save(pd.concat(cuts),'prefissi_week');save(counts,'scelte_meta');save(gate,'affidabilita')
save(pairdata,'vittorie_ranking')
for name,data in [('previsioni',ranked),('settimane',weekly)]:
    z=pd.DataFrame(data)
    for m in ['TR','USA','EU']:save(z[z.area==m],name+'_'+m)
save(bande(rk,rc),'bande_ranking')
save(bande(wk,wc),'bande_week')
