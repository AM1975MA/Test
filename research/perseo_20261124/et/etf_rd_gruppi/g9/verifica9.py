"""Riscontro indipendente dalle curve principali e controllo aritmetico dei costi."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path('g9priv');v=Path('g9');rows=[]
with np.load('sim8/TR_mercato.npz') as env,np.load('sim3/TR_nav.npz') as q:
    z=q['lungo_FULL_c1_H'][env['mo']];f=z[1:]/z[:-1]>=1.1-1.e-12
ord22=(np.arange(82)>=24)&(np.arange(82)<47)&~f
assert ord22.sum()==22 and f.sum()==13
d=pd.read_csv(v/'conti.csv');g=pd.read_csv(v/'coda.csv')
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as env:mo=env['mo'];dates=env['days']
    for src,file in [(d,'conto'),(g,'percorsi_coda')]:
        errors=[];n=0
        with np.load(p/f'{m}_{file}.npz') as path:
            for a in src[src.area==m].itertuples():
                key=a.scenario+a.modello
                if key not in path:continue
                y=path[key];o=path[key+'o']
                assert np.isfinite(y).all() and len(y)==mo[-1]+1 and min(y)>0 and y[0]==10000
                dd=y/np.maximum.accumulate(y)-1
                age=np.zeros(len(y),int)
                for i in range(1,len(y)):
                    if dd[i]<0:age[i]=age[i-1]+1
                assert (age[mo[24]+1:mo[60]+1]>=63).sum()==a.stallo
                gross=y[mo[1:]]/y[mo[:-1]]
                vals=[y[-1],100*dd.min()]+[100*(np.prod(r)-1) for r in [gross,gross[:48],gross[24:60],gross[ord22],gross[f],gross[~f]]]
                ref=[a.finale,a.calo,a.intero,a.prima24,a.triennio,a.ord22,a.forti,a.altri69]
                if file=='conto':
                    assert len(o)==a.ordini
                    vals.append(o['fee'].sum());ref.append(a.spese)
                errors.extend(np.abs(np.array(vals)-ref));n+=1
        assert n==(54 if file=='conto' else 12) and max(errors)<1.e-6
        rows.append(dict(area=m,tabella=file,percorsi=n,scarto_max=max(errors)))
    for group in ['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']:
        with np.load(p/f'{m}_{group}_costi.npz') as a,np.load(p/f'{m}_{group}_stime.npz') as b:
            h=a['h'];ok=a['ok'];mat=a['mat'];u=b['pre'];sel=np.isfinite(u[:,0])
            assert np.array_equal(ok,h+23<len(dates))
            np.testing.assert_array_equal(np.isfinite(mat).all((1,2)),ok)
            mature=(h[:,None]+23<h[None,:]).sum(0)
            assert (mature[sel]>=16).all()
            assert np.all((u[sel,2]>=0)&(u[sel,2]<=1))
            assert np.all(u[sel][:,[0,1,4]]>=0)
            np.testing.assert_allclose(mat[:,:,0],mat[:,:,1]-mat[:,:,2]-mat[:,:,3],rtol=0,atol=1.e-9)
            np.testing.assert_allclose(np.where(mat[ok,:,4]>=.1,np.maximum(-mat[ok,:,0],0),0),mat[ok,:,3])
            assert np.array_equal(b['F']>0,(b['G9']>0)&(b['RQ']>0))
            assert not ((b['G9']>0)&(b['S']<=0)).any()
            for i in np.flatnonzero(sel):
                score=b['vero'][h+23<h[i]].mean(0)
                np.testing.assert_allclose(score,b['base'][i])
pd.DataFrame(rows).to_csv(v/'verifica.csv',index=False,float_format='%.10g')
print(sum(x['percorsi'] for x in rows),max(x['scarto_max'] for x in rows))
