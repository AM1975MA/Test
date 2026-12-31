"""Esecuzione deterministica da radice. Linux, processi fork su input in sola lettura."""
from pathlib import Path
import numpy as np,pandas as pd,sys,multiprocessing as mp,time
from regole import Regola,quattro,campi
from motore import prepara
from criteri import G,S,eta
assert __debug__
P=Path('out');Q=Path('privati');Q.mkdir(exist_ok=True)
assert (P/'rumore.ok').exists()
aree=['TR','USA','EU']
def contabile(y,o,e,sc,cfg,storico):
    # Secondo metodo. Inventari e cassa costruiti dall'elenco movimenti, NAV prima dell’apertura.
    lag,volume,bp,slip=cfg
    n=len(y);k=o['day'].astype(int);j=o['id'].astype(int);u=o['qty']
    assert (u==np.trunc(u)).all() and (u!=0).all() and (k>=lag).all() and (k<n-1).all()
    assert e['ok'][k,j].all()
    cols,col=np.unique(j,return_inverse=True)
    pos=np.zeros((n,len(cols)))
    np.add.at(pos,(k+1,col),u);np.cumsum(pos,axis=0,out=pos)
    assert pos.min()>=0
    px=o['price'];fee=o['fee']
    np.testing.assert_allclose(fee,1+abs(px*u)*bp/1e4,rtol=1.e-12)
    total=np.zeros_like(pos)
    np.add.at(total,(k,col),abs(u))
    day,idx=np.nonzero(total)
    jj=cols[idx];v=total[day,idx]
    cap=e['med'][day,jj];real=e['vol'][day,jj]
    assert (v<=np.floor(cap*volume)).all()
    if not storico:assert (v<=np.floor(real*volume)).all()
    fits=np.sum(np.logical_not(v<=np.floor(real*volume)))
    cash=10000-np.r_[0,np.cumsum(np.bincount(k,weights=px*u+fee,minlength=n))[:-1]]
    assert min(cash)>=-1.e-6
    buys=u>0
    req=np.bincount(k[buys],weights=u[buys]*e['pc'][k[buys],j[buys]]*1.02*(1+bp/1e4)+1,minlength=n)
    assert (req<=cash+1.e-5).all()
    acc=np.cumsum((pos*e['div'][:,cols]).sum(1))
    vpos=pos*e['op'][:,cols]
    nuovo=cash+vpos.sum(1)+acc
    err=abs(nuovo-y).max()
    assert err<1.e-5
    with np.errstate(invalid='ignore',divide='ignore'):
        part=np.maximum(v/cap,v/real)
    # Tempo teorico di uscita all'1%, riferimento di ogni mattina.
    med=e['med'][:,cols]
    dim=np.where(med>0,np.floor(med*.01),0)
    lento=(pos>dim*5)
    rischio=(vpos*lento).sum(1)/y
    stale=(pos>0)&~e['ok'][:,cols]
    dd=np.minimum(0.,y/np.maximum.accumulate(y)-1)
    rr=np.diff(y)/y[:-1];ages=eta(y);mo=e['mo']
    anni=(e['days'][-1]-e['days'][0])/np.timedelta64(1,'D')/365.2425
    expo=vpos.sum(1)/y
    return dict(finale=y[-1],cagr=100*((y[-1]/1e4)**(1/anni)-1),dd=100*dd.min(),
       vol=100*np.std(np.diff(np.log(y)))*np.sqrt(252),sharpe=rr.mean()*np.sqrt(252)/rr.std(ddof=1),
       sortino=rr.mean()*np.sqrt(252/np.mean(np.minimum(0,rr)**2)),esposizione=100*expo.mean(),
       stallo=(ages>=63).sum(),stallo2224=(ages[mo[24]+1:mo[60]+1]>=63).sum(),ordini=len(o),stop=int(o['stop'].sum()),
       commissioni=fee.sum(),commissioni_pb_anno=1e4*np.sum(fee/y[k])/anni,turnover_lati=np.sum(abs(px*u)/y[k])/anni,
       coppie=len(day),oltre1=int((part>.01+1e-10).sum()),oltre5gg=100*rischio.mean(),
       con_residuo=int((rischio>0).sum()),errori_capienza=fits,errore=err,senza_apertura=int(stale.sum()),
       max_peso=100*np.max(vpos/y[:,None]),cassa_min=cash.min()),expo
