"""Prove F25 su stati originali e su conti autonomi."""
import sys
sys.path[:0]=['f23','f23/audit','f24']
from rami import *
from collettivo import etichette,prepara_gruppo
from stima import valuta,scegli
from modelli import stato
from functools import lru_cache
import motore25,verifica,multiprocessing as mp
from code25 import P25
from scelta25 import Opportunita,Politica,DUR,decidi,vettore
from durata import apprendi,controlla
assert __debug__
V=Path('sim25')/m
groups=etichette(m);p=P25(e,groups);db=dict(e,ix=np.arange(nc))
mot=motore25.prepara(e,arrays,e['vol'])
def gruppo(g):
    dest=V/(g+'_conti.npz')
    if dest.exists():return
    args,common=contesto(g);_,base,w,mode,dist,cp=args
    with np.load(V/(g+'_fit.npz')) as z:nuovo=dict(z)
    predict=p.stime(g,nuovo)
    op=Opportunita(p,predict,base,w,cp,common['quote'])
    extra=prepara_gruppo(g,e,groups)
    arch={};records=[];eventi=[];rami=[];teachers=[];cache={}
    with np.load('sim3/'+m+'_nav.npz') as H:arch['H']=H[key(g,'c1','H')]
    with np.load('sim23/'+m+'_nav.npz') as old,np.load('sim23/'+m+'_ordini.npz') as ordini:
        for s in ('c1','c2'):
            with np.load(f'sim23/{m}_{g}_{s}_fit.npz') as z:model=dict(z)
            with np.load(f'sim23/{m}_{g}_{s}_rami.npz') as z:target=z['y']
            cache[s[-1]]=model,target,eta(old[key(g,s,'g')])
        def decisione(sc):
            model,target,age=cache[sc[-1]];bp=S[sc][2]
            @lru_cache(maxsize=5000)
            def registro(z):
                t=month[int(z[0])];x,st=stato(e,z,age,bp)
                v=valuta(np.r_[x,extra(z)[:-1]],t,5,model,target,model['x'])
                q=scegli(st,v,model['se'][t],True)
                return (*z,q,*st[:6],*v,model['count'][t,2],*st[6:])
            return registro
        callbacks={s:decisione(s) for s in S}
        def simula(sc,nome,cut=n-1,start=0,foto=None,ripresa=None,fixed=None):
            reg=[];att=[];cfg=callbacks[sc];size=nome not in ('g','G')
            selector=Politica(op,S[sc],nome,teachers,month,fixed) if nome not in ('O','g') else None
            ids=base.copy() if selector else base
            def quota(z):
                r=cfg(z)
                if ripresa is None:reg.append(r)
                return r[9]
            y,o,L,c=mot(m,ids,w,mode,dist,cp,start,cut,**common,**scenario(sc),decidi=quota if size else lambda z:1.,
                          attese=att,selettore=selector,fotografie=foto,ripresa=ripresa)
            assert not c['anticipati'] and not c['nuovi_gap'] and L[-1]<1.e-6
            logs=(np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9)) if size else None
            return y,o,ids,logs,selector,c
        def registra(sc,nome,data):
            cod=sc+'_'+nome
            y,o,ids,logs,sel,c=data
            if nome in ('O','g'):
                kk=key(g,sc,'E' if nome=='O' else 'g')
                np.testing.assert_array_equal(y,old[kk]);np.testing.assert_array_equal(o,ordini[kk])
            audit=verifica.conto(db,sc,0,ids,w,common['quote'],d[g+'_br'],cp,dist,y,o,logs)
            records.append(dict(area=m,gruppo=g,scenario=sc,conto=nome,attese_dati=c.get('attese_dati',0),**audit))
            arch[cod]=y;arch[cod+'_ord']=o
            if sel is not None:
                arch[cod+'_ids']=ids
                for ev in sel.events:eventi.append(dict(conto=nome,scenario=sc,**ev))
            if logs:arch[cod+'_azioni'],arch[cod+'_limiti']=logs
        # I piani osservatori sono i due conti F23 originali con ritardo base.
        for sc in ['c1','c2']:
            lag=S[sc][0];states={h+lag:None for h,u in enumerate(op.nuovi) if u and h+lag+26<n}
            data=simula(sc,'O',foto=states)
            registra(sc,'O',data);nav0,o0=data[:2]
            pairs=[];traces=[]
            for k,snap in states.items():
                h=k-lag;cash=snap[0];pos,gates,cost,watch,pending,urgent,memo,last=snap[11:]
                r=op.confronto(h,k,pos,cash,gates,urgent,S[sc])
                if r is None or r['C']==r['b']:continue
                end=k+26
                # Prova di ripartenza su ciascuna coppia, inclusi blocchi di quantità ancora attivi.
                v,a,*_=simula(sc,'O',end,k,ripresa=snap)
                np.testing.assert_array_equal(v,nav0[k:end+1])
                np.testing.assert_array_equal(a,o0[(o0['day']>=k)&(o0['day']<end)])
                path=[v];days_in=[];stops=[]
                for life in DUR:
                    value,orders,ids,logs,sel,c=simula(sc,'D',end,k,ripresa=snap,fixed=(r,life))
                    assert len(sel.events)==1 and value[0]==v[0]
                    days_in.append(sel.events[0]['sedute']);stops.append(sel.events[0]['fine'])
                    path.append(value)
                path=np.stack(path);traces.append(path)
                r.update(y=(path[1:,-1]-v[-1])/v[0],retO=v[-1]/v[0]-1,dur=days_in,exit=stops)
                pairs.append(r)
            mdl,prev=apprendi(pairs,mo);teachers.append(mdl)
            if g=='FULL':controlla(pairs,mo,mdl)
            for tag,v in mdl.items():arch[sc+'_durata_'+tag]=v
            arch[sc+'_storie']=np.array(traces).reshape(-1,4,27)
            arch[sc+'_previsioni']=prev
            rami.append(pairs)
            if g=='FULL':info(g,sc,'rami',len(pairs))
        # Diagnosi sugli stessi stati iniziali. Le etichette restano fuori dalla scelta.
        docs=[]
        for l,pairs in enumerate(rami):
            for i,r in enumerate(pairs):
                t=month[r['h']];model=teachers[l]
                ready=model['count'][t,0]>=12
                rec={k:v for k,v in r.items() if k not in ('y','dur','exit')}
                rec.update(scenario='c'+str(l+1),train=model['count'][t,0],validazione=model['count'][t,1],ultimo=model['count'][t,2],
                     specifica=model['pick'][t],stima=int(ready))
                for j,life in enumerate(DUR):
                    rec['val'+str(life)]=r['y'][j];rec['vita'+str(life)]=r['dur'][j];rec['fine'+str(life)]=r['exit'][j]
                    rec['prev'+str(life)]=np.r_[1.,vettore(r)]@model['B'][t,:,j] if ready else np.nan
                for nome in 'DE':
                    _,life=decidi(r,teachers,t,l+1,nome)
                    rec['scelta'+nome]=life;rec['val'+nome]=r['y'][DUR.index(life)] if life else 0.
                docs.append(rec)
        pd.DataFrame(docs).to_csv(V/(g+'_rami.csv'),index=False)
        for sc in S:
            if sc[0]=='s':registra(sc,'O',simula(sc,'O'))
            for nome in ('ZABCDEgG' if g=='FULL' else 'ZABCDE'):
                if nome=='Z':
                    kk=key(g,sc,'Z');data=(old[kk],ordini[kk],base,None,None,{})
                else:data=simula(sc,nome)
                registra(sc,nome,data)
                if g=='FULL' and sc=='c1' and nome in ('D','E'):
                    y,o,ids=data[:3]
                    for t in (24,36,47,48,60,72):
                        cut=mo[t];v0,o0,i0,*_=simula(sc,nome,cut)
                        np.testing.assert_array_equal(v0,y[:cut+1]);np.testing.assert_array_equal(o0,o[o['day']<cut])
                        np.testing.assert_array_equal(i0[:cut-1],ids[:cut-1])
            if g=='FULL':info(g,sc,'conti ok')
    pd.DataFrame(eventi).to_csv(V/(g+'_scelte.csv'),index=False)
    pd.DataFrame(records).to_csv(V/(g+'_audit.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arch);tmp.replace(dest)
    predict.cache_clear();op.storia.cache_clear()
    info(g,'fine',len(records))
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    todo=sys.argv[3:] or G
    if jobs==1:
        for g in todo:gruppo(g)
    else:
        with mp.get_context('fork').Pool(jobs) as pool:list(pool.imap_unordered(gruppo,todo,chunksize=1))
    info('OK')
