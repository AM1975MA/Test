"""Togliere un singolo veto lasciando invariato ogni altro segnale. Solo diagnosi."""
from motore32 import *
from supplemento import ricette
from lettura32 import unione,metrics,save,nomi as elenco
def esame(m):
    z,d,fer,state,dist=setup('FULL',m)
    days=pd.DatetimeIndex(z['dates']);end=len(days)-1
    book,aux=proposte(z,d,fer,state,dist,end)
    book.update(ricette(z,d,fer,state,dist,end)[0])
    u=unione('FULL',m);v=u['v0']
    def calc(y):
        r=metrics(y[None,:],days)
        return np.array([r[k][0] for k in ['CAGR','maxDD']])
    def ref(k):return calc(v[elenco.index(k)])
    emit=[]
    for k,b in [('MERCATO','TEMPI'),('E0','TEMPI'),('MODELLO','TEMPI'),('ST_MERCATO','STOP_STRETTO'),('ST_MODELLO','STOP_STRETTO'),('BP_MERCATO','BP'),('ME_SINGOLA','SINGOLA')]:
        pl=book[k];bw=book[b][1];mask=pl[1][:-1].sum(1)<bw[:-1].sum(1)-1.e-10
        a=np.flatnonzero(mask&~np.r_[False,mask[:-1]]);r=np.flatnonzero(mask&~np.r_[mask[1:],False])+1
        for i,j in zip(a,r):
            w=pl[1].copy();w[i:j]=bw[i:j]
            y,f,lim,er,_=run(m,k,(pl[0],w,*pl[2:]),0,end,'vigilia',aux)
            np.testing.assert_array_equal(y[:i+1],v[elenco.index(k),:i+1])
            delta=ref(k)-calc(y);without=calc(y)-ref('BP');on=calc(y)-ref(b)
            t=min(j+1,end);raw=v[elenco.index(b)]
            emit.append([m,k,b,days[i].date(),days[j-1].date(),j-i,100*(raw[t]/raw[i]-1),*delta,*without,*on])
    return emit
if __name__=='__main__':
    mot.s.setup_market()
    rows=sum([esame(m) for m in aree],[])
    save('esclusioni',pd.DataFrame(rows,columns='area metodo base inizio fine sedute esito_base effetto_CAGR effetto_DD senza_CAGR_BP senza_DD_BP senza_CAGR_base senza_DD_base'.split()))
    print(len(rows))
