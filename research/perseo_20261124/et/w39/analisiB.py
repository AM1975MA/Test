"""Controlli aggiuntivi W39B e confronto a uguale disponibilità."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
P=Path(__file__).resolve().parent
Q=P/'privato'
def save(k,v):pd.DataFrame(v).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def load(q):return pd.read_csv(Q/(q+'.csv.gz'))
def priv(k,v):v.to_csv(Q/(k+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
def metric(v,d):
    g=100*np.expm1(np.log(v[...,-1]/v[...,0])*365.2425/(d[-1]-d[0]).days)
    dd=100*np.expm1((np.log(v)-np.maximum.accumulate(np.log(v),axis=-1)).min(-1))
    r=np.diff(v,axis=-1)/v[...,:-1]
    sor=r.mean(-1)*np.sqrt(252)/np.sqrt((np.minimum(0.,r)**2).mean(-1))
    return np.stack([g,dd,-g/dd,sor],axis=-1)

meas=['CAGR','maxDD','Calmar','Sortino']
eps=1.e-9
ix=['area','gruppo','scenario','metodo']

def summary(z):
    h=z.drop(index='FULL');d=h[['Calmar','Sortino']].to_numpy()
    up=(d>eps).all(1);down=(d< -eps).all(1);eq=(np.abs(d)<=eps).all(1)
    return [*z.loc['FULL'],*h.median(),up.sum(),down.sum(),eq.sum(),30-up.sum()-down.sum()-eq.sum()]

cols=[*meas,*['med_'+k for k in meas],'entrambi','peggio','pari','discordi']

a=load('universi');b=load('universiB');c=load('affiancato')
a0=a.set_index(ix)
dupes=c[c.metodo.isin(['STATO','COMUNE','SOGLIA20'])].set_index(ix)
assert len(dupes)==279 and np.array_equal(a0.loc[dupes.index].impronta,dupes.impronta)
grid=pd.read_csv(P/'configurazioniB.csv').values
starts=pd.read_csv(P/'avvio.csv');clocks=[]
for (m,g),x in b.groupby(['area','gruppo']):
    with np.load(Q/f'run_{g}_{m}.npz') as ar,np.load(Q/f'rami_{g}_{m}.npz') as s,np.load(Q/f'pari_{g}_{m}.npz') as t:
        days=pd.DatetimeIndex(ar['dates']);mo=ar['mo']
        st=starts[(starts.area==m)&(starts.gruppo==g)].iloc[0]
        clocks.append([m,g,*[str(days[st[k]].date()) for k in ['assente','detenuto','comune']]])
        np.testing.assert_allclose(metric(s['v'],days),x[meas],atol=2.e-8,rtol=0.)
        scores=s['score'];picks=s['scelte']
        for j,k in enumerate([10,5]):
            ii=np.flatnonzero(grid[:,5]==k)
            np.testing.assert_equal(ii[scores[:,ii].argmax(1)],picks[j])
        assert (mo[25:-1]-s['last'][25:]>=18).all()
        w=c[(c.area==m)&(c.gruppo==g)]
        np.testing.assert_equal(t['nomi'],w.metodo.values)
        np.testing.assert_allclose(metric(t['v'],days),w[meas],atol=2.e-8,rtol=0.)
        lim=t['lim'];ff=t['ordini']
        for j,v in enumerate(t['v']):
            assert hashlib.sha256(v.tobytes()+ff[lim[j]:lim[j+1]].tobytes()).hexdigest()==w.iloc[j].impronta
save('prime_date',pd.DataFrame(clocks,columns='area gruppo assente detenuto comune'.split()))
z=pd.concat([a,b,c[c.metodo.isin(['PARI','PARI20'])]])
assert not z.duplicated(ix).any()
save('cataloghiB',z[(z.gruppo=='FULL')&z.metodo.isin(['NUOVI','DETENUTI','SOLO_E','NUOVI_R','DETENUTI_R','PARI','PARI20','soloE_1','attiva_0','attiva_1'])].drop(columns='impronta'))
ref=pd.read_csv(Q/'controllo_omissioniB.csv').set_index(['area','gruppo','metodo'])
matched=a0.xs('cap_rit',level='scenario').loc[ref.index]
np.testing.assert_equal(matched.impronta.values,ref.impronta.values)
ev=load('omissioniB')
base=matched.loc[pd.MultiIndex.from_frame(ev[['area','gruppo','metodo']])]
for k in meas:np.testing.assert_allclose(ev[k]+ev['contributo_'+k],base[k],atol=2.e-8,rtol=0.)
rows=[]
for (m,sc),x in z.groupby(['area','scenario']):
    tab={k:t.set_index('gruppo')[meas] for k,t in x.groupby('metodo')}
    tests=[(u,v) for u in ['NUOVI','DETENUTI','SOLO_E'] for v in ['BP','RELATIVA','STATO']]+[('NUOVI','SOLO_E')]
    if sc=='cap_rit':
        tests+=[(u,v) for u in ['NUOVI_R','DETENUTI_R','soloE_1'] for v in ['attiva_0','attiva_1','RELATIVA']]
        tests+=[('STATO','PARI'),('SOGLIA20','PARI20'),('PARI','COMUNE'),('NUOVI_R','soloE_1')]
    for u,v in tests:rows.append([m,sc,u,v,*summary(tab[u]-tab[v])])
save('panieriB',pd.DataFrame(rows,columns=['area','scenario','metodo','base',*cols]))
# Guadagni presenti già nel confronto completo, che resistono a ciascuna singola rimozione.
events=pd.concat([load('omissioni'),ev])
surv=[]
for (m,g),t in a[a.scenario=='cap_rit'].groupby(['area','gruppo']):
    f=t.set_index('metodo')
    for k in ['STATO','SOGLIA20','SOLO_E']:
        init=f.loc[k,['Calmar','Sortino']]-f.loc['RELATIVA',['Calmar','Sortino']]
        tmp=events[(events.area==m)&(events.gruppo==g)&(events.metodo==k)]
        for lev in ['revisione','mese']:
            y=tmp[tmp.livello==lev]
            robust=bool((init>eps).all() and len(y)>0 and (y[['vsRel_Calmar','vsRel_Sortino']].min()>eps).all())
            surv.append([m,g,k,lev,len(y),int((init>eps).all()),int(robust),y.vsRel_Calmar.min(),y.vsRel_Sortino.min()])
v=pd.DataFrame(surv,columns='area gruppo metodo livello n migliori resistono minimo_Calmar minimo_Sortino'.split())
priv('resistenza',v)
save('resistenza',v[v.gruppo!='FULL'].groupby(['area','metodo','livello'])[['n','migliori','resistono']].sum().reset_index())
print('W39B',len(b),'conti. Calibrazione a pari disponibilità',len(c),'conti. Omissioni SOLO_E',len(ev),ref.replay.sum(),'ricalcoli')
