"""G7F. Scomposizione di esecuzione per lato tra 10% e 1%."""
from capienza import *
def sides():
    s=inspect.getsource(patch)
    extra="""    s=change(s,'double a=med[l]>0','double part=(q>0?fraction:real);double a=med[l]>0')
    s=change(s,'floor(real*med[l])','floor(part*med[l])')
    s=change(s,'floor(real*vol[l])','floor(part*vol[l])')
    s=change(s,'v=fill(j,pos[j]);','v=-fill(j,-pos[j]);')
"""
    s=change(s,"    (P7/'cap.cpp')",extra+"    (P7/'cap.cpp')").replace('cap.cpp','lati.cpp').replace('cap.so','lati.so')
    d=globals().copy();exec(s,d);return d['patch']()
def check(e,y,o,buy,sell):
    inv=inventory(e,y,o)
    assert inv['cash'].min()>=-1e-6
    k,j=o['day'].astype(int),o['id'].astype(int);q=o['qty']
    key=k*e['op'].shape[1]+j;u=np.argsort(key,kind='stable')
    begin=np.r_[True,np.diff(key[u])!=0];z=np.r_[0,np.cumsum(abs(q[u]))]
    used=z[1:]-z[np.maximum.accumulate(np.where(begin,np.arange(len(k)),0))]
    limit=np.floor(np.where(q>0,buy,sell)*np.minimum(e['med'][k,j],e['vol'][k,j]))
    assert (used<=limit[u]).all()
    np.testing.assert_allclose(1.+.0015*abs(q*o['price']),o['fee'],rtol=0,atol=2e-8)
def main():
    factory=sides();panel=[];results=[];matrix={};start=time.time()
    d=pd.read_csv(P7/'capienze_tutte.csv').query("tipo=='entrambi'").set_index(['area','gruppo','ritardo','limite','modello'])
    for m in AREAS:
        e=area(m);mo=e['mo'];orig=load(P7/f'{m}_stress.npz')
        for g in G:
            obj=read(m,g);fast=factory(e,g)[0];inp=getclosurevars(fast).nonlocals['inp'];save={}
            for lag in (1,2):
                sc='c'+str(lag)
                for tag in ['Z','I150','B']:
                    base=dict(area=m,gruppo=g,scenario=sc,modello=tag);x={}
                    j,w,q=obj[tag];inp[13]=np.ascontiguousarray(j,'i');inp[14]=np.ascontiguousarray(w,float)
                    for a,b in [(10,10),(1,10),(10,1),(1,1)]:
                        tok=sc+tag+'_'+str(a)+'_'+str(b);S[tok]=(lag,a/100,15,10)
                        y,o,c=fast(tok,q,b/100);check(e,y,o,a/100,b/100)
                        if a==b:
                            ref=d.loc[(m,g,lag,a,tag)]
                            np.testing.assert_allclose(ref.finale,y[-1],rtol=2.e-10)
                            assert len(o)==ref.eseguiti
                            if g=='FULL':
                                rt=sc+'entrambi'+str(a)+tag;verify(y,o,orig[rt],orig[rt+'o'])
                        if g=='FULL':save[tok]=y;save[tok+'o']=o
                        x[a,b]=100*np.diff(np.log(y))
                        results.append(dict(**base,acquisto=a,vendita=b,**metric(y,mo),eseguiti=len(o),stop_incompleti=c[:,8].sum()))
                    top,low,u,v=x[10,10],x[1,1],x[1,10],x[10,1]
                    buy=.5*(top-u+v-low);sell=.5*(top-v+u-low)
                    np.testing.assert_allclose(top-low,buy+sell,atol=1.e-10)
                    effects=dict(acquisto=buy,vendita=sell,totale=top-low,differenza=buy-sell,interazione=top-u-v+low)
                    for lab,val in effects.items():
                        if g=='FULL':matrix[m,sc,tag+'_'+lab]=100*np.add.reduceat(val,mo[:-1])
                        for p in ['intero','triennio','ord22','forti','altri69']:
                            z=val[np.repeat(MASK[p],np.diff(mo))];top3=np.sort(z[z>0])[-3:].sum()
                            panel.append(dict(**base,periodo=p,lato=lab,perdita_log=z.sum(),senza3=z.sum()-top3))
            if g=='FULL':np.savez_compressed(P7/f'{m}_lati.npz',**save)
            if g in ['FULL','15B']:print(m,g,round(time.time()-start,1),flush=True)
    a=out(panel,'lati_tutti',True);d=out(results,'incroci_tutti',True)
    out(d[d.gruppo=='FULL'],'incroci');out(a[(a.gruppo=='FULL')&((a.periodo=='intero')|(a.area=='TR'))],'lati')
    out(a[(a.gruppo!='FULL')&(a.periodo=='intero')].groupby(['area','scenario','modello','lato'],as_index=False).agg(perdita_med=('perdita_log','median'),perdite=('perdita_log',lambda x:(x>0).sum()),perdite_senza3=('senza3',lambda x:(x>0).sum())),'lati_meta')
    confidence(matrix,'bande_lati')
if __name__=='__main__':main()
