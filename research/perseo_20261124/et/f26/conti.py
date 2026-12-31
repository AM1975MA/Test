"""Conti autonomi F26. Percorsi appaiati per la stima netta sul conto O."""
from liste import *
from decisione import coppie,costruisci,dati,stima,decidi
from functools import lru_cache
import verifica
db=dict(e,ix=np.arange(nc))
def gruppo(g):
    dest=V/(g+'_conti.npz')
    if dest.exists():return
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
        ev=events['1'];hs=np.array(sorted(ev),int);Y=np.full((len(hs),4),np.nan)
        for l,sc in enumerate(['c1','c2']):
            lag=S[sc][0];states={h+lag:None for h in hs if h+lag+21<n}
            data=simula(sc,base,foto=states);registra(sc,'O',base,data);nav0,o0=data[:2]
            traces=[]
            for j,(k,snap) in enumerate(states.items()):
                h=k-lag;assert hs[j]==h
                y,o,_=simula(sc,base,k+21,k,ripresa=snap)
                np.testing.assert_array_equal(y,nav0[k:k+22])
                np.testing.assert_array_equal(o,o0[(o0['day']>=k)&(o0['day']<k+21)])
                path=[y]
                for i,op in enumerate('BD'):
                    ids,_=costruisci(base,w,ev,op,None,only=h,stop=h+21)
                    v,a,_=simula(sc,ids,k+21,k,ripresa=snap)
                    assert v[0]==y[0]
                    Y[j,l*2+i]=(v[-1]-y[-1])/y[0]
                    path.append(v)
                traces.append(np.stack(path))
            arch[sc+'_rami']=np.array(traces).reshape(-1,3,22)
        fixed=eta(arch['c1_O'])
        X=np.array([dati(ev[h],fixed) for h in hs],float).reshape(-1,14)
        pred,rec,coef=stima(hs,X,Y,mo)
        scelte={h:decidi(ev[h],v) for h,v in zip(hs,pred)}
        arch.update(h=hs,x=X,y=Y,pred=pred,convalida=rec,coef=coef,scelte=np.array(list(scelte.values()),dtype='U1'))
        if g=='FULL':
            for t in (24,36,47,48,60,72):
                ix=hs<mo[t];y0=Y[ix].copy();y0[hs[ix]+23>mo[t]]=np.nan
                p0,r0,b0=stima(hs[ix],X[ix],y0,mo[:t+1])
                for a,b in [(p0,pred[ix]),(r0,rec[:t]),(b0,coef[:t])]:np.testing.assert_allclose(a,b,rtol=0.,atol=1.e-11)
        for sc in S:
            lag=S[sc][0];last=n-1-lag
            if sc[0]=='s':registra(sc,'O',base,simula(sc,base))
            age=eta(arch[sc+'_O'])
            ref=key(g,sc,'Z');registra(sc,'Z',base,(old[ref],ordini[ref],None))
            known={base[:last].tobytes():(arch[sc+'_O'],arch[sc+'_O_ord'],(arch[sc+'_O_azioni'],arch[sc+'_O_limiti']))}
            for nome in 'LABCDEF':
                src=events[sc[-1]] if nome=='A' else ev
                trigger=None if nome=='L' else (fixed if nome=='F' else age)
                op=nome if nome in 'CDE' else 'B'
                ids,stats=costruisci(base,w,src,op,trigger,scelte,stop=last)
                code=ids[:last].tobytes()
                if code not in known:known[code]=simula(sc,ids)
                data=known[code];y,o=data[:2]
                registra(sc,nome,ids,data)
                if m=='TR' and g=='FULL':
                    if nome=='L' and sc=='c1':
                        with np.load('simtr/c1.npz') as a:
                            np.testing.assert_array_equal(y,a['EL']);np.testing.assert_array_equal(o,a['ordini_EL'])
                    if nome=='A' and sc in ('c1','c2'):
                        with np.load('sim25/TR/stallo.npz') as a:
                            np.testing.assert_array_equal(y,a[sc+'_S']);np.testing.assert_array_equal(o,a[sc+'_S_ord'])
                    if sc=='c2' and nome in 'BF':
                        np.testing.assert_allclose(y[-1],82850.93295497994 if nome=='B' else 75588.79209480177,rtol=0,atol=.00001)
                if g=='FULL' and nome in 'BE' and sc[0]=='c':
                    for t in (24,36,47,48,60,72):
                        cut=mo[t];trunc,_=costruisci(base,w,src,op,trigger,scelte,stop=cut-lag)
                        np.testing.assert_array_equal(trunc[:cut-lag],ids[:cut-lag])
                        vv,oo,_=simula(sc,trunc,cut)
                        np.testing.assert_array_equal(vv,y[:cut+1]);np.testing.assert_array_equal(oo,o[o['day']<cut])
                eligible=[h for h in hs if h<last and age[h-1]>=63]
                report.append(dict(area=m,gruppo=g,scenario=sc,conto=nome,**stats,date_stallo=len(eligible),
                       disponibili=sum(scelte[h]!='O' or rec[month[h],0]>=12 for h in eligible),
                       sceglieB=sum(scelte[h]=='B' for h in eligible),sceglieD=sum(scelte[h]=='D' for h in eligible)))
            if g=='FULL':info(g,sc,'conti ok')
    pd.DataFrame(report).to_csv(V/(g+'_decisioni.csv'),index=False)
    pd.DataFrame(records).to_csv(V/(g+'_audit.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arch);tmp.replace(dest)
    info('conti',g,'ok')
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    todo=sys.argv[3:] or G
    if jobs==1:
        for g in todo:gruppo(g)
    else:
        with mp.get_context('fork').Pool(jobs) as pool:list(pool.imap_unordered(gruppo,todo,chunksize=1))
    info('OK')
