from prova import *
def main():
    m='TR';e=area(m);g='FULL';h=load(D/'TR_full.npz')
    out=[];place=[];vol=[]
    for sc in ['c1','c2']:
        for k in ['G6B','K','RQ','RQK','FK','F','G9']:
            y=h[sc+k];o=h[sc+k+'o'];n=e['op'].shape[1]
            d=o['day'].astype(int);j=o['id'].astype(int)
            ids,ix=np.unique(d*n+j,return_inverse=True)
            dt=ids//n;i=ids%n
            v=np.bincount(ix,weights=abs(o['qty']));eu=np.bincount(ix,weights=abs(o['qty']*o['price']))
            md=v>np.floor(.01*e['med'][dt,i]);vd=v>np.floor(.01*e['vol'][dt,i])
            vol.append(dict(sc=sc,mod=k,eseguiti=len(o),spese=o['fee'].sum(),somma_spese_pb=1e4*(o['fee']/y[d]).sum(),nominale=eu.sum(),strumento_seduta=len(eu),oltre=(md|vd).sum(),nota_pct=100*eu[md].sum()/eu.sum(),solo_finale_pct=100*eu[vd&~md].sum()/eu.sum(),oltre_pct=100*eu[md|vd].sum()/eu.sum()))
    csv(vol,'volumi')
    for flag in [False,True]:
        fn,t,a,q,B=prepare(e,g,factory(flag))
        for sc in ['c1','c2','v1','v2']:
            z=h['FULL'+sc+'G6B']
            for label in ['RQ','F']:
                k=label+('K' if flag else '');sg=t[label]
                y,o,c,err=fn(sc,np.r_[False,sg[:-1]],py=True)
                x=monthly(y,e['mo'])
                if not flag:verify(y,o,h[sc+'p'+k],h[sc+'p'+k+'o'])
                place.append(dict(sc=sc,mod=k,saldo=y[-1],r22=perf(x[M22]),r47=perf(x[M47]),r13=perf(x[M13]),d13_rel=perf((x-z)[M13]),**score(x,z)))
                for i in np.flatnonzero(sg):
                    s=sg.copy();s[i]=False
                    y,o,c,err=fn(sc,s)
                    x=monthly(y,e['mo'])
                    out.append(dict(sc=sc,mod=k,piano=e['days'][a['h'][i]],attuato=int(i in h[sc+k+'i']),saldo_senza=y[-1],r22_senza=perf(x[M22]),r47_senza=perf(x[M47]),d13_rel_senza=perf((x-z)[M13]),d_saldo_rel_senza=perf(x-z),euro_attribuiti=h[sc+k][-1]-y[-1],**score(x,z)))
    csv(out,'omissioni');csv(place,'placebo')
    d=pd.read_csv(D/'parti.csv');rows=[]
    for (m,sc),group in d.groupby(['area','sc']):
        w=group.groupby('mod')
        for k,r in w:
            rows.append(dict(area=m,sc=sc,mod=k,r22_positivi=(r.r22>0).sum(),r22_mediano=r.r22.median(),migliori_22_47=((r.d22>1e-8)&(r.d47>1e-8)).sum(),migliori_22_47_saldo=((r.d22>1e-8)&(r.d47>1e-8)&(r.delta_saldo_pct>1e-8)).sum()))
    csv(rows,'livelli')
if __name__=='__main__':main()
