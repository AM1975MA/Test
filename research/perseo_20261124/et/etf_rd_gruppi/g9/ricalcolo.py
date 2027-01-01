"""Sensibilità ai costi con segnali fissi e quantità ricalcolate dal primo giorno."""
from esiti import *
def main():
    configure();fac=factories();rows=[];t0=time.time()
    orig=pd.read_csv(P9/'conti_tutti.csv').set_index(['area','gruppo','scenario','modello'])
    for m in AREAS:
        e=area(m);mo=e['mo'];n=len(e['days']);book=load(P9/f'{m}_conto.npz')
        ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
        sim=fac[1](e,ar,e['vol'])
        for g in G:
            full=g=='FULL';a=load(R/f'{m}_{g}_eventi.npz');x=load(P9/f'{m}_{g}_stime.npz')
            _,audit,j,w,q,*_=fac[0](e,g);b=getclosurevars(audit).nonlocals
            for sc in (SC if full else ['c1']):
                lag,f,base,slip=S[sc]
                for tag in (['Z','RQ','G9','F'] if full else ['Z','F']):
                    ss=swapplan(a,x[tag])
                    for label,fisso,bp in [('base',1,base),('solo_variabile',0,base),('variabile_meta',1,base/2),('senza_oneri',0,0)]:
                        y,o=sim(m,j,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,n-1,lag=lag,volume=f,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=q,bm=int(e['bm']),swap=ss,fisso=fisso)[:2]
                        v=metric(y,mo)
                        if label=='base':
                            if full:verify(y,o,book[sc+tag],book[sc+tag+'o'])
                            b0=orig.loc[(m,g,sc,tag)]
                            np.testing.assert_allclose(list(v.values()),[b0[k] for k in v],rtol=1.e-9,atol=1.e-9)
                            assert len(o)==b0.ordini
                        np.testing.assert_allclose(o['fee'],fisso+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
                        if full:assert inventory(e,y,o)['cash'].min()>=-1.e-6
                        rows.append(dict(area=m,gruppo=g,scenario=sc,modello=tag,oneri=label,fisso=fisso,pb=bp,**v,
                            eseguiti=len(o),spese=o['fee'].sum(),delta22=v['ord22']-b0.ord22,delta_stallo=v['stallo']-b0.stallo))
            if g in ['FULL','15B']:print(m,g,round(time.time()-t0,1),flush=True)
    t=tab(rows,'ricalcolo_tutti',True);assert len(t)==3*6*4*4+90*2*4
    tab(t[t.gruppo=='FULL'],'ricalcolo')
    tab(t[t.gruppo!='FULL'].groupby(['area','modello','oneri'],as_index=False).agg(ordinari_mediana=('ord22','median'),delta22_mediana=('delta22','median'),
          migliori=('delta22',lambda x:(x>1.e-7).sum()),saldo_mediana=('finale','median'),delta_stallo_mediana=('delta_stallo','median'),
          stallo_minore=('delta_stallo',lambda x:(x<0).sum())),'ricalcolo_meta')
if __name__=='__main__':main()
