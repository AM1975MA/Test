"""G8F. Le scelte ex post restano separate dalle strategie."""
from scenari import *
from prezzi import rawbars,daymask
def diag(m,e,fac,rows,signs):
    a=load(R/f'{m}_FULL_eventi.npz');x=load(R/f'{m}_FULL_scenari.npz')
    mat=np.array([x[s] for s in SC]);valid=np.isfinite(x['pc1'])&np.isfinite(mat).all(0)
    fast,py,_=cover(e,'FULL',fac);mo=e['mo']
    past=np.searchsorted(mo,a['h'],side='right')-1
    for label,idx in [('ritardo',[0,1]),('volume',[0,2]),('quattro',[0,1,2,3]),('sei',list(range(6)))]:
        for period in ['intero','ord22','forti']:
            u=valid&MASK[period][past]
            v=mat[idx][:,u];pos=(v>1.e-7);neg=(v< -1.e-7)
            signs.append(dict(area=m,insieme=label,periodo=period,n=u.sum(),attendere=pos.all(0).sum(),cambiare=neg.all(0).sum(),
                              opposti=(pos.any(0)&neg.any(0)).sum(),zeri=(~(pos|neg)).any(0).sum()))
    for sc in SC:
        y0,_,_=fast(sc,np.full_like(a['swap'],-1));ref=metric(y0,mo)
        for tag,test in [('futuro_c1',mat[0]),('futuro_quattro',mat[:4].min(0))]:
            sel=valid&(test>1.e-7);ss=swapplan(a,sel);y,o,c=fast(sc,ss)
            v=metric(y,mo)
            rows.append(dict(area=m,scenario=sc,diagnosi=tag,n=sel.sum(),**v,delta22=v['ord22']-ref['ord22'],delta13=v['forti']-ref['forti'],delta_stallo=v['stallo']-ref['stallo']))
def liquidity(e):
    m='TR';raw=rawbars(e);cat=e['meta'];d=load(R/'TR_conto.npz')
    rows=[];rq=[]
    for tag in ['Z','ML','G8']:
        for sc in SC:
            o=d[sc+tag+'o'];k=o['day'].astype(int);j=o['id'].astype(int);q=o['qty'];eur=np.abs(q)*o['price']
            key=k*len(cat)+j;u,rev=np.unique(key,return_inverse=True)
            a=u//len(cat);b=u%len(cat);v=np.bincount(rev,weights=abs(q));cap=np.minimum(e['vol'][a,b],e['med'][a,b])
            p=100*v/cap;assert np.max(p)<100*S[sc][1]+1.e-7
            for period in ['intero','ord22','forti']:
                ix=daymask(e,period)[a];sel=ix[rev];over=ix&(p>1.0000001)
                rows.append(dict(modello=tag,scenario=sc,periodo=period,eseguiti=sel.sum(),strumenti=len(np.unique(b[ix])),
                      senza_barra=(~raw[2][a[ix],b[ix]]).sum(),etf_sedute=ix.sum(),oltre1=over.sum(),oltre1_pct_valore=100*eur[over[rev]].sum()/eur[sel].sum(),verifica_book=0))
            if sc=='c1':
                rq.append(pd.DataFrame(dict(simulazione=tag,giorno=e['days'][k].astype('datetime64[D]'),isin=cat['isin'].to_numpy()[j],verso=np.where(q>0,'acquisto','vendita'),quantita_sim=abs(q),stop_sim=o['stop'],prezzo_sim=o['price'],partecipazione_massima_pct=p[rev],ora_utc='',sede_mic='',bid='',quantita_bid='',ask='',quantita_ask='',profondita_per_taglio='',conferma_ora_utc='',conferma_quantita='',conferma_prezzo='',fonte='')))
    save(rows,'quantita');save(pd.concat(rq,ignore_index=True),'TR_requisiti',True)
if __name__=='__main__':
    configure();fac=factories();rows=[];signs=[]
    for m in AREAS:
        e=area(m)
        if m=='TR':liquidity(e)
        diag(m,e,fac,rows,signs)
    save(rows,'diagnosi_futuro');save(signs,'segni')