def job(g):
    ids,w,q=plans[g]
    mode,br,cp,shock=states[g]
    with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    membri=np.ones(N,bool) if g=='FULL' else ul[g].to_numpy(bool)
    output=[];arch={};events=[];riv=[]
    sim=prepara(e,arrays,e['vol']);pre=prepara(e,arrays,e['med'])
    def test(nome,sc,cfg,solo=False,differito=False):
        lag,volume,bp,slip=cfg
        passivo=nome=='ETF'
        id0,w0,q0= (ids,np.zeros_like(w),np.tile([0.,1.],(len(w),1))) if passivo else (ids,w,q)
        def run(end):
            rule=None if nome in ('Z','ETF') else Regola(nome,e,membri,r,adv,mix)
            y,o,logs,c=(pre if solo else sim)(m,id0,w0,mode,dist,cp,0,end,
               lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,
               variante='E',vincolo='J',quote=q0,bm=bm,alloca=rule,dopo=differito,passivo=passivo)
            assert c['anticipati']==0 and logs[-1]<1.e-6
            return y,o,logs,c,([] if rule is None else rule.eventi)
        y,o,logs,c,ev=run(n-1)
        if nome=='Z' and sc in S:
            tag='lungo_'+g+'_'+sc+'_Z'
            np.testing.assert_array_equal(y,refy[tag],err_msg=tag)
            np.testing.assert_array_equal(o,refo[tag],err_msg=tag)
        rec,expo=contabile(y,o,e,sc,cfg,solo)
        res=dict(area=m,gruppo=g,regola=nome,scenario=sc,**rec,attese=c['attese_dati'],
            fine_coda=logs[5],max_nomi=logs[6],episodi=len(ev),ridotti=sum(x[5]<1 for x in ev),sostituiti=sum(x[6]>=0 for x in ev))
        if g=='FULL':
            if sc in S and nome in ('Z','X','C','I','D'):
                for t in (36,48,72):
                    cut=mo[t];v,u,*_,ee=run(cut)
                    np.testing.assert_array_equal(y[:cut+1],v)
                    np.testing.assert_array_equal(o[o['day']<cut],u)
                    assert ee==[x for x in ev if x[0]<cut]
                    riv.append((m,nome,sc,t,len(v),len(u)))
            kk=nome+'_'+sc
            arch[kk]=y;arch[kk+'_o']=o;arch[kk+'_e']=expo
            events.extend((m,nome,sc,*x) for x in ev)
        output.append(res)
    for sc,cfg in S.items():
        for nome in (['Z'] if fase=='base' else (['X','C','I','D','ETF'] if g=='FULL' else ['X'])):
            test(nome,sc,cfg)
    if g=='FULL':
        if fase=='prova':
            # Fattoriale 2^4 ritardo, partecipazione, commissioni proporzionali, scarto stop.
            for nome in ['Z','X']:
                for lag in (1,2):
                    for volume in (.1,.01):
                        for bp in (15,30):
                            for slip in (10,50):
                                cfg=(lag,volume,bp,slip)
                                if cfg not in S.values():test(nome,f'f{lag}_{int(100*volume)}_{bp}_{slip}',cfg)
                for k,v in S.items():
                    test(nome,'med_'+k,v,solo=True)
                    test(nome,'post_'+k,v,differito=True)
                    test(nome,'triplo_'+k,(v[0],v[1],v[2]*3,v[3]))
            pd.DataFrame(events,columns='area regola scenario k h fonte richiesto capienza frazione replica rapporto_errore'.split()).to_csv(Q/f'eventi_{m}.csv',index=False)
        np.savez_compressed(Q/f'{m}_{fase}.npz',days=e['days'],mo=mo,**arch)
        pd.DataFrame(riv,columns='area regola scenario mese saldi movimenti'.split()).to_csv(P/f'prefissi_{m}_{fase}.csv',index=False)
    return output
if __name__=='__main__':
    fase=sys.argv[1];assert fase in ['base','prova']
    if fase=='prova':assert (P/'base.ok').exists()
    tutte=[]
    for m in aree:
        ts=time.time()
        def leggi(path):
            with np.load(path,allow_pickle=False) as z:return dict(z)
        e=leggi('sim8/'+m+'_mercato.npz')
        n,N=e['op'].shape;bm=int(e['bm']);mo=e['mo']
        arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
        with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:names=ar['names']
        ul=pd.read_csv('tmp8/data/W17/privato/universo.csv')
        ul=ul[ul.market==m].set_index('ticker').loc[names]
        assert ul.ammesso.all() and ul.index.is_unique
        for i in range(1,16):assert (ul[f'{i:02}A']!=ul[f'{i:02}B']).all()
        with np.load(f'sim13r/{m}_piani.npz') as z:
            plans={g:tuple(z[g+'_Z_'+k] for k in ['ids','w','q']) for g in G}
        with np.load(f'orig/run/{m}_piani.npz') as z:
            states={g:tuple(z[g+'_'+k] for k in ['mode','br','cap','shock']) for g in G}
        refy={};refo={}
        if fase=='base':
            for tab,kind in [(refy,'nav'),(refo,'ordini')]:
                with np.load(f'sim13r/{m}_{kind}.npz') as z:
                    if kind=='nav':np.testing.assert_array_equal(e['days'],z['days'])
                    for g in G:
                        for sc in S:
                            k='lungo_'+g+'_'+sc+'_Z';tab[k]=z[k]
        else:
            r,adv=campi(e);mix=quattro(plans,mo,N)
        print(fase,m,n,N,'pronto',round(time.time()-ts,1),flush=True)
        with mp.get_context('fork').Pool(6) as pool:
            for z in pool.imap_unordered(job,G):tutte.extend(z)
        print(m,'terminato',len(tutte),round(time.time()-ts,1),flush=True)
    df=pd.DataFrame(tutte).sort_values(['area','gruppo','regola','scenario'])
    assert df.errore.max()<1.e-5
    assert (df.loc[~df.scenario.str.startswith('med_'),'errori_capienza']==0).all()
    if fase=='base':assert len(df)==372
    df.to_csv(P/(fase+'.csv'),index=False,float_format='%.13g')
    (P/(fase+'.ok')).write_text(fase+' verificata\n')
