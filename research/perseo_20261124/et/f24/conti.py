"""Conti autonomi F24. Uso dalla radice di replica con python3 f24/conti.py TR 3."""
import sys
sys.path[:0]=['f23','f23/audit','f23tr']
from rami import *
from collettivo import etichette,prepara_gruppo
from stima import valuta,scegli
from modelli import stato
import motore_tr,verifica
from stima24 import Pannello,stime,COST
from scelta import Selettore
import multiprocessing as mp
assert __debug__
V=Path('sim24')/m
groups=etichette(m)
p=Pannello(e,groups);db=dict(e,ix=np.arange(nc))
simlib=motore_tr.prepara(e,arrays,e['vol'])
def gruppo(g):
    dest=V/(g+'_conti.npz')
    if dest.exists():return
    args,common=contesto(g);_,base,w,mode,dist,cp=args
    assert dist.shape[1]>=nc
    with np.load(V/(g+'_fit.npz')) as z:nuovo=dict(z)
    predict=stime(p,g,nuovo)
    extra=prepara_gruppo(g,e,groups)
    arch={};records=[];eventi=[]
    with np.load('sim3/'+m+'_nav.npz') as H:arch['H']=H[key(g,'c1','H')]
    def run(sc,nome,cut=n-1):
        ids=base.copy();reg=[];att=[];lag,volume,bp,_=S[sc]
        size=nome not in ('g','G')
        selector=Selettore(p,predict,base,w,cp,common['quote'],volume,'E' if nome=='G' else nome) if nome not in ('O','g') else None
        def decidi(z):
            t=month[int(z[0])];x,st=stato(e,z,age,bp)
            v=valuta(np.r_[x,extra(z)[:-1]],t,5,model,target,model['x'])
            q=scegli(st,v,model['se'][t],True)
            reg.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
            return q
        y,o,L,c=simlib(m,ids,w,mode,dist,cp,0,cut,**common,**scenario(sc),
                     decidi=decidi if size else lambda z:1.,attese=att,selettore=selector)
        assert not c['anticipati'] and not c['nuovi_gap'] and L[-1]<1.e-6
        logs=(np.array(reg,float).reshape(-1,24),np.array(att,int).reshape(-1,9)) if size else None
        return y,o,ids,logs,selector,c
    with np.load('sim23/'+m+'_nav.npz') as old,np.load('sim23/'+m+'_ordini.npz') as ordini:
        for lagbase in ('c1','c2'):
            with np.load(f'sim23/{m}_{g}_{lagbase}_fit.npz') as z:model=dict(z)
            with np.load(f'sim23/{m}_{g}_{lagbase}_rami.npz') as z:target=z['y']
            age=eta(old[key(g,lagbase,'g')])
            for sc in (lagbase,'s'+lagbase[-1]):
                for nome in ('ZOABCDEgG' if g=='FULL' else 'ZOABCDE'):
                    cod=sc+'_'+nome
                    if nome=='Z':
                        y=old[key(g,sc,'Z')];o=ordini[key(g,sc,'Z')];ids=base;logs=selector=None;c={}
                    else:
                        y,o,ids,logs,selector,c=run(sc,nome)
                        if nome in ('O','g'):
                            kk=key(g,sc,'E' if nome=='O' else 'g')
                            np.testing.assert_array_equal(y,old[kk]);np.testing.assert_array_equal(o,ordini[kk])
                        if g=='FULL' and sc=='c1' and nome=='E':
                            for t in (24,36,47,48,60,72):
                                cut=mo[t];v0,o0,i0,*_=run(sc,nome,cut)
                                np.testing.assert_array_equal(v0,y[:cut+1])
                                np.testing.assert_array_equal(o0,o[o['day']<cut])
                                np.testing.assert_array_equal(i0[:cut-1],ids[:cut-1])
                    if selector is not None:
                        for evt in selector.events:eventi.append(dict(conto=nome,scenario=sc,**evt))
                    audit=verifica.conto(db,sc,0,ids,w,common['quote'],d[g+'_br'],cp,dist,y,o,logs)
                    records.append(dict(area=m,gruppo=g,scenario=sc,conto=nome,attese_dati=c.get('attese_dati',0),**audit))
                    arch[cod]=y;arch[cod+'_ord']=o
                    if selector is not None:arch[cod+'_ids']=ids
                    if logs:arch[cod+'_azioni'],arch[cod+'_limiti']=logs
                    if g=='FULL':info(g,sc,nome,'OK')
    out=pd.DataFrame(eventi)
    # Solo dopo aver chiuso ogni conto si consultano i risultati futuri a 21 aperture.
    for i,r in out[out.motivo=='confronto'].iterrows():
        h=int(r.h);a=int(r.a);b=int(r.b);lag,part,bp,_=S[r.scenario]
        l=list(S).index(r.scenario);k=int(r.k)
        assert k==h+lag
        Y,raw=p.y(h)
        def delta(j):
            return ((raw[j,lag-1] if j==a else Y[j,l])-Y[b,l])*100
        for name in ('A','B','C','D','E','scelto'):
            j=int(r[name]);out.at[i,'vantaggio_'+name]=delta(j)
        j=int(r.scelto)
        out.at[i,'lordo']=100*(raw[j,lag-1]-raw[b,lag-1])
        out.at[i,'vantaggio1']=100*((raw[j,0] if j==a else Y[j,0])-Y[b,0])
        out.at[i,'vantaggio2']=100*((raw[j,1] if j==a else Y[j,1])-Y[b,1])
    out.to_csv(V/(g+'_scelte.csv'),index=False)
    pd.DataFrame(records).to_csv(V/(g+'_audit.csv'),index=False)
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arch);tmp.replace(dest)
    predict.cache_clear()
    info(g,'fine',len(records))
if __name__=='__main__':
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    todo=sys.argv[3:] or G
    if jobs==1:
        for g in todo:gruppo(g)
    else:
        with mp.get_context('fork').Pool(jobs) as pool:
            list(pool.imap_unordered(gruppo,todo,chunksize=1))
    info('OK')
