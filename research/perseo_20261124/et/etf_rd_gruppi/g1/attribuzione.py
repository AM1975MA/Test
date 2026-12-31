"""Contributi al rendimento netto dei conti, con chiusura esatta giornaliera."""
from analisi import *
from dati import data
def main():
    e,f,_=data("TR");op=e['op'];n,N=op.shape;bm=int(e['bm']);ok=e['ok']
    z=np.load(P/'conti.npz');mo=z['mo'];strong=z['strong']
    with np.load(P/'TR_mappa.npz') as d:h,L,I=d['hh'],d['labels'],d['ids']
    raw=(op[1:]+e['div'][1:])/op[:-1]-1
    month=np.searchsorted(mo,np.arange(n-1),side='right')-1
    good=ok[1:]&ok[:-1]&np.isfinite(raw)
    # Rendimenti dei gruppi senza la famiglia del detenuto.
    last=np.searchsorted(h,np.arange(n-1),side='right')-1
    idx=last.clip(min=0)
    ti,fa=np.where(I[idx]>=0);gi=L[idx[ti],fa];ji=I[idx[ti],fa]
    v=good[ti,ji]
    def agg(vals):return np.bincount(ti*12+gi,weights=vals,minlength=(n-1)*12).reshape(n-1,12)
    total=agg(np.where(v,raw[ti,ji],0));num=agg(v)
    periods=dict(intero=np.ones(n-1,bool),triennio=(month>=24)&(month<60),ord22=z['ordinary'][month],
                 forti13=strong[month],altri69=~strong[month],pre2024=month<48,dal2024=month>=48)
    names=['indice','gruppo','specifico','senza_mappa','esecuzione','oneri']
    result=[];extra=[]
    for r,key in zip(['11','12','13'],'TFZ'):
      for sc in ['c1','c2','s1','s2']:
        nav=z[sc+'_'+key]
        with np.load(P/'rep'/('r'+r)/'TR_ordini.npz') as arc:o=arc['lungo_FULL_'+sc+'_'+key]
        t=o['day'].astype(int);j=o['id'].astype(int);q=o['qty']
        order=np.zeros_like(raw)
        np.add.at(order,(t,j),q)
        pos=np.cumsum(order,axis=0);assert pos.min()>=0
        d,b=np.where(pos>0);amount=pos[d,b]*op[d,b];r0=raw[d,b]
        w=amount/nav[d]
        ix=idx[d];gr=L[ix,f[b]];rep=I[ix,f[b]];gt=gr.clip(min=0)
        nonindex=b!=bm
        known=(gr>=0)&(last[d]>=0)&nonindex&good[d,b]
        valid=good[d,rep]
        denom=num[d,gt]-valid
        known&=denom>=2
        peer=(total[d,gt]-np.where(valid,raw[d,rep],0))/np.maximum(denom,1)
        def bucket(x):return np.bincount(d,weights=amount*x,minlength=n-1)
        def flow(x):return np.bincount(t,weights=x,minlength=n-1)
        comps=np.stack([bucket(r0*(b==bm)),bucket(peer*known),bucket((r0-peer)*known),
            bucket(r0*(nonindex&~known)),flow(q*(op[t,j]-o['price'])),flow(-o['fee'])],1)
        np.testing.assert_allclose(comps.sum(1),np.diff(nav),rtol=0,atol=1.e-7)
        dr=np.diff(nav)/nav[:-1]
        corr=np.divide(np.log1p(dr),dr,out=np.ones_like(dr),where=dr!=0)
        logparts=comps/nav[:-1,None]*corr[:,None]
        np.testing.assert_allclose(logparts.sum(1),np.diff(np.log(nav)),atol=1e-10)
        for tag,mask in periods.items():
            contributions=logparts[mask].sum(0)*100
            a=mask[d]&nonindex
            result.append(dict(regola=key,scenario=sc,periodo=tag,gg=mask.sum(),copertura=100*w[a&known].sum()/max(1e-12,w[a].sum()),
                rendimento=100*np.expm1(contributions.sum()/100),log_tot=contributions.sum(),**dict(zip(names,contributions))))
            # Concentrazione dei contributi e peso di movimenti estremi, senza identificarli.
            y=np.diff(np.log(nav))[mask]
            extra.append(dict(regola=key,scenario=sc,periodo=tag,
                primi3_log=100*np.sort(y)[-3:].sum(),senza3=100*np.expm1(np.sort(y)[:-3].sum()),
                abs_gt10=int((mask[d]&(np.abs(r0)>.10)).sum()),
                log_gt10=100*np.sum((w*corr[d]*r0)[mask[d]&(np.abs(r0)>.10)]),
                peso_quotazioni_mancanti=100*w[a&~good[d,b]].sum()/max(1.e-12,w[a].sum())))
    save(result,'attribuzione');save(extra,'estremi')
if __name__=='__main__':main()
