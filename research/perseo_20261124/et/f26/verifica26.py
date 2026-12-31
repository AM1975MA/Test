"""Riscontro degli archivi privati F26 senza importare il simulatore."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
V=Path('sim26');Q=Path('f26/risultati')
audit=pd.read_csv(V/'audit.csv').set_index(['area','gruppo','scenario','conto'])
stats=pd.read_csv(V/'tutti.csv').set_index(audit.index.names)
assert len(stats)==len(audit)==4094 and not stats.index.has_duplicates
mm=pd.concat([pd.read_csv(Q/('mensili_'+s+'.csv')) for s in ['c1','c2','s1','s2']])
def eq(x,y):np.testing.assert_allclose(x,y,atol=.00002,rtol=0.)
summary=[];count=0;paired=0;zero=0
for m in ('TR','USA','EU'):
    P=V/m;full=mm[mm.area==m]
    for g in sorted(set(audit.loc[m].index.get_level_values('gruppo'))):
        with np.load(P/(g+'_conti.npz')) as z,np.load(P/(g+'_extra.npz')) as r:
            h=z['h'];conv=z['convalida'];p=z['pred'].reshape(-1,2,2)
            sel=z['scelte'];x=z['x'];y=z['y']
            assert ((np.diff(h)>0).all() and (np.diff(conv[:,0])>=0).all())
            for i,op in enumerate(sel):
                if not np.isfinite(p[i]).all():assert op=='O';continue
                q=p[i].min(0)
                if x[i,10]<=0:q[1]=-np.inf
                assert op==('O' if q.max()<=.001 else ('D' if q[1]>=q[0] else 'B'))
            for sc in ['c1','c2','s1','s2']:
                if sc[0]=='c':
                    j=int(sc[1]);hist=z[sc+'_rami'];n=len(hist);paired+=n
                    if n:
                        assert (hist[:,:,0]==hist[:,:1,0]).all()
                        np.testing.assert_array_equal(hist[:,0],z[sc+'_O'][h[:n,None]+j+np.arange(22)])
                        eq((hist[:,1:,-1]-hist[:,:1,-1])/hist[:,:1,0],y[:n,2*(j-1):2*j])
                for c in 'OZLABCDEFRX'+('JK' if m=='TR' and g=='FULL' and sc=='c2' else ''):
                    k=(m,g,sc,c);row=stats.loc[k];au=audit.loc[k]
                    cod=sc+'_'+c;ar=r if c in 'RXJK' else z
                    v=ar[cod];o=ar[cod+'_ord'];dd=100*(v/np.maximum.accumulate(v)-1)
                    assert len(v)==au.saldi and v[0]==10000
                    assert len(o)==au.ordini==row.eseguiti and np.min(v)>0
                    eq(v[-1],row.finale);eq(min(dd),row.MaxDD);eq(o['fee'].sum(),row.costi)
                    assert au.errore_max<1.e-7 and au.cassa_min>=-1.e-7 and au.margine_min>=-1.e-7
                    if row.pari==1 and c!='O' and np.array_equal(v,z[sc+'_O']):zero+=1
                    if sc=='c1' and c in 'AF':
                        for j in ('','_ord','_ids'):np.testing.assert_array_equal(ar[cod+j],z['c1_B'+j])
                    if sc=='c2' and c in 'LF':
                        np.testing.assert_array_equal(ar[cod+'_ids'][:len(v)-3],z['c1_'+c+'_ids'][:len(v)-3])
                    if g=='FULL':
                        f=full[(full.scenario==sc)&(full.conto==c)]
                        assert len(f)==82
                        eq(1e4*np.cumprod(1+f.rendimento/100),f.saldo)
                        eq(100*((1+f[f.ordinario==1].rendimento/100).prod()-1),row.ordinari)
                        eq(100*(f.saldo.iloc[59]/f.saldo.iloc[23]-1),row.r36)
                        assert f.stallo.sum()==row.stallo82 and f.iloc[24:60].stallo.sum()==row.stallo36
                        assert f[f.forte==1].rendimento.ge(10-1e-8).sum()==row.numero
                        summary.append(dict(area=m,scenario=sc,conto=c,eseguiti=len(o),saldi=len(v),errore=au.errore_max))
                    count+=1
assert count==4094 and len(mm)==134*82
print('OK',count,len(mm),audit.saldi.sum(),audit.ordini.sum(),paired,zero)
pd.DataFrame(summary).to_csv(Q/'riscontro.csv',index=False)
rows=[]
for c in 'LABCDEFRX':
    t=stats.reset_index().query("gruppo!='FULL' and conto==@c")
    for group in ['TR','USA','EU','tutte']:
        a=t if group=='tutte' else t[t.area==group]
        b=a[a.scenario.str.startswith('c')].groupby(['area','gruppo'])
        u=a.groupby(['area','gruppo'])
        rows.append(dict(area=group,conto=c,n=len(u),nove_entrambi=sum(b.tutti.sum()==2),nove_quattro=sum(u.tutti.sum()==4),
                     saldo_entrambi=sum(b.saldo_meglio.sum()==2),saldo_quattro=sum(u.saldo_meglio.sum()==4),
                     stallo_ordinari_entrambi=sum((b.stallo36_ok.sum()==2)&(b.ordinari_ok.sum()==2))))
pd.DataFrame(rows).to_csv(Q/'incroci.csv',index=False)
