"""Sottocataloghi complementari. Controlli di cassa, ordini e costi per ogni conto."""
from prove import *
def subs(m):
    e=area(m)
    rows=[]
    for g in G[1:]:
        run,ids,w,q=sim(e,g)
        qs,r=test(e,ids,w,q)
        mat={}
        for sc in SC:
            for k in A+C:
                y,o=run(sc,qs[k],audit=True)
                if k=='Z' and sc[0]!='v':
                    tok=key(g,sc,'Z')
                    verify(y,o,e['ref'][tok],e['orders'][tok])
                mat[sc+k]=y;mat[sc+k+'o']=o
                rows.append(summary(e,sc,g,k,y,o,mat[sc+'Z']))
        for k in A+C:mat[k+'_q']=qs[k]
        np.savez_compressed(PR/'meta'/(m+'_'+g+'.npz'),**mat)
        print(m,g,len(rows),flush=True)
    save(rows,m+'_meta',True)
def totals():
    f=pd.concat(pd.read_csv(PR/(a+'_meta.csv')) for a in AREAS)
    assert len(f)==3240
    res=[]
    for (a,sc,k),p in f.groupby(['area','sc','mod']):
        assert len(p)==30
        if k=='Z':continue
        two=p.sort_values('gruppo').congiunto.to_numpy().reshape(-1,2).all(1)
        res.append(dict(area=a,sc=sc,mod=k,meglio47=(p.d47>1.e-8).sum(),salvi13=(p.d13>=-1.e-8).sum(),
              entrambi=p.congiunto.sum(),coppie=two.sum(),tutti_picchi_e47=p.strettamente.sum(),
              meglio_senza3=(p.d47_senza3>1.e-8).sum(),saldo=(p.delta_saldo_pct>1.e-8).sum(),
              mediana47_pp=p.d47.median(),mediana13_pp=p.d13.median(),mediana_saldo_pct=p.delta_saldo_pct.median()))
    save(res,'meta')
    rr=[]
    for k in ['I150','G6B','R','L','P21']:
        for a in AREAS:
            x=f[(f.area==a)&(f['mod']==k)&(f.sc.isin(['c1','c2']))].set_index(['gruppo','sc'])
            ok=lambda v: int(v.groupby(level=0).all().sum())
            rr.append(dict(area=a,mod=k,meglio47=ok(x.d47>1.e-8),salvi13=ok(x.d13>=-1.e-8),
                entrambi=ok(x.congiunto==1),tutti=ok(x.strettamente==1),anche_senza3=ok((x.congiunto==1)&(x.d47_senza3>1e-8))))
    save(rr,'due_ritardi')
if __name__=='__main__':
    (PR/'meta').mkdir(exist_ok=True)
    if len(sys.argv)>1:subs(sys.argv[1])
    else:totals()
