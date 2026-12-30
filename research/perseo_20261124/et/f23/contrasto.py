"""Riscontro della sola verifica aggiuntiva. Nessuna riscrittura dei risultati della prova principale."""
import numpy as np,pandas as pd
from criteri import G,S
from pathlib import Path
w=Path('f23/doppia')
a=pd.read_csv(w/'stallo.csv');b=pd.read_csv(w/'misure.csv')
ref=pd.read_csv('f23/revisione/stallo.csv')
refe=ref[ref.regola!='E'].reset_index(drop=True)
pd.testing.assert_frame_equal(refe,a[a.regola!='E'].reset_index(drop=True))
z=a.query("regola=='E'").merge(b.query("regola=='E'"),on=['area','scenario','regola'],suffixes=['','_a'])
assert len(z)==12
for c,d in [('n_criteri','nove'),('tutti_30','nove30'),('r36','rendimento36'),('ordinari','ord22'),('DD82','MaxDD'),('CAGR82','CAGR'),('forti','forti_a'),('numero','sopra10'),('stallo','stallo36'),('stallo82','stallo82_a')]:
    np.testing.assert_allclose(z[c],z[d],rtol=0.,atol=1.e-7)
rows=[]
for m in ('TR','USA','EU'):
  with np.load(f'sim8/{m}_mercato.npz') as v:mo=v['mo']
  with np.load(f'sim23/{m}_azioni.npz') as base,np.load(f'sim23x/{m}_azioni.npz') as alt:
    for s in S:
      for g in G:
        name=f'lungo_{g}_{s}_E'
        for reg,src in (('E',base),('X',alt)):
            arr=src[name];reduced=arr[:,9]<1
            if reg=='X':assert np.all(arr[reduced,10:12]==1)
            mm=np.searchsorted(mo,arr[:,1],'right')-1
            for tag,mask in [('82',mm>=0),('2022-23',(mm>=24)&(mm<48)),('2024',(mm>=48)&(mm<60))]:
                ev=arr[mask&reduced]
                rows.append(dict(area=m,scenario=s,conto=reg,universo='catalogo' if g=='FULL' else 'metà',periodo=tag,
                     eventi=mask.sum(),ridotte=len(ev),intermedie=(ev[:,9]>0).sum(),insieme=(ev[:,10]*ev[:,11]).sum(),
                     solo_calma=((ev[:,10]>0)&(ev[:,11]==0)).sum(),solo_stallo=((ev[:,10]==0)&(ev[:,11]>0)).sum()))
pd.DataFrame(rows).groupby(['area','scenario','universo','periodo','conto']).sum().reset_index().to_csv(w/'azioni.csv',index=False,float_format='%.10g')
assert np.all(z.n_criteri<=9)
print(z[['area','scenario','stallo','stallo82','ordinari','r36','CAGR82','DD82','forti','numero','n_criteri','tutti_30','costo22','costo82','criteri_Z']].round(4).to_string(index=False))
print('OK')

# Estratto dei risultati aggregati della sola variante diagnostica X.
pub=[];months=[];annual=[]
for row in z.itertuples():
    m,s=row.area,row.scenario
    with np.load(f'sim23x/{m}_nav.npz') as v, np.load(f'sim23x/{m}_ordini.npz') as tr,np.load(f'sim8/{m}_mercato.npz') as ar:
        kk=f'lungo_FULL_{s}_E';V=v[kk];o=tr[kk];mo=ar['mo']
        labs=v['days'][mo[:-1]].astype('datetime64[M]').astype(str)
    with np.load(f'sim3/{m}_nav.npz') as hist:H=hist['lungo_FULL_c1_H'][mo]
    t=np.arange(82);mask=(t>=24)&(t<47)&(H[1:]/H[:-1]<1.1)
    n=np.add.reduceat(np.bincount(o['day'],minlength=len(V)),mo[:-1])
    cost=np.add.reduceat(np.bincount(o['day'],o['fee'],minlength=len(V)),mo[:-1])
    np.testing.assert_allclose(100*(cost/V[mo[:-1]]).sum(),row.costo82)
    returns=100*(V[mo[1:]]/V[mo[:-1]]-1.)
    pub.append(dict(area=m,scenario=s,regola='X',n_forti=row.n_forti,finale=V[-1],ordini82=len(o),euro_o_usd82=cost.sum(),
               costo82=row.costo82,ordini22=n[mask].sum(),euro_o_usd22=cost[mask].sum(),costo22=row.costo22))
    for lab,r in zip(labs,returns):months.append(dict(area=m,scenario=s,mese=lab,X=r))
    for i in range(0,82,12):
        seg=V[mo[i]:mo[min(i+12,82)]+1]
        annual.append(dict(area=m,scenario=s,regola='X',anno=2020+i//12,mesi=min(12,82-i),
            rendimento=100*(seg[-1]/seg[0]-1),massimo_calo=100*(seg/np.maximum.accumulate(seg)-1).min()))
for name,rows in [('costi',pub),('mensili',months),('annuali',annual)]:
    pd.DataFrame(rows).to_csv(w/(name+'.csv'),index=False,float_format='%.10g')
