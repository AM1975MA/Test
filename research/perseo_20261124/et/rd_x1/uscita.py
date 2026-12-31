
"""Uscite a data fissa, ipotesi distinte dalle traiettorie continue."""
import numpy as np,pandas as pd
from pathlib import Path
from criteri import S
Q=Path('privati');P=Path('out')
def dati(m):
    with np.load(Q/f'{m}_base.npz') as z:d=dict(z)
    with np.load(Q/f'{m}_prova.npz') as z:d.update(dict(z))
    with np.load(Q/f'{m}_y.npz') as z:d.update(dict(z))
    return d
def liquidazione(m):
    a=dati(m)
    with np.load(f'sim8/{m}_mercato.npz') as z:
        op,med,vol,ok,div=map(z.__getitem__,('op','med','vol','ok','div'))
    n=len(op);ris=[];descr=[]
    for nome in ['Z','X','ETF','I','C','D','Y']:
        for sc,(lag,particip,bp,slip) in S.items():
            tag=nome+'_'+sc;o=a[tag+'_o'];v=a[tag]
            k=o['day'].astype(int);j=o['id'];u=o['qty']
            cols,col=np.unique(j,return_inverse=True)
            pos=np.zeros((n,len(cols)))
            np.add.at(pos,(k+1,col),u);np.cumsum(pos,axis=0,out=pos)
            cash=10000-np.r_[0,np.cumsum(np.bincount(k,weights=o['price']*u+o['fee'],minlength=n))[:-1]]
            acc=np.cumsum((pos*div[:,cols]).sum(1))
            mv=pos*op[:,cols]
            np.testing.assert_allclose(cash+acc+mv.sum(1),v,rtol=1.e-10)
            stale=(pos>0)&~ok[:,cols]
            mark=(stale*mv).sum(1)
            descr.append(dict(area=m,regola=nome,scenario=sc,quotazioni_assenti=stale.sum(),
                sedute_assenti=(mark>0).sum(),max_quota_assente=100*np.max(mark/v),
                dd_azzeramento_assenti=100*np.min((v-mark)/np.maximum.accumulate(v-mark)-1),
                valore_finale=v[-1],cassa_finale=cash[-1],diritti_finali=acc[-1],posizioni_finali=mv[-1].sum()))
            for policy,volume in [('originale',particip),('1pct',.01)]:
                # 82 uscite ipotetiche in parallelo. La cassa non include i dividendi maturati.
                end=a['mo'][1:];start=end-4
                saldo=cash[start].copy();diritti=acc[start].copy()
                titoli=pos[start].copy();cost=np.zeros(len(end));vendite=np.zeros(len(end))
                for laggiorno in range(5):
                    t=start+laggiorno
                    if laggiorno:diritti+=(titoli*div[t[:,None],cols]).sum(1)
                    cap=np.minimum(med[t[:,None],cols],vol[t[:,None],cols])
                    cap=np.where(ok[t[:,None],cols]&np.isfinite(cap)&(cap>0),np.floor(volume*cap),0)
                    qty=np.minimum(titoli,cap);px=op[t[:,None],cols]
                    gross=qty*px;fee=(qty>0)+gross*(bp/10000.)
                    saldo+=(gross-fee).sum(1);titoli-=qty;cost+=fee.sum(1);vendite+=(qty>0).sum(1)
                rest=(titoli*op[end[:,None],cols]).sum(1)
                tot=saldo+rest+diritti
                assert (titoli>=0).all() and (saldo>=-1.e-6).all()
                for i,t in enumerate(end):
                    ris.append(dict(area=m,regola=nome,scenario=sc,limite=policy,ciclo=i+1,
                     termine=str(a['days'][t])[:10],nav_continuo=v[t],nav_prima=v[start[i]],cassa=saldo[i],diritti=diritti[i],
                     residuo=rest[i],totale=tot[i],residuo_pct=100*rest[i]/tot[i],costi=cost[i],vendite=int(vendite[i])))
    return ris,descr
if __name__=='__main__':
    ris=[];descr=[]
    for area in ('TR','USA','EU'):
        r,d=liquidazione(area);ris.extend(r);descr.extend(d)
    f=pd.DataFrame(ris)
    assert len(f)==3*7*4*2*82
    f.to_csv(Q/'uscite_mensili.csv',index=False)
    pd.DataFrame(descr).to_csv(P/'valorizzazioni.csv',index=False,float_format='%.10g')
    s=f.groupby(['area','regola','scenario','limite'])
    u=s.agg(cicli=('residuo','size'),incomplete=('residuo',lambda x:(x>0).sum()),
            residuo_medio_pct=('residuo_pct','mean'),residuo_massimo_pct=('residuo_pct','max'),
            finale_cassa=('cassa','last'),finale_diritti=('diritti','last'),finale_residuo=('residuo','last'),finale_totale=('totale','last'))
    u.to_csv(P/'liquidazione.csv',float_format='%.11g')
    print(u.loc['TR'].reset_index().query('scenario=="c1" and limite=="1pct"').round(2).to_string(index=False))
