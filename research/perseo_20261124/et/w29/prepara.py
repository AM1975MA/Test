"""Ricalcolo di BP da W28 ed estrazione delle proposte senza esiti esterni nelle matrici dei segnali."""
from pathlib import Path
import sys,os,inspect
root=Path.cwd()
sys.path.insert(0,str(root/'W28'))
import apertura as AA
from base import *
sys.path.insert(0,str(root/'W28'))
import capienza as CAP, vigilia as VG
from strategie import banda
w=root/'W29';p29=w/'privato'
fixed='BP RANG VOTO RIDGE TERZO PARI INV CORR VOLA CODA MERC TREND PROFIT CALO STRESS STOP LARGO RIENTRO RAPIDO BANDA GRADI LIQ DIFESA DIVERS RECUP MISTO'.split()
labels=fixed+['N','NC','R']
scenes=['base','ritardo','vol10','vol1']
def setup_market():
    for m in M:
        days=pd.DatetimeIndex(conto.carica(m)['dates']);conto.griglia(m,m=='TR')
        if m=='TR':
            with np.load(root/'conto_TR/barre.npz') as z:CAP.market_volume[m]=z['raw'][:,:,4].copy()
        else:
            with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as z:
                ii=pd.DatetimeIndex(z['dates']).get_indexer(days);assert ii.min()>=0
                CAP.market_volume[m]=z['volume'][ii]
def distinct(raw):
    q=np.sort(raw,axis=2)
    a=1/((q[:,:,None,:]==q[:,None,:,:]).all(-1).sum(-1))
    return a/a.sum(1,keepdims=True)
def check(g):
    pp,pred=select(g);qq=K.s11(g,pred);res=[]
    for m in M:
        z=model.market(m);mo=np.flatnonzero(~z.days.to_period('M').duplicated())
        init=mo[27];st=mo[48];end=mo[-1];keep=U[f'{g}_{m}_B']
        same(keep,np.ones(z.cash,bool) if g=='FULL' else P.allcat.loc[P.allcat.market==m,g].to_numpy(bool))
        ti=K.ridge(m,pp[m],keep)
        aa,bp,beta,dense,ext,summaries=AA.estendi(g,m,pp[m],keep,mo)
        with np.load(out/f'est_{g}_{m}.npz') as ar,np.load(out/f'cap_{g}_{m}.npz') as cap,np.load(out/f'vig_{g}_{m}.npz') as vig,np.load(out/f'{g}_{m}.npz') as parent:
            same(bp,ar['bp']);same(aa,ar['ba'])
            new=dict(pp[m],pair=bp);lib=C.getlib(m,new,pred)
            raw=A.assembly(m,z,new)
            assert np.r_[keep,True,True][raw[init:end]].all()
            d,_,F,_=W.form(m,new,pred,keep)
            BASE=banda(F,init)
            R=tuple(a[0] for a in C.getlib(m,pp[m],pred))
            BA=banda(W.form(m,dict(pp[m],pair=aa),pred,keep)[2],init)
            alpha=np.concatenate([.6*distinct(raw[:,:9]),.4*distinct(raw[:,9:])],axis=1)
            vv=A.finalvote(lib,alpha,z.cash,d[2:])
            V=banda(layers(vv,1,0,True),init)
            mat=np.zeros((z.n,z.cash+2));ix=np.arange(z.n)
            np.add.at(mat,(ix[None,:,None],lib[0]),lib[1]*A.vote(raw)['D'].T[:,:,None])
            mat[:,z.cash:]=0
            for j in range(2):
                use=mat.argmax(1);same(np.where(mat[ix,use]>0,use,z.cash),BASE[0][:,j])
                mat[ix,use]=0
            use=mat.argmax(1);third=np.where(mat[ix,use]>0,use,z.cash)
            data={'third':third,'mo':mo,'keep':keep,'dates':z.days.values}
            for tag,plan in [('BP',BASE),('R',R),('RANG',BA),('VOTO',V),('BANDA',F)]:
                for key,x in zip(A.fields,plan):
                    data[tag+'_'+key]=x
                    if tag in ('BP','RANG','R'):
                        name='BA' if tag=='RANG' else tag
                        same(x[st:end],(parent if tag=='R' else ar)[name+'_'+key])
            cnt=orders=0
            for tag,plan in [('BP',BASE),('R',R)]:
                for sc in stress:
                    v,f,lim,err,cash=run(m,plan,st,end,sc,True)
                    key=tag+'_'+sc
                    ref=ar if tag=='BP' else parent
                    same(v,ref[key]);same(f,ref[key+'_ord']);cnt+=1;orders+=len(f)
                    ids,weights,mode,br,cp,shock=plan;dist=A.Dist(m,br)
                    lag,bps,slip,_=stress[sc]
                    if sc!='severo':
                        v,f,_=VG.simprev(m,ids,weights,mode,dist,cp,st,end,lag,bps,slip,1,0.,shock)
                        same(v,vig[key]);same(f,vig[key+'_ord']);cnt+=1;orders+=len(f)
                    v,f,_=CAP.simcap(m,ids,weights,mode,dist,cp,st,end,lag,bps,slip,1,.01 if sc=='severo' else .1,shock)
                    same(v,cap[key]);same(f,cap[key+'_ord']);cnt+=1;orders+=len(f)
            assert cnt==16
            np.savez_compressed(p29/f'seg_{g}_{m}.npz',**data)
            res.append([g,m,keep.sum(),ext.sum(),len(ti),min(t[1] for t in ti.values()),len(qq),max(t[-1] for t in qq),cnt,orders])
    print(g,flush=True)
    return res
def pool(fn):
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        return pool.map(fn,groups,chunksize=1)
if __name__=='__main__':
    setup();setup_market();AA.bank={}
    for m in M:
        z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
        hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        AA.bank[m]=[AA.allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
    items=pool(check)
    a=pd.DataFrame(sum(items,[]),columns='gruppo area candidati ammessi date_ridge distacco trimestri erroreS11 conti ordini'.split())
    assert len(a)==93 and a.distacco.min()>=5
    a.to_csv(p29/'controlli.csv',index=False)
    print('Conti e ordini riprodotti',a.conti.sum(),a.ordini.sum())
