"""Esiti appaiati, attesa iniziale e sensibilità numerica. Nessuna selezione di nuove regole."""
from pathlib import Path
import numpy as np,pandas as pd,sys
U,W,S,T,O=map(Path,sys.argv[1:6]);O.mkdir(exist_ok=True,parents=True)
def save(x,k):pd.DataFrame(x).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
paired=[];gates=[];check=[];gclose=[];near=[]
for m in ['TR','USA','EU']:
    q=pd.read_csv(U/f'{m}_ranking.csv')
    ctrl=pd.read_csv(U/f'{m}_scelte.csv')
    for g,sub in q.groupby('gruppo'):
        a=sub.pivot(index='t',columns='modello',values='coppia')
        for k in ('A','B','V','D','X','M','Y'):
            bb=a[[k,'R']].dropna()
            paired.append(dict(area=m,gruppo=g,modello=k,mesi=len(bb),media_R=bb.R.mean(),media_nuova=bb[k].mean(),delta=(bb[k]-bb.R).mean(),
                             vittorie=(bb[k]>bb.R+1e-10).sum(),pari=((bb[k]-bb.R).abs()<=1e-10).sum(),forti_R=(bb.R>=10).sum(),forti=(bb[k]>=10).sum()))
        q1=sub[sub.modello=='M'].merge(ctrl.query("gruppo==@g")[['t','nvalidi']],on='t')
        for label,seg in [('attesa',q1.nvalidi<6),('bloccato',(q1.nvalidi>=6)&(q1.attivo==0)),('ammesso',q1.attivo==1)]:
            v=q1[seg];gates.append(dict(area=m,gruppo=g,stato=label,revisioni=len(v),n=v.IC.count(),n_coppia=v.coppia.count(),IC=v.IC.mean(),coppia=v.coppia.mean()))
    with np.load(W/f'{m}_pesi.npz') as z:
        for key in z.files:
            if key.endswith('_ranking'):
                val=z[key];ok=(val[:,5]>0)&(np.min(val[:,6:8],1)<=1e-12)
                for row in val[ok]:
                    near.append(dict(area=m,gruppo=key.split('_')[0],t=int(row[0]),voto=min(row[6:])))
    for tag in ('principale','supplemento'):
        x=pd.read_csv(O/f'verifica_extra_{m}.csv') if tag=='supplemento' else pd.read_csv(Path(__file__).parent/'verifica_conto'/f'conti_{m}.csv')
        check.append(dict(area=m,prova=tag,conti=x.conti.sum(),saldi=x.saldi.sum(),ordini=x.ordini.sum(),scarto=x['scarto' if tag=='supplemento' else 'errore_max'].max()))
    with np.load(U/f'{m}_piani.npz') as pl, np.load(U/f'{m}_nav.npz') as nav:
        d=pd.DatetimeIndex(nav['days']);mo=np.flatnonzero(~d.to_period('M').duplicated())
        for k in ('Q','T'):
            v=pl['FULL_'+k+'_q'][:,1]
            for t,(a,b) in enumerate(zip(mo,mo[1:])):
                j=pl['FULL_R_q'][a,1]
                changed=np.flatnonzero(v[a:b]!=j)
                if len(changed):
                    y=nav['lungo_FULL_c1_'+k]
                    gclose.append(dict(area=m,regola=k,t=t,mese=str(d[a])[:7],prima=str(d[a+changed[0]])[:10],giorni=len(changed),peso_iniziale=j,peso_finale=v[b-1],rendimento=100*(y[b]/y[a]-1)))
assert all(r['area']=='USA' and r['gruppo'] in ['09B','14A'] for r in near)
save(paired,'coppie_comuni');save(gates,'filtro');save(check,'riscontro');save(gclose,'rientri')
if near:save(near,'parita_autonomo')
rows=[]
for a,b in [(U,S),(W,T)]:
    f=lambda p:pd.read_csv(p/'USA_esiti.csv').set_index('chiave')
    y=f(b);x=f(a).loc[y.index]
    assert set(y.gruppo)=={'09B','14A'}
    out=y[['gruppo','scenario','regola']].copy()
    for col in ('finale','CAGR','MaxDD','ordini'):out['delta_'+col]=y[col]-x[col]
    rows.append(out)
save(pd.concat(rows),'sensibilita')
