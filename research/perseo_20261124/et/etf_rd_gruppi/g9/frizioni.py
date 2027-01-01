"""Restituzione figurativa delle spese nei rendimenti a esposizioni invariate."""
from esiti import *
def main():
    configure();t=pd.read_csv(V9/'conti.csv').set_index(['area','scenario','modello']);rows=[]
    for m in AREAS:
        book=load(P9/f'{m}_conto.npz')
        with np.load(f'sim8/{m}_mercato.npz') as env:mo=env['mo'];days=env['days']
        for sc in SC:
            masks={p:np.repeat(MASK[p],np.diff(mo)) for p in ['intero','triennio','ord22','forti']}
            if m=='TR' and sc in ['c1','c2']:
                age=times(book[sc+'Z'])[1];end=np.argmax(age[mo[24]+1:mo[60]+1])+mo[24]+1;start=end-age[end]
                assert str(days[start])[:10]=='2022-04-21'
                masks['sotto_Z']=(np.arange(len(days)-1)>=start)&(np.arange(len(days)-1)<end)
            for tag in ['Z','RQ','G9','F']:
                y=book[sc+tag];o=book[sc+tag+'o'];k=o['day'].astype(int);cost=o['fee']
                np.testing.assert_allclose(cost,1+abs(o['qty']*o['price'])*S[sc][2]*.0001,rtol=0,atol=1.e-9)
                paid=np.bincount(k,weights=cost,minlength=len(y)-1);fixed=np.bincount(k,minlength=len(y)-1)
                v=t.loc[(m,sc,tag)]
                assert fixed.sum()==v.ordini and np.isclose(paid.sum(),v.spese)
                r=y[1:]/y[:-1];ret=np.stack([r,r+fixed/y[:-1],r+paid/y[:-1]])
                nav=np.c_[np.ones(3),np.cumprod(ret,axis=1)]*1.e4
                np.testing.assert_allclose(nav[0],y,rtol=1.e-10)
                stall=[metric(a,mo)['stallo'] for a in nav]
                assert stall[0]==v.stallo
                for p,sel in masks.items():
                    rr=100*(np.prod(ret[:,sel],axis=1)-1)
                    if p!='sotto_Z':assert np.isclose(rr[0],v[p])
                    rows.append(dict(area=m,scenario=sc,modello=tag,periodo=p,netto=rr[0],senza_fisso=rr[1],senza_oneri=rr[2],
                                  impatto_pp=rr[2]-rr[0],eseguiti=fixed[sel].sum(),oneri=paid[sel].sum(),stallo_3anni=stall[0],
                                  stallo_3anni_senza_fisso=stall[1],stallo_3anni_senza_oneri=stall[2]))
    df=tab(rows,'frizioni_tutte',True);tab(df[(df.area=='TR')|(df.scenario=='c1')],'frizioni')
if __name__=='__main__':main()
