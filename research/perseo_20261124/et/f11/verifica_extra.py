"""Riconciliazione supplementare per le prove a calendario autonomo e di interazione."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
from verifica_conto import verifica as v
assert __debug__
P,F,B,U,W,C,O=map(Path,sys.argv[1:8]);O.mkdir(exist_ok=True,parents=True)
def run(m):
    base,p,d,mesi=v.mercato_esteso(P,F,m)
    out=[]
    with ExitStack() as st:
        def get(f,k):return st.enter_context(np.load(f/f'{m}_{k}.npz'))
        j=get(B,'piani');n10=get(B,'nav');o10=get(B,'ordini')
        src=get(U,'piani')
        for folder,arms in [(W,['P1','E1','O1']),(C,['QR','QD','QR63','QD63'])]:
            ar=get(folder,'piani');nav=get(folder,'nav');o=get(folder,'ordini')
            st0=v.tabella(folder/f'{m}_esiti.csv',lambda r:r['chiave'])
            assert set(st0)==set(nav.files)-{'days'}==set(o.files) and len(st0)==128*len(arms)
            v.assert_same(nav['days'],p['days'])
            for g in v.GRUPPI:
                def rec(archive,k):return tuple(archive[g+'_'+k+'_'+tag] for tag in ('ids','w','q'))
                J=rec(j,'J');Q=rec(src,'Q')
                with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
                for k in arms:
                    pl=rec(ar,k);ids,w,q=pl
                    v.verifica_piano(ids,w,p);v.assert_same(w,J[1]);v.assert_same(ids[:,0],J[0][:,0])
                    alt=(ids[:,1]!=J[0][:,1])&(w[:,1]>0)
                    assert np.all(w[alt,1]<=w[alt,0])
                    if k.startswith('Q'):
                        v.assert_same(q,Q[2]);other=rec(src,k[1])[0]
                        if k.endswith('63'):
                            assert np.all(np.all(ids==other,1)|np.all(ids==Q[0],1))
                        else:v.assert_same(ids,other)
                    if k=='P1':v.assert_same(q,J[2])
                    if k=='E1':v.assert_same(ids,rec(ar,'P1')[0]);v.assert_same(q,rec(src,'E')[2])
                    cap=v.tetto(p,base,g,ids,w)
                    ch=~v.coincide(pl,J);checks=[]
                    for b in ([0,48] if g=='FULL' else [0]):
                        start=mesi[b];prefix='breve' if b else 'lungo'
                        for sc in v.SCENARI:
                            key=f'{prefix}_{g}_{sc}_';ref=key+'J';key+=k
                            y=nav[key];a=o[key]
                            first=start+int(np.flatnonzero(np.r_[ch[start:],True])[0])
                            v.prefisso(y,a,n10[ref],o10[ref],first,start,int(sc[1]))
                            c=v.conto(p,sc,start,ids,w,q,base[g+'_br'],cap,dist,y,a)
                            v.confronta(st0[key],y,d,mesi,b,c);checks.append(c)
                    out.append(dict(area=m,gruppo=g,regola=k,conti=len(checks),saldi=sum(x['saldi'] for x in checks),ordini=sum(x['ordini'] for x in checks),scarto=max(x['errore_max'] for x in checks)))
    a=pd.DataFrame(out);assert a.conti.sum()==896
    a.to_csv(O/f'verifica_extra_{m}.csv',index=False,float_format='%.10g')
    print(m,a.conti.sum(),a.saldi.sum(),a.ordini.sum(),a.scarto.max())
for m in sys.argv[8:] or ['TR','USA','EU']:run(m)
