"""Esame diagnostico dopo i risultati. Toglie un solo episodio per volta a DIRETTA."""
from simula30 import *
from itertools import groupby
def valori(v,years):
    return np.array([100*((v[-1]/v[0])**(1/years)-1),100*(np.min(v/np.maximum.accumulate(v))-1),v[-1]])
def area(m):
    with np.load(q23/'distanze/FULL_I.npz') as dist:conto.carica(m)['dist']=dist[m]
    with np.load(od/f'seg_FULL_{m}.npz') as ar:z=dict(ar)
    mo=z['mo'];st,end=mo[[48,82]]
    days=pd.DatetimeIndex(z['dates']);years=(days[end]-days[st]).days/365.2425
    book,flags,_=segnali(z,bank[m],end)
    full=book['DIRETTA'];rows=[]
    with np.load(od/f'run_FULL_{m}.npz') as ar:
        vs=ar['v'][15]
        for j,k in enumerate(bits):
            alternative=book[grid[15-2**j]]
            active=np.flatnonzero(flags[st:end,j])+st
            spans=np.split(active,np.flatnonzero(np.diff(active)>1)+1) if j!=2 else [[i] for i in active]
            for span in spans:
                if not len(span):continue
                a,b=span[0],span[-1]+1
                test=tuple(x.copy() for x in full)
                for x,y in zip(test,alternative):x[a:b]=y[a:b]
                for si,sc in enumerate(scenes[:2]):
                    v,f,limit,er=conto30(m,test,st,end,sc)
                    v0=vs[si];f0=ar['DIRETTA_'+sc]
                    same(v[:a-st+1+si],v0[:a-st+1+si])
                    same(f[f['day']<a+si],f0[f0['day']<a+si])
                    d=valori(v0,years)-valori(v,years)
                    delta0=min(end,b+si)-st
                    delta1=min(end,b+si+5)-st
                    early=100*(v0[delta0]-v[delta0])/v0[a-st+si]
                    later=100*(v0[delta1]-v[delta1])/v0[a-st+si]
                    rows.append([m,k,sc,str(days[a])[:10],str(days[b-1])[:10],b-a,int(not np.array_equal(f0,f)),early,later,*d])
    return rows
if __name__=='__main__':
    setup_market()
    bank={m:ca.prices(m)[:3] for m in M}
    with mp.get_context('fork').Pool(3) as pool:
        rows=sum(pool.map(area,M),[])
    a=pd.DataFrame(rows,columns='area azione scenario inizio fine durata cambiato effetto_breve dopo5 dCAGR dmaxDD saldo'.split())
    a.to_csv(od/'omissioni.csv',index=False,float_format='%.10g')
    rec=[]
    for (m,k,sc),x in a.groupby(['area','azione','scenario']):
        rec.append([m,k,sc,len(x),x.cambiato.sum(),(x.effetto_breve>1.e-8).sum(),(x.effetto_breve< -1.e-8).sum(),
          (x.dopo5>1.e-8).sum(),(x.dopo5< -1.e-8).sum(),(x.dmaxDD>1.e-8).sum(),(x.dmaxDD< -1.e-8).sum(),x.dCAGR.min(),x.dCAGR.max()])
    b=pd.DataFrame(rec,columns='area azione scenario episodi ordini_diversi favorevoli contrari favorevoli5 contrari5 miglioraDD peggioraDD minCAGR maxCAGR'.split())
    b.to_csv(root/'W30/omissioni.csv',index=False,float_format='%.10g')
    print('Omissioni con prefisso invariato',len(a))
