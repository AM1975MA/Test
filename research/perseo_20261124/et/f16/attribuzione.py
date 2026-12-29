"""Separare contabilmente l'ETF indice. Il portafoglio ricombinato non è un consiglio operativo."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
from criteri import G,S
assert __debug__
T,L,Z,H,W,O=map(Path,sys.argv[1:])
def write(tag,ar):pd.DataFrame(ar).to_csv(O/f'{tag}.csv',index=False,float_format='%.10g')
def comp(v,mask):return 100*(np.prod((v[mo[1:]]/v[mo[:-1]])[mask])-1)
def tranche(o,idx):
    # L'ETF indice è attribuito per intero all'indice, anche quando compare nel ranking attivo.
    o=o[(o['id']==bm)==idx]
    t=o['day'].astype(int);j=o['id'].astype(int);u=o['qty']
    def agg(v):return np.bincount(t,weights=v,minlength=n)
    pag=agg(u*o['price']+o['fee'])
    op_buy=np.where(u>0,u*pc[t,j]*1.02*(1+S[sc][2]/10000)+1,0.)
    assert np.isfinite(op_buy).all()
    cap=agg(op_buy)
    cash=-np.r_[0,pag[:-1].cumsum()]
    if idx:
        pos=np.r_[0,agg(u)[:-1].cumsum()]
        pnl=cash+pos*op[:,bm]
        if div is not None:pnl+=(pos*div[:,bm]).cumsum()
        return cash,cap,pnl
    return cash,cap
def opers(g,k):
    key=f'lungo_{g}_{sc}_{k}';a,o=src[k]
    v=a[key];b=o[key]
    return v,tranche(b,True),tranche(b,False)
out=[];monthly=[]
for m in ['TR','USA','EU']:
    with ExitStack() as stack:
        def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
        e=get(T,'mercato');days=e['days'];mo=e['mo'];op=e['op'];pc=e['pc'];bm=int(e['bm']);div=e['div'] if m=='TR' else None;n=len(days)
        h=get(L,'nav')
        src={}
        for path,ks in [(Z,'Z'),(H,'h'),(W,'abodervxP')]:
            obj=get(path,'nav'),get(path,'ordini')
            for k in ks:src[k]=obj
        for g in G:
            hv=h[f'lungo_{g}_c1_H']
            forte=hv[mo[1:]]/hv[mo[:-1]]>=1.1;t=np.arange(82)
            masks={'ord22':(~forte)&(t>=24)&(t<47),'ord47':(~forte)&(t<47),'forti':forte,'intero':np.ones_like(forte)}
            for sc in S:
                keys='ZhabodervxP' if g=='FULL' else 'Zhab'
                results={k:opers(g,k) for k in keys}
                for k,ref in [('h','Z'),('b','a')]+([('b','Z'),('d','o'),('e','b'),('v','r'),('x','v'),('P','Z')] if g=='FULL' else []):
                    base,ind0,altri0=results[ref];alt,ind,altri=results[k]
                    for i,a in [(ind0,altri0),(ind,altri)]:
                        assert (10000+i[0]+a[0]-i[1]-a[1]).min()>-1e-6
                    mix=base+ind[2]-ind0[2]
                    cash=10000+ind[0]+altri0[0];left=cash-ind[1]-altri0[1]
                    meta=dict(area=m,gruppo=g,scenario=sc,prova=k,base=ref)
                    for tag,mask in masks.items():
                        use=mask[np.minimum(np.searchsorted(mo,np.arange(n),'right')-1,81)]
                        if not mask.any():continue
                        b=comp(base,mask);u=comp(alt,mask);f=comp(mix,mask) if mix.min()>0 else np.nan
                        out.append(dict(**meta,segmento=tag,r_base=b,r_prova=u,totale=u-b,solo_indice=f-b,residuo=u-f,
                          cassa_negativa=(cash[use]<-1e-6).sum(),budget_insufficiente=(left[use]<-1e-6).sum(),
                          cassa_minima=cash[use].min(),margine_minimo=left[use].min(),positivo=int(mix.min()>0)))
                    if g=='FULL':
                        rr=np.array([100*(p[mo[1:]]/p[mo[:-1]]-1) for p in (base,alt,mix)])
                        for i,j in enumerate(mo[:-1]):
                            monthly.append(dict(**meta,mese=str(days[j])[:7],ordinario22=int(masks['ord22'][i]),forte=int(forte[i]),
                                 totale=rr[1,i]-rr[0,i],solo_indice=rr[2,i]-rr[0,i],residuo=rr[1,i]-rr[2,i]))
    print(m,len(out),flush=True)
d=pd.DataFrame(out)
write('scomposizione',d.query("gruppo=='FULL'"))
write('scomposizione_mesi',monthly)
a=d.query("gruppo!='FULL'").copy()
a['problema']=a.budget_insufficiente>0;a['scoperto']=a.cassa_negativa>0;a['migliora']=a.solo_indice>1e-8
write('scomposizione_meta',a.groupby(['area','scenario','prova','base','segmento'],as_index=False).agg(
     totale=('totale','median'),solo_indice=('solo_indice','median'),residuo=('residuo','median'),problemi=('problema','sum'),scoperti=('scoperto','sum'),migliora=('migliora','sum')))
