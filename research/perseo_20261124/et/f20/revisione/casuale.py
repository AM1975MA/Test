"""Media e dispersione esatte per assegnazioni di durata senza rimpiazzo."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
from pathlib import Path
import numpy as np
import csv,sys
assert __debug__

def momenti(payout,w,anno):
    # La matrice contiene l'esito di ogni evento i assegnandogli la durata dell'evento j.
    n=len(payout)
    mean=var=0.
    for year in np.unique(anno):
        a=(anno==year)
        M=payout[a][:,w[a]]
        m=len(M)
        assert M.shape==(m,m)
        mean+=M.sum()/m
        # Varianza della somma degli elementi di una permutazione casuale.
        if m>=2:
            C=M-M.mean(axis=0,keepdims=True)
            C-=C.mean(axis=1,keepdims=True)
            var+=np.square(C).sum()/(m-1)
    return mean/n,np.sqrt(var)/n

def esempi():
    from itertools import permutations
    A=np.array([[0,1,1,3],[0,-1,2,4],[0,-2,-1,-1],[0,2,0,2]],float)
    for act in [[0,0,1,2],[0,1,2,3],[1,1,1,1]]:
        target=np.array([A[np.arange(4),p].mean() for p in permutations(act)])
        m,s=momenti(A,np.array(act),np.ones(4))
        np.testing.assert_allclose((m,s),(target.mean(),target.std()),atol=1.e-14)

def visione(m,groups=None):
    rows=[]
    with np.load(f'sim8/{m}_mercato.npz') as d:
        days=d['days'];mo=d['mo']
    month0=np.datetime64('2020-01')
    cal=(days.astype('datetime64[M]')-month0).astype(int)
    assert np.array_equal(cal[mo],np.arange(83))
    with np.load(f'sim20/{m}_azioni.npz') as u,np.load(f'sim20/{m}_rami.npz') as v,np.load(f'sim3/{m}_nav.npz') as h:
        for key in v.files:
            periodo,g,sc,rule=key.split('_')
            assert rule=='P' and periodo=='lungo'
            if groups and g not in groups:continue
            base=h[f'lungo_{g}_c1_H'][mo]
            strong=(base[1:]/base[:-1]>=1.1)
            z=u[key];mat=v[key];k=z[:,1].astype(int)
            t=cal[k];lag=int(sc[-1])
            with np.load(f'sim20/{m}_{g}_c{lag}_fit.npz') as f:
                # Ricostruzione delle date con almeno otto previsioni concluse.
                zi=f['z'];dates=zi[:,1].astype(int)
                allmature=np.searchsorted(dates,mo-15,side='right')
                pred=dates[allmature[cal[dates-lag]]>=12]
                avail=mo[cal[k-lag]]
                ok=np.searchsorted(pred,avail-15,side='right')>=8
                np.testing.assert_array_equal(ok,f['count'][cal[k-lag],1]>=8)
            w=np.fromiter(([0,1,3,5].index(int(x)) for x in z[:,-1]),dtype=int)
            assert not w[~ok].any()
            vals=(mat[:,:,0]-mat[:,:1,0])/z[:,4:5]*1.e4
            yr=days[k].astype('datetime64[Y]').astype(int)
            cases=dict(totale=t>=0,ord22=(t>=24)&(t<=46)&~strong[t],ord44=(t<=46)&~strong[t],
                       forti=strong[t],dal24=t>=48,fino23=t<48,senza26=t<72)
            valid=k+10<len(days)
            disjoint=np.zeros_like(valid)
            j=0
            while j<len(k) and valid[j]:
                disjoint[j]=True
                j=np.searchsorted(k,k[j]+10)
            for tag,mask in cases.items():
                for no_overlap,keep in enumerate((valid,disjoint)):
                    j=np.flatnonzero(mask&keep)
                    if not len(j):continue
                    gain=vals[j,w[j]]
                    dollars=(mat[j,0,1]-mat[j,w[j],1])/z[j,4]*1.e4
                    fixed,std=mem=momenti(vals[j],w[j],np.where(ok[j],yr[j],-1))
                    loose,std2=momenti(vals[j],w[j],yr[j])
                    if np.all(ok[j]):np.testing.assert_equal(mem,(loose,std2))
                    rows.append(dict(area=m,gruppo=g,scenario=sc,periodo=tag,distanti=no_overlap,
                        eventi=len(j),mobilitabili=int(ok[j].sum()),rinvii=int((w[j]>0).sum()),
                        media=gain.mean(),commissioni=dollars.mean(),vs_immediato_Z=(gain-vals[j,-1]).mean(),
                        casuale=fixed,dispersione=std,scelta=gain.mean()-fixed,
                        casuale_esteso=loose,dispersione_estesa=std2,scelta_estesa=gain.mean()-loose))
    return rows

def compare(rows,paths):
    ref={}
    def key(r):return tuple(str(r[k]) for k in ('area','gruppo','scenario','periodo','distanti'))
    for src in paths:
        with open(src,newline='') as f:
            for r in csv.DictReader(f):
                if r['origine']=='conto' and r['regola']=='P':
                    assert key(r) not in ref
                    ref[key(r)]=r
    checks=[]
    for r in rows:
        other=ref.pop(key(r))
        for k in ('eventi','mobilitabili','rinvii'):
            assert int(other[k])==r[k],(r,k)
        for k in ('media','commissioni','vs_immediato_Z','casuale','scelta'):
            x=abs(float(other[k])-r[k])
            assert x<1e-6,(r,k,x)
            checks.append(x)
    assert not ref
    print(len(checks),'valori in punti base. Scarto massimo',max(checks),flush=True)

if __name__=='__main__':
    esempi()
    args=sys.argv[1:]
    markets=[x for x in args if x!='--riscontro'] or ['TR','USA','EU']
    assert all(x in ('TR','USA','EU') for x in markets)
    rows=[]
    for m in markets:
        rows.extend(visione(m));print(m,len(rows),flush=True)
    if markets==['TR','USA','EU']:
        if '--riscontro' in args:compare(rows,['f20/risultati/decisioni.csv','sim20/decisioni_panieri.csv'])
        with open(Path(__file__).with_name('casuale.csv'),'w',newline='') as f:
            names=rows[0].keys();w=csv.DictWriter(f,names);w.writeheader()
            for r in rows:
                if r['gruppo']=='FULL':
                    w.writerow({k:f'{v:.11g}' if isinstance(v,float) else v for k,v in r.items()})
