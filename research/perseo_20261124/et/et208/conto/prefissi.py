"""Verifica di portafoglio. Le decisioni sono i piani da selettore.py, verificati separatamente."""
import motore as m
from motore import *
D=Path('et208/conto')
cases={}
src=np.load('et208/piani.npz')
for name in ['ML0','NE1']:
    for rep in [0,71,171,271]:
        z=src[name];z=z[z[:,0]==rep]
        cases[name,rep]=(z[:,1],z[:,2:4],dict(confirm=z[:,4].astype(bool),ramo='P'))
rows=[]
# Esito pieno e controllo dei dati di apertura. Nessun campo delle stesse sedute
# è letto per ranking, conferma o freno.
scenarios=['base','insieme','stress']
refs={(id,sc):run(ix,pair,scenario=sc,**kwargs) for id,(ix,pair,kwargs) in cases.items() for sc in scenarios}
full=brake('P')
def masked(a,k,poison,constant=None):
    if not poison:return a[:k].copy()
    b=a.copy()
    if constant is not None:b[k:]=constant
    elif a.dtype.kind=='f':b[k:]=9987.
    elif a.dtype.kind=='b':b[k:]=~a[k:]
    elif a.dtype.kind=='u':b[k:]=0
    return b
for dt in sorted(set([dates[max(j,2)] for j in np.flatnonzero(~dates.year.duplicated())]+[pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30')])):
    k=dates.searchsorted(dt,side='right');assert dates[k-1]<=dt
    for poison in [False,True]:
        m.n=n if poison else k
        m.mo=mo[mo<m.n]
        m.q={j:masked(a,k,poison,1 if j in ['g','O'] else 0 if j=='gap' else None) if a.shape[0]==n else a for j,a in q.items()}
        for name in ['mark','pc','lo','cl','ok','vol','obs','div','limits','threshold']:
            setattr(m,name,masked(globals()[name],k,poison))
        m.book=make_book()
        m.lr=masked(lr,k+offset,poison);m.l=masked(l,k+offset,poison)
        m.mom=masked(mom,k+offset-1,poison)
        pre=masked(full,k,poison,.12)
        m.brake=lambda ramo:pre
        for id,(ix,pair,kw) in cases.items():
            for sc in scenarios:
                y=ix<k-1
                args=dict(kw)
                if poison:
                    y[:]=True
                    pair=pair.copy();pair[ix>=k]=[1,2]
                args['confirm']=args['confirm'][y]
                _,v,ff=run(ix[y],pair[y],scenario=sc,**args)
                _,v0,f0=refs[id,sc]
                f0=f0[f0['day']<k-1];ff=ff[ff['day']<k-1]
                np.testing.assert_array_equal(f0,ff)
                np.testing.assert_allclose(v0[:k],v[:k],atol=1.e-7,rtol=0.)
                rows.append([*id,sc,'alterazione' if poison else 'prefisso',dates[k-1],len(ff),np.max(abs(v0[:k]-v[:k]))])
        print(dt,poison,len(rows),flush=True)
pd.DataFrame(rows,columns='regola paniere scenario test fino_a eseguiti errore_nav'.split()).to_csv(D/'controllo_conto.csv',index=False)
