"""Diagnosi aggiuntiva F26-X."""
from liste import *
from decisione import coppie,costruisci,dati,stima,decidi
from functools import lru_cache
import verifica
db=dict(e,ix=np.arange(nc))
def gruppo(g):
    dest=V/(g+'_extra.npz')
    if dest.exists() or not (V/(g+'_conti.npz')).exists():return
    args,common=contesto(g);_,base,w,mode,dist,cp=args
    extra=prepara_gruppo(g,e,groups)
    arch={};records=[];events={};lista={};report=[]
    righe=pd.read_csv(V/(g+'_scelte.csv'))
    with np.load(V/(g+'_liste.npz')) as z:
        for i in '12':
            sc='c'+i
            rows=[{k:v for k,v in row.items() if not pd.isna(v)} for row in righe[righe.osservatore==sc].to_dict('records')]
            lista[i]=z[sc];events[i]=coppie(base,w,z[sc],rows,n-1-int(i))
            recon,_=costruisci(base,w,events[i],'B',None)
            assert np.array_equal(recon[w>0],z[sc][w>0])
    with np.load('sim3/'+m+'_nav.npz') as H:arch['H']=H[key(g,'c1','H')]
    with np.load('sim23/'+m+'_nav.npz') as old,np.load('sim23/'+m+'_ordini.npz') as ordini:
        cache={i:carica(g,'c'+i,old) for i in '12'}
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

        def simula(sc,ids,cut=n-1,start=0,foto=None,ripresa=None):
            reg=[];att=[];cfg=callbacks[sc]
            def quota(z):
                r=cfg(z)
                if ripresa is None:reg.append(r)
                return r[9]
            y,o,L,c=mot(m,ids,w,mode,dist,cp,start,cut,**common,**scenario(sc),decidi=quota,
                          attese=att,fotografie=foto,ripresa=ripresa)
            assert not c['anticipati'] and not c['nuovi_gap'] and L[-1]<1.e-6
            logs=(np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9))
            return y,o,logs
        def registra(sc,nome,ids,data):
            cod=sc+'_'+nome
            y,o,logs=data
            if nome=='O':
                kk=key(g,sc,'E')
                np.testing.assert_array_equal(y,old[kk]);np.testing.assert_array_equal(o,ordini[kk])
            audit=verifica.conto(db,sc,0,ids,w,common['quote'],d[g+'_br'],cp,dist,y,o,logs)
            records.append(dict(area=m,gruppo=g,scenario=sc,conto=nome,**audit))
            arch[cod]=y;arch[cod+'_ord']=o
            if nome not in 'OZ':arch[cod+'_ids']=ids
            if logs:arch[cod+'_azioni'],arch[cod+'_limiti']=logs
        ev=events['1']
        for pairs in ev.values():
            for r in pairs:r['X']=r['B'] if r['D']==r['B'] else r['b']
        with np.load(V/(g+'_conti.npz')) as main:
            decisioni=dict(zip(main['h'],main['scelte']))
            for sc in S:
                age=eta(main[sc+'_O']);end=n-1-S[sc][0]
                for name in ('RX'+('JK' if m=='TR' and g=='FULL' and sc=='c2' else '')):
                    if name=='R':
                        ids=base.copy()
                        for h,pairs in ev.items():
                            if h>=end or age[h-1]<63:continue
                            for r in pairs:
                                for day,i in r['slot']:
                                    if day<end:ids[day,i]=r['D']
                        mask=(ids[:,0]==ids[:,1])&(w>0).all(1)&(ids!=base).any(1)
                        test=ids.copy();test[mask]=base[mask]
                        np.testing.assert_array_equal(test,main[sc+'_D_ids'])
                        ids[mask]=main[sc+'_B_ids'][mask]
                        stats=dict(conflitti=mask.sum(),sedute_diverse=((ids!=base)&(w>0)).any(1).sum())
                    elif name=='X':
                        ids,stats=costruisci(base,w,ev,'X',age,stop=end)
                    else:
                        ids,stats=costruisci(base,w,ev,'D' if name=='J' else 'E',eta(main['c1_O']),decisioni,stop=end)
                        np.testing.assert_array_equal(ids[:end],main['c1_'+('D' if name=='J' else 'E')+'_ids'][:end])
                    assert not ((ids[:,0]==ids[:,1])&(w>0).all(1)&(ids!=base).any(1)).any()
                    match='O' if np.array_equal(ids,base) else ('D' if np.array_equal(ids,main[sc+'_D_ids']) else None)
                    if match:
                        ref=sc+'_'+match
                        data=(main[ref],main[ref+'_ord'],(main[ref+'_azioni'],main[ref+'_limiti']))
                    else:data=simula(sc,ids)
                    registra(sc,name,ids,data)
                    report.append(dict(area=m,gruppo=g,scenario=sc,conto=name,**stats))
    pd.DataFrame(report).to_csv(V/(g+'_supp.csv'),index=False)
    pd.DataFrame(records).to_csv(V/(g+'_check.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arch);tmp.replace(dest)
    info('extra',g,'ok')
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    todo=sys.argv[3:] or G
    if jobs==1:
        for g in todo:gruppo(g)
    else:
        with mp.get_context('fork').Pool(jobs) as pool:list(pool.imap_unordered(gruppo,todo,chunksize=1))
    info('OK')
